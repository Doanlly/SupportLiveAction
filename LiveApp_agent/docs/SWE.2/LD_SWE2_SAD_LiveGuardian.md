Software Architectural Design

LiveGuardian

**Project Code: LD**

| Version | 1.0.6 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 3 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: record that violation_events and mandatory_events are local-only tables<br>Section 2: align with the shared decisions A-SP-36 and A-SP-40 (ViolationRepository and GuardianEventDao descriptions, purge of the 12-month retention by LocalDataManager, table paragraph of the data types) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: scope, boundary and references follow shared_ports v1.2<br>Section 2: GuardianEngine reads the phase through LiveStateReader (A-SP-48); suspend disarm, ViolationLogger start and flush, ViolationEvent.replacement and the final status read by LiveEngine (A-SP-49); AppStartGate (A-SP-51); LiveDisplayStandards; interfaces 50 to 55<br>Section 3: INIT rewritten in the start and end order of A-SP-54 with the arm failure branch; ENDED sequence rewritten; `ref` step limits (A-SP-50); expiry steps of the display timers; Output lines; modes, concurrency and resources updated | 2026-12-21 PROP-02 and review fixes | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Section 2: the relationship of `LiveEngine` to `GuardianEngine` says that the Guardian is armed before the session enters LIVE (A-SP-54) | Cross-SAD reconciliation (A-SP-54) | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.5 | 24-Dec-2026 PROP-03<br>U4: `GuardianEngine.warningsOff` and the fixed line "Cảnh báo từ cấm đang tắt" (FALLBACK, PAUSED_INTERRUPTED, LIVE with the ASR not listening for more than 2 s); add the realization of LD_GuardianAlert_UC_001_SC_EXCEPTION_004 (LD_GuardianAlert_UC_001_SQ_013)<br>U6: the alert banner sits below the reading zone and the current sentence<br>M4: a personal keyword that raised a dictionary row keeps its suggestion | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |
| 6 | 24-Dec-2026 | 1.0.6 | 24-Dec-2026 Q-beh-F10-24<br>Sections 2 and 3: `warningsOff` also follows the listening state of the ASR in PAUSED_MANUAL (LD_GuardianAlert_UC_001_SQ_013) | The ASR restart loop of F10 now runs in PAUSED_MANUAL (A-SP-72) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 GuardianAlert – Alert on Prohibited Phrase](#312-guardianalert--alert-on-prohibited-phrase)
    - [3.1.3 GuardianAlert – Suppress Repeated and Allowed Alerts](#313-guardianalert--suppress-repeated-and-allowed-alerts)
    - [3.1.4 MandatoryPhrase – Remind and Acknowledge Mandatory Phrase](#314-mandatoryphrase--remind-and-acknowledge-mandatory-phrase)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F08 LiveGuardian of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of LiveGuardian: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 3 usecases and 28 scenarios of its SRS. LiveGuardian watches the ASR text of a LIVE session on screen S10, alerts the seller when a prohibited phrase or a personal keyword is said (red border, banner, vibration by severity), keeps the seller from being alerted twice for the same entry within 10 seconds, reminds the seller to say a mandatory phrase (blue card), and records the violation and mandatory events of the session. It works fully on the device and needs no network.

Design rules that govern the implementation:
- Hot path: from the ASR partial result to the first alert frame the budget is 300 ms (p95) (NFR-PERF-001). The lookup runs on the single matcher thread (`AppDispatchers.matcher`), uses only the index held in memory and touches no disk and no network; the violation event is queued and written on the IO dispatcher.
- The alert never waits for the database: a failed write is logged in the technical log (30 days) and the alert has already been shown.
- BR-004: no audio and no transcript are stored; an event holds the keyword, the time and the level only; the technical log holds no matched text.
- The Guardian matches nothing itself: normalization, allowlist and syllable matching belong to the Matcher (F05); the Guardian reads the hits and the coverage ratio.
- The hard constraints C-1..C-4 are not touched: no AI service, no payment, no data of other apps, and the Guardian sends no network request.
- Start and end of a session (A-SP-54): the Guardian arms before the ASR starts, so the first partial result is evaluated; a failed `arm` cancels the start. At the end the Guardian records `missed` when the phase ENDED arrives, and the `suspend` `disarm` waits until the queued events are written before the report is built (A-SP-49).
- The Guardian only reminds. Texts shown to the user never state that the session violates a law or a platform policy, and the app never claims that a session is compliant (BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật.").

## 1.2 Scope
The SAD covers FR-LIVE-005 (look up every partial and final result in the index in memory; no repeat alert of the same entry within 10 seconds), FR-LIVE-006 (alert by severity: border, vibration and banner for severity 3, banner for severity 2, record only for severity 1; personal keywords at level 1, 2 or 3), FR-LIVE-007 (mandatory phrase: reminder card, check mark at 80 % of the syllables, said, reminded and missed events), BR-008 and NFR-PERF-001, realized by the usecases LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002 and LD_MandatoryPhrase_UC_001. The target modules are `live-engine` (engine, tracker, adapter, writer, technical log), `core` (ViolationRepository, GuardianEventDao) and `ui` (the Guardian pane of S10); the Matcher lives in module `matcher`.

Components in scope (MAIN): AlertOverlay, GuardianPresenter, GuardianEngine, MandatoryPhraseTracker, AlertDispatcher, ViolationLogger, GuardianTechLog, ViolationRepository and GuardianEventDao. GuardianEngine, AlertDispatcher, ViolationLogger and ViolationRepository are the owners of the shared port SP-08; the pane contract of AlertOverlay and GuardianPresenter follows A-SP-21.

Boundary with other functions and systems:
- LiveSessionLifecycle (F10) owns the screen S10 (LiveScreen, LiveViewModel), the session state machine (LiveEngine) and the ASR text (AsrEngine); they appear here as RELATED components. The panes of F08 are drawn by LiveScreen and fed by LiveViewModel. LiveEngine arms the Guardian before it starts the ASR, reads the final mandatory status and calls the `suspend` `disarm` after the engines stop (A-SP-49, A-SP-54). The Guardian reads the session phase through `LiveStateReader` (provider LiveStateHolder in `core`) and never injects LiveEngine (A-SP-48).
- TextMatcher (F05) and DictionarySync (F12) own the matching, the effective rules and the dictionary; the Guardian reads them once at arm time through EffectiveRulesResolver, DictionaryStore and Matcher (SP-05, SP-06, SP-07). Personal keywords come from F14, the plan from F13 (SP-13) and the products and categories of the session from F02; `arm` waits for `AppStartGate.await()` first so that the plan, the keywords and the settings are loaded (A-SP-51).
- LiveDirectorClock (F09) calls `GuardianEngine.onMilestone`; it never reads the state of the Guardian. PostLiveReport (F11) reads the events through ViolationRepository (SP-08, SP-25); it does not read the engine: the final mandatory status reaches it in the handover that LiveEngine builds (A-SP-49).
- AppSettings (F14) owns the vibration setting and HapticPlayer; the Guardian reads the setting from memory and asks for one pulse; the flash timing of the border comes from `LiveDisplayStandards.flashSchedule` (F14, A-SP-37). AccountPrivacy (F01) owns the owner id and the purge of old data (LocalDataManager).
- Local-only data (A-SP-36, A-SP-40, A-F08-145): `violation_events` and `mandatory_events` stay on the device and are never synchronised; `SyncEngine` does not list them and `ViolationRepository` calls no `SyncRequester`. F01 `LocalDataManager` exports, backs up and deletes them with the other user data and calls `ViolationRepository.purgeOlderThan` for the 12-month retention; PostLiveReport reads them through `eventsFor` and `mandatoryEventsFor` (SP-25). The row stamps `owner_id`, `updated_at`, `deleted_at` and `dirty` are written as for every user table but nothing reads `dirty`. The system operations on both tables (change of owner, wipe by owner) are done by `UserTableDao` of F01 with `sync = false` in the table spec (A-SP-57).
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. Android APIs: the vibration motor is used only through HapticPlayer (F14) and the app-private directory only for the technical log (no permission); Compose, ViewModel, Room and Flow are the other platform dependencies.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Guardian | The F08 function that watches the ASR text during LIVE, raises alerts and reminders and records events |
| 2 | ASR partial / final result | Text delivered by the speech recognizer while the seller speaks (partial, grows) or when an utterance ends (final) |
| 3 | Severity | Level 1 (record only), 2 (yellow banner) or 3 (red border, vibration, black banner with red frame) of a dictionary entry or of a personal keyword |
| 4 | Personal keyword | A word added by the user (F14) with a level 1 to 3, default 2; shown with the label "từ do bạn thêm" |
| 5 | Allowlist context | A phrase such as "không cam kết 100%" in which a forbidden term is allowed; decided by the Matcher (BR-007) |
| 6 | Cooldown | The 10-second window after an alert in which the same entry raises no new alert; half-open: 0 s to under 10 s |
| 7 | Mandatory phrase | A phrase the seller must say (TPBVSK: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh", BR-008) |
| 8 | Milestone | A moment reported by DirectorClock: a repeat milestone every 15 minutes or the switch to a product (GuardianMilestone) |
| 9 | Reminder card | The blue card "Nhắc: hãy nói …"; it gets a ✓ when the phrase is said and is removed 3 seconds later |
| 10 | said / reminded / missed | The three statuses of a mandatory phrase recorded in `mandatory_events` |
| 11 | Hot path | The chain from an ASR result to the first alert frame; budget 300 ms (p95) |
| 12 | TPBVSK | Thực phẩm bảo vệ sức khỏe (health supplement) |
| 13 | Pane | One part of screen S10 with its own UiState and presenter (A-SP-21); the Guardian pane is AlertOverlay with GuardianPresenter |
| 14 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 15 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-LIVE-005..007, BR-004, BR-005, BR-007, BR-008, NFR-PERF-001) |
| 2 | LD_SWE1_LiveGuardian_SRS.md | 0.4 | SWE.1 requirements of this function: 3 usecases, 28 scenarios, with the PROP-03 package applied |
| 3 | LiveGuardian_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q23 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types (v1.2 amendments of 2026-12-21) |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | LiveGuardian_QA_Log.md | - | SWE.2 assumptions (A-F08-nnn) and open questions of this SAD |
| 7 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, Channel, SharedFlow and StateFlow, main-safe suspend functions |
| 8 | Android Developers: Room persistence library | - | Room DAO, transactions |
| 9 | Android Developers: Vibrate for haptic feedback | - | Vibrator and VibrationEffect, used through HapticPlayer |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types and the UI texts (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F08-nnn` in `docs/SWE.2/QA/LiveGuardian_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 28 scenarios of the 3 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).
# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-LiveGuardian-01 — Guardian pane, alert pipeline and mandatory phrase reminder on screen S10

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-ALERT | AlertOverlay | UI | Composable | Vẽ viền đỏ nhấp nháy, banner cảnh báo (dưới vùng đọc), thẻ nhắc xanh dương và dòng cảnh báo tắt của pane Guardian từ AlertUiState; nhịp nháy lấy từ LiveDisplayStandards | CMP-UI-STG-LIVESTD |
| CMP-UI-ALERTPRES | GuardianPresenter | Presentation | Presenter | Gom GuardianAlert và MandatoryStatus thành AlertUiState (một nơi ghi, luồng Main) và chạy các bộ đếm giờ hiển thị | CMP-LIVE-GUARD, CMP-CORE-DISP |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Kotlin engine (pure) | Nhận partial/final của ASR, hỏi matcher, chống báo lặp 10 giây, phát cảnh báo và sự kiện, công bố cờ cảnh báo tắt, tạm dừng/tiếp tục theo pha phiên; disarm là suspend: xả hàng đợi ghi rồi thả chỉ mục | CMP-LIVE-ALERT, CMP-LIVE-LOG, CMP-CORE-VIOL, CMP-LIVE-GRD-MAND, CMP-ASR, CMP-CORE-LSH, CMP-CORE-ASG, CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-DICT, CMP-CORE-PKW, CMP-BILL-ENT, CMP-MATCH-RULES, CMP-MATCH, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-LIVE-GRD-MAND | MandatoryPhraseTracker | Domain | Kotlin component (pure) | Giữ trạng thái từng câu bắt buộc: lần nhận gần nhất, thẻ nhắc đang mở; quyết định nhắc, đã nói, bỏ lỡ | CMP-MATCH |
| CMP-LIVE-ALERT | AlertDispatcher | Data | Adapter (implements AlertSink) | Cài AlertSink: đọc cài đặt phản hồi trong RAM và nhờ HapticPlayer rung khi cảnh báo mức 3 | CMP-CORE-SET, CMP-CORE-HAPTIC |
| CMP-LIVE-LOG | ViolationLogger | Data | Async writer | Nhận sự kiện bằng hàng đợi không chặn, ghi bất đồng bộ trên IO, ghi log kỹ thuật khi ghi lỗi; start mở hàng đợi, flush đóng và ghi hết | CMP-CORE-VIOL, CMP-LIVE-GRD-TLOG, CMP-CORE-DISP |
| CMP-LIVE-GRD-TLOG | GuardianTechLog | Data | File logger | Ghi log kỹ thuật vào tệp riêng của app, giữ 30 ngày (dọn mỗi lần arm và khi ghi); chỉ có nguồn, mã lỗi, thời điểm | CMP-CORE-DISP |
| CMP-CORE-VIOL | ViolationRepository | Data | Repository (Room) | Một cửa tới bảng violation_events và mandatory_events; đóng dấu owner, thời gian; đọc cho báo cáo; xóa quá 12 tháng | CMP-CORE-GRD-DAO, CMP-CORE-AUTH, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-CORE-GRD-DAO | GuardianEventDao | Data | Room DAO | Truy cập Room tới violation_events và mandatory_events | — |
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Màn S10 (F10): ghép các pane và truyền AlertUiState cho AlertOverlay | CMP-UI-LIVEVM, CMP-UI-ALERT |
| CMP-UI-LIVEVM | LiveViewModel | Presentation | Hilt ViewModel; composes the pane states into `LiveUiState` | ViewModel của S10 (F10): ghép trạng thái pane và gửi sự kiện attach/detach | CMP-UI-ALERTPRES |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine; the only writer of LiveStateWriter (A-SP-48) | Máy trạng thái phiên (F10): arm trước khi bật ASR, đọc trạng thái cuối, ghi pha qua LiveStateWriter, disarm sau khi dừng engine | CMP-LIVE-GUARD, CMP-CORE-LSH |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin engine | Đồng hồ đạo diễn (F09): gọi onMilestone | CMP-LIVE-GUARD |
| CMP-ASR | AsrEngine | Data | Kotlin interface + adapters (SpeechRecognizerAdapter, SherpaOnnxAdapter) | Nhận dạng giọng nói (F10): phát partial/final | — |
| CMP-MATCH | Matcher | Domain | Kotlin facade (pure) | Bộ so khớp thuần Kotlin (F05) | — |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Kotlin component (pure) | Hợp nhất luật hiệu lực (F05) | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room); implements RawRulesSource | Từ điển cục bộ (F12): snapshot | — |
| CMP-CORE-PKW | PersonalKeywordStore | Data | Store (Room; local only, owner-scoped); implements PersonalKeywordSource | Từ khóa riêng (F14) | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Gói Free/Pro (F13) cho RulesQuery.plan | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Cấu hình phiên (F02) | — |
| CMP-CORE-PRODUCT | ProductRepository | Data | Repository (Room) | Sản phẩm của phiên (F02) | — |
| CMP-CORE-SET | AppSettingsStore | Data | Store (DataStore) | Cài đặt phản hồi (F14) | — |
| CMP-CORE-HAPTIC | HapticPlayer | Data | Adapter (PLT-VIB) | Rung thiết bị (F14) | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth + CMP via PLT-CREDMGR); guest mode | Owner id (F01) | — |
| CMP-CORE-RPT | ReportRepository | Data | Repository (Room) | Báo cáo sau live (F11): đọc sự kiện qua ViolationRepository | CMP-CORE-VIOL |
| CMP-CORE-LOCALDATA | LocalDataManager | Data | Backup, restore, export, wipe | Quản lý dữ liệu cục bộ (F01): xóa quá hạn | CMP-CORE-VIOL |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface (nowMs, elapsedNanos) | Đồng hồ hệ thống (core) | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object (main, io, default, matcher = Default.limitedParallelism(1)) | Bộ dispatcher (core) | — |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton; implements LiveStateReader, LiveStateWriter, LiveActivityGate | Chủ trạng thái phiên live (core): chỉ LiveEngine ghi, engine con chỉ đọc (A-SP-48) | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cổng nạp xong chủ sở hữu, gói, từ khóa riêng và cài đặt trước khi arm (A-SP-51) | — |
| CMP-UI-STG-LIVESTD | LiveDisplayStandards | Domain | Kotlin object (pure, F14) | Chuẩn nhấp nháy tối đa 3 lần/giây và token màu của S10 (F14) | — |

#### Component Relationships: CM-LiveGuardian-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | LiveEngine | GuardianEngine | GuardianEngine.arm | sync | LiveEngine kích hoạt Guardian trước khi phiên vào LIVE (A-SP-54) |
| R-02 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts | event | SharedFlow cảnh báo, Presenter là bên thu |
| R-03 | LiveEngine | GuardianEngine | GuardianEngine.mandatoryStatus | sync | LiveEngine đọc trạng thái câu bắt buộc cuối cùng trước khi công bố ENDED (A-SP-49, A-SP-54) |
| R-04 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone | async | Đồng hồ đạo diễn báo mốc, không chờ kết quả |
| R-05 | GuardianEngine | AlertDispatcher | AlertSink.dispatch | sync | Cổng AlertSink do domain sở hữu, AlertDispatcher cài đặt |
| R-06 | GuardianEngine | ViolationLogger | ViolationLogger.record | async | Xếp hàng sự kiện vi phạm, không chặn đường cảnh báo; arm gọi start, disarm gọi flush |
| R-07 | ViolationLogger | ViolationRepository | ViolationRepository.insert | sync | Logger ghi sự kiện vi phạm trên IO |
| R-08 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor | sync | Báo cáo đọc sự kiện vi phạm |
| R-09 | GuardianEngine | ViolationRepository | ViolationRepository.mandatoryEventsFor | sync | Khôi phục thời điểm said; báo cáo đọc độ phủ |
| R-10 | LocalDataManager | ViolationRepository | ViolationRepository.purgeOlderThan | sync | Xóa sự kiện quá hạn 12 tháng |
| R-11 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation | sync | Ghi dòng violation_events |
| R-12 | ViolationLogger | GuardianTechLog | GuardianTechLog.write | sync | Ghi log kỹ thuật khi ghi sự kiện lỗi; start gọi purgeOlderThan để dọn tệp quá 30 ngày |
| R-13 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.load | sync | Nạp câu bắt buộc, nhóm sản phẩm, thời điểm said khi arm |
| R-14 | GuardianPresenter | LiveViewModel | GuardianPresenter.state | event | StateFlow trạng thái pane, LiveViewModel là bên thu |
| R-15 | LiveViewModel | GuardianPresenter | GuardianPresenter.onEvent | sync | LiveViewModel chuyển sự kiện pane |
| R-16 | LiveViewModel | LiveScreen | LiveViewModel.uiState | event | StateFlow LiveUiState về màn hình |
| R-17 | LiveScreen | AlertOverlay | AlertOverlay.render | sync | Màn hình gọi Composable của pane |
| R-18 | AsrEngine | GuardianEngine | AsrEngine.partials | event | Flow partial, Guardian là bên thu |
| R-19 | LiveStateHolder | GuardianEngine | LiveStateReader.state | event | StateFlow pha phiên; Guardian không tiêm LiveEngine (A-SP-48) |
| R-20 | GuardianEngine | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên khi arm |
| R-21 | GuardianEngine | ProductRepository | ProductRepository.products | sync | Đọc sản phẩm khi arm |
| R-22 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot từ điển khi arm |
| R-23 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current | sync | Đọc từ khóa riêng khi arm |
| R-24 | GuardianEngine | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói khi arm |
| R-25 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Hợp nhất luật khi arm |
| R-26 | GuardianEngine | Matcher | Matcher.buildIndex | sync | Dựng chỉ mục một lần khi arm |
| R-27 | MandatoryPhraseTracker | Matcher | Matcher.coverage | sync | Đo độ phủ âm tiết câu bắt buộc |
| R-28 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback | sync | Đọc cài đặt phản hồi trong RAM |
| R-29 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse | sync | Nhờ HapticPlayer rung một xung |
| R-30 | ViolationRepository | AuthRepository | AuthRepository.ownerId | sync | Đọc owner id để đóng dấu |
| R-31 | GuardianEngine | TimeSource | TimeSource.nowMs | sync | Đọc giờ hệ thống |
| R-32 | ViolationRepository | TimeSource | TimeSource.nowMs | sync | Đọc giờ hệ thống |
| R-33 | GuardianPresenter | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho Presenter |
| R-34 | GuardianEngine | AppDispatchers | AppDispatchers.matcher | sync | Dispatcher matcher cho đường nóng |
| R-35 | ViolationLogger | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho ghi sự kiện |
| R-36 | ViolationRepository | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho ghi sự kiện |
| R-37 | GuardianTechLog | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho ghi sự kiện |
| R-38 | LiveEngine | LiveStateHolder | LiveStateWriter.publish | sync | LiveEngine là nơi ghi duy nhất của trạng thái phiên (A-SP-48) |
| R-39 | GuardianEngine | AppStartGate | AppStartGate.await | sync | Chờ nạp xong chủ, gói, từ khóa và cài đặt trước khi dựng luật (A-SP-51) |
| R-40 | AlertOverlay | LiveDisplayStandards | LiveDisplayStandards.flashSchedule | sync | Lấy lịch nháy tối đa 3 lần/giây của F14 |
| R-41 | AsrEngine | GuardianEngine | AsrEngine.state | event | Trạng thái nghe của ASR, dùng cho cờ cảnh báo tắt (PROP-03/U4) |
| R-42 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff | event | StateFlow cờ cảnh báo tắt, Presenter là bên thu (PROP-03/U4) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 AlertOverlay

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ALERT |
| Layer | UI |
| Type | Composable (border, banner, reminder card) |
| Package | app.livedirector.ui.live.alert |

**Description:** The Guardian pane of screen S10. It draws the flashing red border, the alert banner, the blue reminder card and the fixed line "Cảnh báo từ cấm đang tắt" from the AlertUiState that LiveScreen passes in. The banner and the line sit outside the reading zone (top third) and below the current sentence, so neither covers the text being read (PROP-03/U4 and U6). Colors and the fixed texts of the SRS are theme and string resources (A-F08-131) whose values equal the tokens of LiveDisplayStandards (F14); the flash timing comes from `LiveDisplayStandards.flashSchedule` (A-F08-208).

**Responsibilities:**
- Draws border, banner, reminder card and the warnings-off line from AlertUiState
- Keeps the banner and the line below the reading zone and the current sentence
- Limits the border flashing to 3 times per second through LiveDisplayStandards
- Shows the label of a personal keyword on the banner

**Required Permissions:** N/A

---

#### 2.2.1.2 GuardianPresenter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ALERTPRES |
| Layer | Presentation |
| Type | Presenter (pane state reducer) |
| Package | app.livedirector.ui.live.alert |

**Description:** Pane presenter of the Guardian, created by LiveViewModel. It collects the alert stream, the mandatory status and the warnings-off flag of GuardianEngine, reduces them to AlertUiState on the Main dispatcher and runs the display timers: border 3 s, banner 5 s (severity 3) or 3 s (severity 2), card removal 3 s after the check mark.

**Responsibilities:**
- Reduces alerts, mandatory status and the warnings-off flag to AlertUiState
- Runs the display timers and replaces a displayed alert
- Holds only the phrase being displayed, never the transcript

**Required Permissions:** N/A

---

#### 2.2.1.3 GuardianEngine

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-GUARD |
| Layer | Domain |
| Type | Kotlin engine (pure, no Android dependency) |
| Package | app.livedirector.live.guardian |

**Description:** The Guardian core and owner of the shared port SP-08. It arms from the effective rules of the session, evaluates every ASR partial and final result on the matcher dispatcher, raises at most one alert per result, hands it to AlertSink, queues the event for the logger and publishes alerts and mandatory status. It follows the session phase to pause, resume and finish; it reads the phase from LiveStateReader and never injects LiveEngine (A-SP-48). It arms before the ASR starts (A-SP-54); `disarm` is a `suspend` function that waits until the queued events are written, cancels the collectors and releases the rule index, the tracker state and the cooldown memory, and never writes `missed` (A-SP-49). It also publishes `warningsOff` (PROP-03/U4, A-F08-218): true in FALLBACK (also while the fixed-pace scroll is paused) and in PAUSED_INTERRUPTED, and in LIVE once `AsrEngine.state` has been other than LISTENING for more than 2 s in a row, whether or not the fixed-pace proposal is on screen; also in PAUSED_MANUAL once the recognizer has not been listening for more than 2 s in a row (A-SP-72, LD_GuardianAlert_UC_001_SC_EXCEPTION_004); false in every other case.

**Responsibilities:**
- Evaluates each ASR result inside the 300 ms budget
- Suppresses a repeated alert of the same entry for 10 seconds
- Pauses, resumes and finishes with the session phase
- Publishes the warnings-off flag from the phase and the listening state of the ASR

**Required Permissions:** N/A

---

#### 2.2.1.4 MandatoryPhraseTracker

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-GRD-MAND |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.guardian |

**Description:** Keeps the state of every mandatory phrase of the session (last recognition time, open reminder) and returns decisions to GuardianEngine: remind at a clock milestone when the phrase was not recognized in the last 15 minutes, mark as said at 80 % of its syllables, mark as missed at the end. It returns at most one Remind decision per milestone, so at most one reminder card is open (A-F08-209). It holds no timer of its own.

**Responsibilities:**
- Decides a reminder from a milestone and the 15-minute window
- Recognizes a phrase at 80 % of its syllables
- Reports Missed for each open reminder at the session end

**Required Permissions:** N/A

---

#### 2.2.1.5 AlertDispatcher

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-ALERT |
| Layer | Data |
| Type | Adapter (implements the domain port AlertSink) |
| Package | app.livedirector.live.alert |

**Description:** Data adapter of the domain port AlertSink. For a severity 3 alert it reads the feedback settings from memory and asks HapticPlayer for one pulse of the chosen level when vibration is on; other alerts need no device feedback. It never calls the Android Vibrator directly.

**Responsibilities:**
- Maps an alert to device feedback
- Reads the feedback settings without disk access

**Required Permissions:** N/A

---

#### 2.2.1.6 ViolationLogger

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LOG |
| Layer | Data |
| Type | Async writer to ViolationRepository |
| Package | app.livedirector.live.log |

**Description:** Asynchronous writer of the Guardian events (violation and mandatory). `record` and `recordMandatory` only queue the event and return at once; a writer coroutine on the IO dispatcher stores it through ViolationRepository and writes a technical log entry when the store fails, so the alert path never waits for the disk. `start` opens the queue and the writer coroutine when the Guardian arms; `flush` closes the queue and waits until every queued event is written (A-F08-206).

**Responsibilities:**
- Queues events without blocking the alert path
- Writes events on the IO dispatcher
- Reports a failed write to the technical log

**Required Permissions:** N/A

---

#### 2.2.1.7 GuardianTechLog

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-GRD-TLOG |
| Layer | Data |
| Type | File logger (app-private directory) |
| Package | app.livedirector.live.log |

**Description:** Appends technical log entries to files in the app-private directory and removes files older than 30 days, when it writes and at each arm (`purgeOlderThan`, called by `ViolationLogger.start`). It is kept next to `TechLogStore` (A-SP-32) on purpose: it must still work when Room, the store that failed, cannot be written (A-F08-207). An entry holds a source, an error code and a time; it never holds the matched text or any transcript (BR-004).

**Responsibilities:**
- Appends one entry per failed event write
- Deletes log files older than 30 days

**Required Permissions:** N/A

---

#### 2.2.1.8 ViolationRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-VIOL |
| Layer | Data |
| Type | Repository (Room; keyword, time, severity only - BR-004) |
| Package | app.livedirector.core.violation |

**Description:** Single access point to the tables `violation_events` and `mandatory_events` and owner of the storage part of SP-08. It stamps owner id, update time and dirty flag on each row (A-SP-20), reads the events of a session for the report and the recovery, and purges rows older than 12 months (SRS 7.2). It lives in `core` so that PostLiveReport can read it without a call upward. A violation row keeps the replacement phrase of the dictionary entry (`replacement`), so the report needs no call to the dictionary (A-SP-49). Rows are stamped after `arm` waited for `AppStartGate`, so the owner id is loaded (A-F08-205). Both tables are local-only: they are never synchronised (A-SP-36, A-SP-40), so the repository calls no `SyncRequester`; `LocalDataManager` (F01) exports, backs up and deletes them.

**Responsibilities:**
- Stores violation and mandatory events with row stamps
- Reads the events of a session
- Purges events older than the retention cutoff

**Required Permissions:** N/A

---

#### 2.2.1.9 GuardianEventDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-GRD-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.violation |

**Description:** Room access to the tables `violation_events` and `mandatory_events`. The rows carry the columns `owner_id`, `updated_at`, `deleted_at` and `dirty` required for every user table (A-SP-20, A-F08-134); they hold the keyword, the time and the level only (BR-004). The tables are local-only and never synchronised (A-SP-36, A-SP-40, A-F08-145).

**Responsibilities:**
- Inserts and reads the event rows of a session
- Purges the rows older than a cutoff in one transaction

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in LiveGuardian function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveScreen | CMP-UI-LIVE | UI | Screen S10 that composes the panes; it collects the LiveUiState of LiveViewModel and passes `alert` to AlertOverlay | LD_GuardianAlert_UC_001: show border, banner and vibration result<br>LD_MandatoryPhrase_UC_001: show the reminder card |
| 2 | LiveViewModel | CMP-UI-LIVEVM | Presentation | Composes the pane states into LiveUiState; it collects GuardianPresenter.state and sends the attach and detach events | LD_GuardianAlert_UC_001: carry the alert state to the screen<br>LD_MandatoryPhrase_UC_001: carry the card state to the screen |
| 3 | LiveEngine | CMP-LIVE-ENGINE | Domain | Arms the Guardian before the ASR starts, reads the final mandatory status, publishes the session phase through LiveStateWriter (it pauses, resumes and ends the Guardian) and calls the `suspend` disarm after the engines stop | LD_GuardianAlert_UC_001: pause on FALLBACK and PAUSED_INTERRUPTED, resume on LIVE<br>LD_MandatoryPhrase_UC_001: the Guardian records missed at ENDED, then LiveEngine disarms |
| 4 | DirectorClock | CMP-LIVE-CLOCK | Domain | Calls `GuardianEngine.onMilestone` for a repeat milestone of a mandatory phrase and for a switch to a product | LD_MandatoryPhrase_UC_001: trigger a reminder at a repeat or product milestone |
| 5 | AsrEngine | CMP-ASR | Data | Source of the partial and final text that the Guardian evaluates | LD_GuardianAlert_UC_001: deliver the text of the speech<br>LD_GuardianAlert_UC_002: deliver the repeated text<br>LD_MandatoryPhrase_UC_001: deliver the text for recognition |
| 6 | Matcher | CMP-MATCH | Domain | Finds forbidden phrases, builds the rule index and measures the syllable coverage of a mandatory phrase | LD_GuardianAlert_UC_001: find the phrase<br>LD_GuardianAlert_UC_002: return no hit for allowlist and one-syllable near-miss<br>LD_MandatoryPhrase_UC_001: measure coverage |
| 7 | EffectiveRulesResolver | CMP-MATCH-RULES | Domain | Builds the effective rules (dictionary, personal keywords, mandatory phrases) of the session at arm time | LD_GuardianAlert_UC_001: load the rules of the session<br>LD_MandatoryPhrase_UC_001: load the mandatory phrases |
| 8 | DictionaryStore | CMP-DICT | Data | Gives the immutable dictionary snapshot read once at arm time | LD_GuardianAlert_UC_001: load the dictionary<br>LD_MandatoryPhrase_UC_001: load the mandatory phrases |
| 9 | PersonalKeywordStore | CMP-CORE-PKW | Data | Gives the personal keywords of the owner, merged into the effective rules | LD_GuardianAlert_UC_001: load personal keywords (levels 1-3) |
| 10 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the plan that goes into the rules query | LD_GuardianAlert_UC_001: build the rules query |
| 11 | SessionRepository | CMP-CORE-SESS | Data | Gives the platform, categories and session type for the rules query | LD_GuardianAlert_UC_001: build the rules query |
| 12 | ProductRepository | CMP-CORE-PRODUCT | Data | Gives the products of the session so that a product switch maps to its category | LD_MandatoryPhrase_UC_001: map a product switch to its category |
| 13 | AppSettingsStore | CMP-CORE-SET | Data | Gives the feedback settings (vibration on/off and level) read from memory | LD_GuardianAlert_UC_001: read the vibration setting (default ON, level Vừa) |
| 14 | HapticPlayer | CMP-CORE-HAPTIC | Data | Plays one vibration pulse of the chosen level | LD_GuardianAlert_UC_001: vibrate on a severity 3 alert |
| 15 | AuthRepository | CMP-CORE-AUTH | Data | Gives the owner id that ViolationRepository stamps on each row | LD_GuardianAlert_UC_001: stamp the stored event<br>LD_MandatoryPhrase_UC_001: stamp the stored event |
| 16 | ReportRepository | CMP-CORE-RPT | Data | Reads the events of a session through ViolationRepository for the post-live report; it reads no state of the engine (A-SP-49); it appears in no sequence of this SAD | LD_GuardianAlert_UC_001: read the stored events after the session |
| 17 | LocalDataManager | CMP-CORE-LOCALDATA | Data | Purges events older than 12 months; it appears in no sequence of this SAD | LD_GuardianAlert_UC_001: apply the retention of stored events |
| 18 | TimeSource | CMP-CORE-TIME | Core | Gives the monotonic and wall-clock time for the 10-second and 15-minute windows and for the row stamps | LD_GuardianAlert_UC_002: measure the 10-second window<br>LD_MandatoryPhrase_UC_001: measure the 15-minute window |
| 19 | AppDispatchers | CMP-CORE-DISP | Core | Gives the matcher, Default, IO and Main dispatchers | LD_GuardianAlert_UC_001: pick the dispatcher of each step |
| 20 | LiveStateHolder | CMP-CORE-LSH | Core | Holds the session phase: LiveEngine writes it, the Guardian reads it (A-SP-48) | LD_GuardianAlert_UC_001: pause on FALLBACK and PAUSED_INTERRUPTED, resume on LIVE<br>LD_MandatoryPhrase_UC_001: finish at ENDED |
| 21 | AppStartGate | CMP-CORE-ASG | Core | Returns when the owner id, the plan, the personal keywords and the settings are loaded (at most 2 s) (A-SP-51) | LD_GuardianAlert_UC_001: arm with loaded stores |
| 22 | LiveDisplayStandards | CMP-UI-STG-LIVESTD | Domain | Returns the flash schedule of at most 3 flashes per second (F14) | LD_GuardianAlert_UC_001: limit the border flashing; it is shown once, in LD_GuardianAlert_UC_001_SQ_001, and applies to every sequence that flashes the border |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveEngine | GuardianEngine | UseCase Dependency | LiveEngine arms the Guardian before the session enters LIVE (A-SP-54: before the ASR starts) | Domain to Domain |
| 2 | GuardianEngine | GuardianPresenter | Flow Subscription | Presenter collects the alert stream (SharedFlow) and the warnings-off flag (StateFlow) | Domain to Presentation |
| 3 | LiveEngine | GuardianEngine | UseCase Dependency | LiveEngine reads the final mandatory status before it publishes ENDED (A-SP-49) | Domain to Domain |
| 4 | DirectorClock | GuardianEngine | UseCase Dependency | The director clock reports a milestone without waiting | Domain to Domain |
| 5 | GuardianEngine | AlertDispatcher | Repository Dependency | Engine hands the alert to the adapter of its domain port | Domain to Data |
| 6 | GuardianEngine | ViolationLogger | Repository Dependency | Engine queues the violation event without waiting | Domain to Data |
| 7 | ViolationLogger | ViolationRepository | Repository Dependency | Writer stores the violation event | Data to Data |
| 8 | ReportRepository | ViolationRepository | Repository Dependency | Report reads the violation events | Data to Data |
| 9 | GuardianEngine | ViolationRepository | Repository Dependency | Engine restores said times; report reads the coverage events | Domain to Data |
| 10 | LocalDataManager | ViolationRepository | Repository Dependency | Data manager purges events older than 12 months | Data to Data |
| 11 | ViolationRepository | GuardianEventDao | Persistence Dependency | Repository writes the violation row | Data to Data |
| 12 | ViolationLogger | GuardianTechLog | Persistence Dependency | Writer logs a failed event write | Data to Data |
| 13 | GuardianEngine | MandatoryPhraseTracker | UseCase Dependency | Engine loads the tracker at arm time | Domain to Domain |
| 14 | GuardianPresenter | LiveViewModel | Flow Subscription | LiveViewModel collects the pane state (StateFlow) | Presentation to Presentation |
| 15 | LiveViewModel | GuardianPresenter | Presentation Dependency | LiveViewModel forwards the pane events (Presentation to Presentation) | Presentation to Presentation |
| 16 | LiveViewModel | LiveScreen | Flow Subscription | Screen collects the composed S10 state (StateFlow) | Presentation to UI |
| 17 | LiveScreen | AlertOverlay | Presentation Dependency | Screen invokes the pane Composable with its state (UI to UI) | UI to UI |
| 18 | AsrEngine | GuardianEngine | Flow Subscription | Engine collects the partial and final text and the listening state | Data to Domain |
| 19 | LiveStateHolder | GuardianEngine | Flow Subscription | Engine collects the session phase (StateFlow); no injection of LiveEngine (A-SP-48) | Core to Domain |
| 20 | GuardianEngine | SessionRepository | Repository Dependency | Engine reads the session config at arm time | Domain to Data |
| 21 | GuardianEngine | ProductRepository | Repository Dependency | Engine reads the products at arm time | Domain to Data |
| 22 | GuardianEngine | DictionaryStore | Repository Dependency | Engine reads the dictionary at arm time | Domain to Data |
| 23 | GuardianEngine | PersonalKeywordStore | Repository Dependency | Engine reads the personal keywords at arm time | Domain to Data |
| 24 | GuardianEngine | EntitlementRepository | Repository Dependency | Engine reads the plan at arm time | Domain to Data |
| 25 | GuardianEngine | EffectiveRulesResolver | UseCase Dependency | Engine resolves the rules at arm time | Domain to Domain |
| 26 | GuardianEngine | Matcher | UseCase Dependency | Engine builds the index at arm time (Default dispatcher) | Domain to Domain |
| 27 | MandatoryPhraseTracker | Matcher | UseCase Dependency | Tracker measures the coverage of each phrase | Domain to Domain |
| 28 | AlertDispatcher | AppSettingsStore | Repository Dependency | Adapter reads the feedback settings | Data to Data |
| 29 | AlertDispatcher | HapticPlayer | Repository Dependency | Adapter asks for one pulse (Data to Data, module core) | Data to Data |
| 30 | ViolationRepository | AuthRepository | Repository Dependency | Repository reads the owner id | Data to Data |
| 31 | GuardianEngine | TimeSource | UseCase Dependency | Engine and repository read the wall clock | Domain to Core |
| 32 | ViolationRepository | TimeSource | UseCase Dependency | Engine and repository read the wall clock | Data to Core |
| 33 | GuardianPresenter | AppDispatchers | UseCase Dependency | Presenter uses the Main dispatcher | Presentation to Core |
| 34 | GuardianEngine | AppDispatchers | UseCase Dependency | Engine runs its collectors on the matcher dispatcher | Domain to Core |
| 35 | ViolationLogger | AppDispatchers | UseCase Dependency | Writer, repository and log use the IO dispatcher | Data to Core |
| 36 | ViolationRepository | AppDispatchers | UseCase Dependency | Writer, repository and log use the IO dispatcher | Data to Core |
| 37 | GuardianTechLog | AppDispatchers | UseCase Dependency | Writer, repository and log use the IO dispatcher | Data to Core |
| 38 | LiveEngine | LiveStateHolder | UseCase Dependency | LiveEngine publishes the session phase, the only writer (A-SP-48) | Domain to Core |
| 39 | GuardianEngine | AppStartGate | UseCase Dependency | Engine waits for the loaded stores at arm time (A-SP-51) | Domain to Core |
| 40 | AlertOverlay | LiveDisplayStandards | UseCase Dependency | The pane asks for the flash schedule of the border | UI to Domain |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.live.guardian | `suspend GuardianEngine.arm(sessionId: String): Result<Unit>` | GuardianEngine | LiveEngine | Arm the Guardian before the ASR starts (A-SP-54): wait for the loaded stores, load the rules, build the index, start the event writer and the milestone consumer, register collectors; a failure result cancels the start | DESIGNED A-SP-08 |
| 2 | app.livedirector.live.guardian | `suspend GuardianEngine.disarm(): Unit` | GuardianEngine | LiveEngine | Disarm the Guardian on the matcher dispatcher: wait until the queued events are written, cancel the collectors and the milestone consumer, release the rule index, the tracker state and the cooldown memory; it never writes `missed` (A-SP-49) | DESIGNED A-SP-49 |
| 3 | app.livedirector.live.guardian | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` | GuardianEngine | GuardianPresenter | Stream the alerts and the mandatory reminders to the pane presenter | DESIGNED A-SP-08 |
| 4 | app.livedirector.live.guardian | `GuardianEngine.mandatoryStatus(): StateFlow<List<MandatoryStatus>>` | GuardianEngine | GuardianPresenter, LiveEngine | Publish the status of each mandatory phrase; LiveEngine reads the final status before ENDED for the handover (A-SP-49) | DESIGNED A-SP-08 |
| 5 | app.livedirector.live.guardian | `GuardianEngine.onMilestone(milestone: GuardianMilestone): Unit` | GuardianEngine | DirectorClock | Receive a repeat or product-change milestone of a mandatory phrase | DESIGNED A-SP-08 |
| 6 | app.livedirector.live.alert | `AlertSink.dispatch(alert: GuardianAlert): Unit` | AlertDispatcher | GuardianEngine | Hand a raised alert to the device feedback adapter (port declared in package app.livedirector.live.guardian) | DESIGNED A-SP-08 |
| 7 | app.livedirector.live.log | `suspend ViolationLogger.record(event: ViolationEvent): Unit` | ViolationLogger | GuardianEngine | Queue one violation event; returns at once, the write happens on IO | DESIGNED A-SP-08 |
| 8 | app.livedirector.live.log | `suspend ViolationLogger.recordMandatory(event: MandatoryEvent): Unit` | ViolationLogger | GuardianEngine | Queue one mandatory event (said, reminded, missed); returns at once, the write happens on IO | DESIGNED A-F08-109 |
| 9 | app.livedirector.core.violation | `suspend ViolationRepository.insert(event: ViolationEvent): Unit` | ViolationRepository | ViolationLogger | Store one violation event with owner, time and dirty stamps | DESIGNED A-SP-08 |
| 10 | app.livedirector.core.violation | `suspend ViolationRepository.insertMandatory(event: MandatoryEvent): Unit` | ViolationRepository | ViolationLogger | Store one mandatory event with owner, time and dirty stamps | DESIGNED A-F08-110 |
| 11 | app.livedirector.core.violation | `suspend ViolationRepository.eventsFor(sessionId: String): List<ViolationEvent>` | ViolationRepository | ReportRepository | Read the violation events of a session for the report | DESIGNED A-SP-08 |
| 12 | app.livedirector.core.violation | `suspend ViolationRepository.mandatoryEventsFor(sessionId: String): List<MandatoryEvent>` | ViolationRepository | GuardianEngine, ReportRepository | Read the mandatory events of a session (recovery of the said times; report coverage) | DESIGNED A-SP-36 |
| 13 | app.livedirector.core.violation | `suspend ViolationRepository.purgeOlderThan(cutoffMs: Long): Int` | ViolationRepository | LocalDataManager | Purge violation and mandatory events older than the retention cutoff (12 months, called by LocalDataManager; the tables are local-only, A-SP-40) | DESIGNED A-SP-08 |
| 14 | app.livedirector.core.violation | `suspend GuardianEventDao.insertViolation(entity: ViolationEventEntity): Unit` | GuardianEventDao | ViolationRepository | Insert one row of `violation_events` | DESIGNED A-F08-112 |
| 15 | app.livedirector.core.violation | `suspend GuardianEventDao.insertMandatory(entity: MandatoryEventEntity): Unit` | GuardianEventDao | ViolationRepository | Insert one row of `mandatory_events` | DESIGNED A-F08-113 |
| 16 | app.livedirector.core.violation | `suspend GuardianEventDao.violationsFor(sessionId: String): List<ViolationEventEntity>` | GuardianEventDao | ViolationRepository | Read the not-deleted violation rows of a session | DESIGNED A-F08-114 |
| 17 | app.livedirector.core.violation | `suspend GuardianEventDao.mandatoryFor(sessionId: String): List<MandatoryEventEntity>` | GuardianEventDao | ViolationRepository | Read the not-deleted mandatory rows of a session | DESIGNED A-F08-115 |
| 18 | app.livedirector.core.violation | `suspend GuardianEventDao.purgeOlderThan(cutoffMs: Long): Int` | GuardianEventDao | ViolationRepository | Delete the rows of both tables older than the cutoff in one transaction; returns the number of rows deleted | DESIGNED A-F08-116 |
| 19 | app.livedirector.live.log | `suspend GuardianTechLog.write(entry: TechLogEntry): Unit` | GuardianTechLog | ViolationLogger | Append one technical log entry (source, code, time) to the app-private log file | DESIGNED A-F08-117 |
| 20 | app.livedirector.live.guardian | `MandatoryPhraseTracker.load(setup: MandatorySetup): Unit` | MandatoryPhraseTracker | GuardianEngine | Load the mandatory phrases, the product categories and the restored said times at arm time | DESIGNED A-F08-104 |
| 21 | app.livedirector.live.guardian | `MandatoryPhraseTracker.onSpeech(text: String, nowNanos: Long): List<MandatoryDecision>` | MandatoryPhraseTracker | GuardianEngine | Measure the coverage of every mandatory phrase on the ASR text; returns Said decisions | DESIGNED A-F08-105 |
| 22 | app.livedirector.live.guardian | `MandatoryPhraseTracker.onMilestone(milestone: GuardianMilestone, nowNanos: Long): List<MandatoryDecision>` | MandatoryPhraseTracker | GuardianEngine | Decide the reminders of a milestone; returns Remind decisions (empty when the phrase was recognized less than 15 minutes ago) | DESIGNED A-F08-106 |
| 23 | app.livedirector.live.guardian | `MandatoryPhraseTracker.finish(): List<MandatoryDecision>` | MandatoryPhraseTracker | GuardianEngine | Return Missed for each phrase whose latest status is Reminded when the session ends | DESIGNED A-F08-107 |
| 24 | app.livedirector.live.guardian | `MandatoryPhraseTracker.snapshot(): List<MandatoryStatus>` | MandatoryPhraseTracker | GuardianEngine | Return the current status of every mandatory phrase | DESIGNED A-F08-108 |
| 25 | app.livedirector.ui.live.alert | `GuardianPresenter.state(): StateFlow<AlertUiState>` | GuardianPresenter | LiveViewModel | Expose the Guardian pane state that LiveViewModel composes into LiveUiState | DESIGNED A-SP-21 |
| 26 | app.livedirector.ui.live.alert | `GuardianPresenter.onEvent(event: AlertUiEvent): Unit` | GuardianPresenter | LiveViewModel | Receive the pane events (attach and detach) forwarded by LiveViewModel | DESIGNED A-SP-21 |
| 27 | app.livedirector.ui.live | `LiveViewModel.uiState(): StateFlow<LiveUiState>` | LiveViewModel | LiveScreen | Expose the composed S10 state (field `alert` is the Guardian pane state); interface owned by F10 and assumed here | DESIGNED A-SP-21 |
| 28 | app.livedirector.ui.live.alert | `AlertOverlay.render(state: AlertUiState): Unit` | AlertOverlay | LiveScreen | Draw the border, banner and reminder card of the Guardian pane (Composable invoked by LiveScreen) | DESIGNED A-F08-103 |
| 29 | app.livedirector.asr | `AsrEngine.partials(): Flow<AsrPartial>` | AsrEngine | GuardianEngine | Receive the ASR partial text of the speech | DESIGNED A-SP-01 |
| 30 | app.livedirector.asr | `AsrEngine.finals(): Flow<AsrFinal>` | AsrEngine | GuardianEngine | Receive the ASR final text of an utterance | DESIGNED A-SP-01 |
| 31 | app.livedirector.core.gate | `LiveStateReader.state(): StateFlow<LiveSessionState>` | LiveStateHolder | GuardianEngine | Follow the session phase: pause on FALLBACK and PAUSED_INTERRUPTED, resume on LIVE, finish on ENDED; PRECHECK and LIVE both listen | DESIGNED A-SP-48 |
| 32 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | GuardianEngine | Read platform, categories and session type for the rules query | DESIGNED A-SP-03 |
| 33 | app.livedirector.core.product | `suspend ProductRepository.products(sessionId: String): List<ProductRecord>` | ProductRepository | GuardianEngine | Read the products to map a product to its category | DESIGNED A-SP-03 |
| 34 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | GuardianEngine | Read the immutable dictionary snapshot | DESIGNED A-SP-07 |
| 35 | app.livedirector.core.keywords | `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` | PersonalKeywordStore | GuardianEngine | Read the personal keywords of the owner (loaded: `arm` awaited AppStartGate) | DESIGNED A-SP-15 |
| 36 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | GuardianEngine | Read the plan for the rules query (loaded: `arm` awaited AppStartGate) | DESIGNED A-SP-13 |
| 37 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | GuardianEngine | Build the effective rules of the session | DESIGNED A-SP-06 |
| 38 | app.livedirector.matcher | `Matcher.buildIndex(rules: EffectiveRules): ForbiddenIndex` | Matcher | GuardianEngine | Build the forbidden-phrase index once per session | DESIGNED A-SP-04 |
| 39 | app.livedirector.matcher | `Matcher.findForbidden(text: String, index: ForbiddenIndex): List<MatchHit>` | Matcher | GuardianEngine | Find forbidden phrases in an ASR text (hot path, pure, no I/O) | DESIGNED A-SP-04 |
| 40 | app.livedirector.matcher | `Matcher.coverage(text: String, phrase: MandatoryRule): CoverageResult` | Matcher | MandatoryPhraseTracker | Measure the syllable coverage of a mandatory phrase in an ASR text | DESIGNED A-SP-04 |
| 41 | app.livedirector.core.settings | `AppSettingsStore.feedback(): StateFlow<FeedbackSettings>` | AppSettingsStore | AlertDispatcher | Read the vibration setting from memory | DESIGNED A-SP-15 |
| 42 | app.livedirector.core.feedback | `HapticPlayer.pulse(level: HapticLevel): Unit` | HapticPlayer | AlertDispatcher | Play one vibration pulse of the chosen level | DESIGNED A-SP-15 |
| 43 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | ViolationRepository | Read the owner id to stamp each row | DESIGNED A-SP-14 |
| 44 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | GuardianEngine, ViolationRepository | Read the wall-clock time for event times and row stamps | DESIGNED A-SP-18 |
| 45 | app.livedirector.core.time | `TimeSource.elapsedNanos(): Long` | TimeSource | GuardianEngine | Read the monotonic time for the 10-second window and the 300 ms budget | DESIGNED A-SP-18 |
| 46 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | GuardianPresenter | Dispatcher of the presenter work | DESIGNED A-SP-18 |
| 47 | app.livedirector.core.dispatch | `AppDispatchers.matcher(): CoroutineDispatcher` | AppDispatchers | GuardianEngine | Single-thread dispatcher of the hot path and of the engine state | DESIGNED A-SP-18 |
| 48 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | GuardianEngine | Dispatcher of the one-time index build | DESIGNED A-SP-18 |
| 49 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | ViolationLogger, ViolationRepository, GuardianTechLog | Dispatcher of the event writes and the log file | DESIGNED A-SP-18 |
| 50 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | GuardianEngine | Return at once when ready, otherwise when the owner, plan, keywords and settings are loaded or after 2 s (A-SP-51) | DESIGNED A-SP-51 |
| 51 | app.livedirector.core.gate | `LiveStateWriter.publish(state: LiveSessionState): Unit` | LiveStateHolder | LiveEngine | Publish a session state; LiveEngine is the only writer (interface owned by Core, used here to show who changes the phase) | DESIGNED A-SP-48 |
| 52 | app.livedirector.live.log | `ViolationLogger.start(retentionCutoffMs: Long): Unit` | ViolationLogger | GuardianEngine | Open the event queue, start the writer coroutine on its own scope and delete the technical log files older than the cutoff (30 days) | DESIGNED A-F08-206 |
| 53 | app.livedirector.live.log | `suspend ViolationLogger.flush(): Unit` | ViolationLogger | GuardianEngine | Close the event queue and wait until every queued event is written (at most 2 s, a design budget); then the writer coroutine ends | DESIGNED A-F08-206 |
| 54 | app.livedirector.live.log | `suspend GuardianTechLog.purgeOlderThan(cutoffMs: Long): Int` | GuardianTechLog | ViolationLogger | Delete the log files older than the cutoff; returns the number of files deleted | DESIGNED A-F08-207 |
| 55 | app.livedirector.ui.settings.domain | `LiveDisplayStandards.flashSchedule(requestedPerSecond: Int, durationMs: Long): FlashSchedule` | LiveDisplayStandards | AlertOverlay | Limit the flashing of the border to 3 per second and return its timing (owner F14) | DESIGNED A-SP-37 |
| 56 | app.livedirector.live.guardian | `GuardianEngine.warningsOff(): StateFlow<Boolean>` | GuardianEngine | GuardianPresenter | Publish whether the prohibited-phrase warnings are inactive while the session runs (PROP-03/U4) | DESIGNED A-F08-218 |
| 57 | app.livedirector.asr | `AsrEngine.state(): StateFlow<AsrState>` | AsrEngine | GuardianEngine | Follow whether the recognizer is listening; more than 2 s without LISTENING in LIVE or PAUSED_MANUAL sets the warnings-off flag (PROP-03/U4) | DESIGNED A-SP-01 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| GuardianAlert (SP-08, owner F08) | alertId: String, entryId: String, phrase: String, replacement: String?, severity: Int, kind: AlertKind (FORBIDDEN, MANDATORY_REMINDER), source: SourceLabel (DICTIONARY, PERSONAL), receivedAtNanos: Long (field added by F08, A-F08-121). For a reminder: entryId = phraseId, phrase = the mandatory phrase, severity = 0, replacement = null | GuardianEngine.alerts, AlertSink.dispatch |
| GuardianMilestone (SP-08, owner F08) | kind: MilestoneKind (REPEAT, PRODUCT_CHANGE), productId: String?, category: String?, phraseId: String? (field added by F08, A-F08-121; DirectorClock fills it from `TimelineItem.phraseId` for a repeat milestone) | GuardianEngine.onMilestone, MandatoryPhraseTracker.onMilestone |
| MandatoryStatus (SP-08, owner F08) | phraseId: String, status: MandatoryState (PENDING, SAID, REMINDED, MISSED) | GuardianEngine.mandatoryStatus, MandatoryPhraseTracker.snapshot |
| ViolationEvent (SP-08, owner F08) | sessionId: String, entryId: String, severity: Int, atMs: Long (wall clock, the ordering key of the events), matchedText: String (the matched keyword only, never the utterance), replacement: String? (v1.2, A-SP-49: copied from the hit when the event is recorded; null for a personal keyword that matches no dictionary row, PROP-03/M4), elapsedSec: Int (seconds since the last `arm`, A-F08-215), source: SourceLabel (fields matchedText, elapsedSec, source added by F08, A-F08-121). No audio, no transcript (BR-004) | ViolationLogger.record, ViolationRepository.insert, ViolationRepository.eventsFor |
| MandatoryEvent (F08) | sessionId: String, phraseId: String, status: MandatoryState (SAID, REMINDED, MISSED), atMs: Long, elapsedSec: Int (seconds since the last `arm`, A-F08-215) | ViolationLogger.recordMandatory, ViolationRepository.insertMandatory, ViolationRepository.mandatoryEventsFor |
| MandatorySetup (F08) | rules: List<MandatoryRule>, productCategories: Map<String, String> (productId to category), restoredEvents: List<MandatoryEvent>, nowMs: Long, nowNanos: Long | MandatoryPhraseTracker.load |
| MandatoryDecision (F08) | sealed: Remind(phraseId: String, phrase: String), Said(phraseId: String, hadCard: Boolean), Missed(phraseId: String) | MandatoryPhraseTracker.onSpeech, MandatoryPhraseTracker.onMilestone, MandatoryPhraseTracker.finish |
| ViolationEventEntity | id: String, sessionId: String, entryId: String, severity: Int, matchedText: String, replacement: String? (column beyond SRS 7.1: A-F08-203), elapsedSec: Int, atMs: Long, source: String, ownerId: String, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (columns owner, updated, deleted, dirty beyond SRS 7.1: A-F08-134) | GuardianEventDao.insertViolation, GuardianEventDao.violationsFor |
| MandatoryEventEntity | id: String, sessionId: String, phraseId: String, status: String, elapsedSec: Int, atMs: Long, ownerId: String, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (A-F08-134) | GuardianEventDao.insertMandatory, GuardianEventDao.mandatoryFor |
| TechLogEntry | source: String, code: String, atMs: Long (no matched text, no transcript) | GuardianTechLog.write |
| GuardianError | sealed: RulesUnavailable(cause: String), SessionNotFound | Result.failure of GuardianEngine.arm (LiveEngine cancels the start, A-F08-204) |
| FlashSchedule (owner F14) | flashesPerSecond: Int (min of the request and 3), periodMs: Long, count: Int | LiveDisplayStandards.flashSchedule, AlertOverlay.render |
| AlertUiState (pane state of LiveUiState, owner F08) | border: BorderUi?, banner: BannerUi?, card: ReminderCardUi? (at most one reminder card is open, A-F08-209), warningsOff: Boolean (draws the line "Cảnh báo từ cấm đang tắt", PROP-03/U4) | GuardianPresenter.state, AlertOverlay.render |
| BorderUi / BannerUi / ReminderCardUi | BorderUi(flashing: Boolean); BannerUi(alertId: String, style: BannerStyle (SEVERITY_3, SEVERITY_2), phrase: String, replacement: String? (set also for a dictionary row that a personal keyword raised, PROP-03/M4), personalLabel: Boolean (true when the source of the alert is PERSONAL)); ReminderCardUi(phraseId: String, phrase: String, checked: Boolean) | AlertUiState |
| AlertUiEvent | sealed: PaneAttached(sessionId: String), PaneDetached | GuardianPresenter.onEvent |
| ForbiddenIndex (owner F05) | Opaque index built by `Matcher.buildIndex`; the engine only holds and passes it | Matcher.findForbidden |
| Shared types used | AsrPartial, AsrFinal, LiveSessionState, SessionPhase, SessionConfig, ProductRecord, DictionarySnapshot, RulesQuery, EffectiveRules, MandatoryRule, MatchHit, CoverageResult, PersonalKeyword, Entitlement, FeedbackSettings, HapticLevel, LiveUiState: defined in `shared_ports.md` section 2 | The interfaces of the consumed ports |

Local-only tables (A-SP-36, A-SP-40, A-SP-57, A-F08-145). `violation_events` and `mandatory_events` are never synchronised; the rows keep the stamps `owner_id`, `updated_at`, `deleted_at` and `dirty` of A-SP-20 only so that the owner-scoped export, backup and delete of F01 work like those of the other tables. The additions of F08 to the shared types and ports (`GuardianAlert.receivedAtNanos`, `GuardianMilestone.phraseId`, `ViolationEvent.matchedText/elapsedSec/source`, `MandatoryEvent`, `ViolationLogger.recordMandatory`, `ViolationRepository.insertMandatory`, port SP-25 `mandatoryEventsFor`) are documented in `shared_ports.md` section 4; the signatures of this section 2.4 are the reference for the consumers (A-F08-146).

UI texts quoted verbatim from the SRS (keys are resource keys; the texts belong to the UI resources, NFR-MAINT-001 of the SRS):

| Key | Text | Shown when |
| --- | --- | --- |
| alert_banner_replace | Đã nói: %1$s → Hãy nói: %2$s | Banner of a severity 2 or 3 dictionary entry (`replacement` present) |
| alert_banner_said_only | Đã nói: %1$s | Banner of an alert without a replacement (a personal keyword that matches no dictionary row) |
| alert_label_personal | từ do bạn thêm | Label next to the banner of an alert whose source is PERSONAL (also a dictionary row that a personal keyword raised, PROP-03/M4) |
| guardian_off_line | Cảnh báo từ cấm đang tắt | Line on S10, outside the reading zone, while `warningsOff` is true (PROP-03/U4) |
| reminder_card_text | Nhắc: hãy nói %1$s | Blue reminder card of a mandatory phrase |

Colors (SRS 3.2 and PROP-01/B0): border `#DC2626`; severity 3 banner white `#FFFFFF` on black `#000000` framed by `#DC2626`; severity 2 banner black `#000000` on yellow `#FBBF24`; reminder card black `#000000` on blue `#60A5FA`. Timing: border 3 s at no more than 3 flashes per second; banner 5 s (severity 3) or 3 s (severity 2); card removed 3 s after the check mark; reminder card visible within 1 s of the trigger.

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-ASR-TEXT | 29, 30, 57 | Partial and final text are collected by GuardianEngine on the matcher dispatcher; the listening state drives the warnings-off line |
| IF-MATCH-RESULT | 38, 39, 40 | Hits (severity, replacement, source, allowlisted) and the syllable coverage of a mandatory phrase; the Guardian never matches text itself |
| IF-DICT-RULES | 32, 33, 34, 35, 36, 37, 50 | Effective rules, personal keywords and mandatory phrases are read once at arm time (the dictionary is not synced during LIVE) |
| IF-UI-ALERT | 3, 4, 25, 26, 27, 28, 55, 56 | Border, banner, reminder card, check mark and the warnings-off line reach S10 through the pane state |
| IF-HAPTIC | 6, 41, 42 | One pulse of the chosen level for a severity 3 alert; no pulse when vibration is off |
| IF-LOCALDB | 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 43, 44, 52, 53, 54 | Events are written asynchronously on IO; the technical log (30 days) is written when a write fails; said times are read back for recovery |
| IF-GUARDIAN-SESSION-STATE | 1, 2, 31, 51 | Pause on FALLBACK and PAUSED_INTERRUPTED, resume on LIVE, missed events at ENDED, restart after RECOVERABLE |
| IF-GUARDIAN-MILESTONE | 5, 22 | DirectorClock reports the repeat and product-change milestones; the tracker applies the 15-minute window |
| IF-APP-SETTINGS | 41 | Vibration on/off and level are read from memory when a severity 3 alert is dispatched |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 3 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_LiveGuardian_INIT_SQ_001<br>
**Description:** The session starts in the order of A-SP-54: the Guardian arms with the effective rules of the session before the ASR starts, the phase LIVE is published, S10 opens and the pane attaches. At the end the session ends, the Guardian is disarmed after the queued events are written, and the pane detaches. Steps 1 to 3 are the opening part that other sequences refer to; steps 4 and 5 are the exit part. Trigger: System

| Step | LiveScreen | LiveViewModel | GuardianPresenter | LiveEngine | GuardianEngine | MandatoryPhraseTracker | Matcher | EffectiveRulesResolver | ViolationLogger | GuardianTechLog | ViolationRepository | GuardianEventDao | AsrEngine | DictionaryStore | PersonalKeywordStore | EntitlementRepository | SessionRepository | ProductRepository | AppStartGate | LiveStateHolder | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 not displayed | Not created | Not created | Session in PRECHECK, Guardian not armed, ASR not started | Disarmed, no collector | Empty | No index | — | Queue closed | — | — | — | — | — | — | — | — | — | — | Phase PRECHECK | — | — |
| 1. Start order: arm the Guardian | — | — | — | 1. Foreground service and audio focus are ready<br>2. Request arming for the session<br>*Interface: GuardianEngine.arm* | 1. Start arming<br>2. Request the matcher dispatcher<br>3. Wait until the owner, plan, keywords and settings are loaded<br>*Incoming Interface: GuardianEngine.arm*<br>*Outgoing Interface: AppDispatchers.matcher*<br>*Outgoing Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — | — | — | — | Return at once when ready, otherwise when everything is loaded or after 2 s<br>*Interface: AppStartGate.await* | — | — | Provide the matcher dispatcher<br>*Interface: AppDispatchers.matcher* |
| 2. Load the rules of the session | — | — | — | Only on failure: cancel the start, the phase stays PRECHECK and the effect StartFailed is raised (F10)<br>*Interface: Not needed* | 1. Read the session config<br>2. Read the products of the session<br>3. Read the dictionary snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the effective rules<br>7. On a failed read return the failure result, stay Disarmed and register nothing (only on failure)<br>*Interface: SessionRepository.config*<br>*Interface: ProductRepository.products*<br>*Interface: DictionaryStore.snapshot*<br>*Interface: PersonalKeywordStore.current*<br>*Interface: EntitlementRepository.current*<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Merge dictionary, personal keywords and mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | Return the snapshot<br>*Interface: DictionaryStore.snapshot* | Return the keywords with their levels<br>*Interface: PersonalKeywordStore.current* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the products<br>*Interface: ProductRepository.products* | — | — | — | — |
| 3. Build the index and restore the said times | — | — | — | — | 1. Request the Default dispatcher<br>2. Build the forbidden-phrase index<br>3. Read the stored mandatory events of the session<br>4. Read the wall-clock time<br>5. Read the monotonic time<br>6. Load the tracker at arm time<br>*Interface: AppDispatchers.default*<br>*Interface: Matcher.buildIndex*<br>*Interface: ViolationRepository.mandatoryEventsFor*<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MandatoryPhraseTracker.load* | Keep the phrases, the categories and the said times<br>*Interface: MandatoryPhraseTracker.load* | Return the ForbiddenIndex<br>*Interface: Matcher.buildIndex* | — | — | — | 1. Return the events<br>2. Request the IO dispatcher<br>3. Read the mandatory rows of the session<br>*Incoming Interface: ViolationRepository.mandatoryEventsFor*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GuardianEventDao.mandatoryFor* | Return the rows<br>*Interface: GuardianEventDao.mandatoryFor* | — | — | — | — | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | 1. Provide the Default dispatcher<br>2. Provide the IO dispatcher<br>*Interface: AppDispatchers.default*<br>*Interface: AppDispatchers.io* |
| 4. Start the event writer and the milestone consumer | — | — | — | — | 1. Start the event writer with the 30-day cutoff<br>2. Start the milestone consumer on the matcher dispatcher<br>*Interface: ViolationLogger.start* | — | — | — | 1. Open the queue and start the writer coroutine on its own scope<br>2. Request the IO dispatcher<br>3. Ask the log to delete the files older than the cutoff<br>*Incoming Interface: ViolationLogger.start*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GuardianTechLog.purgeOlderThan* | 1. Delete the log files older than 30 days<br>2. Request the IO dispatcher<br>*Incoming Interface: GuardianTechLog.purgeOlderThan*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Register the collectors | — | — | — | — | 1. Collect the partial text<br>2. Collect the final text<br>3. Collect the listening state of the ASR<br>4. Collect the session phase<br>5. Start Listening and publish the status<br>*Interface: AsrEngine.partials*<br>*Interface: AsrEngine.finals*<br>*Interface: AsrEngine.state*<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | — | 1. Provide the partial flow<br>2. Provide the final flow<br>3. Provide the listening state<br>*Interface: AsrEngine.partials*<br>*Interface: AsrEngine.finals*<br>*Interface: AsrEngine.state* | — | — | — | — | — | — | Provide the session state<br>*Interface: LiveStateReader.state* | — | — |
| 6. The ASR starts and the phase LIVE is published | — | — | — | 1. Start the ASR and the clock after the Guardian is armed<br>2. Publish the session state with phase LIVE<br>*Interface: LiveStateWriter.publish* | Receive the phase LIVE on the matcher dispatcher and stay Listening<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Keep the new state<br>2. Send the phase LIVE to the Guardian<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — | — |
| 7. Open S10 and attach the pane | 1. Show S10 and collect the LiveUiState<br>2. Collect the composed S10 state<br>*Interface: LiveViewModel.uiState* | 1. Provide the S10 state with the pane states<br>2. Create the Guardian pane presenter<br>3. Collect the pane state<br>4. Forward the attach event<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: GuardianPresenter.state*<br>*Outgoing Interface: GuardianPresenter.onEvent* | 1. Provide the pane state flow<br>2. Receive PaneAttached<br>3. Request the Main dispatcher<br>4. Collect the alert stream<br>5. Collect the mandatory status<br>6. Collect the warnings-off flag<br>*Outgoing Interface: GuardianEngine.warningsOff*<br>*Incoming Interface: GuardianPresenter.state*<br>*Incoming Interface: GuardianPresenter.onEvent*<br>*Outgoing Interface: AppDispatchers.main*<br>*Outgoing Interface: GuardianEngine.alerts*<br>*Outgoing Interface: GuardianEngine.mandatoryStatus* | — | 1. Provide the alert stream<br>2. Provide the status flow<br>*Interface: GuardianEngine.alerts*<br>*Interface: GuardianEngine.mandatoryStatus* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* |
| 8. The session ends and the Guardian is disarmed | — | — | — | 1. Stop the engines and publish the phase ENDED first<br>2. Request disarming<br>*Interface: GuardianEngine.disarm* | 1. Switch to the matcher dispatcher<br>2. Wait until the queued events are written<br>3. Cancel the ASR collectors<br>4. Cancel the phase collector<br>5. Cancel the milestone consumer and release the index, the tracker state and the cooldown<br>*Incoming Interface: GuardianEngine.disarm*<br>*Outgoing Interface: AppDispatchers.matcher*<br>*Outgoing Interface: ViolationLogger.flush* | — | — | — | Close the queue and return after every queued event is written (at most 2 s)<br>*Interface: ViolationLogger.flush* | — | — | — | Stop emitting text to the Guardian<br>*Interface: Not needed* | — | — | — | — | — | — | Stop sending the phase to the Guardian<br>*Interface: Not needed* | — | Provide the matcher dispatcher<br>*Interface: AppDispatchers.matcher* |
| 9. Leave S10 | 1. Leave S10 and cancel the LiveUiState collector<br>2. Cancel the collector<br>*Interface: Not needed* | 1. Cancel the pane collectors<br>2. Forward the detach event<br>*Interface: GuardianPresenter.onEvent* | 1. Receive PaneDetached<br>2. Cancel the engine collectors and the display timers<br>*Interface: GuardianPresenter.onEvent* | — | Stop publishing alerts and status<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S10 shown, left at the end | — | Attached, after exit Detached | — | Listening, after exit Disarmed | Loaded with the mandatory phrases | Index built once for the session | — | Queue open and writer running, after exit queue closed and empty | — | — | — | — | — | — | — | — | — | — | Phase LIVE | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveGuardian_INIT_SQ_001

#### Sequence: LD_LiveGuardian_INIT_SQ_001 — Arm the Guardian, start the session, attach the pane and release both at the end   (Scenario: INIT)
Participants: P1=User · P2=System · P3=LiveScreen · P4=LiveViewModel · P5=GuardianPresenter · P6=LiveEngine · P7=GuardianEngine · P8=MandatoryPhraseTracker · P9=Matcher · P10=EffectiveRulesResolver · P11=ViolationLogger · P12=GuardianTechLog · P13=ViolationRepository · P14=GuardianEventDao · P15=AsrEngine · P16=DictionaryStore · P17=PersonalKeywordStore · P18=EntitlementRepository · P19=SessionRepository · P20=ProductRepository · P21=AppStartGate · P22=LiveStateHolder · P23=TimeSource · P24=AppDispatchers
Input States: LiveScreen = S10 not displayed; LiveViewModel = Not created; GuardianPresenter = Not created; LiveEngine = Session in PRECHECK, Guardian not armed, ASR not started; GuardianEngine = Disarmed, no collector; MandatoryPhraseTracker = Empty; Matcher = No index; ViolationLogger = Queue closed; LiveStateHolder = Phase PRECHECK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session starts: foreground service and audio focus are ready | — | async |  | Trigger: System, start order of A-SP-54 (arm first, then the ASR), transition owned by F10 |
| 1.1 | LiveEngine | GuardianEngine | GuardianEngine.arm(sessionId) | String → Result<Unit> | sync |  | suspend call, returns Result<Unit>, runs before AsrEngine.start so the first partial result is evaluated |
| 1.1.1 | GuardianEngine | AppDispatchers | AppDispatchers.matcher() | — → CoroutineDispatcher | sync |  | engine state and the hot path are confined to this single-thread dispatcher |
| 1.1.2 | GuardianEngine | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call, returns at once when the gate is ready, otherwise when the owner, plan, keywords and settings are loaded or after 2 s (A-SP-51) |
| 1.1.3 | GuardianEngine | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | platform, categories and session type for the rules query |
| 1.1.4 | GuardianEngine | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | product to category map for the product-change milestone |
| 1.1.5 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | immutable snapshot, no sync during LIVE |
| 1.1.6 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | current value of the StateFlow, loaded because the gate was awaited |
| 1.1.7 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for the RulesQuery (A-SP-23) |
| 1.1.8 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure merge, the RulesQuery is built from the config and the plan |
| 1.1.9 | GuardianEngine | GuardianEngine | return Result.failure(RulesUnavailable), stay Disarmed and register nothing (internal) | — | self | break [a read of the rules failed] | no index, no writer and no collector exist yet; LiveEngine cancels the start, the phase stays PRECHECK and the effect StartFailed is raised on the F10 side (A-F08-204) |
| 1.1.9.1 | — | — | — | — | — | end |  |
| 1.1.10 | GuardianEngine | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound build runs off the matcher thread |
| 1.1.11 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  | thread=Dispatchers.Default, once per session, Output: Matcher = Index built once for the session |
| 1.1.12 | GuardianEngine | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | restores the said times after a crash, empty for a new session |
| 1.1.12.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 1.1.12.2 | ViolationRepository | GuardianEventDao | GuardianEventDao.mandatoryFor(sessionId) | String → List<MandatoryEventEntity> | sync |  | thread=Dispatchers.IO |
| 1.1.13 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the restored times and for the 30-day cutoff |
| 1.1.14 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | arm time, start of the elapsed-seconds counter (A-F08-215) |
| 1.1.15 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.load(setup) | MandatorySetup → Unit | sync |  | MandatorySetup holds rules, categories and restored events, Output: MandatoryPhraseTracker = Loaded with the mandatory phrases |
| 1.1.16 | GuardianEngine | ViolationLogger | ViolationLogger.start(retentionCutoffMs) | Long → Unit | sync |  | opens the queue and starts the writer coroutine on its own scope, the cutoff is now minus 30 days (A-F08-206), Output: ViolationLogger = Queue open and writer running |
| 1.1.16.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 1.1.16.2 | ViolationLogger | GuardianTechLog | GuardianTechLog.purgeOlderThan(cutoffMs) | Long → Int | sync |  | deletes the log files older than 30 days, returns the number of files deleted (A-F08-207) |
| 1.1.16.2.1 | GuardianTechLog | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the file work |
| 1.1.17 | GuardianEngine | GuardianEngine | start the milestone consumer on the matcher dispatcher (internal) | — | self |  | it takes the milestones queued by onMilestone and stops at disarm |
| 1.1.18 | GuardianEngine | AsrEngine | AsrEngine.partials() | — → Flow<AsrPartial> | sync |  | collector registered (architectural subscription), runs on the matcher dispatcher |
| 1.1.19 | GuardianEngine | AsrEngine | AsrEngine.finals() | — → Flow<AsrFinal> | sync |  | collector registered (architectural subscription), runs on the matcher dispatcher |
| 1.1.20 | GuardianEngine | AsrEngine | AsrEngine.state() | — → StateFlow<AsrState> | sync |  | collector registered (architectural subscription), runs on the matcher dispatcher; drives the warnings-off flag (PROP-03/U4) |
| 1.1.21 | GuardianEngine | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered (architectural subscription), runs on the matcher dispatcher; PRECHECK and LIVE both keep Listening (A-F08-200) |
| 1.1.22 | GuardianEngine | GuardianEngine | set the mode to Listening and publish the first mandatory status (internal) | — | self |  | Output: GuardianEngine = Listening |
| 2 | System | LiveEngine | the ASR starts and the phase LIVE is published | — | async |  | Trigger: System, AsrEngine.start and the clock start run after arm (A-SP-54), owned by F10 and F09 |
| 2.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | the only writer of the live state (A-SP-48), phase LIVE, Output: LiveStateHolder = Phase LIVE |
| 2.1.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=matcher dispatcher (collector registered in step 1), phase LIVE, the mode stays Listening |
| 3 | System | LiveScreen | open screen S10 for the session | — | async |  | Trigger: System, thread=Main; an alert raised before the pane is attached is not shown, it is still vibrated and recorded (A-F08-204) |
| 3.1 | LiveScreen | LiveViewModel | LiveViewModel.uiState() | — → StateFlow<LiveUiState> | sync |  | collector registered (architectural subscription), thread=Main, Output: LiveScreen = S10 shown |
| 3.1.1 | LiveViewModel | LiveViewModel | create the Guardian pane presenter for the session (internal) | — | self |  | the presenter lives as long as the ViewModel |
| 3.1.2 | LiveViewModel | GuardianPresenter | GuardianPresenter.state() | — → StateFlow<AlertUiState> | sync |  | collector registered (architectural subscription) |
| 3.1.3 | LiveViewModel | GuardianPresenter | GuardianPresenter.onEvent(event) | AlertUiEvent → Unit | sync |  | AlertUiEvent PaneAttached(sessionId), Output: GuardianPresenter = Attached |
| 3.1.3.1 | GuardianPresenter | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the pane work |
| 3.1.3.2 | GuardianPresenter | GuardianEngine | GuardianEngine.alerts() | — → SharedFlow<GuardianAlert> | sync |  | collector registered (architectural subscription) |
| 3.1.3.3 | GuardianPresenter | GuardianEngine | GuardianEngine.mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | sync |  | collector registered (architectural subscription) |
| 3.1.3.4 | GuardianPresenter | GuardianEngine | GuardianEngine.warningsOff() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); false while the ASR listens in LIVE or PAUSED_MANUAL |
| 4 | System | LiveEngine | the session ends | — | async |  | Trigger: System, exit sequence, the ENDED handling is in LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 |
| 4.1 | LiveEngine | GuardianEngine | GuardianEngine.disarm() | — → Unit | sync |  | suspend call, made after the phase ENDED is published and the engines stopped (A-SP-49) |
| 4.1.1 | GuardianEngine | AppDispatchers | AppDispatchers.matcher() | — → CoroutineDispatcher | sync |  | disarm continues with withContext(matcher), so it never touches the state from another thread (A-F08-201) |
| 4.1.2 | GuardianEngine | ViolationLogger | ViolationLogger.flush() | — → Unit | sync |  | suspend call, closes the queue and returns after every queued event is written, at most 2 s (design budget), Output: ViolationLogger = Queue closed and empty |
| 4.1.3 | GuardianEngine | AsrEngine | cancel the partials, finals and state collectors | — | destroy |  | collectors cancelled |
| 4.1.4 | GuardianEngine | LiveStateHolder | cancel the state collector | — | destroy |  | collector cancelled |
| 4.1.5 | GuardianEngine | GuardianEngine | cancel the milestone consumer and release the index, the tracker state and the cooldown memory (internal) | — | self |  | no missed event is written here (A-SP-49), Output: GuardianEngine = Disarmed |
| 5 | User | LiveScreen | leave S10 | — | async |  | Trigger: Touch, exit sequence, thread=Main |
| 5.1 | LiveScreen | LiveViewModel | cancel the LiveUiState collector (lifecycle) | — | destroy |  | viewModelScope is cleared, Output: LiveScreen = S10 left |
| 5.1.1 | LiveViewModel | GuardianPresenter | GuardianPresenter.onEvent(event) | AlertUiEvent → Unit | sync |  | AlertUiEvent PaneDetached |
| 5.1.1.1 | GuardianPresenter | GuardianEngine | cancel the alerts, mandatoryStatus and warningsOff collectors | — | destroy |  | collectors and the display timers cancelled, Output: GuardianPresenter = Detached |

---

### 3.1.2 GuardianAlert – Alert on Prohibited Phrase

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_GuardianAlert_UC_001<br>
**Description:** The SW shall detect a prohibited phrase (or a personal keyword added by the user) in the ASR partial or final text of a LIVE session and shall alert the user according to the severity of the phrase (or the level chosen for the personal keyword), fully on the device.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Alert on Severity 3 Phrase

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_001<br>
**Description:** While LIVE the seller says "trị dứt điểm", severity 3 with replacement "hỗ trợ cải thiện". Border, banner and one pulse appear within 300 ms (p95) and one violation event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | LiveDisplayStandards | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | — | Index holds trị dứt điểm severity 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | — | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit trị dứt điểm: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>2. Request the flash schedule: at most 3 flashes per second<br>*Incoming Interface: AlertOverlay.render*<br>*Outgoing Interface: LiveDisplayStandards.flashSchedule* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | Return the flash schedule<br>*Interface: LiveDisplayStandards.flashSchedule* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s, banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện for 5 s, then both cleared | — | AlertUiState empty after the timers | Listening, cooldown of the entry runs for 10 s | — | — | — | — | One violation event stored | — | — | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_001

#### Sequence: LD_GuardianAlert_UC_001_SQ_001 — Alert on a severity 3 phrase in a partial result   (Scenario: LD_GuardianAlert_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=LiveDisplayStandards · P7=GuardianEngine · P8=Matcher · P9=AlertDispatcher · P10=ViolationLogger · P11=ViolationRepository · P12=GuardianEventDao · P13=AsrEngine · P14=AppSettingsStore · P15=HapticPlayer · P16=AuthRepository · P17=TimeSource · P18=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds trị dứt điểm severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "trị dứt điểm" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | no mandatory phrase in this session, so the mandatory check is skipped |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Listening, cooldown of the entry runs for 10 s |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 3.1.2.1.1 | AlertOverlay | LiveDisplayStandards | LiveDisplayStandards.flashSchedule(requestedPerSecond, durationMs) | Int, Long → FlashSchedule | sync |  | at most 3 flashes per second (F14 standard); shown once here and applied by AlertOverlay in every sequence that flashes the border (A-F08-208) |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission, Output: GuardianPresenter = AlertUiState empty after the timers |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, Output: AlertOverlay = empty |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Alert on Severity 2 Phrase

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_002<br>
**Description:** While LIVE the seller says "tốt nhất", severity 2 with replacement "được nhiều khách yêu thích". A yellow banner shows for 3 s with no border and no vibration, and one violation event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | Index holds tốt nhất severity 2 | — | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 2, replacement được nhiều khách yêu thích<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "tốt nhất"<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit tốt nhất: severity 2, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for tốt nhất, severity 2<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Decide that severity 2 needs no device feedback<br>*Interface: AlertSink.dispatch* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the banner on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the yellow banner Đã nói: tốt nhất → Hãy nói: được nhiều khách yêu thích<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the banner timer<br>2. Publish the new AlertUiState with the yellow severity 2 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The banner timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the banner when the 3 s timer ends<br>2. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Yellow banner Đã nói: tốt nhất → Hãy nói: được nhiều khách yêu thích for 3 s, no border | — | — | Listening, cooldown of the entry runs for 10 s | — | — | — | One violation event stored | — | — | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_002

#### Sequence: LD_GuardianAlert_UC_001_SQ_002 — Alert on a severity 2 phrase, yellow banner without vibration   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds tốt nhất severity 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "tốt nhất" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | no mandatory phrase in this session, so the mandatory check is skipped |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AlertDispatcher | decide the device feedback: severity 2 needs no pulse and the vibration setting is not read (internal) | — | self |  | Output: no vibration |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Listening, cooldown of the entry runs for 10 s |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with banner SEVERITY_2 and no border, start the 3 s timer (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the banner (internal) | — | self |  | thread=Main |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, Output: AlertOverlay = empty |

##### 3.1.2.2.2 Record Severity 1 Phrase Without Live Alert

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_003<br>
**Description:** While LIVE the seller says a severity 1 term. One violation event with severity 1 is stored and nothing is shown or vibrated on S10. Trigger: Voice

| Step | GuardianEngine | Matcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Armed and Listening, no alert for the entry in the last 10 s | Index holds a severity 1 term | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 1<br>*Interface: Matcher.findForbidden* | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing the severity 1 term<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Record without an alert | 1. Pick the severity 1 hit and decide to record it without an alert<br>2. Remember the time of the entry<br>3. Read the wall-clock time<br>4. Queue the violation event for the severity 1 term<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Store the violation event | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | Listening, cooldown of the entry runs for 10 s | — | — | One violation event with severity 1 stored | — | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_003

#### Sequence: LD_GuardianAlert_UC_001_SQ_003 — Record a severity 1 phrase without any live alert   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=GuardianEngine · P3=Matcher · P4=ViolationLogger · P5=ViolationRepository · P6=GuardianEventDao · P7=AsrEngine · P8=AuthRepository · P9=TimeSource · P10=AppDispatchers
Input States: GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds a severity 1 term
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say the severity 1 term into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit and see severity 1: record only, no alert, no dispatch (internal) | — | self | alt [the hit has severity 1] |  |
| 2.1.3.1 | GuardianEngine | GuardianEngine | remember the alert time of the entry for the 10-second cooldown (internal) | — | self |  | no GuardianAlert is built and the pane is not touched |
| 2.1.3.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.3 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Listening, cooldown of the entry runs for 10 s |
| 2.1.3.4 | — | — | — | — | — | end |  |
| 3 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 3.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 3.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 3.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 3.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 3.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 3.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event with severity 1 stored |

##### 3.1.2.2.3 Alert on Phrase Found in ASR Final Result

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_004<br>
**Description:** The seller says "chữa khỏi" and only the final result contains the term, severity 3. Border, banner and one pulse appear within 300 ms of the final result and one event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no earlier partial of the utterance had the term | Index holds chữa khỏi severity 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the final result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.finals*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech and finish the utterance<br>2. Emit the final text containing "chữa khỏi"<br>*Interface: AsrEngine.finals* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit chữa khỏi: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for chữa khỏi, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: chữa khỏi → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s, banner Đã nói: chữa khỏi → Hãy nói: hỗ trợ cải thiện for 5 s, then both cleared | — | — | Listening, cooldown of the entry runs for 10 s | — | — | — | One violation event stored | — | — | — | — | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_004

#### Sequence: LD_GuardianAlert_UC_001_SQ_004 — Alert on a phrase found in an ASR final result   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=HapticPlayer · P15=AuthRepository · P16=TimeSource · P17=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no earlier partial of the utterance had the term; Matcher = Index holds chữa khỏi severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "chữa khỏi" and finish the utterance | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the final result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | final and partial results take the same path |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Listening, cooldown of the entry runs for 10 s |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.2.2.4 Alert While the Device Is Offline

###### 3.1.2.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_005<br>
**Description:** With no network the seller says "trị dứt điểm". The same alert appears on the device within 300 ms, the event is stored locally and no network request is made. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, device offline, no alert for the entry in the last 10 s | Index holds trị dứt điểm severity 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech on the device<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit trị dứt điểm: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event on the device | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Same border and banner as online, then both cleared | — | — | — | — | — | — | One violation event stored on the device only | — | — | — | — | — | — | — |

###### 3.1.2.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_005

#### Sequence: LD_GuardianAlert_UC_001_SQ_005 — Alert while the device is offline   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=HapticPlayer · P15=AuthRepository · P16=TimeSource · P17=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, device offline, no alert for the entry in the last 10 s; Matcher = Index holds trị dứt điểm severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "trị dứt điểm" into the microphone | — | async |  | Trigger: Voice, the device is offline |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | no component of this path calls a network port, the rules and the index are in memory |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn, no network wait |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored on the device only |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.2.2.5 Resume Guardian When the Session Returns to LIVE

###### 3.1.2.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_006<br>
**Description:** The Guardian is paused in FALLBACK or PAUSED_INTERRUPTED. When the session returns to LIVE it resumes with its index and cooldown memory, removes the line "Cảnh báo từ cấm đang tắt" once the ASR listens, and alerts on the first partial. Trigger: Mixed

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | LiveEngine | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | LiveStateHolder | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | — | Paused, index and cooldown memory kept in memory | Index holds trị dứt điểm severity 3 | — | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. The session returns to LIVE | — | — | — | — | Publish the session state with phase LIVE<br>*Interface: LiveStateWriter.publish* | 1. Receive the phase on the matcher dispatcher<br>2. Detect the return to LIVE<br>3. Resume with the index and the cooldown memory kept<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | 1. Keep the new state<br>2. Emit it to the collectors<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — | — | — | — | — |
| 2. Remove the warnings-off line | Collect the new LiveUiState and invoke the pane Composable<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the line "Cảnh báo từ cấm đang tắt"<br>*Interface: AlertOverlay.render* | Compose and publish LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | Receive the flag false and publish the pane state<br>*Incoming Interface: GuardianEngine.warningsOff*<br>*Outgoing Interface: GuardianPresenter.state* | — | Publish the flag false because the ASR listens in LIVE<br>*Interface: GuardianEngine.warningsOff* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Speak and receive the first partial after the return | — | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 4. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | — | 1. Pick the hit trị dứt điểm: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 5. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Store the violation event | — | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 7. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Nothing at the moment of resuming, then border and banner for the first partial | — | — | — | Listening after the return | — | — | — | One violation event stored for the first partial only | — | — | — | — | — | — | — | — |

###### 3.1.2.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_006

#### Sequence: LD_GuardianAlert_UC_001_SQ_006 — Resume the Guardian when the session returns to LIVE   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_005)
Participants: P1=User · P2=System · P3=LiveScreen · P4=AlertOverlay · P5=LiveViewModel · P6=GuardianPresenter · P7=LiveEngine · P8=LiveStateHolder · P9=GuardianEngine · P10=Matcher · P11=AlertDispatcher · P12=ViolationLogger · P13=ViolationRepository · P14=GuardianEventDao · P15=AsrEngine · P16=AppSettingsStore · P17=HapticPlayer · P18=AuthRepository · P19=TimeSource · P20=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Paused, index and cooldown memory kept in memory; Matcher = Index holds trị dứt điểm severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | LiveEngine | ASR recovered or the user chose speech again | — | async |  | Trigger: System, transition owned by F10 |
| 2.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | the only writer of the live state (A-SP-48), phase LIVE |
| 2.1.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=matcher dispatcher (collector registered in INIT), phase LIVE |
| 2.1.1.1 | GuardianEngine | GuardianEngine | compare the phase with the mode: LIVE and Paused (internal) | — | self | alt [phase is LIVE and the mode is Paused] |  |
| 2.1.1.1.1 | GuardianEngine | GuardianEngine | set the mode to Listening, raise nothing and record nothing at the resume (internal) | — | self |  | Output: GuardianEngine = Listening |
| 2.1.1.1.2 | — | — | — | — | — | end |  |
| 3 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  | false, the ASR is listening again in LIVE (PROP-03/U4); thread=Main (collector registered in INIT) |
| 3.1 | GuardianPresenter | GuardianPresenter | reduce the flag to AlertUiState (internal) | — | self |  | thread=Main |
| 3.2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.2.1.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, the line "Cảnh báo từ cấm đang tắt" is removed within 500 ms after the return (design budget) |
| 4 | User | AsrEngine | say "trị dứt điểm" into the microphone | — | async |  | Trigger: Voice |
| 4.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 4.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 4.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 4.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | the first text after the resume is evaluated like any other |
| 4.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 4.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 4.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 4.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 4.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 4.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 4.1.3.3.2.2 | — | — | — | — | — | end |  |
| 4.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 4.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 4.1.3.6 | — | — | — | — | — | end |  |
| 5 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 6 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 6.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 6.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 6.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 6.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 6.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 6.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored for the first partial only |
| 7 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 7.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 7.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 7.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 7.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 8 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 8.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 8.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 8.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 8.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.2.2.6 Alert on Severity 3 Phrase Without Vibration When the User Turned Vibration Off

###### 3.1.2.2.6.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_006<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_007<br>
**Description:** The user turned the vibration off. The seller says "trị dứt điểm": border and banner appear as usual within 300 ms, the device does not vibrate and one event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | Index holds trị dứt điểm severity 3 | — | — | — | — | — | Vibration OFF | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit trị dứt điểm: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide not to pulse because vibration is OFF<br>4. Return without a pulse<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration OFF<br>*Interface: AppSettingsStore.feedback* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s and banner for 5 s, no vibration, then both cleared | — | — | — | — | — | — | One violation event stored | — | — | — | — | — | — |

###### 3.1.2.2.6.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_007

#### Sequence: LD_GuardianAlert_UC_001_SQ_007 — Alert on a severity 3 phrase with vibration turned off   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_006)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=AuthRepository · P15=TimeSource · P16=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds trị dứt điểm severity 3; AppSettingsStore = Vibration OFF
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "trị dứt điểm" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | no mandatory phrase in this session, so the mandatory check is skipped |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: vibration setting is OFF (internal) | — | self | alt [vibration OFF] |  |
| 2.1.3.3.2.1 | AlertDispatcher | AlertDispatcher | return without calling HapticPlayer (internal) | — | self |  | Output: no vibration, border and banner are not affected |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn, same timing as with vibration ON |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.2.2.7 Alert on a Personal Keyword at the Default Level 2

###### 3.1.2.2.7.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_007<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_008<br>
**Description:** The seller says the personal keyword "shop đối thủ" at the default level 2. A yellow banner with the label "từ do bạn thêm" shows for 3 s, no vibration, one event stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | Index holds the personal keyword shop đối thủ at level 2 | — | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: personal keyword, severity 2, no replacement<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "shop đối thủ"<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the personal keyword shop đối thủ: level 2, no alert in the last 10 s<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for the personal keyword shop đối thủ, level 2<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Decide that level 2 needs no device feedback<br>*Interface: AlertSink.dispatch* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the banner on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the yellow banner Đã nói: shop đối thủ with the label từ do bạn thêm<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the banner timer<br>2. Publish the new AlertUiState with the yellow banner and the personal label<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The banner timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the banner and the label<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the banner when the 3 s timer ends<br>2. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Yellow banner Đã nói: shop đối thủ with the label từ do bạn thêm for 3 s | — | — | — | — | — | — | One violation event stored | — | — | — | — | — |

###### 3.1.2.2.7.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_008

#### Sequence: LD_GuardianAlert_UC_001_SQ_008 — Alert on a personal keyword at the default level 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_007)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds the personal keyword shop đối thủ at level 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "shop đối thủ" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | a personal keyword takes the same path as a dictionary entry |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AlertDispatcher | decide the device feedback: level 2 needs no pulse and the vibration setting is not read (internal) | — | self |  | Output: no vibration |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with banner SEVERITY_2, personal label and no replacement, start the 3 s timer (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the banner (internal) | — | self |  | thread=Main |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, Output: AlertOverlay = empty |

##### 3.1.2.2.8 Alert on a Personal Keyword at the Level 3 Chosen by the User

###### 3.1.2.2.8.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_ALTERNATE_008<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_009<br>
**Description:** The seller says the personal keyword "shop đối thủ" at level 3. Border, banner with the label "từ do bạn thêm" and one pulse appear, and one event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | Index holds the personal keyword shop đối thủ at level 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: personal keyword, severity 3, no replacement<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "shop đối thủ"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the personal keyword shop đối thủ: level 3, no alert in the last 10 s<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for the personal keyword shop đối thủ, level 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: shop đối thủ with the label từ do bạn thêm<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner with the label<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The border timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the border and keep the banner and the label<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border after 3 s<br>2. Publish the new AlertUiState with the banner only<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. The banner timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the banner and the label<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the banner after 5 s<br>2. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s, banner Đã nói: shop đối thủ with the label từ do bạn thêm for 5 s | — | — | — | — | — | — | One violation event stored | — | — | — | — | — | — | — |

###### 3.1.2.2.8.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_009

#### Sequence: LD_GuardianAlert_UC_001_SQ_009 — Alert on a personal keyword at the level 3 chosen by the user   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_008)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=HapticPlayer · P15=AuthRepository · P16=TimeSource · P17=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds the personal keyword shop đối thủ at level 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "shop đối thủ" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | a personal keyword takes the same path as a dictionary entry |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, personal label and no replacement, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One violation event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner and the label stay |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner and label removed, Output: AlertOverlay = empty |

#### 3.1.2.3 Edge Scenario

*None defined.*

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Pause Guardian When the Session Enters FALLBACK

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_010<br>
**Description:** The session enters FALLBACK. The Guardian pauses: a text still in flight is dropped, so no alert, no reminder and no event follow while paused. The line "Cảnh báo từ cấm đang tắt" is shown on S10 while the state lasts. Trigger: System

| Step | LiveEngine | GuardianEngine | AsrEngine | LiveStateHolder | GuardianPresenter | LiveViewModel | LiveScreen | AlertOverlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Armed and Listening | — | — | Collecting the flag, false | — | S10 shown | No line |
| 1. The session enters FALLBACK | Publish the session state with phase FALLBACK<br>*Interface: LiveStateWriter.publish* | 1. Receive the phase on the matcher dispatcher<br>2. Detect the switch to FALLBACK<br>3. Pause the Guardian<br>*Interface: LiveStateReader.state* | — | 1. Keep the new state<br>2. Emit it to the collectors<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — | — | — | — |
| 2. A text still in flight arrives while paused | — | 1. Receive the text on the matcher dispatcher<br>2. Drop the late text because the Guardian is paused<br>3. Return with no effect<br>*Interface: AsrEngine.partials* | Emit the late partial text<br>*Interface: AsrEngine.partials* | — | — | — | — | — |
| 3. Show the warnings-off line | — | Publish the flag true<br>*Interface: GuardianEngine.warningsOff* | — | — | Receive the flag and publish the pane state<br>*Incoming Interface: GuardianEngine.warningsOff*<br>*Outgoing Interface: GuardianPresenter.state* | Compose and publish LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | Invoke the pane Composable<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the line "Cảnh báo từ cấm đang tắt" outside the reading zone<br>*Interface: AlertOverlay.render* |
| → Output State | — | Paused, index and cooldown memory kept | — | — | Flag true | — | — | Line "Cảnh báo từ cấm đang tắt" shown |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_010

#### Sequence: LD_GuardianAlert_UC_001_SQ_010 — Pause the Guardian when the session enters FALLBACK   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=GuardianEngine · P9=AsrEngine
Input States: GuardianEngine = Armed and Listening
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | LiveEngine | the user chooses the fixed-pace scroll | — | async |  | Trigger: System, transition owned by F10 |
| 2.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | the only writer of the live state (A-SP-48), phase FALLBACK |
| 2.1.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=matcher dispatcher (collector registered in INIT), phase FALLBACK |
| 2.1.1.1 | GuardianEngine | GuardianEngine | compare the phase with the mode: FALLBACK and Listening (internal) | — | self | alt [phase is FALLBACK] |  |
| 2.1.1.1.1 | GuardianEngine | GuardianEngine | set the mode to Paused and keep the index and the cooldown memory (internal) | — | self |  | Output: GuardianEngine = Paused |
| 2.1.1.1.2 | — | — | — | — | — | end |  |
| 3 | System | AsrEngine | a partial recognized just before the switch is still in flight | — | async |  | Trigger: System |
| 3.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT) |
| 3.1.1 | GuardianEngine | GuardianEngine | check the mode: Paused, drop the text without lookup, alert or event (internal) | — | self | alt [the mode is Paused] |  |
| 3.1.1.1 | GuardianEngine | GuardianEngine | return without calling the matcher, the dispatcher, the tracker or the logger (internal) | — | self |  | Output: no alert, no reminder, no event |
| 3.1.1.2 | — | — | — | — | — | end |  |
| 4 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  | true in FALLBACK, also while the fixed-pace scroll is paused (PROP-03/U4); thread=Main (collector registered in INIT) |
| 4.1 | GuardianPresenter | GuardianPresenter | reduce the flag to AlertUiState (internal) | — | self |  | thread=Main |
| 4.2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, the line "Cảnh báo từ cấm đang tắt" is drawn outside the reading zone within 500 ms after the change (design budget) |

##### 3.1.2.4.2 Pause Guardian While the Microphone Is Interrupted

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_011<br>
**Description:** A call or another app takes the microphone and the session enters PAUSED_INTERRUPTED. The Guardian pauses and a text still in flight is dropped. The line "Cảnh báo từ cấm đang tắt" is shown on S10 while the state lasts. Trigger: System

| Step | LiveEngine | GuardianEngine | AsrEngine | LiveStateHolder | GuardianPresenter | LiveViewModel | LiveScreen | AlertOverlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Armed and Listening | — | — | Collecting the flag, false | — | S10 shown | No line |
| 1. The session enters PAUSED_INTERRUPTED | Publish the session state with phase PAUSED_INTERRUPTED<br>*Interface: LiveStateWriter.publish* | 1. Receive the phase on the matcher dispatcher<br>2. Detect the interruption<br>3. Pause the Guardian<br>*Interface: LiveStateReader.state* | — | 1. Keep the new state<br>2. Emit it to the collectors<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — | — | — | — |
| 2. A text still in flight arrives while paused | — | 1. Receive the text on the matcher dispatcher<br>2. Drop the late text because the Guardian is paused<br>3. Return with no effect<br>*Interface: AsrEngine.finals* | Emit the late final text<br>*Interface: AsrEngine.finals* | — | — | — | — | — |
| 3. Show the warnings-off line | — | Publish the flag true<br>*Interface: GuardianEngine.warningsOff* | — | — | Receive the flag and publish the pane state<br>*Incoming Interface: GuardianEngine.warningsOff*<br>*Outgoing Interface: GuardianPresenter.state* | Compose and publish LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | Invoke the pane Composable<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the line "Cảnh báo từ cấm đang tắt" outside the reading zone<br>*Interface: AlertOverlay.render* |
| → Output State | — | Paused, index and cooldown memory kept | — | — | Flag true | — | — | Line "Cảnh báo từ cấm đang tắt" shown |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_011

#### Sequence: LD_GuardianAlert_UC_001_SQ_011 — Pause the Guardian while the microphone is interrupted   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_002)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=GuardianEngine · P9=AsrEngine
Input States: GuardianEngine = Armed and Listening
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | LiveEngine | an incoming call or another app takes the microphone | — | async |  | Trigger: System, transition owned by F10 |
| 2.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | the only writer of the live state (A-SP-48), phase PAUSED_INTERRUPTED |
| 2.1.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=matcher dispatcher (collector registered in INIT), phase PAUSED_INTERRUPTED |
| 2.1.1.1 | GuardianEngine | GuardianEngine | compare the phase with the mode: PAUSED_INTERRUPTED and Listening (internal) | — | self | alt [phase is PAUSED_INTERRUPTED] |  |
| 2.1.1.1.1 | GuardianEngine | GuardianEngine | set the mode to Paused and keep the index and the cooldown memory (internal) | — | self |  | Output: GuardianEngine = Paused |
| 2.1.1.1.2 | — | — | — | — | — | end |  |
| 3 | System | AsrEngine | a final result recognized just before the interruption is still in flight | — | async |  | Trigger: System |
| 3.1 | AsrEngine | GuardianEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=matcher dispatcher (collector registered in INIT) |
| 3.1.1 | GuardianEngine | GuardianEngine | check the mode: Paused, drop the text without lookup, alert or event (internal) | — | self | alt [the mode is Paused] |  |
| 3.1.1.1 | GuardianEngine | GuardianEngine | return without calling the matcher, the dispatcher, the tracker or the logger (internal) | — | self |  | Output: no alert, no reminder, no event |
| 3.1.1.2 | — | — | — | — | — | end |  |
| 4 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  | true in PAUSED_INTERRUPTED (PROP-03/U4); thread=Main (collector registered in INIT) |
| 4.1 | GuardianPresenter | GuardianPresenter | reduce the flag to AlertUiState (internal) | — | self |  | thread=Main |
| 4.2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, the line "Cảnh báo từ cấm đang tắt" is drawn outside the reading zone within 500 ms after the change (design budget) |

##### 3.1.2.4.3 Raise Alert When the Violation Event Cannot Be Stored

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_012<br>
**Description:** The local database cannot be written when the seller says "trị dứt điểm". The alert shows at once without waiting for the write, no event is stored and one technical log entry is written. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | GuardianTechLog | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, no alert for the entry in the last 10 s | Index holds trị dứt điểm severity 3 | — | — | — | — | Not writable, storage full | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert without waiting for the disk | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit trị dứt điểm: severity 3, not allowlisted, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. The write fails and a technical log entry is written | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>4. Detect the failed write<br>5. Write one technical log entry<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert*<br>*Interface: GuardianTechLog.write* | 1. Append the entry to the log file<br>2. Request the IO dispatcher<br>*Incoming Interface: GuardianTechLog.write*<br>*Outgoing Interface: AppDispatchers.io* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Try to insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Fail, the row is not stored<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s, banner for 5 s, shown before the write fails, then both cleared | — | — | — | — | — | — | One technical log entry written, kept 30 days | 0 violation events stored | — | — | — | — | — | — | — |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_012

#### Sequence: LD_GuardianAlert_UC_001_SQ_012 — Raise the alert although the violation event cannot be stored   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_003)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=GuardianTechLog · P11=ViolationRepository · P12=GuardianEventDao · P13=AsrEngine · P14=AppSettingsStore · P15=HapticPlayer · P16=AuthRepository · P17=TimeSource · P18=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, no alert for the entry in the last 10 s; Matcher = Index holds trị dứt điểm severity 3; GuardianEventDao = Not writable, storage full; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "trị dứt điểm" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | the alert path never waits for the database |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004) |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn, before the write is attempted |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO, the call fails |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, the insert throws because the database cannot be written |
| 4.3 | ViolationLogger | ViolationLogger | catch the failure, drop the event and keep no copy (internal) | — | self | alt [the write failed] | Output: ViolationRepository = 0 events stored |
| 4.3.1 | ViolationLogger | GuardianTechLog | GuardianTechLog.write(entry) | TechLogEntry → Unit | sync |  | TechLogEntry holds source, error code and time only, never the phrase (BR-004) |
| 4.3.1.1 | GuardianTechLog | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the file work, entries kept 30 days, Output: GuardianTechLog = One technical log entry written, kept 30 days |
| 4.3.2 | — | — | — | — | — | end |  |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.2.4.4 Show the Warnings-Off Line While the ASR Does Not Come Back in LIVE or PAUSED_MANUAL

###### 3.1.2.4.4.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_001_SC_EXCEPTION_004<br>
**Sequence ID:** LD_GuardianAlert_UC_001_SQ_013<br>
**Description:** The session is LIVE or PAUSED_MANUAL and the recognizer has not been listening for more than 2 seconds; S10 shows the line "Cảnh báo từ cấm đang tắt" until the recognizer listens again, with or without the fixed-pace proposal. Trigger: System

| Step | AsrEngine | GuardianEngine | GuardianPresenter | LiveViewModel | LiveScreen | AlertOverlay |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Listening | Armed and Listening | Collecting the flag, false | — | S10 shown | No line |
| 1. The recognizer stops listening | Publish a state other than LISTENING<br>*Interface: AsrEngine.state* | Receive the state and start the 2-second timer<br>*Interface: AsrEngine.state* | — | — | — | — |
| 2. The timer expires | — | 1. Set the flag true<br>2. Publish it<br>*Interface: GuardianEngine.warningsOff* | Receive the flag and publish the pane state<br>*Incoming Interface: GuardianEngine.warningsOff*<br>*Outgoing Interface: GuardianPresenter.state* | Compose and publish LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | Invoke the pane Composable<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the line "Cảnh báo từ cấm đang tắt" outside the reading zone<br>*Interface: AlertOverlay.render* |
| 3. The recognizer listens again | Publish LISTENING<br>*Interface: AsrEngine.state* | 1. Receive the state<br>2. Publish the flag false<br>*Incoming Interface: AsrEngine.state*<br>*Outgoing Interface: GuardianEngine.warningsOff* | Receive the flag and publish the pane state<br>*Incoming Interface: GuardianEngine.warningsOff*<br>*Outgoing Interface: GuardianPresenter.state* | Compose and publish LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | Invoke the pane Composable<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the line<br>*Interface: AlertOverlay.render* |
| → Output State | Listening | Armed and Listening, flag false | — | — | S10 shown | Line shown only while not listening for more than 2 s |

###### 3.1.2.4.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_001_SQ_013

#### Sequence: LD_GuardianAlert_UC_001_SQ_013 — Show the warnings-off line while the ASR does not come back in LIVE or PAUSED_MANUAL   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_004)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=AsrEngine
Input States: AsrEngine = Listening; GuardianEngine = Armed and Listening; GuardianPresenter = Collecting the flag, false; LiveScreen = S10 shown; AlertOverlay = No line
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | AsrEngine | the recognizer stops listening and does not come back | — | async |  | Trigger: System; for example the automatic restart after ASR errors fails |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.state() | — → AsrState | async |  | thread=matcher dispatcher (collector registered in INIT); a state other than LISTENING, phase LIVE or PAUSED_MANUAL |
| 2.1.1 | GuardianEngine | GuardianEngine | start the 2-second timer of the warnings-off flag (internal) | — | self |  | a return to LISTENING within 2 s cancels it, so a normal restart shows nothing |
| 3 | GuardianEngine | GuardianEngine | the timer expires with the ASR still not listening: set the flag true (internal) | — | self |  | the session phase does not change; independent of the fixed-pace proposal |
| 4 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  | true: not listening for more than 2 s in LIVE or PAUSED_MANUAL (PROP-03/U4); thread=Main (collector registered in INIT) |
| 4.1 | GuardianPresenter | GuardianPresenter | reduce the flag to AlertUiState (internal) | — | self |  | thread=Main |
| 4.2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.2.1.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, the line "Cảnh báo từ cấm đang tắt" is drawn outside the reading zone within 500 ms after the 2 s (design budget) |
| 5 | System | AsrEngine | the recognizer listens again | — | async |  | Trigger: System |
| 5.1 | AsrEngine | GuardianEngine | AsrEngine.state() | — → AsrState | async |  | thread=matcher dispatcher; LISTENING |
| 5.1.1 | GuardianEngine | GuardianEngine | set the flag false (internal) | — | self |  |  |
| 6 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  | false, the ASR is listening again; thread=Main (collector registered in INIT) |
| 6.1 | GuardianPresenter | GuardianPresenter | reduce the flag to AlertUiState (internal) | — | self |  | thread=Main |
| 6.2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.2.1.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, the line is removed within 500 ms (design budget), Output: AlertOverlay = no line |

---

### 3.1.3 GuardianAlert – Suppress Repeated and Allowed Alerts

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_GuardianAlert_UC_002<br>
**Description:** The SW shall not raise an alert that is redundant or a false positive: a term already alerted less than 10 seconds ago, a term inside an allowlisted context, or a near-miss of a one-syllable term; the SW shall raise the alert again once the 10-second window has elapsed.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Suppress Repeated Alert Within 10 Seconds

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_GuardianAlert_UC_002_SQ_001<br>
**Description:** The entry "trị dứt điểm" was alerted 5 s ago and the next partial contains it again. The Guardian raises no alert and stores no additional event. Trigger: Voice

| Step | GuardianEngine | Matcher | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- |
| Input State | Armed and Listening, last alert for trị dứt điểm 5 s ago, 1 event stored | Index holds trị dứt điểm severity 3 | — | — |
| 1. Speak and receive the partial result | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm" again<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Suppress the repeated hit | 1. Find 5 s since the last alert of trị dứt điểm, below the 10 s window<br>2. Suppress the hit and keep the cooldown time<br>*Interface: Not needed* | — | — | — |
| → Output State | Listening, cooldown unchanged, 5 s remain | — | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_002_SQ_001

#### Sequence: LD_GuardianAlert_UC_002_SQ_001 — Suppress a repeated alert within 10 seconds   (Scenario: LD_GuardianAlert_UC_002_SC_MAIN_001)
Participants: P1=User · P2=GuardianEngine · P3=Matcher · P4=AsrEngine · P5=TimeSource
Input States: GuardianEngine = Armed and Listening, last alert for trị dứt điểm 5 s ago, 1 event stored; Matcher = Index holds trị dứt điểm severity 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | keep speaking, the partial text still contains "trị dứt điểm" | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | compare the elapsed time since the last alert of the entry with 10 s: 5 s is less (internal) | — | self | alt [every hit is inside its 10-second cooldown] | the window runs from the last alert and is half-open, 0 to under 10 s |
| 2.1.3.1 | GuardianEngine | GuardianEngine | return without alert, dispatch, emission, cooldown update or event (internal) | — | self |  | Output: no alert, 0 additional events; GuardianEngine = Listening, cooldown unchanged, 5 s remain |
| 2.1.3.2 | — | — | — | — | — | end |  |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Alert for a Different Term Within 10 Seconds

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_GuardianAlert_UC_002_SQ_002<br>
**Description:** "trị dứt điểm" was alerted 5 s ago. The seller now says "cam kết 100%", another entry: it alerts at once and its banner replaces the old one while the first entry stays suppressed. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Banner of trị dứt điểm still shown | Armed and Listening, last alert for trị dứt điểm 5 s ago, none for cam kết 100% | Index holds cam kết 100% severity 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement nhiều khách phản hồi tích cực<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "cam kết 100%"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit cam kết 100%: severity 3, no alert in the last 10 s, not a continuing sighting<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for cam kết 100%, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Replace the banner on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: cam kết 100% → Hãy nói: nhiều khách phản hồi tích cực<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Replace the old banner and restart the display timers<br>2. Publish the new AlertUiState with the new banner in place of the old one<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border restarted, banner Đã nói: cam kết 100% → Hãy nói: nhiều khách phản hồi tích cực replaces the old one, then both cleared | — | — | Cooldown of trị dứt điểm unchanged, 5 s remain, cooldown of cam kết 100% starts | — | — | — | One new violation event for cam kết 100% | — | — | — | — | — | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_002_SQ_002

#### Sequence: LD_GuardianAlert_UC_002_SQ_002 — Alert for a different term within 10 seconds   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=HapticPlayer · P15=AuthRepository · P16=TimeSource · P17=AppDispatchers
Input States: GuardianPresenter = Banner of trị dứt điểm still shown; GuardianEngine = Armed and Listening, last alert for trị dứt điểm 5 s ago, none for cam kết 100%; Matcher = Index holds cam kết 100% severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "cam kết 100%" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | pick the hit: skip allowlisted hits, entries inside the cooldown and a continuing sighting of the same entry, keep the highest severity (internal) | — | self | alt [a hit is left to raise] | the cooldown is kept per entry, so the other entry does not matter |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Cooldown of trị dứt điểm unchanged, 5 s remain, cooldown of cam kết 100% starts |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | replace the displayed banner with the new alert, restart the border and the banner timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = One new violation event for cam kết 100% |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.3.2.2 Suppress Alert for Allowlisted Context

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_GuardianAlert_UC_002_SQ_003<br>
**Description:** The seller says "không cam kết 100%". The term "cam kết 100%" occurs only inside the allowlisted context, so the Guardian raises no alert and stores no event. Trigger: Voice

| Step | GuardianEngine | Matcher | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- |
| Input State | Armed and Listening | Index holds cam kết 100% severity 3 and the allowlist không cam kết 100% | — | — |
| 1. Speak and receive the partial result | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit flagged allowlisted because the term sits inside its allowlist context<br>*Interface: Matcher.findForbidden* | 1. Recognize the speech<br>2. Emit the partial text containing "không cam kết 100%"<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Ignore the allowlisted hit | 1. Find that the only hit is allowlisted<br>2. Ignore the hit<br>*Interface: Not needed* | — | — | — |
| → Output State | Listening, no cooldown set | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_002_SQ_003

#### Sequence: LD_GuardianAlert_UC_002_SQ_003 — Suppress an alert inside an allowlisted context   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=GuardianEngine · P3=Matcher · P4=AsrEngine · P5=TimeSource
Input States: GuardianEngine = Armed and Listening; Matcher = Index holds cam kết 100% severity 3 and the allowlist không cam kết 100%
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "không cam kết 100%" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | drop every hit flagged allowlisted (internal) | — | self | alt [every hit is allowlisted] | the matcher decides the allowlist, the Guardian only reads the flag |
| 2.1.3.1 | GuardianEngine | GuardianEngine | return without alert, dispatch, emission, cooldown mark or event (internal) | — | self |  | Output: no alert, 0 events; GuardianEngine = Listening, no cooldown set |
| 2.1.3.2 | — | — | — | — | — | end |  |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Raise New Alert When the Same Term Repeats After 10 Seconds

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_GuardianAlert_UC_002_SQ_004<br>
**Description:** The last alert for "trị dứt điểm" was exactly 10 s ago. The window [0 s, 10 s) is closed, so the partial raises a new alert and one more event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | Matcher | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AppSettingsStore | HapticPlayer | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts, pane state empty | Armed and Listening, last alert for trị dứt điểm exactly 10 s ago, 1 event stored | Index holds trị dứt điểm severity 3 | — | — | — | — | — | Vibration ON, level Vừa | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return one MatchHit: severity 3, replacement hỗ trợ cải thiện<br>*Interface: Matcher.findForbidden* | — | — | — | — | 1. Recognize the speech<br>2. Emit the partial text containing "trị dứt điểm"<br>*Interface: AsrEngine.partials* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Decide and raise the alert | — | — | — | Receive the alert on the Main dispatcher<br>*Interface: GuardianEngine.alerts* | 1. Pick the hit trị dứt điểm: exactly 10 s since the last alert and not a continuing sighting, so it is raised<br>2. Build the alert and remember its time for the 10-second cooldown<br>3. Emit the alert on the stream<br>4. Hand the alert to the device feedback adapter<br>5. Read the wall-clock time<br>6. Queue the violation event for trị dứt điểm, severity 3<br>*Interface: GuardianEngine.alerts*<br>*Interface: AlertSink.dispatch*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.record* | — | 1. Receive the alert<br>2. Read the vibration setting<br>3. Decide to pulse for severity 3 with vibration ON<br>4. Request one pulse of the chosen level<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: AppSettingsStore.feedback*<br>*Outgoing Interface: HapticPlayer.pulse* | Receive the event in the queue<br>*Interface: ViolationLogger.record* | — | — | — | Return FeedbackSettings: vibration ON, level Vừa<br>*Interface: AppSettingsStore.feedback* | Vibrate the device for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the alert on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the flashing red border and, below the reading zone and the current sentence, the banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the alert to the pane state and start the display timers<br>2. Publish the new AlertUiState with border flashing and the severity 3 banner<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Store the violation event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insert* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insert*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertViolation* | Write the row<br>*Interface: GuardianEventDao.insertViolation* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The display timers expire | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | 1. Remove the border and keep the banner<br>2. Remove the banner<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the border when the 3 s timer ends<br>2. Publish the new AlertUiState with the banner only<br>3. Clear the banner when the 5 s timer ends<br>4. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Border flashes 3 s, banner Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện for 5 s, then both cleared | — | — | Cooldown of the entry restarts at this alert | — | — | — | 2 violation events for the entry | — | — | — | — | — | — | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_002_SQ_004

#### Sequence: LD_GuardianAlert_UC_002_SQ_004 — Raise the alert again exactly 10 seconds after the previous one   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_001)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=Matcher · P8=AlertDispatcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AppSettingsStore · P14=HapticPlayer · P15=AuthRepository · P16=TimeSource · P17=AppDispatchers
Input States: GuardianPresenter = Collecting alerts, pane state empty; GuardianEngine = Armed and Listening, last alert for trị dứt điểm exactly 10 s ago, 1 event stored; Matcher = Index holds trị dứt điểm severity 3; AppSettingsStore = Vibration ON, level Vừa
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say "trị dứt điểm" again | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | compare the elapsed time since the last alert of the entry with 10 s: exactly 10 s is not inside the window (internal) | — | self | alt [a hit is left to raise] | the suppressed window is half-open, 0 to under 10 s |
| 2.1.3.1 | GuardianEngine | GuardianEngine | build the GuardianAlert and remember the alert time of the entry (internal) | — | self |  | alertId from a session counter, receivedAtNanos = receipt time of the text |
| 2.1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 2.1.3.3 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink, runs on the matcher thread and needs no disk, called after the alert is emitted so that the pulse never delays the first frame (A-F08-211) |
| 2.1.3.3.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value read from memory |
| 2.1.3.3.2 | AlertDispatcher | AlertDispatcher | decide the pulse: severity 3 and vibration ON (internal) | — | self | alt [severity 3 and vibration ON] |  |
| 2.1.3.3.2.1 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | HapticLevel MEDIUM = 200 ms |
| 2.1.3.3.2.2 | — | — | — | — | — | end |  |
| 2.1.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.record(event) | ViolationEvent → Unit | async |  | queue only and return at once, the event holds keyword, replacement, time and level (BR-004), Output: GuardianEngine = Cooldown of the entry restarts at this alert |
| 2.1.3.6 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the alert to AlertUiState with border flashing and banner SEVERITY_3, start the 3 s and 5 s timers (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 300 ms budget ends when the pane is drawn |
| 4 | ViolationLogger | ViolationLogger | take the queued violation event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | ViolationEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, replacement, time and level only (BR-004), Output: ViolationRepository = 2 violation events for the entry |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s clear the border (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, border removed, the banner stays |
| 6 | GuardianPresenter | GuardianPresenter | after 5 s clear the banner (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 6.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, banner removed, Output: AlertOverlay = empty |

##### 3.1.3.3.2 Single-Syllable Term Matches Exactly Only

###### 3.1.3.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_GuardianAlert_UC_002_SC_EDGE_002<br>
**Sequence ID:** LD_GuardianAlert_UC_002_SQ_005<br>
**Description:** The index holds the one-syllable term "fake". The partial holds a word that differs from it by one character, so the matcher returns no hit and the Guardian raises nothing. Trigger: Voice

| Step | GuardianEngine | Matcher | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- |
| Input State | Armed and Listening | Index holds fake with exact-syllable match mode | — | — |
| 1. Speak and receive the partial result | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | Return an empty list because a one-syllable term needs an identical syllable<br>*Interface: Matcher.findForbidden* | 1. Recognize the speech<br>2. Emit the partial text with a near-miss of fake<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Nothing to raise | 1. Find no hit in the result<br>2. Raise nothing<br>*Interface: Not needed* | — | — | — |
| → Output State | Listening, no cooldown set | — | — | — |

###### 3.1.3.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_GuardianAlert_UC_002_SQ_005

#### Sequence: LD_GuardianAlert_UC_002_SQ_005 — A one-syllable term matches exactly only   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_002)
Participants: P1=User · P2=GuardianEngine · P3=Matcher · P4=AsrEngine · P5=TimeSource
Input States: GuardianEngine = Armed and Listening; Matcher = Index holds fake with exact-syllable match mode
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say a word that differs from "fake" by one character | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 300 ms budget starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 10-second cooldown |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | find no hit in the result (internal) | — | self | alt [the result has no hit] | the matching rule belongs to the matcher |
| 2.1.3.1 | GuardianEngine | GuardianEngine | return without alert, dispatch, emission or event (internal) | — | self |  | Output: no alert, 0 events; GuardianEngine = Listening, no cooldown set |
| 2.1.3.2 | — | — | — | — | — | end |  |

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 MandatoryPhrase – Remind and Acknowledge Mandatory Phrase

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_MandatoryPhrase_UC_001<br>
**Description:** The SW shall remind the user to say a mandatory phrase when a reminder trigger occurs and the phrase was not recognized in the last 15 minutes, shall mark the phrase as said when the user says it, and shall record the status of the phrase (said, reminded or missed) for the session.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Show Blue Reminder Card at Repeat Milestone

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_001<br>
**Description:** The 15-minute repeat milestone of the TPBVSK phrase is reached and the phrase was not recognized in the last 15 minutes. The blue card appears within 1 s and one reminded event is stored. Trigger: System

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | DirectorClock | GuardianEngine | MandatoryPhraseTracker | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts and status, no card shown | Repeat milestone of the TPBVSK phrase reached | Armed and Listening | TPBVSK phrase PENDING, not recognized in the last 15 min | — | — | — | — | — | — | — |
| 1. The director clock reports the repeat milestone | — | — | — | — | 1. Detect the repeat milestone of the phrase<br>2. Report the repeat milestone with the phrase id<br>*Interface: GuardianEngine.onMilestone* | Queue the milestone<br>*Interface: GuardianEngine.onMilestone* | — | — | — | — | — | — | — | — |
| 2. Decide the reminder on the matcher dispatcher | — | — | — | 1. Receive the alert on the Main dispatcher<br>2. Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.alerts*<br>*Interface: GuardianEngine.mandatoryStatus* | — | 1. Take the milestone from the queue<br>2. Read the monotonic time<br>3. Ask what the milestone triggers<br>4. Handle the Remind decision<br>5. Build the reminder alert<br>6. Hand the reminder to the device feedback adapter<br>7. Emit the reminder on the stream<br>8. Read the wall-clock time<br>9. Queue the mandatory event REMINDED for the TPBVSK phrase<br>10. Read the status of every phrase<br>11. Publish the status list with REMINDED<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: AlertSink.dispatch*<br>*Interface: GuardianEngine.alerts*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the milestone and the time<br>2. Select the phrase and check the 15-minute window<br>3. Mark the phrase REMINDED and return the decision<br>4. Return the status list<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: MandatoryPhraseTracker.snapshot* | 1. Receive the alert<br>2. Decide that a reminder card needs no device feedback<br>*Interface: AlertSink.dispatch* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the card on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the reminder to the pane state<br>2. Publish the new AlertUiState with the blue reminder card<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | — | Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown | — | — | — | — | TPBVSK phrase REMINDED | — | — | One reminded event stored | — | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_001

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_001 — Show the blue reminder card at the repeat milestone   (Scenario: LD_MandatoryPhrase_UC_001_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=DirectorClock · P7=GuardianEngine · P8=MandatoryPhraseTracker · P9=AlertDispatcher · P10=ViolationLogger · P11=ViolationRepository · P12=GuardianEventDao · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Collecting alerts and status, no card shown; DirectorClock = Repeat milestone of the TPBVSK phrase reached; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase PENDING, not recognized in the last 15 min
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | DirectorClock | the 15-minute repeat milestone of the TPBVSK phrase is reached | — | async |  | Trigger: System, owned by F09, 1 s budget starts |
| 2.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, GuardianMilestone REPEAT with phraseId |
| 3 | GuardianEngine | GuardianEngine | take the milestone from the queue and check that the mode is Listening (internal) | — | self |  | thread=matcher dispatcher, the queue is read on the engine thread |
| 3.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 15-minute window |
| 3.2 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | select the phrase by phraseId and apply the 15-minute window |
| 3.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | select the phrase by phraseId and find that it was not recognized in the last 15 minutes (internal) | — | self |  | the window is half-open, a recognition exactly 15 min 0 s ago is outside |
| 3.2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | set the phrase to REMINDED and return Remind with the phrase (internal) | — | self |  | Output: MandatoryPhraseTracker = TPBVSK phrase REMINDED |
| 3.3 | GuardianEngine | GuardianEngine | handle the decisions: one Remind (internal) | — | self | alt [a Remind decision is returned] |  |
| 3.3.1 | GuardianEngine | GuardianEngine | build the reminder GuardianAlert: kind MANDATORY_REMINDER, severity 0, phrase verbatim from the dictionary (internal) | — | self |  | alertId from the session counter |
| 3.3.2 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink |
| 3.3.2.1 | AlertDispatcher | AlertDispatcher | decide the device feedback: a reminder card needs none (internal) | — | self |  | Output: no vibration |
| 3.3.3 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 3.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 3.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status REMINDED |
| 3.3.6 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 3.3.7 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 3.3.8 | — | — | — | — | — | end |  |
| 4 | GuardianPresenter | GuardianPresenter | reduce the reminder to AlertUiState with the blue card (internal) | — | self |  | thread=Main |
| 4.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 1 s budget ends when the pane is drawn, Output: AlertOverlay = Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown |
| 5 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 5.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 5.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 5.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 5.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 5.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 5.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One reminded event stored |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Show Blue Reminder Card When Switching to a TPBVSK Product

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_002<br>
**Description:** The director clock reaches the milestone that switches to a TPBVSK product and the phrase was not recognized in the last 15 minutes. The blue card appears and one reminded event is stored. Trigger: System

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | DirectorClock | GuardianEngine | MandatoryPhraseTracker | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts and status, no card shown | Milestone switching to a TPBVSK product reached | Armed and Listening | TPBVSK phrase PENDING, not recognized in the last 15 min | — | — | — | — | — | — | — |
| 1. The director clock reports the product change | — | — | — | — | 1. Detect the product-change milestone<br>2. Report the product change with the product id<br>*Interface: GuardianEngine.onMilestone* | Queue the milestone<br>*Interface: GuardianEngine.onMilestone* | — | — | — | — | — | — | — | — |
| 2. Decide the reminder on the matcher dispatcher | — | — | — | 1. Receive the alert on the Main dispatcher<br>2. Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.alerts*<br>*Interface: GuardianEngine.mandatoryStatus* | — | 1. Take the milestone from the queue<br>2. Read the monotonic time<br>3. Ask what the milestone triggers<br>4. Handle the Remind decision<br>5. Build the reminder alert<br>6. Hand the reminder to the device feedback adapter<br>7. Emit the reminder on the stream<br>8. Read the wall-clock time<br>9. Queue the mandatory event REMINDED for the TPBVSK phrase<br>10. Read the status of every phrase<br>11. Publish the status list with REMINDED<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: AlertSink.dispatch*<br>*Interface: GuardianEngine.alerts*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the milestone and the time<br>2. Map the product to its category and select the phrase<br>3. Check the 15-minute window and mark the phrase REMINDED<br>4. Return the status list<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: MandatoryPhraseTracker.snapshot* | 1. Receive the alert<br>2. Decide that a reminder card needs no device feedback<br>*Interface: AlertSink.dispatch* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the card on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the reminder to the pane state<br>2. Publish the new AlertUiState with the blue reminder card<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | — | Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown | — | — | — | — | TPBVSK phrase REMINDED | — | — | One reminded event stored | — | — | — | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_002

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_002 — Show the blue reminder card when switching to a TPBVSK product   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=DirectorClock · P7=GuardianEngine · P8=MandatoryPhraseTracker · P9=AlertDispatcher · P10=ViolationLogger · P11=ViolationRepository · P12=GuardianEventDao · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Collecting alerts and status, no card shown; DirectorClock = Milestone switching to a TPBVSK product reached; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase PENDING, not recognized in the last 15 min
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | DirectorClock | the milestone that switches to a product of the TPBVSK category is reached | — | async |  | Trigger: System, owned by F09, 1 s budget starts |
| 2.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, GuardianMilestone PRODUCT_CHANGE with productId |
| 3 | GuardianEngine | GuardianEngine | take the milestone from the queue and check that the mode is Listening (internal) | — | self |  | thread=matcher dispatcher, the queue is read on the engine thread |
| 3.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 15-minute window |
| 3.2 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | select the phrases by the category of the product, apply the 15-minute window |
| 3.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | map the product to its category TPBVSK with the map loaded at arm and select the phrases of that category (internal) | — | self |  | the map comes from the products read at arm time |
| 3.2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | find that the phrase was not recognized in the last 15 minutes, set REMINDED and return Remind (internal) | — | self |  | Output: MandatoryPhraseTracker = TPBVSK phrase REMINDED |
| 3.3 | GuardianEngine | GuardianEngine | handle the decisions: one Remind (internal) | — | self | alt [a Remind decision is returned] |  |
| 3.3.1 | GuardianEngine | GuardianEngine | build the reminder GuardianAlert: kind MANDATORY_REMINDER, severity 0, phrase verbatim from the dictionary (internal) | — | self |  | alertId from the session counter |
| 3.3.2 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink |
| 3.3.2.1 | AlertDispatcher | AlertDispatcher | decide the device feedback: a reminder card needs none (internal) | — | self |  | Output: no vibration |
| 3.3.3 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 3.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 3.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status REMINDED |
| 3.3.6 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 3.3.7 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 3.3.8 | — | — | — | — | — | end |  |
| 4 | GuardianPresenter | GuardianPresenter | reduce the reminder to AlertUiState with the blue card (internal) | — | self |  | thread=Main |
| 4.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 1 s budget ends when the pane is drawn, Output: AlertOverlay = Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown |
| 5 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 5.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 5.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 5.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 5.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 5.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 5.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One reminded event stored |

##### 3.1.4.2.2 Mark Reminder Card as Said When the User Says the Phrase

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_003<br>
**Description:** The blue card is displayed. The seller says the phrase and a partial result matches at least 80 % of its syllables. The card gets a check mark, one said event is stored and the card goes after 3 s. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | MandatoryPhraseTracker | Matcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Blue card shown without a check mark | Armed and Listening | TPBVSK phrase REMINDED | — | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>4. Find no forbidden hit and go on<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | — | Return an empty list, the text holds no forbidden phrase<br>*Interface: Matcher.findForbidden* | — | — | — | 1. Recognize the speech<br>2. Emit the partial text matching 14 of the 17 syllables of the TPBVSK phrase<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Measure the coverage of the phrase | — | — | — | Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Check the mandatory phrases on the same text<br>2. Handle the Said decision<br>3. Read the wall-clock time<br>4. Queue the mandatory event SAID for the phrase<br>5. Read the status of every phrase<br>6. Publish the status list with SAID<br>*Interface: MandatoryPhraseTracker.onSpeech*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the text and the time<br>2. Measure the syllable coverage of the phrase<br>3. Find that the ratio reaches the threshold<br>4. Mark the phrase SAID and store the recognition time<br>5. Return the status list<br>*Incoming Interface: MandatoryPhraseTracker.onSpeech*<br>*Incoming Interface: MandatoryPhraseTracker.snapshot*<br>*Outgoing Interface: Matcher.coverage* | Return ratio 0.824 (14 of 17 syllables)<br>*Interface: Matcher.coverage* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Mark the card | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the ✓ on the blue card<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark the card with the check mark and start the removal timer<br>2. Publish the new AlertUiState with the card marked ✓<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The removal timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the card<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Remove the card when the 3 s timer ends<br>2. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Card marked ✓ then removed 3 s later | — | — | — | TPBVSK phrase SAID, recognition time stored | — | — | One said event stored | — | — | — | — | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_003

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_003 — Mark the reminder card as said and remove it after 3 seconds   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=MandatoryPhraseTracker · P8=Matcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Blue card shown without a check mark; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say the TPBVSK phrase into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 1 s budget for the check mark starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the cooldown and the 15-minute window |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | no forbidden hit to raise, continue with the mandatory check (internal) | — | self |  | the alert path is skipped for an empty result |
| 2.1.4 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  | the check follows the alert path on every ASR result |
| 2.1.4.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | one call per phrase that was not recognized in the last 10 s |
| 2.1.4.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare the ratio 0.824 with the 80 % threshold on the ratio (internal) | — | self | alt [ratio at least 0.80 and no recognition in the last 10 s] | the tracker uses the ratio of CoverageResult, not its covered flag; every text at 0.80 or more refreshes the recognition time, so the partials of one utterance give one Said (A-F08-210) |
| 2.1.4.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | set the phrase to SAID, store the recognition time and return Said with hadCard = true (internal) | — | self |  | Output: MandatoryPhraseTracker = TPBVSK phrase SAID |
| 2.1.4.2.2 | — | — | — | — | — | end |  |
| 2.1.5 | GuardianEngine | GuardianEngine | handle the decisions: one Said (internal) | — | self | alt [a Said decision is returned] |  |
| 2.1.5.1 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.5.2 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status SAID |
| 2.1.5.3 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 2.1.5.4 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 2.1.5.5 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | mark the displayed card ✓ and start the 3 s removal timer (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, ✓ shown within 1 s of the result |
| 4 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One said event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s remove the card (internal) | — | self |  | thread=Main |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, Output: AlertOverlay = empty |

##### 3.1.4.2.3 Record Phrase as Said Without a Reminder Card

###### 3.1.4.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_004<br>
**Description:** No card is displayed. The seller says the TPBVSK phrase on their own and a partial result matches at least 80 % of its syllables. One said event is stored and nothing is shown. Trigger: Voice

| Step | GuardianPresenter | GuardianEngine | MandatoryPhraseTracker | Matcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No card shown | Armed and Listening | TPBVSK phrase PENDING, not recognized in the last 15 min | — | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>4. Find no forbidden hit and go on<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | — | Return an empty list, the text holds no forbidden phrase<br>*Interface: Matcher.findForbidden* | — | — | — | 1. Recognize the speech<br>2. Emit the partial text matching 14 of the 17 syllables of the TPBVSK phrase<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Measure the coverage of the phrase | Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Check the mandatory phrases on the same text<br>2. Handle the Said decision<br>3. Read the wall-clock time<br>4. Queue the mandatory event SAID for the phrase<br>5. Read the status of every phrase<br>6. Publish the status list with SAID<br>*Interface: MandatoryPhraseTracker.onSpeech*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the text and the time<br>2. Measure the syllable coverage of the phrase<br>3. Find that the ratio reaches the threshold<br>4. Mark the phrase SAID and store the recognition time<br>5. Return the status list<br>*Incoming Interface: MandatoryPhraseTracker.onSpeech*<br>*Incoming Interface: MandatoryPhraseTracker.snapshot*<br>*Outgoing Interface: Matcher.coverage* | Return ratio 0.824 (14 of 17 syllables)<br>*Interface: Matcher.coverage* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. The pane stays unchanged | Keep the pane state because no card is shown<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | AlertUiState unchanged, no card and no ✓ | — | TPBVSK phrase SAID, counted as recognized for the next 15 min | — | — | One said event stored | — | — | — | — | — |

###### 3.1.4.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_004

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_004 — Record the phrase as said without a reminder card   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=GuardianPresenter · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=Matcher · P6=ViolationLogger · P7=ViolationRepository · P8=GuardianEventDao · P9=AsrEngine · P10=AuthRepository · P11=TimeSource · P12=AppDispatchers
Input States: GuardianPresenter = No card shown; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase PENDING, not recognized in the last 15 min
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say the TPBVSK phrase into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 1 s budget for the check mark starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the cooldown and the 15-minute window |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | no forbidden hit to raise, continue with the mandatory check (internal) | — | self |  | the alert path is skipped for an empty result |
| 2.1.4 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  | the check follows the alert path on every ASR result |
| 2.1.4.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | one call per phrase that was not recognized in the last 10 s |
| 2.1.4.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare the ratio 0.824 with the 80 % threshold on the ratio (internal) | — | self | alt [ratio at least 0.80 and no recognition in the last 10 s] | every text at 0.80 or more refreshes the recognition time, so the partials of one utterance give one Said (A-F08-210) |
| 2.1.4.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | set the phrase to SAID, store the recognition time and return Said with hadCard = false (internal) | — | self |  | the recognition time feeds the next 15-minute check, Output: MandatoryPhraseTracker = TPBVSK phrase SAID |
| 2.1.4.2.2 | — | — | — | — | — | end |  |
| 2.1.5 | GuardianEngine | GuardianEngine | handle the decisions: one Said (internal) | — | self | alt [a Said decision is returned] |  |
| 2.1.5.1 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.5.2 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status SAID |
| 2.1.5.3 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 2.1.5.4 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 2.1.5.5 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the status SAID of a phrase with no displayed card: no card and no ✓ (internal) | — | self |  | thread=Main, AlertUiState is unchanged, Output: no reminder card and no ✓; GuardianPresenter = AlertUiState unchanged, no card and no ✓ |
| 4 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One said event stored |

##### 3.1.4.2.4 Skip Reminder When the Phrase Was Said Within the Last 15 Minutes

###### 3.1.4.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_005<br>
**Description:** The TPBVSK phrase was recognized 10 minutes ago. A reminder trigger arrives and the Guardian shows no card and stores no event. Trigger: System

| Step | DirectorClock | GuardianEngine | MandatoryPhraseTracker | TimeSource |
| --- | --- | --- | --- | --- |
| Input State | Repeat or product-change milestone reached | Armed and Listening | TPBVSK phrase SAID 10 min ago | — |
| 1. The director clock reports the milestone | 1. Detect the repeat or product-change milestone<br>2. Report the milestone<br>*Interface: GuardianEngine.onMilestone* | Queue the milestone<br>*Interface: GuardianEngine.onMilestone* | — | — |
| 2. Decide that no reminder is needed | — | 1. Take the milestone from the queue<br>2. Read the monotonic time<br>3. Ask what the milestone triggers<br>4. Raise nothing<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MandatoryPhraseTracker.onMilestone* | 1. Receive the milestone and the time<br>2. Check the 15-minute window and return no decision<br>*Interface: MandatoryPhraseTracker.onMilestone* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | No alert and no event | TPBVSK phrase SAID, unchanged | — |

###### 3.1.4.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_005

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_005 — Skip the reminder when the phrase was said within the last 15 minutes   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=DirectorClock · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=TimeSource
Input States: DirectorClock = Repeat or product-change milestone reached; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase SAID 10 min ago
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | DirectorClock | a reminder trigger of the TPBVSK phrase is reached | — | async |  | Trigger: System, owned by F09 |
| 2.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once |
| 3 | GuardianEngine | GuardianEngine | take the milestone from the queue and check that the mode is Listening (internal) | — | self |  | thread=matcher dispatcher, the queue is read on the engine thread |
| 3.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 15-minute window |
| 3.2 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | apply the 15-minute window |
| 3.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | find the last recognition 10 min ago, inside the 15-minute window, and return an empty list (internal) | — | self |  | the status stays SAID, Output: no decision; MandatoryPhraseTracker = TPBVSK phrase SAID, unchanged |
| 3.3 | GuardianEngine | GuardianEngine | handle the decisions: none, raise nothing and record nothing (internal) | — | self |  | Output: no reminder card, 0 mandatory events; GuardianEngine = No alert and no event |

##### 3.1.4.2.5 Record Missed Status When the Session Ends

###### 3.1.4.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_006<br>
**Description:** The blue card is displayed and the session ends. The Guardian stores one missed event for each phrase whose latest status is reminded when it receives the phase ENDED; LiveEngine then disarms the Guardian, which waits until the queued events are written. Trigger: System

| Step | GuardianPresenter | LiveEngine | GuardianEngine | MandatoryPhraseTracker | ViolationLogger | ViolationRepository | GuardianEventDao | LiveStateHolder | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Blue card shown | Session in LIVE | Armed and Listening | TPBVSK phrase REMINDED | — | — | — | Phase LIVE | — | — | — |
| 1. The session ends | — | 1. Read the final status of every phrase before the phase changes<br>2. Publish the session state with phase ENDED<br>*Interface: GuardianEngine.mandatoryStatus*<br>*Interface: LiveStateWriter.publish* | Return the status list<br>*Interface: GuardianEngine.mandatoryStatus* | — | — | — | — | 1. Keep the new state<br>2. Send the phase ENDED to the Guardian<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — | — | — |
| 2. Record the missed phrases | Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.mandatoryStatus* | — | 1. Receive the phase ENDED on the matcher dispatcher<br>2. Ask for the missed phrases<br>3. Read the wall-clock time<br>4. Queue the mandatory event MISSED for the phrase<br>5. Read the status of every phrase<br>6. Publish the status list with MISSED<br>7. Set the mode to Finished<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: MandatoryPhraseTracker.finish*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ViolationLogger.recordMandatory*<br>*Outgoing Interface: MandatoryPhraseTracker.snapshot*<br>*Outgoing Interface: GuardianEngine.mandatoryStatus* | 1. Receive the request<br>2. Select the REMINDED phrases and mark them MISSED<br>3. Return the status list<br>*Interface: MandatoryPhraseTracker.finish*<br>*Interface: MandatoryPhraseTracker.snapshot* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. The pane shows nothing new | Keep the pane state, no new element<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 4. LiveEngine disarms the Guardian | — | Request disarming after the engines stopped<br>*Interface: GuardianEngine.disarm* | 1. Switch to the matcher dispatcher<br>2. Check the phase and run the ENDED handling only when it has not run yet<br>3. Wait until the queued events are written<br>4. Release the index, the tracker state and the cooldown<br>*Incoming Interface: GuardianEngine.disarm*<br>*Outgoing Interface: AppDispatchers.matcher*<br>*Outgoing Interface: LiveStateReader.state*<br>*Outgoing Interface: ViolationLogger.flush* | — | — | — | — | Return the current phase<br>*Interface: LiveStateReader.state* | — | — | Provide the matcher dispatcher<br>*Interface: AppDispatchers.matcher* |
| 5. Store the mandatory event | — | — | — | — | 1. Close the queue<br>2. Take the queued event on the IO dispatcher<br>3. Request the IO dispatcher<br>4. Store the event<br>*Incoming Interface: ViolationLogger.flush*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | — | — | Finished, then Disarmed after the events are written | TPBVSK phrase MISSED | Queue closed and empty | One missed event stored | — | — | — | — | — |

###### 3.1.4.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_006

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_006 — Record the missed status when the session ends and disarm after the write   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=GuardianPresenter · P3=LiveEngine · P4=GuardianEngine · P5=MandatoryPhraseTracker · P6=ViolationLogger · P7=ViolationRepository · P8=GuardianEventDao · P9=LiveStateHolder · P10=AuthRepository · P11=TimeSource · P12=AppDispatchers
Input States: GuardianPresenter = Blue card shown; LiveEngine = Session in LIVE; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase REMINDED; LiveStateHolder = Phase LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | LiveEngine | the user ends the live session | — | async |  | Trigger: System, transition owned by F10, end order of A-SP-54 |
| 2.1 | LiveEngine | GuardianEngine | GuardianEngine.mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | sync |  | LiveEngine reads the final status of every phrase before it publishes ENDED, for the handover (A-SP-49) |
| 2.2 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | the only writer of the live state (A-SP-48), phase ENDED |
| 2.2.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=matcher dispatcher (collector registered in INIT), phase ENDED |
| 2.2.1.1 | GuardianEngine | GuardianEngine | compare the phase with the mode: ENDED and Listening (internal) | — | self | alt [phase is ENDED] |  |
| 2.2.1.1.1 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.finish() | — → List<MandatoryDecision> | sync |  | return Missed for each phrase whose latest status is REMINDED |
| 2.2.1.1.1.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | select the phrases whose latest status is REMINDED and set them to MISSED (internal) | — | self |  | a phrase with the latest status SAID gives no Missed, Output: MandatoryPhraseTracker = TPBVSK phrase MISSED |
| 2.2.1.1.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.2.1.1.3 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status MISSED |
| 2.2.1.1.4 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 2.2.1.1.5 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 2.2.1.1.6 | GuardianEngine | GuardianEngine | set the mode to Finished and stop evaluating texts (internal) | — | self |  | the writer keeps the queued event until disarm waits for it, Output: GuardianEngine = Finished |
| 2.2.1.1.7 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | reduce the status MISSED: no new Guardian element is shown, the pane state is unchanged (internal) | — | self |  | thread=Main, the screen is left by F10 |
| 4 | LiveEngine | GuardianEngine | GuardianEngine.disarm() | — → Unit | sync |  | suspend call, made after the engines stopped (A-SP-49, A-SP-54) |
| 4.1 | GuardianEngine | AppDispatchers | AppDispatchers.matcher() | — → CoroutineDispatcher | sync |  | withContext(matcher) so the state is touched from one thread only |
| 4.2 | GuardianEngine | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | guard read of the current phase, in case the phase collector has not yet handled ENDED (A-F08-201) |
| 4.3 | GuardianEngine | GuardianEngine | run the ENDED handling now when the mode is not Finished (internal) | — | self | alt [the ENDED handling has not run yet] | same steps as 2.2.1.1.1 to 2.2.1.1.6, shown there; skipped in this sequence because the collector ran first |
| 4.3.1 | — | — | — | — | — | end |  |
| 4.4 | GuardianEngine | ViolationLogger | ViolationLogger.flush() | — → Unit | sync |  | suspend call, closes the queue and returns after every queued event is written, at most 2 s (design budget), Output: ViolationLogger = Queue closed and empty |
| 4.4.1 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.4.1.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.4.1.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.4.1.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.4.1.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.4.1.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.4.1.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One missed event stored |

#### 3.1.4.3 Edge Scenario

##### 3.1.4.3.1 Remind When the Phrase Was Last Recognized Exactly 15 Minutes Ago

###### 3.1.4.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_007<br>
**Description:** The phrase was last recognized exactly 15 min 0 s before the repeat milestone. The window is half-open, so the blue card appears and one reminded event is stored. Trigger: System

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | DirectorClock | GuardianEngine | MandatoryPhraseTracker | AlertDispatcher | ViolationLogger | ViolationRepository | GuardianEventDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Collecting alerts and status, no card shown | Repeat milestone of the TPBVSK phrase reached | Armed and Listening | TPBVSK phrase SAID exactly 15 min 0 s ago | — | — | — | — | — | — | — |
| 1. The director clock reports the repeat milestone | — | — | — | — | 1. Detect the repeat milestone of the phrase<br>2. Report the repeat milestone with the phrase id<br>*Interface: GuardianEngine.onMilestone* | Queue the milestone<br>*Interface: GuardianEngine.onMilestone* | — | — | — | — | — | — | — | — |
| 2. Decide the reminder on the matcher dispatcher | — | — | — | 1. Receive the alert on the Main dispatcher<br>2. Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.alerts*<br>*Interface: GuardianEngine.mandatoryStatus* | — | 1. Take the milestone from the queue<br>2. Read the monotonic time<br>3. Ask what the milestone triggers<br>4. Handle the Remind decision<br>5. Build the reminder alert<br>6. Hand the reminder to the device feedback adapter<br>7. Emit the reminder on the stream<br>8. Read the wall-clock time<br>9. Queue the mandatory event REMINDED for the TPBVSK phrase<br>10. Read the status of every phrase<br>11. Publish the status list with REMINDED<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: AlertSink.dispatch*<br>*Interface: GuardianEngine.alerts*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the milestone and the time<br>2. Find the last recognition outside the half-open window<br>3. Mark the phrase REMINDED and return the decision<br>4. Return the status list<br>*Interface: MandatoryPhraseTracker.onMilestone*<br>*Interface: MandatoryPhraseTracker.snapshot* | 1. Receive the alert<br>2. Decide that a reminder card needs no device feedback<br>*Interface: AlertSink.dispatch* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the card on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Reduce the reminder to the pane state<br>2. Publish the new AlertUiState with the blue reminder card<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| → Output State | — | Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown | — | — | — | — | TPBVSK phrase REMINDED | — | — | One reminded event stored | — | — | — | — |

###### 3.1.4.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_007

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_007 — Remind when the phrase was last recognized exactly 15 minutes ago   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_001)
Participants: P1=System · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=DirectorClock · P7=GuardianEngine · P8=MandatoryPhraseTracker · P9=AlertDispatcher · P10=ViolationLogger · P11=ViolationRepository · P12=GuardianEventDao · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Collecting alerts and status, no card shown; DirectorClock = Repeat milestone of the TPBVSK phrase reached; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase SAID exactly 15 min 0 s ago
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | DirectorClock | the 15-minute repeat milestone of the TPBVSK phrase is reached | — | async |  | Trigger: System, owned by F09, 1 s budget starts |
| 2.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, GuardianMilestone REPEAT with phraseId |
| 3 | GuardianEngine | GuardianEngine | take the milestone from the queue and check that the mode is Listening (internal) | — | self |  | thread=matcher dispatcher, the queue is read on the engine thread |
| 3.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the 15-minute window |
| 3.2 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | select the phrase by phraseId and apply the 15-minute window |
| 3.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare 15 min 0 s since the last recognition with the 15-minute window: not under 15 min, so it is outside (internal) | — | self |  | the window is half-open, 0 to under 15 min is inside, 14 min 59 s gives no reminder |
| 3.2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | set the phrase to REMINDED and return Remind with the phrase (internal) | — | self |  | Output: MandatoryPhraseTracker = TPBVSK phrase REMINDED |
| 3.3 | GuardianEngine | GuardianEngine | handle the decisions: one Remind (internal) | — | self | alt [a Remind decision is returned] |  |
| 3.3.1 | GuardianEngine | GuardianEngine | build the reminder GuardianAlert: kind MANDATORY_REMINDER, severity 0, phrase verbatim from the dictionary (internal) | — | self |  | alertId from the session counter |
| 3.3.2 | GuardianEngine | AlertDispatcher | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  | domain port AlertSink |
| 3.3.2.1 | AlertDispatcher | AlertDispatcher | decide the device feedback: a reminder card needs none (internal) | — | self |  | Output: no vibration |
| 3.3.3 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thread=Main (collector registered in INIT), the pane update continues in the next top-level row |
| 3.3.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 3.3.5 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status REMINDED |
| 3.3.6 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 3.3.7 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 3.3.8 | — | — | — | — | — | end |  |
| 4 | GuardianPresenter | GuardianPresenter | reduce the reminder to AlertUiState with the blue card (internal) | — | self |  | thread=Main |
| 4.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, 1 s budget ends when the pane is drawn, Output: AlertOverlay = Blue card Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh shown |
| 5 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 5.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 5.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 5.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 5.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 5.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 5.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One reminded event stored |

##### 3.1.4.3.2 Mark Said When 14 of 17 Syllables Match

###### 3.1.4.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_008<br>
**Description:** The blue card is displayed and a partial result matches 14 of the 17 syllables (82.4 %), the smallest count that reaches 80 %. The card gets a check mark and one said event is stored. Trigger: Voice

| Step | LiveScreen | AlertOverlay | LiveViewModel | GuardianPresenter | GuardianEngine | MandatoryPhraseTracker | Matcher | ViolationLogger | ViolationRepository | GuardianEventDao | AsrEngine | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Blue card shown without a check mark | Armed and Listening | TPBVSK phrase REMINDED | — | — | — | — | — | — | — | — |
| 1. Speak and receive the partial result | — | — | — | — | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>4. Find no forbidden hit and go on<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | — | Return an empty list, the text holds no forbidden phrase<br>*Interface: Matcher.findForbidden* | — | — | — | 1. Recognize the speech<br>2. Emit the partial text matching 14 of the 17 syllables of the TPBVSK phrase<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| 2. Measure the coverage of the phrase | — | — | — | Receive the status on the Main dispatcher<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Check the mandatory phrases on the same text<br>2. Handle the Said decision<br>3. Read the wall-clock time<br>4. Queue the mandatory event SAID for the phrase<br>5. Read the status of every phrase<br>6. Publish the status list with SAID<br>*Interface: MandatoryPhraseTracker.onSpeech*<br>*Interface: TimeSource.nowMs*<br>*Interface: ViolationLogger.recordMandatory*<br>*Interface: MandatoryPhraseTracker.snapshot*<br>*Interface: GuardianEngine.mandatoryStatus* | 1. Receive the text and the time<br>2. Measure the syllable coverage of the phrase<br>3. Find that the ratio reaches the threshold<br>4. Mark the phrase SAID and store the recognition time<br>5. Return the status list<br>*Incoming Interface: MandatoryPhraseTracker.onSpeech*<br>*Incoming Interface: MandatoryPhraseTracker.snapshot*<br>*Outgoing Interface: Matcher.coverage* | Return ratio 0.824 (14 of 17 syllables)<br>*Interface: Matcher.coverage* | Receive the event in the queue<br>*Interface: ViolationLogger.recordMandatory* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — |
| 3. Mark the card | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Draw the ✓ on the blue card<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark the card with the check mark and start the removal timer<br>2. Publish the new AlertUiState with the card marked ✓<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| 4. Store the mandatory event | — | — | — | — | — | — | — | 1. Take the queued event on the IO dispatcher<br>2. Request the IO dispatcher<br>3. Store the event<br>*Interface: AppDispatchers.io*<br>*Interface: ViolationRepository.insertMandatory* | 1. Receive the event<br>2. Request the IO dispatcher<br>3. Request the owner id<br>4. Request the time<br>5. Insert the row<br>*Incoming Interface: ViolationRepository.insertMandatory*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: GuardianEventDao.insertMandatory* | Write the row<br>*Interface: GuardianEventDao.insertMandatory* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. The removal timer expires | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the alert state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: AlertOverlay.render* | Remove the card<br>*Interface: AlertOverlay.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new alert field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: GuardianPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Remove the card when the 3 s timer ends<br>2. Publish the new AlertUiState empty<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | Card marked ✓, then removed 3 s later | — | — | — | TPBVSK phrase SAID | — | — | One said event stored | — | — | — | — | — |

###### 3.1.4.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_008

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_008 — Mark the phrase said when 14 of 17 syllables match   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_002)
Participants: P1=User · P2=LiveScreen · P3=AlertOverlay · P4=LiveViewModel · P5=GuardianPresenter · P6=GuardianEngine · P7=MandatoryPhraseTracker · P8=Matcher · P9=ViolationLogger · P10=ViolationRepository · P11=GuardianEventDao · P12=AsrEngine · P13=AuthRepository · P14=TimeSource · P15=AppDispatchers
Input States: GuardianPresenter = Blue card shown without a check mark; GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say the TPBVSK phrase with 14 of its 17 syllables recognized | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 1 s budget for the check mark starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the cooldown and the 15-minute window |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | no forbidden hit to raise, continue with the mandatory check (internal) | — | self |  | the alert path is skipped for an empty result |
| 2.1.4 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  | the check follows the alert path on every ASR result |
| 2.1.4.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | one call per phrase that was not recognized in the last 10 s |
| 2.1.4.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare the ratio 0.824 with the 80 % threshold on the ratio: 14 of 17 is the smallest count that reaches it (internal) | — | self | alt [ratio at least 0.80 and no recognition in the last 10 s] | every text at 0.80 or more refreshes the recognition time, so the partials of one utterance give one Said (A-F08-210) |
| 2.1.4.2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | set the phrase to SAID, store the recognition time and return Said with hadCard = true (internal) | — | self |  | Output: MandatoryPhraseTracker = TPBVSK phrase SAID |
| 2.1.4.2.2 | — | — | — | — | — | end |  |
| 2.1.5 | GuardianEngine | GuardianEngine | handle the decisions: one Said (internal) | — | self | alt [a Said decision is returned] |  |
| 2.1.5.1 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall clock for the event time |
| 2.1.5.2 | GuardianEngine | ViolationLogger | ViolationLogger.recordMandatory(event) | MandatoryEvent → Unit | async |  | queue only and return at once, status SAID |
| 2.1.5.3 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.snapshot() | — → List<MandatoryStatus> | sync |  | read the status of every phrase |
| 2.1.5.4 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | thread=Main, new StateFlow value, the pane update continues in the next top-level row |
| 2.1.5.5 | — | — | — | — | — | end |  |
| 3 | GuardianPresenter | GuardianPresenter | mark the displayed card ✓ and start the 3 s removal timer (internal) | — | self |  | thread=Main |
| 3.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, ✓ shown within 1 s of the result |
| 4 | ViolationLogger | ViolationLogger | take the queued mandatory event on the writer coroutine (internal) | — | self |  | thread=Dispatchers.IO, off the alert path |
| 4.1 | ViolationLogger | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the writer coroutine |
| 4.2 | ViolationLogger | ViolationRepository | ViolationRepository.insertMandatory(event) | MandatoryEvent → Unit | sync |  | thread=Dispatchers.IO |
| 4.2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the Room work |
| 4.2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the row stamp |
| 4.2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated_at for the row stamp |
| 4.2.4 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | MandatoryEventEntity → Unit | sync |  | thread=Dispatchers.IO, dirty = true, the row holds keyword, time and level only (BR-004), Output: ViolationRepository = One said event stored |
| 5 | GuardianPresenter | GuardianPresenter | after 3 s remove the card (internal) | — | self |  | thread=Main, the timer is cancelled at PaneDetached |
| 5.1 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | thread=Main, card removed, Output: AlertOverlay = empty |

##### 3.1.4.3.3 Keep Reminder When Only 13 of 17 Syllables Match

###### 3.1.4.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_009<br>
**Description:** The blue card is displayed and a partial result matches only 13 of the 17 syllables (76.5 %). The ratio stays under 80 %, so there is no check mark and no said event. Trigger: Voice

| Step | GuardianEngine | MandatoryPhraseTracker | Matcher | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- |
| Input State | Armed and Listening | TPBVSK phrase REMINDED | — | — | — |
| 1. Speak and receive the partial result | 1. Receive the text on the matcher dispatcher<br>2. Read the monotonic time<br>3. Look up the text in the index<br>4. Find no forbidden hit and go on<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: Matcher.findForbidden* | — | Return an empty list, the text holds no forbidden phrase<br>*Interface: Matcher.findForbidden* | 1. Recognize the speech<br>2. Emit the partial text matching 13 of the 17 syllables of the TPBVSK phrase<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Measure the coverage of the phrase | 1. Check the mandatory phrases on the same text<br>2. Raise nothing<br>*Interface: MandatoryPhraseTracker.onSpeech* | 1. Receive the text and the time<br>2. Measure the syllable coverage of the phrase<br>3. Find that the ratio is under the threshold<br>*Incoming Interface: MandatoryPhraseTracker.onSpeech*<br>*Outgoing Interface: Matcher.coverage* | Return ratio 0.765 (13 of 17 syllables)<br>*Interface: Matcher.coverage* | — | — |
| → Output State | — | TPBVSK phrase REMINDED, unchanged | — | — | — |

###### 3.1.4.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_009

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_009 — Keep the reminder when only 13 of 17 syllables match   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_003)
Participants: P1=User · P2=GuardianEngine · P3=MandatoryPhraseTracker · P4=Matcher · P5=AsrEngine · P6=TimeSource
Input States: GuardianEngine = Armed and Listening; MandatoryPhraseTracker = TPBVSK phrase REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | User | AsrEngine | say part of the TPBVSK phrase with 13 of its 17 syllables recognized | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=matcher dispatcher (collector registered in INIT), 1 s budget for the check mark starts at the partial result |
| 2.1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the cooldown and the 15-minute window |
| 2.1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | thread=matcher, pure lookup in the prebuilt index, no I/O |
| 2.1.3 | GuardianEngine | GuardianEngine | no forbidden hit to raise, continue with the mandatory check (internal) | — | self |  | the alert path is skipped for an empty result |
| 2.1.4 | GuardianEngine | MandatoryPhraseTracker | MandatoryPhraseTracker.onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  | the check follows the alert path on every ASR result |
| 2.1.4.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | one call per phrase that was not recognized in the last 10 s |
| 2.1.4.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare the ratio 0.765 with the 80 % threshold on the ratio: under it, return an empty list (internal) | — | self |  | the status stays REMINDED, Output: no decision; MandatoryPhraseTracker = TPBVSK phrase REMINDED, unchanged |
| 2.1.5 | GuardianEngine | GuardianEngine | handle the decisions: none, publish nothing and record nothing (internal) | — | self |  | Output: no ✓, the card stays, 0 said events |

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Withhold Reminder While the Guardian Is Paused

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_010<br>
**Description:** The Guardian is paused in FALLBACK or PAUSED_INTERRUPTED. The repeat milestone arrives and is ignored: no card, no event, and the milestone is not replayed at the resume. Trigger: System

| Step | DirectorClock | GuardianEngine |
| --- | --- | --- |
| Input State | Repeat milestone of the TPBVSK phrase reached | Paused |
| 1. The director clock reports the repeat milestone | 1. Detect the repeat milestone of the phrase<br>2. Report the repeat milestone<br>*Interface: GuardianEngine.onMilestone* | Queue the milestone<br>*Interface: GuardianEngine.onMilestone* |
| 2. Discard the milestone | — | 1. Take the milestone from the queue and find the mode Paused<br>2. Discard the milestone<br>*Interface: Not needed* |
| → Output State | — | Paused, milestone discarded |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_MandatoryPhrase_UC_001_SQ_010

#### Sequence: LD_MandatoryPhrase_UC_001_SQ_010 — Withhold the reminder while the Guardian is paused   (Scenario: LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=DirectorClock · P3=GuardianEngine
Input States: DirectorClock = Repeat milestone of the TPBVSK phrase reached; GuardianEngine = Paused
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveGuardian_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, Guardian armed, collectors registered |
| 2 | System | DirectorClock | the 15-minute repeat milestone of the TPBVSK phrase is reached | — | async |  | Trigger: System, owned by F09 |
| 2.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once |
| 3 | GuardianEngine | GuardianEngine | take the milestone from the queue and check the mode (internal) | — | self | alt [the mode is Paused] | thread=matcher dispatcher |
| 3.1 | GuardianEngine | GuardianEngine | discard the milestone without tracker call, alert or event (internal) | — | self |  | the withheld milestone is not replayed at the resume, Output: no reminder card, 0 mandatory events; GuardianEngine = Paused, milestone discarded |
| 3.2 | — | — | — | — | — | end |  |


## 3.2 Software Modes

The modes of the Guardian follow the session phases of the SRS operating modes (SRS 2.3, owner F10); GuardianEngine reads the phase through `LiveStateReader.state` (A-SP-48) and never changes it (A-F08-119, A-F08-200). The state "Alerting" of the SRS output data is not an engine mode: it is the display state of the pane, that is a non-empty `AlertUiState` held by GuardianPresenter for 3 s or 5 s, while the engine stays in Listening and keeps evaluating every text (A-F08-120).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Disarmed | The Guardian holds no rules, no index, no collector and no cooldown memory | Application start, `GuardianEngine.disarm()` or a failed `arm` | `GuardianEngine.arm(sessionId)` is called by LiveEngine | The streams `alerts` and `mandatoryStatus` stay silent; `onMilestone` returns at once and the milestone is dropped; no event is written; a second `disarm` returns at once |
| Arming | `arm` is running: the stores are awaited, rules are loaded, the index is built once and the queues are started | `GuardianEngine.arm` is called, before the ASR starts (A-SP-54) | Success leads to Listening; a failed read returns `Result.failure(GuardianError)`, registers nothing and leads back to Disarmed; LiveEngine then cancels the start and the phase stays PRECHECK | `AppStartGate.await()` comes first; the collectors of ASR text and session phase are registered last, so no text is evaluated before the index is ready; the dictionary is read once and is not synced during LIVE |
| Listening | The Guardian evaluates every ASR text and processes every milestone | Arming succeeded, or the phase returns to LIVE from FALLBACK or PAUSED_INTERRUPTED | Phase FALLBACK or PAUSED_INTERRUPTED leads to Paused; phase ENDED leads to Finished; `disarm` leads to Disarmed | The phases PRECHECK (between `arm` and the phase LIVE, when the first texts already arrive) and LIVE both keep this mode; each partial and final result is looked up on the matcher dispatcher within the 300 ms budget (NFR-PERF-001); at most one alert per result; the phase PAUSED_MANUAL keeps this mode because the ASR keeps running (A-F08-119; F10 keeps restarting it, A-SP-72); milestones are decided by MandatoryPhraseTracker; `warningsOff` is true in LIVE and in PAUSED_MANUAL only after more than 2 s without a listening recognizer (PROP-03/U4, A-SP-72) |
| Paused | The Guardian ignores texts and milestones, keeps its memory | Phase FALLBACK or PAUSED_INTERRUPTED | Phase LIVE leads to Listening; phase ENDED leads to Finished; `disarm` leads to Disarmed | A text still in flight and every milestone are dropped without lookup; 0 alert, 0 reminder, 0 event; index, cooldown times and said times are kept; `warningsOff` is true and S10 shows "Cảnh báo từ cấm đang tắt" (PROP-03/U4); a card or banner already on screen runs out its own timer; a dropped milestone is not replayed at the resume (A-F08-119) |
| Finished | The session has ended and the last events are queued | Phase ENDED (taken by the phase collector; `disarm` runs the same handling once when the collector has not yet run) | `disarm` leads to Disarmed | MandatoryPhraseTracker returns Missed for each phrase whose latest status is Reminded and the events are queued; texts are no longer evaluated; `disarm` then waits in `ViolationLogger.flush` until the queued events are written (A-F08-130, A-F08-201) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The state of the engine and of the tracker is confined to the single matcher thread, so it needs no lock (A-F08-125); `disarm` is a `suspend` function that switches to that thread with `withContext(matcher)` before it touches any state (A-F08-201). The use cases and repositories that are called from the Main thread are main-safe suspend functions.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | GuardianPresenter, AlertOverlay | Main dispatcher (`AppDispatchers.main`) | UI | Each alert emission, each status emission, each display timer | `AlertUiState` (pane state), display timers of border, banner and card | StateFlow with GuardianPresenter as single writer; timers are coroutine delays on the Main dispatcher; `GuardianEngine.alerts` is a SharedFlow with an extra buffer, so the engine never waits for the Main thread |
| Matcher | GuardianEngine, MandatoryPhraseTracker, AlertDispatcher | Single-thread dispatcher (`AppDispatchers.matcher`) | High (hot path, NFR-PERF-001) | Each ASR partial and final result, each milestone taken from the queue (consumer started by `arm`, stopped by `disarm`), each session phase change, the `disarm` call | Forbidden index (immutable after arm), alert time of each entry, tracker state, mode, milestone queue | Thread confinement: every read and write of the state happens on this single thread; milestones cross threads through a `Channel` (`trySend` from the thread of DirectorClock); `AlertSink.dispatch` runs on this thread and does no disk or network access (A-F08-125, A-F08-137) |
| Default | GuardianEngine | Dispatchers.Default (`AppDispatchers.default`) | Normal | Once per arm: `Matcher.buildIndex` | Effective rules (read-only input), the built index | The index is built inside `withContext(default)` and handed to the matcher thread as an immutable value; nothing is shared while it is built |
| IO | ViolationLogger, ViolationRepository, GuardianEventDao, GuardianTechLog | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | Each queued event; each failed write; the purge of old rows | Event queue (`Channel`), Room tables `violation_events` and `mandatory_events`, files of the technical log | `Channel` with the matcher thread as producer and one writer coroutine as consumer, so rows are written in the order of the events; the writer coroutine lives on a scope owned by ViolationLogger (started by `start` at arm, ended by `flush`), so it outlives the engine collectors; `flush` closes the queue and waits at most 2 s (design budget, not measured), after that the writer keeps draining on its own scope; Room transactions; the log files are appended only by the writer coroutine; files older than 30 days are deleted at each arm and at the start of a write (A-F08-126, A-F08-206, A-F08-207) |

## 3.4 Resource Usage

The SRS gives one performance requirement for this function: LD_NFR_PERFORMANCE_001, a first alert frame within 300 ms (p95) after the partial result, measured with an index of at least 300 terms on the 5 reference devices; it gives no RAM or CPU budget (SRS 4.5). The numbers below are estimates, recorded as A-F08-141 and not yet measured. The estimated split of the 300 ms is: hand-over to the matcher thread up to 10 ms, lookup up to 30 ms, device feedback call up to 20 ms, pane update and first frame up to 100 ms, leaving a margin of about 140 ms.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | GuardianPresenter, AlertOverlay | 1 | 1 | 6 | LD_NFR_PERFORMANCE_001: pane update and first frame within the 300 ms (p95) budget; CPU steady ≤ 15 % (ASSUMPTION A-F08-141) | ASSUMPTION A-F08-141: one alert state and three timers; the border flashes at most 3 times per second, so the redraw is light |
| 2 | Matcher | GuardianEngine, MandatoryPhraseTracker, AlertDispatcher | 4 | 3 | 12 | LD_NFR_PERFORMANCE_001: from the partial result to the first alert frame ≤ 300 ms (p95) with an index of at least 300 terms; CPU steady ≤ 15 % (ASSUMPTION A-F08-141) | ASSUMPTION A-F08-141: index of 300 to 500 terms held by reference about 3 MB, alert times and tracker state under 1 MB; one lookup per ASR result, about 5 results per second while the seller speaks; reference device is a 2019 mid-range phone with 3 GB RAM |
| 3 | Default | GuardianEngine | 2 | 0 | 25 | No SRS limit; the build runs before LIVE (ASSUMPTION A-F08-141) | Runs once per arm for under 1 s; idle otherwise; the 2 MB are released after the index is built |
| 4 | IO | ViolationLogger, ViolationRepository, GuardianEventDao, GuardianTechLog | 1 | 0 | 5 | SRS 5.4.3: the stored event holds keyword, time and level only (BR-004); CPU steady ≤ 15 % (ASSUMPTION A-F08-141) | ASSUMPTION A-F08-141: at most one write per alert or per mandatory event, about one event per 10 s at the busiest; queue of tiny objects; the 30-day log purge at each arm deletes a few small files, and `disarm` waits at most 2 s (design budget, not measured) for the queue to empty (A-F08-206, A-F08-207) |
| 5 | Total | All components of the function | 8 | 4 | 25 | CPU steady ≤ 15 % (ASSUMPTION A-F08-141) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together; the Default peak occurs only at arm time |
