Software Architectural Design

PostLiveReport

**Project Code: LD**

| Version | 1.0.5 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces, data types and SWE.1 interface traceability<br>Section 3: Add scenario realization of 3 usecases (25 scenarios), initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1.4: shared_ports.md v1.1<br>Section 2: align with the shared decisions A-SP-27, A-SP-34, A-SP-35, A-SP-36 and A-SP-40 (the report reads the milestone results from `MilestoneResultRepository` of F09 and no longer defines its own port for them; the Execution Rate leaves in the returned `ReportSummary` and is stored by LiveEngine; new methods `ReportRepository.purgeViolationSnapshots` and `ReportDao.clearViolationFigures`; `session_reports` is local-only)<br>Section 3: component names of the milestone results in the matrices and sequences of 5 scenarios | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 17-Dec-2026 | 1.0.2 | Section 1: the source of `blockProgress` is stated as `TeleprompterEngine.sentences()` and `CheckpointStore.latest(sessionId).sentenceIndex` (A-SP-44)<br>Section 2: wording of `BlockProgress`<br>Section 3: note of the block progress in the creation of the report | Alignment with decision A-SP-44 | AI agent (SWE.2) | Owner | - |
| 4 | 21-Dec-2026 | 1.0.3 | PROP-02 and review fixes<br>Section 1: the end order and the data the report reads (A-SP-49, A-SP-54), the write order of the report, the Execution Rate after `ensureReport`, `shared_ports.md` v1.2<br>Section 2: remove `DictionaryStore`; add `CheckpointStore.saveExecutionRate` and `AppStartGate.await`; `ReportViewBuilder.build` takes the wall time and `ReportCalculator.deliveryFigures` takes the mandatory status; `TermStat` keeps the stored replacement; `mandatoryStatus` in the handover and in the row; failure `WRITE_FAILED`; UI strings<br>Section 3: update of the matrices and sequences of the 25 scenarios and of the initialization (REPORTED before the READY row, no dictionary read, 12-month rule and purge, route without session id, error path of the read-only report, explicit retry), modes and concurrency | PROP-02 and SAD reviews of 17-Dec-2026 | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Section 1: the milestone results are written before `createFor`, because `DirectorClock.stop` waits for them<br>Section 3: the history view is opened by the item "Lịch sử" of S03 | Cross-SAD reconciliation (A-SP-10, A-SP-68) | AI agent (SWE.2) | Owner | - |
| 6 | 24-Dec-2026 | 1.0.5 | 24-Dec-2026 PROP-03<br>M4: a dictionary row that a personal keyword raised is reported as a dictionary entry: it keeps its stored suggestion and also shows the label "từ do bạn thêm" | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 ReportSummary – Generate Post-Live Report](#312-reportsummary--generate-post-live-report)
    - [3.1.3 ReportSummary – Show Execution Rate and Delivery Coverage](#313-reportsummary--show-execution-rate-and-delivery-coverage)
    - [3.1.4 ReportHistory – Review Session History and Violation Trend](#314-reporthistory--review-session-history-and-violation-trend)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F11 PostLiveReport of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of PostLiveReport: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 3 usecases and 25 scenarios of its SRS. The function turns an ended live session into a report on screen S11 (duration against the target, violations by level, top 3 terms with replacement suggestions, Execution Rate, presented blocks and mandatory-sentence coverage, with the disclaimer), moves the session from ENDED to REPORTED, and lets the user review the history of sessions and the trend of violations per hour.

Design rules that govern the implementation:
- The report is built only from records stored on the device: the violation events, the mandatory-sentence events, the milestone results, the timeline and the handover of the ended session. No audio and no transcript is read or stored (BR-004), and the function sends nothing to a server (A-F11-108).
- The disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." is shown with every report display, also with 0 violations and also when a past report is reopened; the report never states that a session complies with a platform policy or a law (BR-005, A-F11-117).
- A personal keyword of the user counts in the figures, is shown with the label "từ do bạn thêm", has no replacement suggestion and is never called a legal violation (A-F11-110). A dictionary row that a personal keyword raised (source PERSONAL, the entry id of the dictionary) keeps the suggestion stored with its events and also shows the label (PROP-03/M4).
- `ReportRepository.createFor` and `ensureReport` are idempotent: the phase REPORTED is written first and the READY row after it, both inside `withContext(NonCancellable)`, so a READY row always belongs to a REPORTED session; a failed write or a process death between the two leaves the PENDING row, and the next call completes the report from the same records. `updatePhase` is called only when the session record read holds ENDED, so a process death after the phase write is completed without a second phase change (A-F11-119, A-F11-204).
- The layers are kept: `core` owns the calculation and the storage, and `ReportRepository` reads only the handover and repositories of `core`: the violations, the milestone results of `MilestoneResultRepository` (F09, SP-24, A-SP-35, A-F11-131), the session record and the timeline (needed for the Execution Rate, A-F11-203). It calls no `live-engine` and no `dict-store` port: the suggested replacement of a term is the one stored with the violation event (A-SP-24, A-SP-49, A-F11-201). `ReportRepository` calls the pure `ReportCalculator` of the same module, a Data to Domain call that is accepted (A-F11-213).
- The end order of F10 (A-SP-54) makes the records complete: F10 awaits `suspend GuardianEngine.disarm()`, which waits for the queued violation events, before it calls `createFor`. A milestone tap in the last instant before the end is covered as well: the `suspend DirectorClock.stop` of F09 returns after the pending result writes (at most 500 ms), and only a write that is still pending after that bound counts as unanswered (A-F11-214).
- A figure whose denominator is 0 is shown as "không áp dụng" and is never divided; a failed read shows one error and a retry button and never a partial report (A-F11-112, A-F11-118).
- The report path never runs on Main for I/O and is outside the 300 ms hot path of the live session (A-F11-120); the performance budgets are 2,000 ms p95 for a report and 1,000 ms p95 for the history (A-F11-124).

## 1.2 Scope
The SAD covers FR-RPT-001 (post-live report), FR-RPT-003 (history and trend of violations), BR-005 (disclaimer in the report), LD_NFR_PERFORMANCE_211 (report within 2,000 ms p95) and LD_NFR_PERFORMANCE_212 (history within 1,000 ms p95), realized by the usecases LD_ReportSummary_UC_001 (generate the report, 10 scenarios), LD_ReportSummary_UC_002 (Execution Rate and delivery coverage, 8 scenarios) and LD_ReportHistory_UC_001 (history and trend, 7 scenarios). The target modules are `ui` and `core`; the screen is S11 (route `report`). The extension PROP-01/C2 (events of personal keywords in the report, released in P2) is included as LD_ReportSummary_UC_001_SC_ALTERNATE_004 and _ALTERNATE_005.

Components in scope (MAIN): ReportScreen, ReportViewModel, ReportViewBuilder, TrendBuilder, ReportRepository, ReportCalculator and ReportDao. The function owns the shared port SP-16 (`ReportRepository.createFor`, `observe`, `history`) and adds the methods `ensureReport` and `purgeViolationSnapshots` and the field `blockProgress` of the handover (A-F11-104, A-F11-109, A-F11-133).

Boundary with other functions and systems:
- LiveSessionLifecycle (F10) ends the session and calls `ReportRepository.createFor` with the handover, then opens S11; it fills `blockProgress` from `TeleprompterEngine.sentences()` (the sentences of each block) and `CheckpointStore.latest(sessionId).sentenceIndex` (the farthest sentence read) (A-SP-30, A-SP-44, A-F11-136, A-F11-137), and after `createFor` returns it stores the Execution Rate of the returned `ReportSummary` in `live_sessions.execution_rate` through `CheckpointStore.saveExecutionRate` (A-SP-27, A-F11-132); `ReportViewModel` writes the same value again after each successful `ensureReport`, so a report completed by the retry or from the history also gets it (A-F11-205). The handover also carries `mandatoryStatus`, the status of each mandatory phrase read before ENDED (A-SP-49). The route `report` takes an optional `sessionId`: F10 navigates with the id of the ended session, and without an id S11 opens the history (A-SP-34, A-F11-134).
- LiveGuardian (F08) owns the violation events and the mandatory-sentence events that the report reads (SP-08, SP-25, A-SP-36, A-F11-135), and the `replacement` that it stores with each event is the suggestion that the report shows (A-SP-49); LiveDirectorClock (F09) owns `MilestoneResultRepository` and the local table `milestone_results`, from which the report reads the results of the milestones (SP-24, A-SP-35).
- SessionSetup (F02) owns the session record and the phase; this function writes REPORTED through `SessionRepository.updatePhase` (SP-03); `live_sessions.execution_rate` belongs to F10 (A-SP-27), and this function writes it only through the F10 port `CheckpointStore.saveExecutionRate` (A-F11-205). TimelinePlanner (F06) provides the milestones through `TimelineRepository.items` (SP-11).
- AccountPrivacy (F01) provides the owner id (SP-14); the coordinator component `AppStartGate` tells when the stores are loaded (SP-29, A-SP-51); the `LocalDataManager` of F01 exports, backs up and deletes the table `session_reports`, which `SyncEngine` never synchronizes, and calls `ReportRepository.purgeViolationSnapshots` in the 12-month purge (A-SP-40, A-F11-133). The report makes no call to DictionarySync (F12): the suggestion comes from the stored events (A-SP-49).
- AI suggestions for improvement (FR-RPT-002, P2) and the telemetry of BG-1 and BG-2 are outside this function.
- Platform APIs used: none directly; the function uses Room, Kotlin coroutines and Flow, and the Compose and ViewModel libraries of the project. No Edge Function, no Supabase call, no Google Play call and no AI provider is used.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Post-live report | The summary of one ended session shown on S11: duration, violations by level, top 3 terms, Execution Rate, presented blocks, mandatory-sentence coverage and the disclaimer |
| 2 | ENDED / REPORTED | Session phases of SRS 5.2: ENDED after the live session stops; REPORTED after the report is stored; this function writes REPORTED |
| 3 | Handover | The `EndedHandover` (session id, actual seconds, violation count, end time, mandatory status, block progress) that LiveEngine gives to `ReportRepository.createFor` |
| 4 | PENDING / READY | States of a row of `session_reports`: PENDING holds only the handover facts; READY holds the calculated figures |
| 5 | `session_reports` | The local table of this function that keeps one snapshot of the figures of each ended session; derived data that is local-only: `SyncEngine` never uploads it, `LocalDataManager` exports, backs up and deletes it, and its violation figures are cleared after 12 months (A-F11-108, A-F11-133) |
| 6 | Execution Rate | Share of the non-repeating milestones due within the session that were marked "Xong" within 120 seconds of their time (inclusive); null when there is no such milestone |
| 7 | Milestone result | The outcome of a milestone, DONE or SKIPPED, with the second of the tap, kept by `MilestoneResultRepository` (F09) and read with `resultsFor` |
| 8 | Block presented | A script block with at least one sentence of which the farthest sentence reached covers 80% or more (5 x presented >= 4 x sentences) |
| 9 | Mandatory coverage | Required phrases are the phrases of the handover status and of the mandatory events; a phrase is covered when it is SAID (a said event or the status SAID); a phrase not SAID counts as MISSED (A-SP-49, A-F11-202); null when there is no required phrase |
| 10 | Top 3 terms | The three most frequent violating entries, ranked by count, then severity, then the earliest event time `atMs` (A-F11-110, A-F11-201) |
| 11 | Personal keyword | A keyword added by the user; its events carry `source == PERSONAL` and are shown with the label "từ do bạn thêm"; they carry no suggestion unless the keyword raised a dictionary row, whose stored suggestion is shown (PROP-03/M4) |
| 12 | Violations per hour | Total violations divided by (actual seconds / 3600), with one decimal; the unit of the trend, with a 12-month limit |
| 13 | Trend | The violations per hour of the listed sessions from oldest to newest; the change indicator needs at least 2 values |
| 14 | `ensureReport` | The idempotent entry of S11 that returns the stored report or finishes a pending one (A-F11-104) |
| 15 | UiState / UiEvent / UiEffect | State exposed by the ViewModel as StateFlow / user action sent by `onEvent` / one-shot effect; S11 has no UiEffect (A-F11-101) |
| 16 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 17 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 18 | p95 | The 95th percentile of the measured durations on the 5 reference devices |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-RPT-001, FR-RPT-003, BR-005, BR-004, SRS 5.2, 7.1, 7.2) |
| 2 | LD_SWE1_PostLiveReport_SRS.md | 0.2 | SWE.1 requirements of this function: 3 usecases, 25 scenarios |
| 3 | PostLiveReport_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as "SRS Q1..Q22" or "QA SWE.1 A-F11-0nn" |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md and registry_additions/PostLiveReport.md | - | Registry of component IDs, layers, packages and modules, and the 6 IDs added by this function |
| 6 | PostLiveReport_QA_Log.md | - | SWE.2 assumptions (A-F11-nnn) and open questions of this SAD |
| 7 | LD_SWE2_SAD_LiveSessionLifecycle.md | 1.0.3 | SAD of F10: ends the session and calls `ReportRepository.createFor` |
| 8 | LD_SWE2_SAD_LiveGuardian.md | 1.0.3 | SAD of F08: violation events and mandatory-sentence events (SP-08) |
| 9 | LD_SWE2_SAD_LiveDirectorClock.md | 1.0.3 | SAD of F09: milestone results and `MilestoneResultRepository` |
| 10 | LD_SWE2_SAD_LiveTeleprompter.md | 1.0.3 | SAD of F07: sentences of the script used for the block progress |
| 11 | Android Developers: Room persistence library and Kotlin coroutines | - | DAO, Flow, transactions, dispatchers, main-safe suspend functions |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types and UI messages (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F11-nnn` in `docs/SWE.2/QA/PostLiveReport_QA_Log.md`, and the shared ports and the owner additions of other functions carry the `A-SP-nn` of the shared ports log (no interface carries `T.B.D` after the alignment of 16-Dec-2026).

Section 3 gives the dynamic architecture: the initialization and, for each of the 25 scenarios of the 3 usecases, a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4). Section 3.1 is ordered as the SRS: ReportSummary generate the report (3.1.2), ReportSummary Execution Rate and delivery coverage (3.1.3) and ReportHistory (3.1.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-PostLiveReport-01 — Post-live report and history on screen S11

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-REPORT | ReportScreen | UI | Compose Screen | Hiển thị S11: báo cáo của một phiên, tuyên bố miễn trừ, lịch sử và xu hướng, thông báo lỗi và nút thử lại | CMP-UI-REPORTVM |
| CMP-UI-REPORTVM | ReportViewModel | Presentation | Hilt ViewModel | Giữ UiState của S11, gọi tạo/đọc báo cáo và lịch sử, ghép ReportView/HistoryView, đổi lỗi thành trạng thái lỗi kèm nút thử lại | CMP-UI-RPT-VIEW, CMP-UI-RPT-TREND, CMP-CORE-RPT, CMP-CORE-AUTH, CMP-CORE-TIME, CMP-CORE-DISP, CMP-LIVE-CKPT, CMP-CORE-ASG |
| CMP-UI-RPT-VIEW | ReportViewBuilder | Domain | Kotlin use case (pure, no Android dependency) | Dựng ReportView từ ReportSummary: hiện gợi ý thay thế đã lưu cùng sự kiện, nhãn từ do bạn thêm, định dạng mm:ss, chênh lệch có dấu, phần trăm làm tròn; ẩn số liệu vi phạm của phiên quá 12 tháng | — |
| CMP-UI-RPT-TREND | TrendBuilder | Domain | Kotlin use case (pure, no Android dependency) | Dựng danh sách lịch sử (mới nhất trước) và xu hướng số lần vi phạm mỗi giờ (cũ đến mới), loại phiên quá 12 tháng hoặc 0 giây | — |
| CMP-CORE-RPT-CALC | ReportCalculator | Domain | Kotlin use case (pure, no Android dependency) | Tính số liệu báo cáo: số vi phạm theo mức, top 3 từ, Execution Rate, block được trình bày, độ phủ câu bắt buộc; không chia cho 0 | — |
| CMP-CORE-RPT | ReportRepository | Data | Repository (Room) | Tạo báo cáo từ bản ghi cục bộ, lưu snapshot, chuyển ENDED sang REPORTED; cấp báo cáo và lịch sử dưới dạng Flow; xóa số liệu vi phạm của bản chụp quá 12 tháng khi LocalDataManager yêu cầu | CMP-CORE-RPT-DAO, CMP-CORE-RPT-CALC, CMP-CORE-CLK-RES, CMP-CORE-SESS, CMP-CORE-VIOL, CMP-CORE-TML, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-CORE-RPT-DAO | ReportDao | Data | Room DAO | Truy cập Room cho bảng session_reports: ghi/đọc một báo cáo, quan sát một báo cáo và danh sách báo cáo của chủ; xóa số liệu vi phạm của các hàng cũ hơn một mốc thời gian | — |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Kotlin component | Gọi ReportRepository.createFor một lần khi phiên ENDED rồi mở S11 (F10, SP-16) | CMP-CORE-RPT |
| CMP-CORE-LOCALDATA | LocalDataManager | Data | Backup, restore, export, wipe | Sao lưu, xuất và xóa các bảng chỉ ở máy (kể cả session_reports); gọi purgeViolationSnapshots trong lần dọn 12 tháng (F01, A-SP-40) | CMP-CORE-RPT |
| CMP-CORE-CLK-RES | MilestoneResultRepository | Data | Repository (Room) | Lưu kết quả mốc "Xong"/"Bỏ qua" của một phiên và cấp lại cho báo cáo qua resultsFor; chỉ đọc đối với F11 (F09, SP-24) | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository / adapter | Cung cấp bản ghi phiên (chủ, số phút kế hoạch, pha) và nhận đổi ENDED sang REPORTED (F02) | — |
| CMP-CORE-VIOL | ViolationRepository | Data | Repository / adapter | Cung cấp sự kiện vi phạm và sự kiện câu bắt buộc đã lưu; chỉ có từ khóa, thời điểm, mức (F08) | — |
| CMP-CORE-TML | TimelineRepository | Data | Repository / adapter | Cung cấp các mốc của timeline phiên: giờ mốc, chu kỳ lặp (F06) | — |
| CMP-LIVE-CKPT | CheckpointStore | Data | Repository (Room) | Ghi Execution Rate vào dòng chạy của phiên qua saveExecutionRate (F10, A-SP-27) | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton | Báo khi dữ liệu khởi động đã nạp, trước khi đọc mã chủ (A-SP-51) | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository / adapter | Cung cấp mã chủ của bản ghi cục bộ (mã người dùng hoặc guest) (F01) | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cung cấp giờ thực cho thời điểm lưu và quy tắc 12 tháng | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin interface | Cung cấp các dispatcher main, io, default | — |

#### Component Relationships: CM-PostLiveReport-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | ReportScreen | ReportViewModel | ReportViewModel.onEvent | sync | UI → Presentation |
| R-02 | ReportViewModel | ReportScreen | ReportViewModel.uiState | event | Presentation → UI |
| R-03 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build | sync | Presentation → Domain |
| R-04 | ReportViewModel | TrendBuilder | TrendBuilder.build | sync | Presentation → Domain |
| R-05 | LiveEngine | ReportRepository | ReportRepository.createFor | sync | Domain → Data |
| R-06 | ReportRepository | ReportViewModel | ReportRepository.observe | event | Data → Presentation |
| R-07 | ReportRepository | ReportViewModel | ReportRepository.history | event | Data → Presentation |
| R-08 | ReportViewModel | ReportRepository | ReportRepository.ensureReport | sync | Presentation → Data |
| R-09 | ReportRepository | ReportDao | ReportDao.upsert | sync | Data → Data |
| R-10 | ReportRepository | ReportDao | ReportDao.find | sync | Data → Data |
| R-11 | ReportDao | ReportRepository | ReportDao.observe | event | Data → Data |
| R-12 | ReportDao | ReportRepository | ReportDao.observeAll | event | Data → Data |
| R-13 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures | sync | Data → Domain |
| R-14 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures | sync | Data → Domain |
| R-15 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures | sync | Data → Domain |
| R-16 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor | sync | Data → Data (core → core, SP-24) |
| R-17 | ReportRepository | SessionRepository | SessionRepository.get | sync | Data → Data |
| R-18 | ReportRepository | SessionRepository | SessionRepository.updatePhase | sync | Data → Data |
| R-19 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor | sync | Data → Data |
| R-20 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor | sync | Data → Data |
| R-21 | ReportRepository | TimelineRepository | TimelineRepository.items | sync | Data → Data |
| R-22 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate | sync | Presentation → Data; sau mỗi lần ensureReport thành công (A-F11-205) |
| R-23 | AuthRepository | ReportViewModel | AuthRepository.ownerId | event | Data → Presentation |
| R-24 | ReportRepository | TimeSource | TimeSource.nowMs | sync | Data → Core |
| R-25 | ReportViewModel | TimeSource | TimeSource.nowMs | sync | Presentation → Core |
| R-26 | ReportViewModel | AppDispatchers | AppDispatchers.main | sync | Presentation → Core |
| R-27 | ReportRepository | AppDispatchers | AppDispatchers.io | sync | Data → Core |
| R-28 | ReportRepository | AppDispatchers | AppDispatchers.default | sync | Data → Core |
| R-29 | ReportViewModel | AppDispatchers | AppDispatchers.default | sync | Presentation → Core |
| R-30 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots | sync | Data → Data; lần dọn 12 tháng của F01 (A-SP-40) |
| R-31 | ReportRepository | ReportDao | ReportDao.clearViolationFigures | sync | Data → Data; xóa số liệu vi phạm của các hàng cũ |
| R-32 | ReportViewModel | AppStartGate | AppStartGate.await | sync | Presentation → Core; trước khi đọc mã chủ (A-SP-51) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 ReportScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-REPORT |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.report |

**Description:** The Report screen S11 (route `report`). It renders either the report of one session or the history view with the violation trend, from the UiState. The history view is a mode of S11, so both modes share one screen and one ViewModel.

**Responsibilities:**
- Renders report, history, trend and error from UiState
- Shows the disclaimer in every report display
- Sends every user action to the ViewModel as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.2 ReportViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-REPORTVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.report |

**Description:** Holds the UiState of S11. It asks ReportRepository to create or read the report of a session, builds the display model with ReportViewBuilder, collects the history and builds the list and the trend with TrendBuilder. It waits for `AppStartGate` before it reads the owner id, keeps the history collector open while S11 is shown, ignores a repeated ScreenShown of the same session and, after each successful `ensureReport`, writes the Execution Rate through `CheckpointStore.saveExecutionRate` (A-F11-205, A-F11-207, A-F11-209). A failed read or write, and a failure of a core Flow (caught on every collector, A-F11-210), becomes an error state with a retry action; no partial report is ever published.

**Responsibilities:**
- Builds the report and history state for S11
- Calls report creation, reading and history
- Stores the Execution Rate after a successful ensureReport
- Maps a failed read to the error and retry state

**Required Permissions:** N/A

---

#### 2.2.1.3 ReportViewBuilder

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-RPT-VIEW |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.report.domain |

**Description:** Builds the display model of one report from the stored figures. It shows the replacement stored with the events (no dictionary read, A-SP-49), labels the personal keywords, formats the durations as mm:ss with a signed difference, rounds the percentages half up and marks the not-applicable figures. For a session that ended more than 12 months before the given wall time it marks the violation data as unavailable instead of 0, with the same rule as TrendBuilder (A-F11-206). It is a pure use case of the `ui` module.

**Responsibilities:**
- Shows the stored replacement of each listed term
- Formats durations, difference and percentages
- Marks not-applicable figures, personal keywords and violation data older than 12 months

**Required Permissions:** N/A

---

#### 2.2.1.4 TrendBuilder

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-RPT-TREND |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.report.domain |

**Description:** Builds the history list from the stored figures of the sessions, newest first, and the violation trend in violations per hour from the oldest to the newest session. It leaves out of the trend a session older than 12 months or with 0 seconds and marks its figures as unavailable or not applicable.

**Responsibilities:**
- Orders the list newest first with one entry per session
- Computes violations per hour with one decimal
- Leaves old and zero-length sessions out of the trend

**Required Permissions:** N/A

---

#### 2.2.1.5 ReportCalculator

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-RPT-CALC |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.core.report |

**Description:** Pure functions over the stored records of one session: the violation counts by severity and the ranking of the top 3 terms, the Execution Rate from the milestone results, and the blocks presented and the mandatory phrase coverage. A zero denominator gives a not-applicable value, never 0 percent. The coverage takes the phrases of the handover status and of the mandatory events as required, and a phrase that is not SAID counts as MISSED (A-SP-49, A-F11-202). `ReportRepository` of the same module calls it (A-F11-213).

**Responsibilities:**
- Counts violations by severity and ranks the top 3 terms
- Computes the Execution Rate from the milestone results
- Computes blocks presented and mandatory coverage

**Required Permissions:** N/A

---

#### 2.2.1.6 ReportRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-RPT |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.report |

**Description:** Owner of the shared port SP-16. It first stores the handover of the ended session as a PENDING row, reads the stored records of the session, lets ReportCalculator compute the figures, moves the session ENDED to REPORTED (only when the record still holds ENDED) and then stores the READY row, both writes inside `withContext(NonCancellable)` (A-F11-204). It reads only the handover and repositories of `core` (A-SP-49, A-F11-203). It reads the milestone results from `MilestoneResultRepository` of F09 (also in `core`, A-SP-35) and returns the report with its Execution Rate, which LiveEngine stores (A-SP-27). It is idempotent, so the end flow, the opening of S11 and a retry can all call it. On the request of `LocalDataManager` it clears the violation figures of the snapshots older than 12 months and keeps the date, the duration and the other figures (A-SP-40, A-F11-133).

**Responsibilities:**
- Creates the report and moves ENDED to REPORTED
- Resumes a pending report and keeps one report per session
- Provides the report and the history as Flow
- Clears the violation figures of the snapshots older than 12 months on request

**Required Permissions:** N/A

---

#### 2.2.1.7 ReportDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-RPT-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.report |

**Description:** Room access to the table `session_reports`, the stored snapshot of the report figures of a session. It separates persistence from ReportRepository and exposes the rows as Flow for the report and the history. The table is local-only: `SyncEngine` never uploads it (A-SP-40).

**Responsibilities:**
- Writes and reads the report row of a session
- Observes one row for the report
- Observes the rows of an owner for the history
- Clears the violation figures of the rows that ended before a cutoff

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in PostLiveReport function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveEngine | CMP-LIVE-ENGINE | Domain | Calls `ReportRepository.createFor` once when the session reaches ENDED, with the handover that it builds, then opens S11; stores the Execution Rate of the returned summary in `live_sessions.execution_rate` through `CheckpointStore.saveExecutionRate` (F10, SP-16, A-SP-27) | LD_ReportSummary_UC_001: create the report at ENDED |
| 2 | MilestoneResultRepository | CMP-CORE-CLK-RES | Data | Stores the milestone results during the live session in the local table `milestone_results` and gives them back with `resultsFor` (F09, SP-24, A-SP-35); this function only reads | LD_ReportSummary_UC_002: provides the stored milestone results |
| 3 | SessionRepository | CMP-CORE-SESS | Data | Gives the session record (owner, planned minutes, phase) and accepts the change ENDED to REPORTED | LD_ReportSummary_UC_001: read the record and write REPORTED<br>LD_ReportSummary_UC_002: same path<br>LD_ReportHistory_UC_001: same path for a session still ENDED |
| 4 | ViolationRepository | CMP-CORE-VIOL | Data | Gives the stored violation events and mandatory phrase events of a session; keyword, time and severity only (BR-004) | LD_ReportSummary_UC_001: violation events<br>LD_ReportSummary_UC_002: mandatory phrase events |
| 5 | TimelineRepository | CMP-CORE-TML | Data | Gives the milestones of the session timeline: time, repeat interval | LD_ReportSummary_UC_002: milestones announced during the live session |
| 6 | CheckpointStore | CMP-LIVE-CKPT | Data | Stores the Execution Rate in the run row of the session with `saveExecutionRate` (F10, A-SP-27) | LD_ReportSummary_UC_001: rate after `ensureReport`<br>LD_ReportHistory_UC_001: rate of a report created from the history |
| 7 | AuthRepository | CMP-CORE-AUTH | Data | Gives the owner id of the local records (user id or `guest`) | LD_PostLiveReport_INIT: collect the owner id<br>LD_ReportHistory_UC_001: owner of the history |
| 8 | TimeSource | CMP-CORE-TIME | Core | Gives the wall time for the stored times and for the 12-month rule | LD_ReportSummary_UC_001: created and updated times<br>LD_ReportHistory_UC_001: age of a session |
| 9 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main, IO and Default dispatchers | LD_PostLiveReport_INIT: Main for the ViewModel<br>LD_ReportSummary_UC_001: IO for Room, Default for the figures |
| 10 | LocalDataManager | CMP-CORE-LOCALDATA | Data | Calls `ReportRepository.purgeViolationSnapshots` in the 12-month purge and exports, backs up and deletes the table `session_reports` (F01, A-SP-40) | LD_ReportHistory_UC_001: removes the violation figures older than 12 months that the history shows as unavailable |
| 11 | AppStartGate | CMP-CORE-ASG | Core | Tells when the stores are loaded (SP-29, A-SP-51) | LD_PostLiveReport_INIT: before the owner id is read |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | ReportScreen | ReportViewModel | Presentation Dependency | Receive one user action of S11: open, open history, open a past report, retry | UI to Presentation |
| 2 | ReportViewModel | ReportScreen | Flow Subscription | Expose the state of S11: loading, report, history or error | Presentation to UI |
| 3 | ReportViewModel | ReportViewBuilder | UseCase Dependency | Build the display model of one report: replacements, labels, formatted figures | Presentation to Domain |
| 4 | ReportViewModel | TrendBuilder | UseCase Dependency | Build the history list and the violation trend from the stored figures | Presentation to Domain |
| 5 | LiveEngine | ReportRepository | Repository Dependency | Create the report of the ended session and move ENDED to REPORTED | Domain to Data |
| 6 | ReportRepository | ReportViewModel | Flow Subscription | Read the stored report of a past session without any write (and 1 more call) | Data to Presentation |
| 7 | ReportViewModel | ReportRepository | Repository Dependency | Return the report of an ended session, creating or completing it when it is not ready | Presentation to Data |
| 8 | ReportRepository | ReportDao | Persistence Dependency | Insert or replace the report row of a session (and 2 more calls) | Data to Data |
| 9 | ReportDao | ReportRepository | Flow Subscription | Observe the report row of one session (and 1 more call) | Data to Data |
| 10 | ReportRepository | ReportCalculator | UseCase Dependency | Count the events by severity and rank the top 3 terms (and 2 more calls) | Data to Domain |
| 11 | ReportRepository | MilestoneResultRepository | Repository Dependency | Read the stored "Xong" and "Bỏ qua" results of the milestones of a session | Data to Data |
| 12 | ReportRepository | SessionRepository | Repository Dependency | Read the session record: owner, planned minutes and phase (and 1 more call) | Data to Data |
| 13 | ReportRepository | ViolationRepository | Repository Dependency | Read the stored violation events of the session (and 1 more call) | Data to Data |
| 14 | ReportRepository | TimelineRepository | Repository Dependency | Read the milestones of the session timeline | Data to Data |
| 15 | ReportViewModel | CheckpointStore | Repository Dependency | Store the execution rate of the report in the run row of the session | Presentation to Data |
| 16 | AuthRepository | ReportViewModel | Flow Subscription | Read the owner id for the history query | Data to Presentation |
| 17 | ReportRepository | TimeSource | UseCase Dependency | Read the wall time for the stored times and for the age of a session | Data to Core |
| 18 | ReportViewModel | TimeSource | UseCase Dependency | Read the wall time for the stored times and for the age of a session | Presentation to Core |
| 19 | ReportViewModel | AppDispatchers | UseCase Dependency | Dispatcher for the ViewModel work (and 1 more call) | Presentation to Core |
| 20 | ReportRepository | AppDispatchers | UseCase Dependency | Dispatcher for the Room reads and writes (and 1 more call) | Data to Core |
| 21 | LocalDataManager | ReportRepository | Repository Dependency | Delete the violation figures kept in the report snapshots of sessions that ended before the cutoff (12 months, same cutoff as the violation events) | Data to Data |
| 22 | ReportViewModel | AppStartGate | UseCase Dependency | Wait until the stores are loaded before the owner id is read | Presentation to Core |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.report | `ReportViewModel.onEvent(event: ReportUiEvent): Unit` | ReportViewModel | ReportScreen | Receive one user action of S11: open, open history, open a past report, retry | DESIGNED A-F11-101 |
| 2 | app.livedirector.ui.report | `ReportViewModel.uiState(): StateFlow<ReportUiState>` | ReportViewModel | ReportScreen | Expose the state of S11: loading, report, history or error | DESIGNED A-F11-101 |
| 3 | app.livedirector.ui.report.domain | `ReportViewBuilder.build(summary: ReportSummary, nowMs: Long): ReportView` | ReportViewBuilder | ReportViewModel | Build the display model of one report: stored replacements, labels, formatted figures and the 12-month rule | DESIGNED A-F11-206 |
| 4 | app.livedirector.ui.report.domain | `TrendBuilder.build(reports: List<ReportSummary>, nowMs: Long): HistoryView` | TrendBuilder | ReportViewModel | Build the history list and the violation trend from the stored figures | DESIGNED A-F11-103 |
| 5 | app.livedirector.core.report | `suspend ReportRepository.createFor(handover: EndedHandover): Result<ReportSummary>` | ReportRepository | LiveEngine | Create the report of the ended session and move ENDED to REPORTED; the returned summary carries the Execution Rate that LiveEngine stores (A-SP-27) | DESIGNED A-SP-16 |
| 6 | app.livedirector.core.report | `ReportRepository.observe(sessionId: String): Flow<ReportSummary?>` | ReportRepository | ReportViewModel | Read the stored report of a past session without any write | DESIGNED A-SP-16 |
| 7 | app.livedirector.core.report | `ReportRepository.history(ownerId: String): Flow<List<ReportSummary>>` | ReportRepository | ReportViewModel | Collect the stored reports of the owner for the history view | DESIGNED A-SP-16 |
| 8 | app.livedirector.core.report | `suspend ReportRepository.ensureReport(sessionId: String): Result<ReportSummary>` | ReportRepository | ReportViewModel | Return the report of an ended session, creating or completing it when it is not ready | DESIGNED A-F11-104 |
| 9 | app.livedirector.core.report | `suspend ReportDao.upsert(row: ReportRow): Unit` | ReportDao | ReportRepository | Insert or replace the report row of a session | DESIGNED A-F11-105 |
| 10 | app.livedirector.core.report | `suspend ReportDao.find(sessionId: String): ReportRow?` | ReportDao | ReportRepository | Read the report row of a session | DESIGNED A-F11-105 |
| 11 | app.livedirector.core.report | `ReportDao.observe(sessionId: String): Flow<ReportRow?>` | ReportDao | ReportRepository | Observe the report row of one session | DESIGNED A-F11-105 |
| 12 | app.livedirector.core.report | `ReportDao.observeAll(ownerId: String): Flow<List<ReportRow>>` | ReportDao | ReportRepository | Observe all report rows of an owner for the history | DESIGNED A-F11-105 |
| 13 | app.livedirector.core.report | `ReportCalculator.violationFigures(events: List<ViolationEvent>): ViolationFigures` | ReportCalculator | ReportRepository | Count the events by severity and rank the top 3 terms | DESIGNED A-F11-106 |
| 14 | app.livedirector.core.report | `ReportCalculator.executionFigures(items: List<TimelineItem>, results: List<MilestoneResult>, actualSeconds: Int): ExecutionFigures` | ReportCalculator | ReportRepository | Compute the milestones announced, the on-time milestones and the Execution Rate | DESIGNED A-F11-106 |
| 15 | app.livedirector.core.report | `ReportCalculator.deliveryFigures(blocks: List<BlockProgress>, mandatory: List<MandatoryEvent>, status: List<MandatoryStatus>): DeliveryFigures` | ReportCalculator | ReportRepository | Compute the blocks presented and the mandatory phrase coverage; a phrase that is not SAID counts as MISSED | DESIGNED A-F11-202 |
| 16 | app.livedirector.core.clock | `suspend MilestoneResultRepository.resultsFor(sessionId: String): List<MilestoneResult>` | MilestoneResultRepository | ReportRepository | Read the stored "Xong" and "Bỏ qua" results of the milestones of a session | DESIGNED A-SP-35 |
| 17 | app.livedirector.core.session | `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | ReportRepository | Read the session record: owner, planned minutes and phase | DESIGNED A-SP-03 |
| 18 | app.livedirector.core.session | `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` | SessionRepository | ReportRepository | Write the phase REPORTED before the READY row is stored | DESIGNED A-SP-03 |
| 19 | app.livedirector.core.violation | `suspend ViolationRepository.eventsFor(sessionId: String): List<ViolationEvent>` | ViolationRepository | ReportRepository | Read the stored violation events of the session | DESIGNED A-SP-08 |
| 20 | app.livedirector.core.violation | `suspend ViolationRepository.mandatoryEventsFor(sessionId: String): List<MandatoryEvent>` | ViolationRepository | ReportRepository | Read the stored mandatory phrase events of the session | DESIGNED A-SP-36 |
| 21 | app.livedirector.core.timeline | `suspend TimelineRepository.items(sessionId: String): List<TimelineItem>` | TimelineRepository | ReportRepository | Read the milestones of the session timeline | DESIGNED A-SP-11 |
| 22 | app.livedirector.live.checkpoint | `suspend CheckpointStore.saveExecutionRate(sessionId: String, rate: Double?): Result<Unit>` | CheckpointStore | ReportViewModel | Store the Execution Rate of the report in the run row of the session after a successful `ensureReport`; the same F10 port that LiveEngine calls after `createFor` | DESIGNED A-F11-205 |
| 23 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | ReportViewModel | Read the owner id for the history query | DESIGNED A-SP-14 |
| 24 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | ReportRepository, ReportViewModel | Read the wall time for the stored times and for the age of a session | DESIGNED A-SP-18 |
| 25 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | ReportViewModel | Dispatcher for the ViewModel work | DESIGNED A-SP-18 |
| 26 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | ReportRepository | Dispatcher for the Room reads and writes | DESIGNED A-SP-18 |
| 27 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | ReportRepository, ReportViewModel | Dispatcher for the figures and the display model | DESIGNED A-SP-18 |
| 28 | app.livedirector.core.report | `suspend ReportRepository.purgeViolationSnapshots(cutoffMs: Long): Int` | ReportRepository | LocalDataManager | Delete the violation figures kept in the report snapshots of sessions that ended before the cutoff (12 months, same cutoff as the violation events); returns the number of snapshots changed | DESIGNED A-F11-133 |
| 29 | app.livedirector.core.report | `suspend ReportDao.clearViolationFigures(cutoffMs: Long): Int` | ReportDao | ReportRepository | Set the severity counts, the total and the top terms of the rows that ended before the cutoff to zero and empty, keep the other columns, and return the number of rows changed | DESIGNED A-F11-133 |
| 30 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | ReportViewModel | Wait until the stores are loaded before the owner id is read | DESIGNED A-SP-51 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| ReportUiEvent | sealed: ScreenShown(sessionId: String?), OpenHistory, OpenReport(sessionId: String), Retry (the history is a mode of S11, not a second screen; A-F11-122) | ReportViewModel.onEvent |
| ReportUiState | mode: ReportMode, report: ReportView?, history: HistoryView?, errorTarget: ErrorTarget? | ReportViewModel.uiState |
| ReportMode | enum LOADING, REPORT, HISTORY, ERROR | Field of ReportUiState |
| ErrorTarget | enum REPORT, HISTORY (which read failed; the retry repeats it) | Field of ReportUiState |
| ReportView | sessionId: String, actualDuration: String ("mm:ss", A-F11-113), targetDuration: String ("mm:ss"), difference: String (signed "+mm:ss" or "-mm:ss"), violationDataAvailable: Boolean (false when the session ended more than 12 months ago), severity1: Int?, severity2: Int?, severity3: Int?, total: Int? (null when the data is unavailable), terms: List<TermLine> (empty when unavailable), executionRatePercent: Int? (null = not applicable), blocks: BlocksLine? (null = not applicable), mandatory: CoverageLine? (null = not applicable), disclaimerKey: String | ReportViewBuilder.build |
| TermLine | label: String, count: Int, severity: Int, replacement: String? (the replacement stored with the events; null for a personal keyword that matched no dictionary row, or an event recorded without one, PROP-03/M4), personalLabel: Boolean | Field of ReportView |
| BlocksLine | presented: Int, total: Int | Field of ReportView |
| CoverageLine | covered: Int, required: Int, percent: Int | Field of ReportView |
| HistoryView | entries: List<HistoryEntry> (newest first), trend: List<TrendPoint> (oldest first), changeIndicatorVisible: Boolean (true only with 2 or more trend values) | TrendBuilder.build |
| HistoryEntry | sessionId: String, endedAtMs: Long, actualDuration: String, status: ReportStatus, total: Int? (null = unavailable), executionRatePercent: Int? (null = not applicable), violationsPerHour: String? (one decimal; null = not applicable or unavailable), violationDataAvailable: Boolean | Field of HistoryView |
| TrendPoint | sessionId: String, violationsPerHour: Double, text: String (one decimal, for example "10.0") | Field of HistoryView |
| ReportSummary | sessionId: String, ownerId: String, status: ReportStatus, endedAtMs: Long, actualSeconds: Int, plannedSeconds: Int, violations: ViolationFigures?, execution: ExecutionFigures?, delivery: DeliveryFigures?, createdAtMs: Long (the three figure groups are null while the status is PENDING); `execution.rate` is the Execution Rate that LiveEngine stores in `live_sessions.execution_rate` after `createFor` returns (A-SP-27, A-F11-132) and that ReportViewModel writes again after `ensureReport` (A-F11-205); shared type of SP-16, owner F11 | ReportViewBuilder.build, TrendBuilder.build, ReportRepository.createFor, ReportRepository.observe, ReportRepository.history, ReportRepository.ensureReport |
| ReportStatus | enum PENDING (handover stored, figures not stored), READY (figures stored after the session is REPORTED) | Field of ReportSummary, ReportRow, HistoryEntry |
| ViolationFigures | severity1: Int, severity2: Int, severity3: Int, total: Int, topTerms: List<TermStat> (at most 3) | ReportCalculator.violationFigures |
| TermStat | entryId: String, source: SourceLabel (DICTIONARY, PERSONAL), matchedText: String (of the earliest event by `atMs`), replacement: String? (stored with the earliest event), severity: Int, count: Int, firstAtMs: Long | Field of ViolationFigures |
| ExecutionFigures | milestonesTotal: Int, milestonesOnTime: Int, rate: Double? (0 to 1; null when milestonesTotal is 0) | ReportCalculator.executionFigures |
| DeliveryFigures | blocksPresented: Int, blocksTotal: Int, mandatoryCovered: Int (phrases that are SAID), mandatoryRequired: Int (phrases of the handover status and of the mandatory events) | ReportCalculator.deliveryFigures |
| EndedHandover | sessionId: String, actualSeconds: Int, violationCount: Int, endedAtMs: Long, mandatoryStatus: List<MandatoryStatus> (shared_ports v1.2, A-SP-49; the status of each mandatory phrase read before ENDED, empty when the session has none), blockProgress: List<BlockProgress> (field added by F11, A-F11-109; empty when the session has no script); `violationCount` is kept for the technical log only and is not used for the figures (A-F11-128); shared type of SP-16, owner F11 | ReportRepository.createFor |
| BlockProgress | blockId: String, sentenceCount: Int, presentedCount: Int (sentences up to the farthest sentence read: the larger of `CheckpointStore.latest(sessionId).sentenceIndex` and the position read before the recognizer stops, as F10 builds it) | Field of EndedHandover, ReportRow |
| ReportRow | sessionId: String (primary key), ownerId: String, status: ReportStatus, endedAtMs: Long, actualSeconds: Int, plannedSeconds: Int, severity1: Int, severity2: Int, severity3: Int, total: Int, topTerms: List<TermStat> (JSON column), executionRate: Double?, milestonesTotal: Int, milestonesOnTime: Int, mandatoryStatus: List<MandatoryStatus> (JSON column), blockProgress: List<BlockProgress> (JSON column; both kept to resume a pending report), blocksPresented: Int, blocksTotal: Int, mandatoryCovered: Int, mandatoryRequired: Int, createdAtMs: Long, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean; Room entity of the table `session_reports` (columns owner_id, updated_at, deleted_at, dirty as in A-SP-20; the table is local-only: never synced, but exported, backed up and deleted by `LocalDataManager`, and its violation columns are cleared after 12 months by `ReportDao.clearViolationFigures`; A-SP-40, A-F11-133) | ReportDao.upsert, ReportDao.find, ReportDao.observe, ReportDao.observeAll |
| MilestoneResult | sessionId: String, milestoneId: String, outcome: NoticeAction, elapsedSec: Int (seconds since the start of the session when the user tapped); an unanswered milestone has no result; type defined by F09 (SP-24) | ReportCalculator.executionFigures, MilestoneResultRepository.resultsFor |
| NoticeAction | enum DONE ("Xong"), SKIPPED ("Bỏ qua"); type defined by F09 (SP-10) | Field of MilestoneResult |
| ReportFailure | kind: ReportFailureKind (UNREADABLE, NOT_ENDED, HANDOVER_MISSING: an ENDED session without a stored row, A-F11-127, WRITE_FAILED: the phase or the READY row could not be written and the PENDING row is kept, A-F11-204), detail: String?; carried by the failure of `Result<ReportSummary>` | Failure of ReportRepository.createFor and ReportRepository.ensureReport |
| Shared types used | SessionPhase, LiveSessionRecord, ViolationEvent (fields replacement v1.2, matchedText, elapsedSec and source added by F08), MandatoryEvent (added by F08, A-F11-126), MandatoryState, MandatoryStatus, TimelineItem, SourceLabel: defined in `shared_ports.md` section 2 or by their owner (F02, F06, F08) | The records read by ReportRepository and ReportViewBuilder |

UI messages (keys are the `messageKey` values; texts quoted verbatim from the SRS; the strings themselves belong to the UI resources, NFR-MAINT-001 of the SRS):

| Key | Text | Shown when |
| --- | --- | --- |
| report.disclaimer | Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật. | Every display of a report, also a past report opened from the history (BR-005); it is the only text that the SRS fixes verbatim |
| report.personal_label | từ do bạn thêm | Label of a personal keyword among the top terms (PROP-01/C2); never a legal wording |
| report.blocks | N trên M block | Blocks presented (N) out of all blocks (M); the wording pattern is quoted from the note of SRS Q14 |
| report.not_applicable | không áp dụng | Execution Rate without a milestone, mandatory coverage without an event, violations per hour of a 0-second session; SRS 4.6 names the string, SWE.3 sets the resource text |
| report.no_data | không có dữ liệu | Violation data of a session older than 12 months, shown instead of 0; SRS 4.6 names the string, SWE.3 sets the resource text |
| report.error | "Chưa đọc được dữ liệu. Hãy thử lại." (not in the SRS, A-F11-212) | One error message when the stored records cannot be read or written (report or history) |
| report.retry | "Thử lại" (not in the SRS, A-F11-212) | One retry button next to the error message |
| report.sections | "Thời lượng", "Vi phạm theo mức", "Từ vi phạm nhiều nhất", "Tỷ lệ thực hiện kịch bản", "Block đã trình bày", "Độ phủ câu bắt buộc" (not in the SRS, A-F11-212) | Titles of the report sections: duration, violations by severity, top terms, Execution Rate, blocks presented, mandatory coverage |
| report.history_entry | "Lịch sử và xu hướng" for the control and "Số lần vi phạm mỗi giờ" for the trend (not in the SRS, A-F11-212) | Control of S11 that opens the history view, and the title of the trend |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-REPORT-INPUT | 1 | The user actions on S11 (open after the live session, open the history, tap a session, retry) arrive as `ReportUiEvent` through `ReportViewModel.onEvent` |
| IF-REPORT-UI | 2 to 4 | The report, the disclaimer, the history list, the trend and the error message leave as `ReportUiState`; the two builders prepare the display models |
| IF-REPORT-SESSION | 8, 17, 18 | The phase ENDED is read and the change ENDED to REPORTED is requested through SessionRepository (A-SP-03); `ensureReport` is the entry of S11 and of the retry |
| IF-REPORT-HANDOVER | 5 | The end flow of F10 hands the ended session to the report once, with actual seconds, violation count, end time, the mandatory status and the progress of the script blocks (A-F11-109, A-SP-49); the mapping of SP-16 to this ID is listed in `shared_ports.md` (A-F11-130) |
| IF-DICT-RULES | 19 | The matched text and the suggested replacement of a listed term come from the violation event (stored by F08 when it records the event, A-SP-49); the report makes no dictionary call and the dictionary is not changed (A-F11-201) |
| IF-LOCALDB | 6, 7, 9 to 16, 19 to 22, 28, 29 | Violation events, mandatory phrase events, milestones and milestone results are read from Room, the figures are stored in `session_reports`; nothing leaves the device; the 12-month purge clears the violation figures of old snapshots on the request of `LocalDataManager` (A-SP-40, A-F11-133); the execution rate is written through the F10 port (A-F11-205) |


# 3 Dynamic Architecture
## 3.1 Scenario Realization

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_PostLiveReport_INIT_SQ_001<br>
**Description:** S11 creates its ViewModel, which waits for the app start gate and then collects the owner id; the screen collects the UiState and sends ScreenShown with the optional session id of the route: with no id the history is shown (the item "Lịch sử" of S03 opens the route in this way, A-SP-68); the collectors end when S11 is left (A-F11-129, A-F11-207, A-F11-208). Trigger: System

| Step | ReportScreen | ReportViewModel | AuthRepository | AppStartGate | AppDispatchers |
| --- | --- | --- | --- | --- | --- |
| Input State | S11 not shown | Not created | Owner id published | App start done | — |
| 1. Open S11 | Receive the navigation and collect the S11 state<br>*Interface: ReportViewModel.uiState* | 1. Hold the state of S11 and publish it<br>2. Request the Main dispatcher<br>*Incoming Interface: ReportViewModel.uiState*<br>*Outgoing Interface: AppDispatchers.main* | — | — | Return the Main dispatcher<br>*Interface: AppDispatchers.main* |
| ↳ | — | Publish the first ReportUiState: mode LOADING, no report, no history (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Wait for the app start gate before the owner id is read<br>*Interface: AppStartGate.await* | — | Return when the app start is done<br>*Interface: AppStartGate.await* | — |
| ↳ | — | Collect the owner id for the history query<br>*Interface: AuthRepository.ownerId* | Publish the owner id of the local records<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | Send the ScreenShown event with the session id of the route, if any<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. With no session id show the history (LD_ReportHistory_UC_001_SQ_001), with one show the report of that session (internal)<br>*Interface: ReportViewModel.onEvent* | — | — | — |
| 2. Leave S11 | — | Cancel the collectors of the report, the history and the owner id (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Shown, left on exit | Ready, after exit Cleared | Collector active | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PostLiveReport_INIT_SQ_001

#### Sequence: LD_PostLiveReport_INIT_SQ_001 — Open S11 and subscribe   (Scenario: INIT)
Participants: P1=User · P2=System · P3=ReportScreen · P4=ReportViewModel · P5=AuthRepository · P6=AppStartGate · P7=AppDispatchers
Input States: ReportScreen = S11 not shown; ReportViewModel = Not created; AuthRepository = Owner id published; AppStartGate = App start done
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ReportScreen | navigate to route report(sessionId) | — | async |  | Trigger: System; thread=Main; the session id of the route is optional (A-SP-34) |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.uiState() | — → StateFlow<ReportUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 1.1.1 | ReportViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the ViewModel work |
| 1.1.2 | ReportViewModel | ReportViewModel | Publish the first ReportUiState: mode LOADING, no report, no history (internal) | — | self |  | Output: ReportViewModel = Ready |
| 1.1.3 | ReportViewModel | AppStartGate | AppStartGate.await() | — → Unit | sync |  | in viewModelScope; returns at once when the app start is done, else when the start initializer makes it ready (about 2 s at most, A-SP-51) |
| 1.1.4 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | collector registered (architectural subscription); read only after the gate; the value is the user id or guest, and the history query follows it with flatMapLatest; Output: AuthRepository = Collector active |
| 1.2 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId or null); a second ScreenShown for the session that is already shown or loading is ignored (A-F11-209); thread=Main |
| 1.2.1 | ReportViewModel | ReportViewModel | Check the session id of the event (internal) | — | self | alt [sessionId is null] | S11 opens in the history mode (A-F11-208) |
| 1.2.1.1 | — | — | — | — | — | ref [LD_ReportHistory_UC_001_SQ_001] | rows 1.1.2 to 2.5 of that sequence only: the history collector, the list, the trend and the state; the owner id is the one collected at row 1.1.4 |
| 1.2.1.2 | — | — | — | — | — | else [a session id is given] |  |
| 1.2.1.3 | ReportViewModel | ReportViewModel | Ask for the report of that session, as in LD_ReportSummary_UC_001_SQ_001 from row 2.1.1 (internal) | — | self |  |  |
| 1.2.1.4 | — | — | — | — | — | end |  |
| 2 | User | ReportScreen | leave S11 (back) | — | async |  | Trigger: Touch; exit sequence; thread=Main; Output: ReportScreen = Shown, left on exit |
| 3 | ReportViewModel | ReportViewModel | Cancel the collectors of the report, the history and the owner id (internal) | — | self |  | collectors cancelled; Output: ReportViewModel = Cleared |

---

### 3.1.2 ReportSummary – Generate Post-Live Report

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ReportSummary_UC_001<br>
**Description:** The SW shall create the post-live report of a session that has ended from the records stored on the device, showing the actual duration against the target duration, the number of violations by severity, the 3 most frequent violated terms with their suggested replacements and the disclaimer of BR-005, and shall set the session state to REPORTED.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Create the Report When the Live Session Has Ended

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_001<br>
**Description:** The end flow hands the ended session to the report; the figures are stored, the session becomes REPORTED and S11 shows the report with the disclaimer. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 10 events of severity 3 | — | — | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 3,870 s, 10 violation events, end time<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 60 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — | — |
| 2. Read the stored records | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 10 events of severity 3: cam kết 100% 4, trị dứt điểm 3, thay thuốc 2, chuyển khoản 1<br>*Interface: ViolationRepository.eventsFor* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the mandatory phrase events of the session<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return no mandatory event in this example<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the milestones of the timeline<br>*Interface: TimelineRepository.items* | — | — | — | Return no milestone in this example<br>*Interface: TimelineRepository.items* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the stored results of the milestones<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | — | Return no result in this example<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| 3. Compute the figures | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | 1. Group by entry id, sort by count, severity and first event time, keep 3<br>2. Sort the groups by count, then severity, then first event time, and cut the list at 3 (internal)<br>*Interface: ReportCalculator.violationFigures* | — | Count the events by severity and rank the terms<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Return 0 milestones and no rate<br>*Interface: ReportCalculator.executionFigures* | — | Compute the Execution Rate of the session<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Return 0 blocks and 0 required phrases<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute blocks presented and mandatory coverage<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | If the phase write fails: keep the PENDING row and return the failure WRITE_FAILED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 3,870 s as 64:30 against 3,600 s as 60:00, difference +04:30 (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 0, 0, 10 and total 10, 3 term lines and the disclaimer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render duration, counts, 3 terms with replacements and the disclaimer<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Report 64:30 against 60:00, 0 0 10 total 10, 3 terms, disclaimer | Mode REPORT | — | — | Hand-over done, S11 opened | Report READY | — | Phase REPORTED | Events unchanged | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_001

#### Sequence: LD_ReportSummary_UC_001_SQ_001 — Create the report when the live session has ended and show it on S11   (Scenario: LD_ReportSummary_UC_001_SC_MAIN_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=TimelineRepository · P12=MilestoneResultRepository · P13=CheckpointStore · P14=TimeSource · P15=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 10 events of severity 3; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED, after F10 has awaited the suspend disarm() of the Guardian, so the queued events are written (A-SP-54); main-safe; the work moves to Dispatchers.IO; Output: LiveEngine = Hand-over done, S11 opened |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; this row lets a retry rebuild the report |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004) |
| 1.1.5 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | status said, reminded or missed per phrase; Output: ViolationRepository = Events unchanged |
| 1.1.6 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone |
| 1.1.7 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps with the elapsed seconds; an unanswered milestone has no result |
| 1.1.8 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.9 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | severity 1 = 0, severity 2 = 0, severity 3 = 10, total 10; top 3 are cam kết 100% (4), trị dứt điểm (3), thay thuốc (2); chuyển khoản (1) is not listed |
| 1.1.9.1 | ReportCalculator | ReportCalculator | Sort the groups by count, then severity, then first event time, and cut the list at 3 (internal) | — | self |  | rule of A-F11-110 and A-F11-201: the first event of a group is the one with the smallest atMs |
| 1.1.10 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | 0 milestones: the figure is not applicable and no division is done (details in LD_ReportSummary_UC_002) |
| 1.1.11 | ReportRepository | ReportRepository | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal) | — | self |  | the handover status is empty in this example: nothing to mark (A-SP-49, A-F11-202) |
| 1.1.12 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | no script progress, no mandatory phrase and no mandatory event in this example: both not applicable |
| 1.1.13 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.14 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.15 | ReportRepository | ReportRepository | Check the result of the phase write (internal) | — | self | alt [the phase REPORTED is written] | a failed phase write keeps the PENDING row (A-F11-204) |
| 1.1.15.1 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | snapshot of the figures; the violation events are read only; 0 network requests and 0 transcript or audio records read |
| 1.1.15.2 | — | — | — | — | — | else [the phase write fails] |  |
| 1.1.15.3 | ReportRepository | ReportRepository | Keep the PENDING row and return the failure WRITE_FAILED (internal) | — | self |  | no READY row; the phase stays ENDED; S11 offers the retry and the next ensureReport completes the report (A-F11-204) |
| 1.1.15.4 | — | — | — | — | — | end |  |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored report is read, not recomputed; the replacements are those stored with the events (A-F11-201) |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 3,870 s as 64:30 against 3,600 s as 60:00, difference +04:30 (internal) | — | self |  | accurate to 1 second; sign shown for the difference |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, trị dứt điểm → hỗ trợ cải thiện, thay thuốc → hỗ trợ sức khỏe; no dictionary read |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 0, 0, 10 and total 10, 3 term lines and the disclaimer (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Report 64:30 against 60:00, 0 0 10 total 10, 3 terms, disclaimer; Output: ReportViewModel = Mode REPORT |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Count Violations of Severity 1, 2 and 3 Separately

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_002<br>
**Description:** The three severities are counted separately and added to the total; the top 3 terms are ranked across all severities. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 9 events of severity 1, 2 and 3 | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 5,400 s, 9 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 90 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Count by severity | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 9 events: severity 1 term 2, tốt nhất (severity 2) 3, cam kết 100% (severity 3) 4<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the three counts, the total 9 and 3 term entries<br>*Interface: ReportCalculator.violationFigures* | — | Count the events of the three severities separately<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 5,400 s as 90:00 against 90:00, difference +00:00 (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 2, 3, 4 and total 9 and 3 term lines with replacements (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the three counts, the total 9 and the 3 terms with replacements<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Counts 2 3 4 total 9, 3 terms, 90:00 against 90:00 | Mode REPORT | — | — | — | Report READY | — | Phase REPORTED | Events unchanged | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_002

#### Sequence: LD_ReportSummary_UC_001_SQ_002 — Count severity 1, 2 and 3 separately for a Pro session   (Scenario: LD_ReportSummary_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 9 events of severity 1, 2 and 3; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; Pro session; the reads of the other records are as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004); Output: ViolationRepository = Events unchanged |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | severity 1 = 2, severity 2 = 3, severity 3 = 4, total 9 = the sum of the three; top 3 across all severities are cam kết 100% (4), tốt nhất (3), the severity 1 term (2) |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with 2, 3, 4 and total 9; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; 3 listed terms of 3 severities, each with its stored replacement |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 5,400 s as 90:00 against 90:00, difference +00:00 (internal) | — | self |  | a zero difference keeps the plus sign |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, tốt nhất → được nhiều khách yêu thích, and the replacement of the severity 1 term; no dictionary read |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 2, 3, 4 and total 9 and 3 term lines with replacements (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Counts 2 3 4 total 9, 3 terms, 90:00 against 90:00; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.2.2 Show Zero Violations Without a Compliance Claim

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_003<br>
**Description:** The report shows 0 for each severity and 0 terms, keeps the disclaimer, and states nothing about compliance. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 0 violation events | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 2,400 s, 0 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 45 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Count zero events | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 0 events<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the counts 0, 0, 0, total 0 and an empty term list<br>*Interface: ReportCalculator.violationFigures* | — | Count the events: all counts are 0<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures; no listed term<br>2. Format 2,400 s as 40:00 against 2,700 s as 45:00, difference -05:00 (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Add the disclaimer and no sentence about compliance or safety of the session (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 0, 0, 0 and total 0, no term line and the disclaimer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the zero counts, no term and the disclaimer<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Counts 0 0 0 total 0, 0 terms, 40:00 against 45:00, disclaimer, no compliance claim | Mode REPORT | 0 term lines, no lookup | — | — | Report READY | — | Phase REPORTED | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_003

#### Sequence: LD_ReportSummary_UC_001_SQ_003 — Show zero violations without a compliance claim   (Scenario: LD_ReportSummary_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 0 violation events; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the reads of the other records are as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004) |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | severity 1 = 0, severity 2 = 0, severity 3 = 0, total 0; 0 term entries; an empty list is a valid result |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with total 0 and no term; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; 0 term lines |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 2,400 s as 40:00 against 2,700 s as 45:00, difference -05:00 (internal) | — | self |  | negative difference shown with the minus sign |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Add the disclaimer and no sentence about compliance or safety of the session (internal) | — | self |  | BR-005 and PD-05: 0 statements that claim compliance; 0 is shown only as a number; Output: ReportViewBuilder = 0 term lines, no lookup |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 0, 0, 0 and total 0, no term line and the disclaimer (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Counts 0 0 0 total 0, 0 terms, 40:00 against 45:00, disclaimer, no compliance claim; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.2.3 Create the Report While the Device Is Offline

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_004<br>
**Description:** The report is created and shown from the local records exactly as with a connection; no step of the flow uses the network. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved, device offline | No report row | — | Phase ENDED | 4 events of severity 3 | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 3,600 s, 4 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 60 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Read the local records | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 4 events of severity 3: cam kết 100% 2, trị dứt điểm 1, thay thuốc 1<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the total 4 and 3 term entries<br>*Interface: ReportCalculator.violationFigures* | — | Count the events and rank the terms<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 3,600 s as 60:00 against 60:00 (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with total 4 and 3 terms with replacements (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the report from the local records<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Report 60:00 against 60:00, total 4, 3 terms, disclaimer | Mode REPORT | — | — | — | Report READY, 0 network requests | — | Phase REPORTED | — | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_004

#### Sequence: LD_ReportSummary_UC_001_SQ_004 — Create the report while the device is offline   (Scenario: LD_ReportSummary_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved, device offline; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 4 events of severity 3; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; offline: nothing in the call chain opens a connection |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; Room only |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | local Room read; BR-004: no transcript, no audio |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | total 4; counts are equal after the first term, so severity and then the first event time decide: cam kết 100% (2), trị dứt điểm (1), thay thuốc (1) |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | same row as online; 0 network requests; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, 0 network requests |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; local figures and stored replacements only; no dictionary read and no network |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 3,600 s as 60:00 against 60:00 (internal) | — | self |  | difference +00:00 |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, trị dứt điểm → hỗ trợ cải thiện, thay thuốc → hỗ trợ sức khỏe; no dictionary read |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with total 4 and 3 terms with replacements (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 2,000 ms of the opening (p95) with the device offline; 0 network requests; Output: ReportScreen = Report 60:00 against 60:00, total 4, 3 terms, disclaimer; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.2.4 Count and List a Personal Keyword With Its Label and Without a Replacement

###### 3.1.2.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_005<br>
**Description:** Events of personal keywords count in the level chosen by the user and rank with the dictionary terms; they show the label and no replacement. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 10 events: 2 dictionary terms and 2 personal keywords | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 10 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Count with the personal keywords | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 10 events: cam kết 100% 4, shop đối thủ 3 (PERSONAL, level 2), shop hoa mai 2 (PERSONAL, level 3), trị dứt điểm 1<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the counts 0, 3, 7 and 3 term entries with their source<br>*Interface: ReportCalculator.violationFigures* | — | Count the events in the stored severity and rank all terms by one rule<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Show shop đối thủ and shop hoa mai with the label "từ do bạn thêm", no replacement and no legal wording (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 0, 3, 7 and total 10, one dictionary line and 2 personal lines with the label (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render 3 terms: 1 with a replacement, 2 with the label and without a replacement<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Counts 0 3 7 total 10, 3 terms, 2 with the personal label, disclaimer | Mode REPORT | — | — | — | Report READY, no server call | — | Phase REPORTED | Events unchanged | — | — | — |

###### 3.1.2.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_005

#### Sequence: LD_ReportSummary_UC_001_SQ_005 — Count and list a personal keyword with its label and without a replacement   (Scenario: LD_ReportSummary_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 10 events: 2 dictionary terms and 2 personal keywords; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; personal keyword events stay on the device; the report sends nothing to a server |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | each event has the entry id, severity, matched text, time and source; Output: ViolationRepository = Events unchanged |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | severity 1 = 0, severity 2 = 3, severity 3 = 7, total 10; the source PERSONAL gives no other rule; top 3 are cam kết 100% (4), shop đối thủ (3), shop hoa mai (2); trị dứt điểm (1) is not listed |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with the matched text of the personal keywords; no server call; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, no server call |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; cam kết 100% keeps its stored replacement; the events of the personal keywords carry none |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực; no dictionary read |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Show shop đối thủ and shop hoa mai with the label "từ do bạn thêm", no replacement and no legal wording (internal) | — | self |  | the label is a fixed text; the matched text is the text stored by the earliest event (atMs) |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 0, 3, 7 and total 10, one dictionary line and 2 personal lines with the label (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Counts 0 3 7 total 10, 3 terms, 2 with the personal label, disclaimer; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.2.5 Count Personal Keyword Events of Level 1 and 2 in a Report of the Free Plan

###### 3.1.2.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_006<br>
**Description:** Severity 1 and 2 counts come from personal keywords and are shown in a Free report; the plan is not consulted. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved, Free plan | No report row | — | Phase ENDED | 7 events: 1 dictionary term and 2 personal keywords | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 7 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Count levels 1 and 2 | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 7 events: cam kết 100% 3 (severity 3), shop đối thủ 2 (PERSONAL, level 2), nói thật là 2 (PERSONAL, level 1)<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the counts 2, 2, 3 and 3 term entries<br>*Interface: ReportCalculator.violationFigures* | — | Count the events and rank all terms by one rule<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Show shop đối thủ and nói thật là with the label "từ do bạn thêm" and no replacement (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 2, 2, 3 and total 7 and 3 term lines (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render counts 2, 2, 3, total 7, 1 term with a replacement and 2 with the label<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Counts 2 2 3 total 7, 3 terms, disclaimer | Mode REPORT | — | — | — | Report READY | — | Phase REPORTED | Events unchanged | — | — | — |

###### 3.1.2.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_006

#### Sequence: LD_ReportSummary_UC_001_SQ_006 — Count personal keyword events of level 1 and 2 in a report of the Free plan   (Scenario: LD_ReportSummary_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved, Free plan; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 7 events: 1 dictionary term and 2 personal keywords; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; Free plan; the plan is not read by the report |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; no entitlement check: counting does not depend on the plan |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004); Output: ViolationRepository = Events unchanged |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | severity 1 = 2, severity 2 = 2, severity 3 = 3, total 7; two terms have 2 events, so the higher severity first: shop đối thủ (severity 2) before nói thật là (severity 1) |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row for a Free session with counts of severity 1 and 2; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the events of the personal keywords carry no replacement |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực; no dictionary read |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Show shop đối thủ and nói thật là with the label "từ do bạn thêm" and no replacement (internal) | — | self |  | level 1 was recorded only during the live session; the report is the only place that shows it |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 2, 2, 3 and total 7 and 3 term lines (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Counts 2 2 3 total 7, 3 terms, disclaimer; Output: ReportViewModel = Mode REPORT |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 List Only 2 Terms When Only 2 Distinct Terms Were Violated

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_007<br>
**Description:** The list holds only the violated terms, so 2 lines are shown and no empty entry stands for a missing third term. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 3 events of 2 distinct terms | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 3 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Rank two terms | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 3 events of severity 3: cam kết 100% 2, trị dứt điểm 1<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the total 3 and 2 term entries<br>*Interface: ReportCalculator.violationFigures* | — | Count the events and rank the terms<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Build exactly 2 term lines and no placeholder for a third term (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with total 3 and 2 term lines (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render total 3 and the 2 terms with replacements and no empty entry<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Total 3, 2 terms, no empty entry | Mode REPORT | — | — | — | Report READY | — | Phase REPORTED | — | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_007

#### Sequence: LD_ReportSummary_UC_001_SQ_007 — List only 2 terms when only 2 distinct terms were violated   (Scenario: LD_ReportSummary_UC_001_SC_EDGE_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 3 events of 2 distinct terms; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the reads of the other records are as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004) |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | total 3; 2 distinct terms, so the list has 2 entries: cam kết 100% (2), trị dứt điểm (1); the list is cut at 3 but never padded |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with 2 term entries; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; 2 term lines, each with its stored replacement |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, trị dứt điểm → hỗ trợ cải thiện; no dictionary read |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Build exactly 2 term lines and no placeholder for a third term (internal) | — | self |  | 0 empty entries |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with total 3 and 2 term lines (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Total 3, 2 terms, no empty entry; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.3.2 Rank Terms With Equal Counts by Severity and Then by Earliest Occurrence

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_008<br>
**Description:** Terms with equal counts are ordered by higher severity first and then by the earlier first event; only the first 3 are listed. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 8 events of 5 terms | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 8 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Rank with ties | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 8 events: 3 terms with 2 events (first at 100, 500, 300 s) and 2 terms with 1 event<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | 1. Return the counts and 3 term entries in the ranked order<br>2. Order the 3 terms with 2 events by severity: the 2 of severity 3 before tốt nhất of severity 2 (internal)<br>*Interface: ReportCalculator.violationFigures* | — | Count the events and rank the terms by three keys<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | Order the 2 terms of severity 3 by the first event: trị dứt điểm at 300 s before cam kết 100% at 500 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the terms in the order trị dứt điểm, cam kết 100%, tốt nhất (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the 3 terms in the ranked order; chuyển khoản and the severity 1 term are not listed<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Top 3 in the order trị dứt điểm, cam kết 100%, tốt nhất | Mode REPORT | — | — | — | Report READY | — | Phase REPORTED | — | — | — | — |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_008

#### Sequence: LD_ReportSummary_UC_001_SQ_008 — Rank terms with equal counts by severity and then by earliest occurrence   (Scenario: LD_ReportSummary_UC_001_SC_EDGE_002)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 8 events of 5 terms; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; Pro session; the reads of the other records are as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | each event carries the entry id, severity, the time atMs and the stored replacement; in seconds since the start: tốt nhất 100 s and 700 s, cam kết 100% 500 s and 900 s, trị dứt điểm 300 s and 1,100 s |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | 3 terms have 2 events and 2 terms have 1 event; the 1-event terms are not listed |
| 1.1.6.1 | ReportCalculator | ReportCalculator | Order the 3 terms with 2 events by severity: the 2 of severity 3 before tốt nhất of severity 2 (internal) | — | self |  | key 2: higher severity first |
| 1.1.6.2 | ReportCalculator | ReportCalculator | Order the 2 terms of severity 3 by the first event: trị dứt điểm at 300 s before cam kết 100% at 500 s (internal) | — | self |  | key 3: earlier first event first |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with the 3 ranked terms; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the order of the stored list is kept and each term shows its stored replacement |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): trị dứt điểm → hỗ trợ cải thiện, cam kết 100% → nhiều khách phản hồi tích cực, tốt nhất → được nhiều khách yêu thích; no dictionary read |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the terms in the order trị dứt điểm, cam kết 100%, tốt nhất (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Top 3 in the order trị dứt điểm, cam kết 100%, tốt nhất; Output: ReportViewModel = Mode REPORT |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Show the Matched Text When the Term Is Not in the Local Dictionary

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_009<br>
**Description:** A listed term whose events carry no replacement (its entry is not in the local dictionary) shows its matched text and no replacement; its events still count in the total. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 6 events of 3 terms, chữa khỏi without a replacement | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 6 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Read the events | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 6 events of severity 3: cam kết 100% 3, matched text chữa khỏi 2 (no replacement stored), trị dứt điểm 1<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the total 6 and 3 term entries<br>*Interface: ReportCalculator.violationFigures* | — | Count the events and rank the terms<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Show chữa khỏi with its matched text and no replacement (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with total 6, 2 lines with a replacement and 1 line with the matched text only (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render 3 terms: chữa khỏi (2) without a replacement<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Total 6, 3 terms, chữa khỏi without a replacement | Mode REPORT | — | — | — | Report READY | — | Phase REPORTED | — | — | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_009

#### Sequence: LD_ReportSummary_UC_001_SQ_009 — Show the matched text when the term is not in the local dictionary   (Scenario: LD_ReportSummary_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 6 events of 3 terms, the 2 events of chữa khỏi carry no replacement; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the stored row keeps the entry id and the matched text, never the replacement |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | keyword reference, time and severity only; no transcript, no audio (BR-004) |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | total 6 counts the 2 events without a replacement; the group keeps the matched text chữa khỏi and a null replacement |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with the matched text and the stored replacement of each term; the report never reads the dictionary, so a missing entry cannot fail it; the reads of the mandatory events, the milestones and their results are as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; a term without a stored replacement is a normal case, not an error |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, trị dứt điểm → hỗ trợ cải thiện, chữa khỏi → none; no dictionary read |
| 2.1.5.2 | ReportViewBuilder | ReportViewBuilder | Show chữa khỏi with its matched text and no replacement, the other 2 terms with their stored replacement (internal) | — | self |  | the 2 events of chữa khỏi stay in the total 6 |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with total 6, 2 lines with a replacement and 1 line with the matched text only (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Total 6, 3 terms, chữa khỏi without a replacement; Output: ReportViewModel = Mode REPORT |

##### 3.1.2.4.2 Keep the Session in ENDED State When the Stored Records Cannot Be Read

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_ReportSummary_UC_001_SQ_010<br>
**Description:** The read of the violation events fails: the failure is caught, no figure is shown, S11 offers an error message and a retry, and the session stays ENDED; once the records can be read, the retry builds the report from the PENDING row. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | Read of the events fails | — | — | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 3,870 s, 10 violation events<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — | — |
| 2. The read fails | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Throw a read exception: the table cannot be read<br>*Interface: ViolationRepository.eventsFor* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Catch the exception, keep the PENDING row and the phase ENDED, return the failure UNREADABLE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Continue the end flow without a report and open S11 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 3. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the failure UNREADABLE<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the PENDING row<br>*Interface: ReportDao.find* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the violation events again<br>*Interface: ViolationRepository.eventsFor* | — | — | Throw a read exception: the table cannot be read<br>*Interface: ViolationRepository.eventsFor* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Catch the exception and return the failure UNREADABLE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode ERROR with target REPORT, one error message and one retry button, no figure (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render one error message and one retry button only<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Tap the retry button | Send the Retry event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Repeat the creation of the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Rebuild the report from the PENDING row<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the PENDING row<br>*Interface: ReportDao.find* | — | — | — | — | — | — | — |
| 5. Build the report once the records are readable | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the violation events and the mandatory phrase events<br>*Interface: ViolationRepository.eventsFor*<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return the events of the session<br>*Interface: ViolationRepository.eventsFor*<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the milestones and their results<br>*Interface: TimelineRepository.items*<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | Return the milestones<br>*Interface: TimelineRepository.items* | Return the results<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return the violation and execution figures<br>*Interface: ReportCalculator.violationFigures*<br>*Interface: ReportCalculator.executionFigures* | — | Count the events and compute the Execution Rate<br>*Interface: ReportCalculator.violationFigures*<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Return the blocks and the coverage<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute blocks presented and mandatory coverage<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the updated time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| 6. Show the report | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Build the term lines and the figure lines (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the report with the disclaimer<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Error message and retry button, no figure; after the retry the report | Mode ERROR with retry, then REPORT | — | — | End flow continued | Failed with the PENDING row kept, then READY | — | Phase ENDED until the retry, then REPORTED | Read failed | — | — | — | — | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_001_SQ_010

#### Sequence: LD_ReportSummary_UC_001_SQ_010 — Keep the session in ENDED state when the stored records cannot be read   (Scenario: LD_ReportSummary_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=System · P3=ReportScreen · P4=ReportViewModel · P5=ReportViewBuilder · P6=ReportCalculator · P7=LiveEngine · P8=ReportRepository · P9=ReportDao · P10=SessionRepository · P11=ViolationRepository · P12=TimelineRepository · P13=MilestoneResultRepository · P14=CheckpointStore · P15=TimeSource · P16=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = Read of the events fails; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration; Output: SessionRepository = Phase ENDED |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; written before any record is read, so the retry can rebuild the report |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | the Room read throws; the failure is caught in ReportRepository, not in the caller |
| 1.1.5 | ReportRepository | ReportRepository | Catch the exception, keep the PENDING row and the phase ENDED, return the failure UNREADABLE (internal) | — | self |  | 0 figures computed, 0 execution rate written, 0 phase change; Output: ReportRepository = Failed, PENDING row kept |
| 1.2 | LiveEngine | LiveEngine | Continue the end flow without a report and open S11 (internal) | — | self |  | the failed creation never blocks the end of the session; Output: LiveEngine = End flow continued |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the row is PENDING, so the creation is repeated |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO |
| 2.1.1.2 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | still unreadable; Output: ViolationRepository = Read failed |
| 2.1.1.3 | ReportRepository | ReportRepository | Catch the exception and return the failure UNREADABLE (internal) | — | self |  | phase stays ENDED; no partial report; no execution rate |
| 2.1.2 | ReportViewModel | ReportViewModel | Build ReportUiState: mode ERROR with target REPORT, one error message and one retry button, no figure (internal) | — | self |  | main-safe; Output: ReportViewModel = Mode ERROR with retry |
| 2.1.3 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 2,000 ms of the opening; 0 figures and no disclaimer-only report; Output: ReportScreen = Error message and retry button, no figure |
| 3 | User | ReportScreen | tap the retry button on S11 | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent Retry; thread=Main |
| 3.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the same entry as the opening; the records can be read now |
| 3.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; the PENDING row keeps the handover |
| 3.1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase ENDED |
| 3.1.1.3 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | readable now |
| 3.1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | status said, reminded or missed per phrase |
| 3.1.1.5 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone |
| 3.1.1.6 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps |
| 3.1.1.7 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 3.1.1.8 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | counts and top 3 |
| 3.1.1.9 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | actual seconds of the PENDING row |
| 3.1.1.10 | ReportRepository | ReportRepository | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal) | — | self |  | the status stored in the PENDING row (A-SP-49, A-F11-202) |
| 3.1.1.11 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | block progress of the PENDING row |
| 3.1.1.12 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | updated time of the row |
| 3.1.1.13 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable) (A-F11-204); Output: SessionRepository = Phase REPORTED |
| 3.1.1.14 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row; Output: ReportRepository = READY |
| 3.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary; LiveEngine wrote no rate because createFor failed, so this is the write of this session (A-F11-205) |
| 3.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 3.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 3.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; stored figures and replacements only |
| 3.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the figures, the term lines and the disclaimer (internal) | — | self |  | main-safe |
| 3.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; Output: ReportViewModel = Mode REPORT |

---

### 3.1.3 ReportSummary – Show Execution Rate and Delivery Coverage

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ReportSummary_UC_002<br>
**Description:** The SW shall compute and display in the report the Execution Rate, the number of blocks presented to at least 80% of their sentences and the mandatory phrase coverage of the session from the recorded milestone results, the recorded script progress and the recorded mandatory phrase events, and shall store the Execution Rate of the session.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Compute the Execution Rate From the Milestone Results

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_001<br>
**Description:** The report counts the milestones announced, the on-time "Xong" taps within 120 seconds, divides them, stores the rate and shows it as a percentage. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 10 non-repeating milestones and 1 repeating | 8 stored results | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 3,870 s<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 2. Read the milestones and their results | — | — | — | — | — | Read the milestones of the timeline<br>*Interface: TimelineRepository.items* | — | — | Return 11 milestones: 10 non-repeating at 300 to 3,300 s and 1 repeating every 900 s<br>*Interface: TimelineRepository.items* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the stored results of the milestones<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | Return 8 results: 7 "Xong" (6 within 120 s, 1 at 300 s after the milestone) and 1 "Bỏ qua"; 2 milestones have no result<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| 3. Compute the Execution Rate | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | 1. Return 10 milestones, 6 on time and the rate 0.6<br>2. Keep the non-repeating milestones announced, then test each tap against the 120 s limit (internal)<br>*Interface: ReportCalculator.executionFigures* | — | Compute the Execution Rate of the session<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Round the rate 0.6 half up to 60% (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the Execution Rate 60% (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the Execution Rate 60% with the other figures<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Execution Rate 60% | Mode REPORT | — | — | — | Report READY, rate 0.6 | — | Phase REPORTED | Milestones read | Results read | — | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_001

#### Sequence: LD_ReportSummary_UC_002_SQ_001 — Compute the Execution Rate from the milestone results   (Scenario: LD_ReportSummary_UC_002_SC_MAIN_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=TimelineRepository · P11=MilestoneResultRepository · P12=CheckpointStore · P13=TimeSource · P14=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; TimelineRepository = 10 non-repeating milestones and 1 repeating; MilestoneResultRepository = 8 stored results; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone; Output: TimelineRepository = Milestones read |
| 1.1.5 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps with the elapsed seconds; an unanswered milestone has no result; Output: MilestoneResultRepository = Results read |
| 1.1.6 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | total 10 (the repeating milestone is not counted); on time 6; a "Bỏ qua", the "Xong" 300 s late and the 2 unanswered milestones are not on time; rate 6 / 10 = 0.6 |
| 1.1.7.1 | ReportCalculator | ReportCalculator | Keep the non-repeating milestones announced, then test each tap against the 120 s limit (internal) | — | self |  | rule of A-F11-111; integer seconds |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with milestonesTotal 10, milestonesOnTime 6 and executionRate 0.6, the value that LiveEngine stores as `live_sessions.execution_rate` after `createFor` returns (A-SP-27) |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, rate 0.6 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored rate 0.6 is formatted, not recomputed |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Round the rate 0.6 half up to 60% (internal) | — | self |  | integer arithmetic on the stored counts: 6 of 10 |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the Execution Rate 60% (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Execution Rate 60%; Output: ReportViewModel = Mode REPORT |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Count the Blocks Presented to at Least 80% of Their Sentences

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_002<br>
**Description:** The handover carries the sentences presented per block; a block counts when at least 80% of its sentences were presented, and S11 shows N trên M block. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, script of 5 blocks, 14 of 20 sentences presented | No report row | — | Phase ENDED | No mandatory event | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session with the progress of 5 blocks: 14 of 20 sentences presented<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Compute the blocks presented | — | — | — | — | — | Read the mandatory phrase events of the session<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return 0 mandatory events in this example<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | 1. Return 3 blocks presented of 5<br>2. Count a block as presented when 5 x presented is at least 4 x its sentences, with blocks without sentences left out (internal)<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute the blocks presented from the block progress<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format the blocks line as 3 trên 5 block (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with blocks presented 3 of 5 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the blocks line 3 trên 5 block<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Blocks 3 trên 5 block | Mode REPORT | — | — | Hand-over with the block progress done | Report READY, blocks 3 of 5 | — | Phase REPORTED | — | — | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_002

#### Sequence: LD_ReportSummary_UC_002_SQ_002 — Count the blocks presented to at least 80% of their sentences   (Scenario: LD_ReportSummary_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, script of 5 blocks, 14 of 20 sentences presented; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = No mandatory event; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; block progress 4 of 4, 5 of 5, 5 of 6, 0 of 3, 0 of 2, built by LiveEngine from the sentences of the script and the farthest sentence read (A-F11-109, A-SP-44); Output: LiveEngine = Hand-over with the block progress done |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the block progress is kept in the row (JSON column) |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | status said, reminded or missed per phrase |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | block 3 has 5 of 6 sentences (83%): 5 x 5 >= 4 x 6, so it counts; blocks 4 and 5 have 0 presented and do not count; 3 presented of 5 |
| 1.1.6.1 | ReportCalculator | ReportCalculator | Count a block as presented when 5 x presented is at least 4 x its sentences, with blocks without sentences left out (internal) | — | self |  | rule of A-F11-112; integer arithmetic, no rounding |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with blocksPresented 3 and blocksTotal 5; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, blocks 3 of 5 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored counts are formatted |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format the blocks line as 3 trên 5 block (internal) | — | self |  | wording pattern "N trên M block" |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with blocks presented 3 of 5 (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Blocks 3 trên 5 block; Output: ReportViewModel = Mode REPORT |

##### 3.1.3.2.2 Compute the Mandatory Phrase Coverage

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_003<br>
**Description:** A phrase is required when it has an event or is in the handover status (not SAID counts as MISSED) and covered when it is SAID; S11 shows the covered number, the required number and the percentage. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | Events of 3 mandatory phrases | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Read the mandatory phrase events | — | — | — | — | — | Read the mandatory phrase events of the session<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return events of 3 phrases: TPBVSK phrase reminded and said, cosmetics phrase reminded and missed, the phrase for every session said<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — |
| 3. Compute the coverage | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | — | — | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | Return 2 covered of 3 required phrases<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute the mandatory phrase coverage<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 2 of 3 required phrases as 67%, rounded half up (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with coverage 2 of 3 and 67% (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the coverage 2 of 3 phrases, 67%<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Coverage 2 of 3, 67% | Mode REPORT | — | — | — | Report READY, coverage 2 of 3 | — | Phase REPORTED | Events read | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_003

#### Sequence: LD_ReportSummary_UC_002_SQ_003 — Compute the mandatory phrase coverage   (Scenario: LD_ReportSummary_UC_002_SC_ALTERNATE_002)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = Events of 3 mandatory phrases; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; the handover carries the status of the 3 mandatory phrases (EndedHandover.mandatoryStatus) |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | only the status and the time of each event; no phrase text is read; Output: ViolationRepository = Events read |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportRepository | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal) | — | self |  | TPBVSK phrase SAID, cosmetics phrase REMINDED → MISSED, the phrase for every session SAID (A-SP-49, A-F11-202) |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | required = the phrases of the handover status and of the events = 3; covered = SAID = 2; the phrase reminded then missed is not covered |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with mandatoryCovered 2 and mandatoryRequired 3; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, coverage 2 of 3 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored counts are formatted |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 2 of 3 required phrases as 67%, rounded half up (internal) | — | self |  | the report lists no single phrase |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with coverage 2 of 3 and 67% (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Coverage 2 of 3, 67%; Output: ReportViewModel = Mode REPORT |

##### 3.1.3.2.3 Count Only the Milestones Reached Before a Free Session Ended

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_004<br>
**Description:** Milestones later than the actual duration are left out of the total; the rate is computed on the milestones announced and stored. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED at the Free limit of 1,800 s | No report row | — | Phase ENDED | 6 non-repeating milestones | 3 stored results | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 1,800 s<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 60 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 2. Read the milestones and their results | — | — | — | — | — | Read the milestones of the timeline<br>*Interface: TimelineRepository.items* | — | — | Return 6 non-repeating milestones at 300, 600, 1,200, 1,500, 2,400 and 3,000 s<br>*Interface: TimelineRepository.items* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the stored results of the milestones<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | Return 3 "Xong" results within 120 s; the milestone at 1,500 s has no result<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| 3. Compute the rate on the milestones announced | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return 4 milestones, 3 on time and the rate 0.75<br>*Interface: ReportCalculator.executionFigures* | — | Compute the Execution Rate of the milestones announced<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 1,800 s as 30:00 against 3,600 s as 60:00, difference -30:00, and the rate 0.75 as 75% (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the Execution Rate 75% and 30:00 against 60:00 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the Execution Rate 75% and the durations<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Execution Rate 75%, 30:00 against 60:00 | Mode REPORT | — | — | — | Report READY, rate 0.75 | — | Phase REPORTED | Milestones read | Results read | — | — | — |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_004

#### Sequence: LD_ReportSummary_UC_002_SQ_004 — Count only the milestones reached before a Free session ended   (Scenario: LD_ReportSummary_UC_002_SC_ALTERNATE_003)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=TimelineRepository · P11=MilestoneResultRepository · P12=CheckpointStore · P13=TimeSource · P14=AppDispatchers
Input States: LiveEngine = Session ENDED at the Free limit of 1,800 s; ReportRepository = No report row; SessionRepository = Phase ENDED; TimelineRepository = 6 non-repeating milestones; MilestoneResultRepository = 3 stored results; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; ended by the Free limit of 30 minutes; the plan is not read by the report |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone; Output: TimelineRepository = Milestones read |
| 1.1.5 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps with the elapsed seconds; an unanswered milestone has no result; Output: MilestoneResultRepository = Results read |
| 1.1.6 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | actual 1,800 s: the milestones at 2,400 s and 3,000 s were never announced and are left out; total 4; on time 3; rate 3 / 4 = 0.75 |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with milestonesTotal 4, milestonesOnTime 3 and executionRate 0.75 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, rate 0.75 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored values are formatted |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format 1,800 s as 30:00 against 3,600 s as 60:00, difference -30:00, and the rate 0.75 as 75% (internal) | — | self |  | the total is 4, not 6 |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the Execution Rate 75% and 30:00 against 60:00 (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Execution Rate 75%, 30:00 against 60:00; Output: ReportViewModel = Mode REPORT |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Treat a Done Result at Exactly 120 Seconds as On Time

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_005<br>
**Description:** A "Xong" tap exactly 120 seconds after its milestone is on time and a tap 121 seconds after is not, giving 50%. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | 2 milestones | 2 stored results | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 1,800 s<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 2. Read the milestones and their results | — | — | — | — | — | Read the milestones of the timeline<br>*Interface: TimelineRepository.items* | — | — | Return 2 non-repeating milestones at 600 and 1,200 s<br>*Interface: TimelineRepository.items* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the stored results of the milestones<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | Return "Xong" at elapsed 720 s for the first and "Xong" at elapsed 1,321 s for the second<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| 3. Test the limit of 120 seconds | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return 2 milestones, 1 on time and the rate 0.5<br>*Interface: ReportCalculator.executionFigures* | — | Compute the Execution Rate of the session<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format the rate 0.5 as 50% (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the Execution Rate 50% (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the Execution Rate 50%<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Execution Rate 50% | Mode REPORT | — | — | — | Report READY, rate 0.5 | — | Phase REPORTED | — | Results read | — | — | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_005

#### Sequence: LD_ReportSummary_UC_002_SQ_005 — Treat a Done result at exactly 120 seconds as on time   (Scenario: LD_ReportSummary_UC_002_SC_EDGE_001)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=TimelineRepository · P11=MilestoneResultRepository · P12=CheckpointStore · P13=TimeSource · P14=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; TimelineRepository = 2 milestones; MilestoneResultRepository = 2 stored results; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone |
| 1.1.5 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps with the elapsed seconds; an unanswered milestone has no result; Output: MilestoneResultRepository = Results read |
| 1.1.6 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | tap 720 s - time 600 s = 120 s, inside the inclusive limit: on time; tap 1,321 s - time 1,200 s = 121 s: not on time; rate 1 / 2 = 0.5 |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with executionRate 0.5 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, rate 0.5 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored rate 0.5 is formatted |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format the rate 0.5 as 50% (internal) | — | self |  | 1 on-time milestone of 2 |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the Execution Rate 50% (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Execution Rate 50%; Output: ReportViewModel = Mode REPORT |

##### 3.1.3.3.2 Count a Block Presented at Exactly 80% of Its Sentences

###### 3.1.3.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_EDGE_002<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_006<br>
**Description:** A block with exactly 80% of its sentences presented counts, a block with 0 does not; S11 shows 2 trên 3 block. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, script of 3 blocks, 9 of 15 sentences presented | No report row | — | Phase ENDED | No mandatory event | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session with the progress of 3 blocks: 5 of 5, 4 of 5, 0 of 5<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Test the limit of 80 percent | — | — | — | — | — | Read the mandatory phrase events of the session<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return 0 mandatory events in this example<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return 2 blocks presented of 3<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute the blocks presented from the block progress<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format the blocks line as 2 trên 3 block (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with blocks presented 2 of 3 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the blocks line 2 trên 3 block<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Blocks 2 trên 3 block | Mode REPORT | — | — | — | Report READY, blocks 2 of 3 | — | Phase REPORTED | — | — | — | — |

###### 3.1.3.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_006

#### Sequence: LD_ReportSummary_UC_002_SQ_006 — Count a block presented at exactly 80% of its sentences   (Scenario: LD_ReportSummary_UC_002_SC_EDGE_002)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED, script of 3 blocks, 9 of 15 sentences presented; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = No mandatory event; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO; block progress built by LiveEngine (A-F11-109) |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the block progress is kept in the row |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | status said, reminded or missed per phrase |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | block 2: 4 of 5 = 80%: 5 x 4 = 20 is at least 4 x 5 = 20, so it counts; block 3: 0 of 5 does not count; 2 presented of 3 |
| 1.1.7 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.8 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.9 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with blocksPresented 2 and blocksTotal 3 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, blocks 2 of 3 |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the stored counts are formatted |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Format the blocks line as 2 trên 3 block (internal) | — | self |  | wording pattern "N trên M block" |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with blocks presented 2 of 3 (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Blocks 2 trên 3 block; Output: ReportViewModel = Mode REPORT |

##### 3.1.3.3.3 Show Not Applicable When the Timeline Has No Milestone

###### 3.1.3.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_EDGE_003<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_007<br>
**Description:** With 0 milestones the rate is not applicable, no value is stored as 0 and S11 does not show 0%. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | TimelineRepository | MilestoneResultRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED, end data saved | No report row | — | Phase ENDED | Only 1 repeating milestone | 0 stored results | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 1,500 s<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 2. Read the milestones | — | — | — | — | — | Read the milestones of the timeline<br>*Interface: TimelineRepository.items* | — | — | Return 1 repeating milestone every 900 s and no non-repeating milestone<br>*Interface: TimelineRepository.items* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the stored results of the milestones<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — | Return no result<br>*Interface: MilestoneResultRepository.resultsFor* | — | — | — |
| 3. Skip the division | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | Return 0 milestones and no rate (null)<br>*Interface: ReportCalculator.executionFigures* | — | Compute the Execution Rate of the session<br>*Interface: ReportCalculator.executionFigures* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Mark the Execution Rate as không áp dụng and never as 0% (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the Execution Rate not applicable (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the Execution Rate as không áp dụng with the other elements<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Execution Rate not applicable | Mode REPORT | — | — | — | Report READY, rate empty | — | Phase REPORTED | Milestones read | — | — | — | — |

###### 3.1.3.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_007

#### Sequence: LD_ReportSummary_UC_002_SQ_007 — Show not applicable when the timeline has no milestone   (Scenario: LD_ReportSummary_UC_002_SC_EDGE_003)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=TimelineRepository · P11=MilestoneResultRepository · P12=CheckpointStore · P13=TimeSource · P14=AppDispatchers
Input States: LiveEngine = Session ENDED, end data saved; ReportRepository = No report row; SessionRepository = Phase ENDED; TimelineRepository = Only 1 repeating milestone; MilestoneResultRepository = 0 stored results; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | time and repeat interval of each milestone; Output: TimelineRepository = Milestones read |
| 1.1.5 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor(sessionId) | String → List<MilestoneResult> | sync |  | the "Xong" and "Bỏ qua" taps with the elapsed seconds; an unanswered milestone has no result |
| 1.1.6 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.executionFigures(items, results, actualSeconds) | List<TimelineItem>, List<MilestoneResult>, Int → ExecutionFigures | sync |  | total 0: no division is done, so no division by zero; the rate is null, not 0 |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with executionRate empty (null): the Execution Rate stays empty, so LiveEngine stores no `execution_rate` and the KPI does not count a 0% session |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, rate empty |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; a null rate is shown as not applicable |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Mark the Execution Rate as không áp dụng and never as 0% (internal) | — | self |  | the other report elements are built as usual |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the Execution Rate not applicable (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Execution Rate not applicable; Output: ReportViewModel = Mode REPORT |

##### 3.1.3.3.4 Show Not Applicable When the Session Has No Mandatory Phrase Event

###### 3.1.3.3.4.1 Scenario-Components mapping

**Scenario ID:** LD_ReportSummary_UC_002_SC_EDGE_004<br>
**Sequence ID:** LD_ReportSummary_UC_002_SQ_008<br>
**Description:** With 0 mandatory phrase events the coverage is not applicable and S11 shows neither 0% nor 100%. Trigger: System

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportCalculator | LiveEngine | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, S11 not open | Not created | — | — | Session ENDED after 5 minutes, no mandatory phrase in the session rules | No report row | — | Phase ENDED | 0 mandatory phrase events | — | — | — |
| 1. Hand over the ended session | — | — | — | — | Hand over the ended session: 300 s<br>*Interface: ReportRepository.createFor* | 1. Create the report and move ENDED to REPORTED<br>2. Request the IO dispatcher for the Room work<br>*Incoming Interface: ReportRepository.createFor*<br>*Outgoing Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the handover as a PENDING row<br>*Interface: ReportDao.upsert* | Insert or replace the PENDING row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 2. Skip the division | — | — | — | — | — | Read the mandatory phrase events of the session<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | Return 0 events<br>*Interface: ViolationRepository.mandatoryEventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | — | — | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | Return 0 covered of 0 required phrases<br>*Interface: ReportCalculator.deliveryFigures* | — | Compute the mandatory phrase coverage<br>*Interface: ReportCalculator.deliveryFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| 4. Open S11 | Send the ScreenShown event of the session<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Ask for the report of the session<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.ensureReport* | — | — | — | 1. Return the stored report<br>2. Read the report row of the session<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the READY row<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Mark the mandatory coverage as không áp dụng, with no percentage (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with the mandatory coverage not applicable (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the coverage as không áp dụng with the other elements<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Coverage not applicable | Mode REPORT | — | — | — | Report READY, coverage not applicable | — | Phase REPORTED | No mandatory event | — | — | — |

###### 3.1.3.3.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportSummary_UC_002_SQ_008

#### Sequence: LD_ReportSummary_UC_002_SQ_008 — Show not applicable when the session has no mandatory phrase event   (Scenario: LD_ReportSummary_UC_002_SC_EDGE_004)
Participants: P1=System · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportCalculator · P6=LiveEngine · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: LiveEngine = Session ENDED after 5 minutes, no mandatory phrase in the session rules; ReportRepository = No report row; SessionRepository = Phase ENDED; ViolationRepository = 0 mandatory phrase events; ReportScreen = S10 shown, S11 not open; ReportViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | session reaches ENDED; the end flow builds the handover and opens S11 | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | called once at ENDED; main-safe; the work moves to Dispatchers.IO |
| 1.1.1 | ReportRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(IO); the figures later run on Default |
| 1.1.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED; the planned minutes give the target duration |
| 1.1.3 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | actual seconds, end time, block progress, mandatory status; the figures stay empty; the violation events are read and counted as in LD_ReportSummary_UC_001_SQ_001 |
| 1.1.4 | ReportRepository | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | status said, reminded or missed per phrase; Output: ViolationRepository = No mandatory event |
| 1.1.5 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.6 | ReportRepository | ReportRepository | Mark every phrase of the handover status that is not SAID (PENDING or REMINDED) as MISSED (internal) | — | self |  | the handover status is empty, because the rules of this session hold no mandatory phrase: nothing to mark (A-SP-49, A-F11-202) |
| 1.1.7 | ReportRepository | ReportCalculator | ReportCalculator.deliveryFigures(blocks, mandatory, status) | List<BlockProgress>, List<MandatoryEvent>, List<MandatoryStatus> → DeliveryFigures | sync |  | the handover status is empty and there is no mandatory event: required 0, so no division; the coverage is null, neither 0% nor 100% |
| 1.1.8 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.9 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.10 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with mandatoryRequired 0 |
| 2 | System | ReportScreen | navigate to route report(sessionId) after the end flow | — | async |  | Trigger: System; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId); thread=Main |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the stored READY row is returned and the report row is not written again |
| 2.1.1.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY, coverage not applicable |
| 2.1.2 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 2.1.3 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.4 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.5 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; 0 required phrases is shown as not applicable |
| 2.1.5.1 | ReportViewBuilder | ReportViewBuilder | Mark the mandatory coverage as không áp dụng, with no percentage (internal) | — | self |  | the other report elements are built as usual |
| 2.1.6 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with the mandatory coverage not applicable (internal) | — | self |  | main-safe |
| 2.1.7 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; the first frame within 2,000 ms of the opening (p95); 0 network requests; Output: ReportScreen = Coverage not applicable; Output: ReportViewModel = Mode REPORT |

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 ReportHistory – Review Session History and Violation Trend

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ReportHistory_UC_001<br>
**Description:** The SW shall list the sessions of the user that have ended with their key report figures, shall display the number of violations per hour of those sessions in chronological order as the violation trend, and shall open the report of a session chosen from the list from the records stored on the device.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Show the Session List and the Violation Trend

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_001<br>
**Description:** The user opens the history view; the stored reports are listed newest first with their figures and the violations per hour are shown oldest to newest. Trigger: Touch

| Step | ReportScreen | ReportViewModel | TrendBuilder | ReportRepository | ReportDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S11 shows the report of the last session | Ready | — | 5 REPORTED rows A to E | 5 rows of the owner | Owner id published | — | — |
| 1. Open the history view | Send the OpenHistory event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Read the owner id of the local records<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: AuthRepository.ownerId* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | Collect the stored reports of the owner<br>*Interface: ReportRepository.history* | — | 1. Map the rows of the owner to report summaries<br>2. Observe the report rows of the owner<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: ReportDao.observeAll* | Emit the 5 rows of the owner<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | — | — | Map each row to a report summary<br>*Interface: ReportDao.observeAll* | Deliver the report rows<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | Receive the summaries<br>*Interface: ReportRepository.history* | — | Deliver the list of report summaries<br>*Interface: ReportRepository.history* | — | — | — | — |
| 2. Build the list and the trend | — | Read the wall time for the age of each session<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the list and the trend<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the history list and the trend<br>*Interface: TrendBuilder.build* | 1. Return the list in the order E, D, C, B, A and 5 trend values<br>2. Order the entries by end time, newest first: E, D, C, B, A (internal)<br>*Interface: TrendBuilder.build* | — | — | — | — | — |
| ↳ | — | — | Divide the total by the hours: A 10.0, B 8.0, C 6.0, D 5.0, E 4.0 with one decimal, oldest first (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 3. Show the history view | — | Build ReportUiState: mode HISTORY with 5 entries and the trend 10.0, 8.0, 6.0, 5.0, 4.0 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the list E to A and the trend<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — |
| → Output State | List E D C B A with 90% 80% 70% 60% 40% and trend 10.0 8.0 6.0 5.0 4.0 | Mode HISTORY | List and trend built | 5 sessions stay REPORTED, nothing written | Rows read only | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_001

#### Sequence: LD_ReportHistory_UC_001_SQ_001 — Show the session list and the violation trend   (Scenario: LD_ReportHistory_UC_001_SC_MAIN_001)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=TrendBuilder · P5=ReportRepository · P6=ReportDao · P7=AuthRepository · P8=TimeSource · P9=AppDispatchers
Input States: ReportScreen = S11 shows the report of the last session; ReportViewModel = Ready; ReportRepository = 5 REPORTED rows A to E; ReportDao = 5 rows of the owner; AuthRepository = Owner id published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the history control on S11 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenHistory; thread=Main |
| 1.1.1 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | the flow collected at INIT after AppStartGate.await(); the query follows an owner change with flatMapLatest (A-F11-207) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | collector registered (architectural subscription); main-safe; no network |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.observeAll(ownerId) | String → Flow<List<ReportRow>> | sync |  | one Room query on the owner column; thread=Dispatchers.IO |
| 1.1.2.1.1 | ReportDao | ReportRepository | ReportDao.observeAll(ownerId) | String → List<ReportRow> | async |  | thread=Dispatchers.IO; Output: ReportDao = Rows read only |
| 2 | ReportRepository | ReportViewModel | ReportRepository.history(ownerId) | String → List<ReportSummary> | async |  | thread=Dispatchers.IO; A 3,600 s and 10 events 0.4, B 1,800 s and 4 events 0.6, C 5,400 s and 9 events 0.7, D 3,600 s and 5 events 0.8, E 7,200 s and 8 events 0.9; Output: ReportRepository = 5 sessions stay REPORTED, nothing written |
| 2.1 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of a session is tested against 12 months |
| 2.2 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | main-safe; at most 200 sessions |
| 2.3 | ReportViewModel | TrendBuilder | TrendBuilder.build(reports, nowMs) | List<ReportSummary>, Long → HistoryView | sync |  | list newest first by end time; rate shown as 90%, 80%, 70%, 60%, 40%; trend oldest first |
| 2.3.1 | TrendBuilder | TrendBuilder | Order the entries by end time, newest first: E, D, C, B, A (internal) | — | self |  | one entry per session; the stored rate is shown as a whole percent |
| 2.3.2 | TrendBuilder | TrendBuilder | Divide the total by the hours: A 10.0, B 8.0, C 6.0, D 5.0, E 4.0 with one decimal, oldest first (internal) | — | self |  | rule of A-F11-114; 0 divisions by zero; Output: TrendBuilder = List and trend built |
| 2.4 | ReportViewModel | ReportViewModel | Build ReportUiState: mode HISTORY with 5 entries and the trend 10.0, 8.0, 6.0, 5.0, 4.0 (internal) | — | self |  | main-safe; no record written |
| 2.5 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 1,000 ms of the tap (p95); 0 network requests; Output: ReportScreen = List E D C B A with 90% 80% 70% 60% 40% and trend 10.0 8.0 6.0 5.0 4.0; Output: ReportViewModel = Mode HISTORY |

##### 3.1.4.1.2 Open the Report of a Past Session

###### 3.1.4.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_MAIN_002<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_002<br>
**Description:** The user taps a reported session; its stored report is read without any write and shown with the stored Execution Rate and the disclaimer. Trigger: Touch

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | ReportRepository | ReportDao | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | History view shown | Mode HISTORY | — | Session C is REPORTED | Row of C stored | — | — |
| 1. Tap the session C | Send the OpenReport event of the session C<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Choose the read-only path because the entry of C is READY (internal)<br>*Interface: ReportViewModel.onEvent* | — | — | — | — | — |
| 2. Read the stored report | — | Collect the stored report of the session C<br>*Interface: ReportRepository.observe* | — | 1. Observe the row and map it to a report summary<br>2. Observe the report row of the session C<br>*Incoming Interface: ReportRepository.observe*<br>*Outgoing Interface: ReportDao.observe* | Emit the READY row of C<br>*Interface: ReportDao.observe* | — | — |
| ↳ | — | — | — | Map the row to a report summary<br>*Interface: ReportDao.observe* | Deliver the stored row<br>*Interface: ReportDao.observe* | — | — |
| ↳ | — | Receive the report<br>*Interface: ReportRepository.observe* | — | Deliver the stored report of C<br>*Interface: ReportRepository.observe* | — | — | — |
| ↳ | — | Cancel the observe collector after the first value (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 3. Build and show the report | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Format 5,400 s as 90:00 against 90:00 and the stored rate 0.7 as 70% (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with total 9, 2 terms, Execution Rate 70% and the disclaimer (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the report of C with the disclaimer<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — |
| 4. If the read fails | — | Catch the failure of the observe flow and build ReportUiState: mode ERROR with target REPORT (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render one error message and one retry button only<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — |
| → Output State | Report of C: 90:00 against 90:00, total 9, 70%, disclaimer | Mode REPORT | — | Session C stays REPORTED, 0 writes | Row read only | — | — |

###### 3.1.4.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_002

#### Sequence: LD_ReportHistory_UC_001_SQ_002 — Open the report of a past session   (Scenario: LD_ReportHistory_UC_001_SC_MAIN_002)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=ReportRepository · P6=ReportDao · P7=AppDispatchers · P8=TimeSource
Input States: ReportScreen = History view shown; ReportViewModel = Mode HISTORY; ReportRepository = Session C is REPORTED; ReportDao = Row of C stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the session C in the list | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenReport(sessionId of C); thread=Main |
| 1.1.1 | ReportViewModel | ReportViewModel | Choose the read-only path because the entry of C is READY (internal) | — | self |  | no ensureReport call, so no write is possible; the history collector stays open and keeps the list apart from the report (A-F11-209) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.observe(sessionId) | String → Flow<ReportSummary?> | sync |  | collector registered (architectural subscription); main-safe; first value only |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.observe(sessionId) | String → Flow<ReportRow?> | sync |  | thread=Dispatchers.IO |
| 1.1.2.1.1 | ReportDao | ReportRepository | ReportDao.observe(sessionId) | String → ReportRow? | async |  | thread=Dispatchers.IO; Output: ReportDao = Row read only |
| 2 | ReportRepository | ReportViewModel | ReportRepository.observe(sessionId) | String → ReportSummary? | async |  | thread=Dispatchers.IO; the collector receives the READY summary (90:00, total 9, rate 0.7 as stored) or the failure of the flow; Output: ReportRepository = Session C stays REPORTED, 0 writes |
| 2.1 | ReportViewModel | ReportViewModel | Check the result of the read-only collector (internal) | — | self | alt [the row is emitted] | every collector of a core Flow uses catch (A-F11-210) |
| 2.1.1 | ReportViewModel | ReportViewModel | Cancel the observe collector after the first value (internal) | — | self |  | the history collector stays open |
| 2.1.2 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 2.1.3 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 2.1.4 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; the figures and replacements stored at the creation are shown again; nothing is recomputed |
| 2.1.4.1 | ReportViewBuilder | ReportViewBuilder | Format 5,400 s as 90:00 against 90:00 and the stored rate 0.7 as 70% (internal) | — | self |  | the same values as when the report was first created |
| 2.1.4.2 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): cam kết 100% → nhiều khách phản hồi tích cực, trị dứt điểm → hỗ trợ cải thiện; no dictionary read |
| 2.1.5 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with total 9, 2 terms, Execution Rate 70% and the disclaimer (internal) | — | self |  | main-safe |
| 2.1.6 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 2,000 ms of the tap (p95); 0 writes to the report row and 0 state change; Output: ReportScreen = Report of C: 90:00 against 90:00, total 9, 70%, disclaimer; Output: ReportViewModel = Mode REPORT |
| 2.1.7 | — | — | — | — | — | else [the read throws] |  |
| 2.1.8 | ReportViewModel | ReportViewModel | Catch the failure of the observe flow and build ReportUiState: mode ERROR with target REPORT, one error message and one retry button (internal) | — | self |  | no figure; the retry repeats observe for this past session (A-F11-210) |
| 2.1.9 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; no partial report |
| 2.1.10 | — | — | — | — | — | end |  |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Create the Report of a Session Still in ENDED State From the History

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_003<br>
**Description:** The user taps a session that has no report yet; the report is created like at the end of the live session, S11 shows it and the list entry gets its total. Trigger: Touch

| Step | ReportScreen | ReportViewModel | ReportViewBuilder | TrendBuilder | ReportCalculator | ReportRepository | ReportDao | SessionRepository | ViolationRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | History view shown with session F listed | Mode HISTORY | — | — | — | Session F has a PENDING row | PENDING row of F | Phase ENDED | 6 events of severity 3 | — | — | — |
| 1. Tap the session F | Send the OpenReport event of the session F<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Choose the creation path because the entry of F is PENDING (internal)<br>*Interface: ReportViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Ask for the report of the session F<br>*Interface: ReportRepository.ensureReport* | — | — | — | 1. Complete the PENDING report<br>2. Read the report row of F<br>*Incoming Interface: ReportRepository.ensureReport*<br>*Outgoing Interface: ReportDao.find* | Return the PENDING row with 3,600 s<br>*Interface: ReportDao.find* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the session record<br>*Interface: SessionRepository.get* | — | Return the record: owner, 60 planned minutes, phase ENDED<br>*Interface: SessionRepository.get* | — | — | — | — |
| 2. Create the report | — | — | — | — | — | Read the violation events of the session<br>*Interface: ViolationRepository.eventsFor* | — | — | Return 6 events of severity 3<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | — | Request the Default dispatcher for the figures<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | — | — | Return the total 6 and the term entries<br>*Interface: ReportCalculator.violationFigures* | Count the events and rank the terms<br>*Interface: ReportCalculator.violationFigures* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the wall time for the created and updated times<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Write the phase REPORTED<br>*Interface: SessionRepository.updatePhase* | — | Accept the change ENDED to REPORTED<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | — | Store the READY row with the figures<br>*Interface: ReportDao.upsert* | Replace the PENDING row by the READY row<br>*Interface: ReportDao.upsert* | — | — | — | — | — |
| ↳ | — | Store the execution rate of the report in the run row<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | — | — | — | — | Keep the execution rate in the run row of the session<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | Read the wall time for the age of the session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| 3. Show the report | — | Request the Default dispatcher for the display model<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the display model of the report<br>*Interface: ReportViewBuilder.build* | 1. Format the figures and take the stored replacements<br>2. Take the matched text and the stored replacement of each listed term (internal)<br>*Interface: ReportViewBuilder.build* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode REPORT with 60:00 against 60:00, total 6 and the disclaimer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the report of F with the disclaimer<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| 4. Update the list | — | Read the wall time for the age of each session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the list and the trend<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | 1. Receive the summaries<br>2. Rebuild the list with the total of F<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: TrendBuilder.build* | — | Return the list with F READY and total 6<br>*Interface: TrendBuilder.build* | — | 1. Map the rows to report summaries<br>2. Deliver the updated list of summaries<br>*Incoming Interface: ReportDao.observeAll*<br>*Outgoing Interface: ReportRepository.history* | Deliver the changed rows of the owner<br>*Interface: ReportDao.observeAll* | — | — | — | — | — |
| → Output State | Report of F shown, list entry of F shows total 6 | Mode REPORT, list updated | — | — | — | Report READY | READY row of F | Phase REPORTED | Events unchanged | — | — | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_003

#### Sequence: LD_ReportHistory_UC_001_SQ_003 — Create the report of a session still in ENDED state from the history   (Scenario: LD_ReportHistory_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=ReportViewBuilder · P5=TrendBuilder · P6=ReportCalculator · P7=ReportRepository · P8=ReportDao · P9=SessionRepository · P10=ViolationRepository · P11=CheckpointStore · P12=TimeSource · P13=AppDispatchers
Input States: ReportScreen = History view shown with session F listed; ReportViewModel = Mode HISTORY; ReportRepository = Session F has a PENDING row; ReportDao = PENDING row of F; SessionRepository = Phase ENDED; ViolationRepository = 6 events of severity 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the session F in the list | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenReport(sessionId of F); thread=Main |
| 1.1.1 | ReportViewModel | ReportViewModel | Choose the creation path because the entry of F is PENDING (internal) | — | self |  | same entry as the retry of S11; the history collector stays open and keeps the list apart from the report (A-F11-209) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.ensureReport(sessionId) | String → Result<ReportSummary> | sync |  | main-safe; the creation is the same as at the end of the live session |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.find(sessionId) | String → ReportRow? | sync |  | thread=Dispatchers.IO |
| 1.1.2.2 | ReportRepository | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | the phase must be ENDED or REPORTED; REPORTED is written only when the phase is ENDED |
| 1.1.2.3 | ReportRepository | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | the other reads are as in LD_ReportSummary_UC_001_SQ_001; Output: ViolationRepository = Events unchanged |
| 1.1.2.4 | ReportRepository | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | pure computation off the IO threads |
| 1.1.2.5 | ReportRepository | ReportCalculator | ReportCalculator.violationFigures(events) | List<ViolationEvent> → ViolationFigures | sync |  | total 6 |
| 1.1.2.6 | ReportRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stored with the row |
| 1.1.2.7 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED is written first (only when the record read holds ENDED) and the READY row after it, both in withContext(NonCancellable), so a READY row always belongs to a REPORTED session (A-F11-204); the violation events are not changed; Output: SessionRepository = Phase REPORTED |
| 1.1.2.8 | ReportRepository | ReportDao | ReportDao.upsert(row) | ReportRow → Unit | sync |  | READY row with total 6; the row of F changes from PENDING to READY |
| 1.1.3 | ReportViewModel | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the summary (null without a milestone); the same value that LiveEngine writes after createFor, so a second write is harmless; in withContext(NonCancellable); a failed write is ignored and the next ensureReport writes it again (A-F11-205) |
| 1.1.4 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session, for the 12-month rule of the report (A-F11-206) |
| 1.1.5 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the display model is built off the Main thread |
| 1.1.6 | ReportViewModel | ReportViewBuilder | ReportViewBuilder.build(summary, nowMs) | ReportSummary, Long → ReportView | sync |  | main-safe; report of F: 60:00 against 60:00, total 6, with the stored replacements |
| 1.1.6.1 | ReportViewBuilder | ReportViewBuilder | Take the matched text and the stored replacement of each listed term (internal) | — | self |  | stored with the events when they were recorded (A-SP-49): the replacements stored with the listed terms of F; no dictionary read |
| 1.1.7 | ReportViewModel | ReportViewModel | Build ReportUiState: mode REPORT with 60:00 against 60:00, total 6 and the disclaimer (internal) | — | self |  | main-safe |
| 1.1.8 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 2,000 ms of the tap (p95); 0 network requests; Output: ReportScreen = Report of F shown, list entry of F shows total 6 |
| 2 | ReportDao | ReportRepository | ReportDao.observeAll(ownerId) | String → List<ReportRow> | async |  | the READY row of F reaches the open history collector; thread=Dispatchers.IO; Output: ReportDao = READY row of F |
| 2.1 | ReportRepository | ReportViewModel | ReportRepository.history(ownerId) | String → List<ReportSummary> | async |  | thread=Dispatchers.IO; Output: ReportRepository = Report READY |
| 2.1.1 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of each session, for the 12-month rule of the history |
| 2.1.2 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the list is rebuilt off the Main thread |
| 2.1.3 | ReportViewModel | TrendBuilder | TrendBuilder.build(reports, nowMs) | List<ReportSummary>, Long → HistoryView | sync |  | the entry of F shows total 6; the shown mode stays REPORT; Output: ReportViewModel = Mode REPORT, list updated |

#### 3.1.4.3 Edge Scenario

##### 3.1.4.3.1 Show a Single Session Without a Trend

###### 3.1.4.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_004<br>
**Description:** With one reported session the list has 1 entry and the trend has 1 value; no comparison or change indicator is shown. Trigger: Touch

| Step | ReportScreen | ReportViewModel | TrendBuilder | ReportRepository | ReportDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S11 shows the report of A | Ready | — | 1 REPORTED row A | 1 row of the owner | Owner id published | — | — |
| 1. Open the history view | Send the OpenHistory event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Read the owner id of the local records<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: AuthRepository.ownerId* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | Collect the stored reports of the owner<br>*Interface: ReportRepository.history* | — | 1. Map the rows of the owner to report summaries<br>2. Observe the report rows of the owner<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: ReportDao.observeAll* | Emit the 1 row of the owner<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | — | — | Map each row to a report summary<br>*Interface: ReportDao.observeAll* | Deliver the report rows<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | Receive the summaries<br>*Interface: ReportRepository.history* | — | Deliver the list of report summaries<br>*Interface: ReportRepository.history* | — | — | — | — |
| 2. Build the list and the trend | — | Read the wall time for the age of each session<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the list and the trend<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the history list and the trend<br>*Interface: TrendBuilder.build* | 1. Return 1 entry and 1 trend value without a change indicator<br>2. Keep 1 trend value 10.0 and set the change indicator off because a comparison needs 2 values (internal)<br>*Interface: TrendBuilder.build* | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode HISTORY with 1 entry and the trend 10.0 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render 1 entry and 1 trend value, no change indicator<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — |
| → Output State | 1 list entry, 1 trend value 10.0, no change indicator | Mode HISTORY | Change indicator off | Session A stays REPORTED | — | — | — | — |

###### 3.1.4.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_004

#### Sequence: LD_ReportHistory_UC_001_SQ_004 — Show a single session without a trend   (Scenario: LD_ReportHistory_UC_001_SC_EDGE_001)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=TrendBuilder · P5=ReportRepository · P6=ReportDao · P7=AuthRepository · P8=TimeSource · P9=AppDispatchers
Input States: ReportScreen = S11 shows the report of A; ReportViewModel = Ready; ReportRepository = 1 REPORTED row A; ReportDao = 1 row of the owner; AuthRepository = Owner id published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the history control on S11 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenHistory; thread=Main |
| 1.1.1 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | the flow collected at INIT after AppStartGate.await(); the query follows an owner change with flatMapLatest (A-F11-207) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | collector registered (architectural subscription); main-safe; no network |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.observeAll(ownerId) | String → Flow<List<ReportRow>> | sync |  | one Room query on the owner column; thread=Dispatchers.IO |
| 1.1.2.1.1 | ReportDao | ReportRepository | ReportDao.observeAll(ownerId) | String → List<ReportRow> | async |  | thread=Dispatchers.IO |
| 2 | ReportRepository | ReportViewModel | ReportRepository.history(ownerId) | String → List<ReportSummary> | async |  | thread=Dispatchers.IO; A 3,600 s and 10 events 0.4; Output: ReportRepository = Session A stays REPORTED |
| 2.1 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of the session is tested against 12 months |
| 2.2 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | main-safe; at most 200 sessions |
| 2.3 | ReportViewModel | TrendBuilder | TrendBuilder.build(reports, nowMs) | List<ReportSummary>, Long → HistoryView | sync |  | 1 entry, 1 trend value 10.0 violations per hour |
| 2.3.1 | TrendBuilder | TrendBuilder | Keep 1 trend value 10.0 and set the change indicator off because a comparison needs 2 values (internal) | — | self |  | 0 indicators of increase or decrease; Output: TrendBuilder = Change indicator off |
| 2.4 | ReportViewModel | ReportViewModel | Build ReportUiState: mode HISTORY with 1 entry and the trend 10.0 (internal) | — | self |  | main-safe; no record written |
| 2.5 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 1,000 ms of the tap (p95); Output: ReportScreen = 1 list entry, 1 trend value 10.0, no change indicator; Output: ReportViewModel = Mode HISTORY |

##### 3.1.4.3.2 Show Violation Data as Unavailable for a Session Older Than 12 Months

###### 3.1.4.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_005<br>
**Description:** A session older than 12 months keeps its date, duration and rate but its violation data is shown as unavailable instead of 0 and is left out of the trend. Trigger: Touch

| Step | ReportScreen | ReportViewModel | TrendBuilder | LocalDataManager | ReportRepository | ReportDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S11 shows the report of the last session | Ready | — | 12-month purge due | 3 REPORTED rows X, Y, Z | 3 rows of the owner | Owner id published | — | — |
| 0. Purge the old violation figures | — | — | — | Ask to purge the snapshots older than 12 months<br>*Interface: ReportRepository.purgeViolationSnapshots* | Purge the violation figures of the old snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — | — | — |
| ↳ | — | — | — | — | Clear the violation columns of the rows before the cutoff<br>*Interface: ReportDao.clearViolationFigures* | Clear the violation figures of X with one UPDATE<br>*Interface: ReportDao.clearViolationFigures* | — | — | — |
| 1. Open the history view | Send the OpenHistory event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Read the owner id of the local records<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: AuthRepository.ownerId* | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | Collect the stored reports of the owner<br>*Interface: ReportRepository.history* | — | — | 1. Map the rows of the owner to report summaries<br>2. Observe the report rows of the owner<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: ReportDao.observeAll* | Emit the 3 rows of the owner<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | — | — | — | Map each row to a report summary<br>*Interface: ReportDao.observeAll* | Deliver the report rows<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | Receive the summaries<br>*Interface: ReportRepository.history* | — | — | Deliver the list of report summaries<br>*Interface: ReportRepository.history* | — | — | — | — |
| 2. Apply the 12-month rule | — | Read the wall time for the age of each session<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the list and the trend<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the history list and the trend<br>*Interface: TrendBuilder.build* | 1. Return the list Z, Y, X and 2 trend values<br>2. Mark X as violation data unavailable and show its date, 60:00 and 50% (internal)<br>*Interface: TrendBuilder.build* | — | — | — | — | — | — |
| ↳ | — | — | Leave X out of the trend: Y 6.0 and Z 4.0 violations per hour (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode HISTORY with the list Z, Y, X and the trend 6.0, 4.0 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render the list with X unavailable and the trend of Y and Z<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | List Z Y X, X shows 60:00 and 50% and no violation number, trend 6.0 and 4.0 | Mode HISTORY | X unavailable and out of the trend | — | 3 sessions stay REPORTED | — | — | — | — |

###### 3.1.4.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_005

#### Sequence: LD_ReportHistory_UC_001_SQ_005 — Show violation data as unavailable for a session older than 12 months   (Scenario: LD_ReportHistory_UC_001_SC_EDGE_002)
Participants: P1=User · P2=System · P3=ReportScreen · P4=ReportViewModel · P5=TrendBuilder · P6=ReportRepository · P7=ReportDao · P8=AuthRepository · P9=LocalDataManager · P10=TimeSource · P11=AppDispatchers
Input States: ReportScreen = S11 shows the report of the last session; ReportViewModel = Ready; ReportRepository = 3 REPORTED rows X, Y, Z; ReportDao = 3 rows of the owner; AuthRepository = Owner id published; LocalDataManager = 12-month purge due
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LocalDataManager | the 12-month purge of F01 runs before the history is opened | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 1.1 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | cutoff = now minus 12 months (A-SP-40, A-F11-133); returns 1 changed snapshot, the one of X |
| 1.1.1 | ReportRepository | ReportDao | ReportDao.clearViolationFigures(cutoffMs) | Long → Int | sync |  | one Room UPDATE; X keeps its date, duration and Execution Rate; Output: ReportDao = Violation figures of X cleared |
| 2 | User | ReportScreen | tap the history control on S11 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenHistory; thread=Main |
| 2.1.1 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | the flow collected at INIT after AppStartGate.await(); the query follows an owner change with flatMapLatest (A-F11-207) |
| 2.1.2 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | collector registered (architectural subscription); main-safe; no network |
| 2.1.2.1 | ReportRepository | ReportDao | ReportDao.observeAll(ownerId) | String → Flow<List<ReportRow>> | sync |  | one Room query on the owner column; thread=Dispatchers.IO |
| 2.1.2.1.1 | ReportDao | ReportRepository | ReportDao.observeAll(ownerId) | String → List<ReportRow> | async |  | thread=Dispatchers.IO |
| 3 | ReportRepository | ReportViewModel | ReportRepository.history(ownerId) | String → List<ReportSummary> | async |  | thread=Dispatchers.IO; X ended 13 months ago, Y 2 months ago, Z 1 month ago; Output: ReportRepository = 3 sessions stay REPORTED |
| 3.1 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the cutoff is the wall time minus 12 months; X ended 13 months ago and is older than the cutoff |
| 3.2 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | main-safe; at most 200 sessions |
| 3.3 | ReportViewModel | TrendBuilder | TrendBuilder.build(reports, nowMs) | List<ReportSummary>, Long → HistoryView | sync |  | age by the end time of the session; no purge job is needed for this display |
| 3.3.1 | TrendBuilder | TrendBuilder | Mark X as violation data unavailable and show its date, 60:00 and 50% (internal) | — | self |  | retention of 12 months (§7.2); unavailable is shown as không có dữ liệu, never as 0 |
| 3.3.2 | TrendBuilder | TrendBuilder | Leave X out of the trend: Y 6.0 and Z 4.0 violations per hour (internal) | — | self |  | Y 3,600 s and 6 events, Z 1,800 s and 2 events; Output: TrendBuilder = X unavailable and out of the trend |
| 3.4 | ReportViewModel | ReportViewModel | Build ReportUiState: mode HISTORY with the list Z, Y, X and the trend 6.0, 4.0 (internal) | — | self |  | main-safe; no record written |
| 3.5 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 1,000 ms of the tap (p95); Output: ReportScreen = List Z Y X, X shows 60:00 and 50% and no violation number, trend 6.0 and 4.0; Output: ReportViewModel = Mode HISTORY |

##### 3.1.4.3.3 Skip the Rate for a Session With Zero Actual Duration

###### 3.1.4.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_006<br>
**Description:** A session with 0 actual seconds shows its violations per hour as not applicable, is left out of the trend and causes no division by zero. Trigger: Touch

| Step | ReportScreen | ReportViewModel | TrendBuilder | ReportRepository | ReportDao | AuthRepository | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S11 shows the report of the last session | Ready | — | 3 REPORTED rows P, Q, R | 3 rows of the owner | Owner id published | — | — |
| 1. Open the history view | Send the OpenHistory event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Read the owner id of the local records<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: AuthRepository.ownerId* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | Collect the stored reports of the owner<br>*Interface: ReportRepository.history* | — | 1. Map the rows of the owner to report summaries<br>2. Observe the report rows of the owner<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: ReportDao.observeAll* | Emit the 3 rows of the owner<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | — | — | Map each row to a report summary<br>*Interface: ReportDao.observeAll* | Deliver the report rows<br>*Interface: ReportDao.observeAll* | — | — | — |
| ↳ | — | Receive the summaries<br>*Interface: ReportRepository.history* | — | Deliver the list of report summaries<br>*Interface: ReportRepository.history* | — | — | — | — |
| 2. Skip the division for P | — | Read the wall time for the age of each session<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Request the Default dispatcher for the list and the trend<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | Build the history list and the trend<br>*Interface: TrendBuilder.build* | 1. Return 3 entries and 2 trend values<br>2. Mark the violations per hour of P as not applicable because its duration is 0 s, with no division (internal)<br>*Interface: TrendBuilder.build* | — | — | — | — | — |
| ↳ | — | — | Keep Q 6.0 and R 8.0 in the trend and leave P out (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Build ReportUiState: mode HISTORY with 3 entries and the trend 6.0, 8.0 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render 3 entries with P not applicable and a trend of 2 values<br>*Interface: ReportViewModel.uiState* | — | — | — | — | — | — |
| → Output State | 3 entries, P rate not applicable, trend 6.0 and 8.0 | Mode HISTORY | P out of the trend | 3 sessions stay REPORTED | — | — | — | — |

###### 3.1.4.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_006

#### Sequence: LD_ReportHistory_UC_001_SQ_006 — Skip the rate for a session with zero actual duration   (Scenario: LD_ReportHistory_UC_001_SC_EDGE_003)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=TrendBuilder · P5=ReportRepository · P6=ReportDao · P7=AuthRepository · P8=TimeSource · P9=AppDispatchers
Input States: ReportScreen = S11 shows the report of the last session; ReportViewModel = Ready; ReportRepository = 3 REPORTED rows P, Q, R; ReportDao = 3 rows of the owner; AuthRepository = Owner id published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the history control on S11 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenHistory; thread=Main |
| 1.1.1 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | the flow collected at INIT after AppStartGate.await(); the query follows an owner change with flatMapLatest (A-F11-207) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | collector registered (architectural subscription); main-safe; no network |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.observeAll(ownerId) | String → Flow<List<ReportRow>> | sync |  | one Room query on the owner column; thread=Dispatchers.IO |
| 1.1.2.1.1 | ReportDao | ReportRepository | ReportDao.observeAll(ownerId) | String → List<ReportRow> | async |  | thread=Dispatchers.IO |
| 2 | ReportRepository | ReportViewModel | ReportRepository.history(ownerId) | String → List<ReportSummary> | async |  | thread=Dispatchers.IO; P 0 s and 0 events, Q 3,600 s and 6 events, R 1,800 s and 4 events; Output: ReportRepository = 3 sessions stay REPORTED |
| 2.1 | ReportViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the age of each session is tested against 12 months |
| 2.2 | ReportViewModel | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | main-safe; at most 200 sessions |
| 2.3 | ReportViewModel | TrendBuilder | TrendBuilder.build(reports, nowMs) | List<ReportSummary>, Long → HistoryView | sync |  | the actual duration is tested before the division |
| 2.3.1 | TrendBuilder | TrendBuilder | Mark the violations per hour of P as not applicable because its duration is 0 s, with no division (internal) | — | self |  | 0 divisions by zero; không áp dụng |
| 2.3.2 | TrendBuilder | TrendBuilder | Keep Q 6.0 and R 8.0 in the trend and leave P out (internal) | — | self |  | the list still has 3 entries; Output: TrendBuilder = P out of the trend |
| 2.4 | ReportViewModel | ReportViewModel | Build ReportUiState: mode HISTORY with 3 entries and the trend 6.0, 8.0 (internal) | — | self |  | main-safe; no record written |
| 2.5 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 1,000 ms of the tap (p95); Output: ReportScreen = 3 entries, P rate not applicable, trend 6.0 and 8.0; Output: ReportViewModel = Mode HISTORY |

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Show an Error When the Session Records Cannot Be Read

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ReportHistory_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ReportHistory_UC_001_SQ_007<br>
**Description:** The read of the report rows fails; the history shows one error message and one retry button, no list and no trend, and no session state changes. Trigger: Touch

| Step | ReportScreen | ReportViewModel | ReportRepository | ReportDao | AuthRepository |
| --- | --- | --- | --- | --- | --- |
| Input State | S11 shows the report of the last session | Ready | 5 REPORTED rows, the read fails | Read fails | Owner id published |
| 1. Open the history view | Send the OpenHistory event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Read the owner id of the local records<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: AuthRepository.ownerId* | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* |
| ↳ | — | Collect the stored reports of the owner<br>*Interface: ReportRepository.history* | 1. Map the rows of the owner to report summaries<br>2. Observe the report rows of the owner<br>*Incoming Interface: ReportRepository.history*<br>*Outgoing Interface: ReportDao.observeAll* | Fail with a read exception: the rows cannot be read<br>*Interface: ReportDao.observeAll* | — |
| ↳ | — | — | Pass the exception through the history flow without an emission (internal)<br>*Interface: Not needed* | — | — |
| 2. Show the error | — | Catch the failure of the history flow and build ReportUiState: mode ERROR with target HISTORY, one error message, one retry button (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Expose the state of S11: loading, report, history or error<br>*Interface: ReportViewModel.uiState* | Render one error message and one retry button only<br>*Interface: ReportViewModel.uiState* | — | — | — |
| 3. Tap the retry button | Send the Retry event<br>*Interface: ReportViewModel.onEvent* | 1. Receive one user action of S11: open, open history, open a past report, retry<br>2. Collect the stored reports of the owner again<br>*Incoming Interface: ReportViewModel.onEvent*<br>*Outgoing Interface: ReportRepository.history* | Observe the rows again<br>*Interface: ReportRepository.history* | — | — |
| → Output State | One error message and one retry button, 0 list entries | Mode ERROR with retry | Read failed, 0 writes | Read failed | — |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ReportHistory_UC_001_SQ_007

#### Sequence: LD_ReportHistory_UC_001_SQ_007 — Show an error when the session records cannot be read   (Scenario: LD_ReportHistory_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=ReportScreen · P3=ReportViewModel · P4=ReportRepository · P5=ReportDao · P6=AuthRepository
Input States: ReportScreen = S11 shows the report of the last session; ReportViewModel = Ready; ReportRepository = 5 REPORTED rows, the read fails; ReportDao = Read fails; AuthRepository = Owner id published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ReportScreen | tap the history control on S11 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent OpenHistory; thread=Main |
| 1.1.1 | ReportViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | the flow collected at INIT after AppStartGate.await(); the query follows an owner change with flatMapLatest (A-F11-207) |
| 1.1.2 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | collector registered (architectural subscription); main-safe |
| 1.1.2.1 | ReportRepository | ReportDao | ReportDao.observeAll(ownerId) | String → Flow<List<ReportRow>> | sync |  | thread=Dispatchers.IO; the Room read fails; Output: ReportDao = Read failed |
| 1.1.2.2 | ReportRepository | ReportRepository | Pass the exception through the history flow without an emission (internal) | — | self |  | 0 summaries delivered; no partial list; Output: ReportRepository = Read failed, 0 writes |
| 1.1.3 | ReportViewModel | ReportViewModel | Catch the failure of the history flow and build ReportUiState: mode ERROR with target HISTORY, one error message, one retry button (internal) | — | self |  | 0 list entries and 0 trend values; the state of every session is unchanged; every collector of a core Flow uses catch (A-F11-210) |
| 1.1.4 | ReportViewModel | ReportScreen | ReportViewModel.uiState() | — → ReportUiState | async |  | thread=Main; within 1,000 ms of the tap |
| 2 | User | ReportScreen | tap the retry button on S11 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ReportScreen | ReportViewModel | ReportViewModel.onEvent(event) | ReportUiEvent → Unit | sync |  | UiEvent Retry; thread=Main; Output: ReportScreen = One error message and one retry button, 0 list entries |
| 2.1.1 | ReportViewModel | ReportRepository | ReportRepository.history(ownerId) | String → Flow<List<ReportSummary>> | sync |  | the read of the history is repeated; target HISTORY; Output: ReportViewModel = Mode ERROR with retry |
| 3 | — | — | — | — | — | ref [LD_ReportHistory_UC_001_SQ_001] | rows 1.1.2.1 to 2.5 of that sequence only (the Room read, the emission, the list, the trend and the state): the tap and the owner id read are not repeated; only the history is read, nothing is written |


## 3.2 Software Modes

The report has no mode of its own in the session table of SRS section 5.2; it works on the phases ENDED and REPORTED and on the two views of S11. The phase is written only through `SessionRepository.updatePhase` and only by `ReportRepository` (ENDED to REPORTED, A-SP-16). The plan (Free or Pro) is not a mode of this function: the figures count what was stored and nothing is asked from `EntitlementRepository` (A-F11-116). Every mode works offline and sends no network request.

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Report pending (ENDED) | The session has ended and the report is not stored yet | `LiveEngine` calls `ReportRepository.createFor` at ENDED, or S11 opens and `ensureReport` finds no READY row | The phase REPORTED and then the READY row are stored; or a read or a write fails (Report error) | The PENDING row keeps the handover (actual seconds, end time, block progress, mandatory status); one `Mutex` per session lets only one creation run (A-F11-119); S11 shows the loading state until the report is ready; the violation events are only read |
| Report ready (REPORTED, first display) | The report was just created and S11 shows it | The phase REPORTED is written and the READY row stored (A-F11-204) | The user leaves S11 or opens the history | `ReportViewBuilder` reads the stored figures and replacements; the violation data of a session older than 12 months is shown as unavailable (A-F11-206); the ViewModel writes the execution rate after `ensureReport` (A-F11-205); the disclaimer is shown in every display (A-F11-117); the session stays REPORTED |
| Past report (REPORTED, read only) | S11 shows the stored report of an older session | The user taps a READY entry of the history list | The user leaves S11 or goes back to the history | `ReportRepository.observe` only; 0 writes to the row and 0 phase change; the same figures and the same disclaimer as at the creation; the history collector stays open |
| Report error (Degraded) | The stored records cannot be read or written | A read of the events, the session or the row throws, or the phase or READY write fails, during `createFor` or `ensureReport`; or the read-only collector of a past report throws | The user taps the retry button and the creation or the read succeeds | One error message and one retry button; 0 figures, no partial report; the phase and the PENDING row are kept; `ensureReport` repeats the creation from that row, and for a past report the retry repeats `observe` (A-F11-118, A-F11-204, A-F11-210) |
| History | S11 lists the ended sessions and the violation trend | The user opens the history control of S11, or the route `report` has no session id, which is how the item "Lịch sử" of S03 opens it (A-SP-68, A-F11-208) | The user leaves S11 (opening a report only changes the shown mode) | One collector of `ReportRepository.history` for as long as S11 is shown, on the owner id of the flow collected at INIT (flatMapLatest); the list is newest first, the trend oldest first; a session older than 12 months or with 0 seconds is left out of the trend (A-F11-114); the list updates when a row changes (A-F11-207, A-F11-209) |
| History error (Degraded) | The report rows cannot be read | The history flow throws and the ViewModel catches it | The user taps the retry button and the read succeeds | One error message and one retry button; 0 list entries and 0 trend values; no session state is changed |
| Live session running | The session is LIVE, PAUSED_* or FALLBACK | LiveEngine publishes one of these phases | The session reaches ENDED | The report does nothing: no collector reads the events and no row is written before the handover |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers` (A-SP-18). The report is never on the hot path of the live session (300 ms from partial text to alert): it starts after ENDED and does no I/O on Main (A-F11-120).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | ReportScreen, ReportViewModel | Main dispatcher (`AppDispatchers.main`) | UI | Each UiEvent; each Flow emission of the report and of the history | `ReportUiState` | StateFlow with the ViewModel as single writer; a new report request cancels only the previous report request (the observe collector or the `ensureReport` call) and the history collector stays open while S11 is shown (A-F11-209); the retry repeats the same request |
| Default | ReportCalculator, ReportViewBuilder, TrendBuilder | Dispatchers.Default (`AppDispatchers.default`) | Normal | One creation of a report; one display model; one rebuild of the history list | The lists read from Room, copied to the calculation | Pure functions over immutable lists, so no lock is needed; the result returns to Main through the StateFlow |
| IO | ReportRepository, ReportDao | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | `createFor` at ENDED; `ensureReport` at the opening or the retry; the Flow of `observe` and `history`; `purgeViolationSnapshots` at the 12-month purge of F01 | Table `session_reports`; the tables read from F02, F06 and F08 | One `Mutex` per session id around the creation, so `createFor` and `ensureReport` never run twice together; `upsert` replaces the row by session id, so a repeated creation is harmless; the phase write and the READY write run in `withContext(NonCancellable)` (A-F11-204); `clearViolationFigures` is one Room UPDATE statement, atomic, on rows that ended more than 12 months ago, which no `createFor` or `ensureReport` writes; Room transactions per call |

## 3.4 Resource Usage

The SRS gives no CPU or RAM requirement for this function; the constraints are LD_NFR_PERFORMANCE_211 (report within 2,000 ms p95), LD_NFR_PERFORMANCE_212 (history within 1,000 ms p95), the CPU constraint of SRS 5.1.1 and the Room usage of SRS 5.4.1. The numbers below are one estimate, recorded as A-F11-123 and not yet measured ("chưa đo"), for a 2019 mid-range phone with 3 GB RAM, a session of 120 minutes with 200 violation events and a history of 200 sessions.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | ReportScreen, ReportViewModel | 6 | 1 | 10 | LD_NFR_PERFORMANCE_211 and LD_NFR_PERFORMANCE_212 (ASSUMPTION A-F11-123) | `ReportUiState` with at most 200 history entries and 3 term lines; the peak is the first frame of a report |
| 2 | Default | ReportCalculator, ReportViewBuilder, TrendBuilder | 3 | 0 | 15 | SRS 5.1.1: figures within 2,000 ms and list within 1,000 ms (A-F11-124) | Grouping of 200 events and 30 milestones, or the trend of 200 sessions; each run lasts less than 50 ms |
| 3 | IO | ReportRepository, ReportDao | 4 | 0 | 12 | SRS 5.4.1: Room usage; budget of 800 ms for the reads (A-F11-124) | Reads of at most 200 events, 30 mandatory events, 30 milestones and one row; the history reads up to 200 rows of `session_reports` |
| 4 | Total | All components of the function | 13 | 1 | 15 | LD_NFR_PERFORMANCE_211 and LD_NFR_PERFORMANCE_212 | Steady values are summed; Peak values are not summed (the maximum is shown) because S11 shows one view at a time, the report or the history; the work lasts seconds, so battery and network are 0 |
