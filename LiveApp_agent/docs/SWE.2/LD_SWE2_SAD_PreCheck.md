Software Architectural Design

PreCheck

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 4 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: the start gate is asked by LiveEngine.beginPrecheck; S07 hosts the panel through ScriptEditorScreen<br>Section 2: remove the phase write and the gate call of PreCheckViewModel; add the dialog hosting (PreCheckPanel.renderGateDialog, GateDialogCallback) and the consumer rows of LiveEngine.beginPrecheck and PreLiveViewModel; PanicTextComposer replaces PanicController as the caller of scanText<br>Section 3: rewrite the 7 scenarios of UC_004 for the single start flow; update the software modes | Alignment with decisions A-SP-26..A-SP-42 (A-SP-28, A-SP-38) | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: a scan that cannot run is never read as clean; the gate dialog is shown from state and every way out of it has an event<br>Section 2: add AppDispatchers and AppStartGate; `scanText` returns `Result`; `RuleIndexHolder.ensure` returns `Result` and waits for the start gate; add `RuleIndexHolder.changes`, `PreCheckPanel.markTransformation` and `PreLiveViewModel.uiState`; remove the scan triggers for opening S07 and for the gate; add the not-checked state, `GateDialogDismissed` and the string keys of the skipped fixes<br>Section 3: rewrite 12 sequences (INIT, UC_001 SQ_002, SQ_012, UC_002 SQ_002, SQ_004, UC_003 SQ_002, UC_004 SQ_001, SQ_002, SQ_003, SQ_004, SQ_006, SQ_007) and adjust the wording of the other sequences that call `RuleIndexHolder.ensure` or describe a save (UC_001 SQ_003..SQ_005, SQ_007, SQ_008, SQ_011, UC_003 SQ_001, SQ_003); update the software modes and the concurrency model | 2026-12-21 PROP-02 and review fixes (A-SP-48, A-SP-51, A-SP-63; 15 review findings) | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 PROP-03<br>M4: a dictionary row that a personal keyword raised stays a dictionary entry: its popover keeps the reason, the policy source, the replacement and the replace button, plus the label "từ do bạn thêm"; the popover of a hit of source PERSONAL looks the entry up (LD_PreLiveCheck_UC_002_SQ_003) | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 PreLiveCheck – Scan and Mark Script](#312-prelivecheck--scan-and-mark-script)
    - [3.1.3 PreLiveCheck – Review and Replace Flagged Phrase](#313-prelivecheck--review-and-replace-flagged-phrase)
    - [3.1.4 PreLiveCheck – Warn and Insert Missing Mandatory Phrase](#314-prelivecheck--warn-and-insert-missing-mandatory-phrase)
    - [3.1.5 PreLiveCheck – Confirm Start Live With Unresolved Findings](#315-prelivecheck--confirm-start-live-with-unresolved-findings)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F04 PreCheck of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of PreCheck: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 4 usecases and 27 scenarios of its SRS. PreCheck is the pre-live safety net of the app. While the user prepares the script on S07 it scans every block on the device, marks the phrases of the effective rules by severity, shows the reason, the policy source and the replacement of a marked phrase, replaces one tapped occurrence with one tap, warns when the TPBVSK mandatory sentence is missing and inserts it with one tap, and decides whether the start of the live session needs a confirmation.

Design rules that govern the implementation:
- The scan runs only on the device and works offline: PreCheck sends no network request and calls no Edge Function. It uses the same matcher as the live guardian (BR-006); PreCheck never matches text itself and takes severity, offsets and replacement from the `MatchHit` list.
- A scan that cannot run is never read as clean: when the rule index cannot be built, or is not Ready within 3 s (a design budget, not measured), `scanText` returns a failure `IndexNotReady`, `scanSession` publishes a report marked as not checked, and `gate` answers BLOCKED; every caller shows "chưa kiểm" (A-SP-51, A-F04-203).
- The findings of a scan are held in RAM only and are rebuilt by the next scan (BR-004): no violation event, no transcript and no script text is written. The only record PreCheck writes is one technical log line per confirmed override that holds counts and a short code, never script text or phrases.
- The scan of a script of up to 300 sentences must reach the first frame with the marks within 500 ms at p95, measured from the scan start and without the debounce wait and the index load (LD_NFR_PERFORMANCE_141); no database or network call sits on Main.
- The start gate of FR-PRE-004 is decided only by `PreCheckService.gate`. Following the shared decisions A-SP-12 and A-SP-28 the gate is asked by `LiveEngine.beginPrecheck` (F10) when the user taps "Bắt đầu" on S08, and `LiveEngine.beginPrecheck` is the only writer of READY to PRECHECK; PreCheck draws the confirmation dialog that is shown over S08 while the state `gateDialog` of F10 is set (a rotation draws it again), records the override, and every way out of the dialog (continue, back, dismiss) gives a result event to F10, which clears `busy` (A-SP-63, A-F04-212). The rule index is loaded when S07 opens, within 1 s. The SRS wording that places the gate on the button "Bắt đầu Live" of S07 is realized by the same call (A-F04-111, A-F04-125, A-F04-215, Q-spec-F04-16); the change request SRS-CR-01 asks the SRS to say S08 at the next SWE.1 update, until then the SRS wording stays as it is.
- Two places differ from the SRS wording and are recorded as change requests, not as edits of the SRS: the SRS asks for the red mark 300 to 350 ms after the last keystroke, but the script editor of F02 stores a block only when the user taps Save, so the marks come from the stored script and the 300 ms debounce runs after the save while typed text gets the inline hint only (A-F04-205, SRS-CR-02, Q-spec-F04-17); and the SRS has no scenario for a tap on "Bắt đầu" on S08 while S07 is not open, which the gate serves by an on-demand scan (A-F04-208, SRS-CR-03, Q-spec-F04-18).
- The panel never states or implies that a script complies with a platform policy or the law (BR-005); a mark is a hint, and the popover of a personal keyword that matches no dictionary row shows the label "từ do bạn thêm" only. A dictionary row that a personal keyword raised stays a dictionary entry: its popover keeps the reason, the policy source, the replacement and the replace button and adds the label (PROP-03/M4).
- The hard constraints C-1 to C-4 are not touched: PreCheck calls no AI service, takes no payment, uses no microphone and reads no data of other apps.

## 1.2 Scope
The SAD covers the usecases LD_PreLiveCheck_UC_001 (scan and mark the script, 12 scenarios), UC_002 (review and replace a flagged phrase, 4 scenarios), UC_003 (warn and insert the missing mandatory phrase, 4 scenarios) and UC_004 (confirm the start with unresolved findings, 7 scenarios). It also covers the non-functional requirement LD_NFR_PERFORMANCE_141 (500 ms at p95 for a scan of 300 sentences) and the source requirements FR-PRE-001 to FR-PRE-004, AC-PRE-002, BR-004, BR-005 and PROP-01/C1 and C2.

Components in scope (MAIN): PreCheckService (owner of the shared port SP-12), ScanScheduler, RuleIndexHolder and ScriptScanner in module `live-engine`; PreCheckFixer, PreCheckViewModel and PreCheckPanel in module `ui`. The panel is the pre-check layer of S07 and also draws the confirmation dialog of the start; the editor shell of S07 belongs to SessionSetup, whose `ScriptEditorScreen` embeds `PreCheckPanel` with one call (A-SP-38).

Boundary with other functions and systems:
- TextMatcher (F05) supplies the matcher and the effective-rules resolver; PreCheck builds and holds its own rule index (A-SP-04) and never edits the rule models.
- SessionSetup (F02) owns the sessions, the scripts and the editor of S07: PreCheck reads blocks and the session phase, receives the saved-script event, writes only DRAFT to READY, and saves a fixed block only through the script editor of F02.
- DictionarySync (F12) owns the dictionary (snapshot, active version and entry by id), BillingEntitlement (F13) the plan, AppSettings (F14) the personal keywords, AccountPrivacy (F01) the technical log; PreCheck reads or appends through their ports and owns none of their data.
- LiveSessionLifecycle (F10) owns the start flow of S08 (`PreLiveViewModel`, `LiveEngine.beginPrecheck`, the only writer of READY to PRECHECK, A-SP-28) and the checklist S09; the live guardian (F08) holds a separate index in LIVE and is not called by PreCheck. TimelineScreen (F06) shows the confirmation dialog of PreCheck while the state `gateDialog` of F10 is set and sends every result of the dialog back to F10.
- Core (coordinator): `AppStartGate` tells the rule holder that the plan and the personal keywords are loaded, and `AppDispatchers` supplies the dispatchers. PreCheck reads no live state and never injects `LiveEngine`; the only edge between the two is `LiveEngine` calling `PreCheckService.gate` (A-SP-48, A-F04-201).
- No Edge Function, no Supabase call, no Google Play, no AI provider and no Android framework API is used by the Domain components; the Compose layer uses the standard UI toolkit.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Pre-check | The scan of the written script on the device before the live session, with marks, warnings and the start gate |
| 2 | Scan | One pass of the matcher over all blocks of the script and one coverage measurement of each mandatory phrase |
| 3 | Mark | The visual style of a flagged phrase by severity: red background (severity 3), yellow background (severity 2), grey-yellow underline (severity 1) |
| 4 | Severity | The level 1 to 3 of a dictionary term or a personal keyword; level 3 blocks the start unless the user confirms |
| 5 | Mandatory phrase | The sentence that a TPBVSK script must contain; it counts as present only when all its syllables are found (100% coverage) |
| 6 | TPBVSK | Thực phẩm bảo vệ sức khỏe (dietary supplement), the product category that requires the mandatory sentence |
| 7 | Rule index | The in-memory structure of the effective rules built by the matcher; PreCheck holds its own copy while S07 is open |
| 8 | Debounce | The wait of 300 ms after the last user edit before a scan; each new edit restarts it |
| 9 | Held scan | A scan that waits, with no mark and no error, until the rule index is Ready |
| 10 | Gate (FR-PRE-004) | The decision at the start: ALLOWED, BLOCKED (confirmation needed) or OVERRIDDEN (the user confirmed) |
| 11 | Override | The user's confirmation to start although severity 3 phrases remain or the mandatory sentence is missing; one technical log line records it |
| 12 | Popover | The small panel next to a marked phrase with the reason, the policy source, the replacement and the replace button |
| 13 | Personal keyword | A phrase added by the owner with an optional level; it is marked like a term and labelled "từ do bạn thêm" |
| 14 | DRAFT / READY / PRECHECK | Session phases: the script is not scanned yet / scanned and editable / the pre-live checklist is open |
| 15 | UiState / UiEvent / UiEffect | The state exposed by a ViewModel as a StateFlow / the user action sent to it with `onEvent` / a one-shot effect such as navigation |
| 16 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 17 | p95 | The 95th percentile of the measured times |
| 18 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 19 | Main-safe | A function that can be called from the Main dispatcher without blocking it |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-PRE-001 to FR-PRE-004, AC-PRE-002, BR-004, BR-005, BR-006, BR-007, PROP-01/C1, PROP-01/C2) |
| 2 | LD_SWE1_PreCheck_SRS.md | - | SWE.1 requirements of this function: 4 usecases, 27 scenarios |
| 3 | PreCheck_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q25 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | PreCheck_QA_Log.md | - | SWE.2 assumptions (A-F04-nnn) and open questions of this SAD |
| 7 | LD_SWE2_SAD_TextMatcher.md | 1.0.0 | SAD of F05: the matcher, the index and the resolver that PreCheck calls |
| 8 | LD_SWE2_SAD_SessionSetup.md | - | SAD of F02: script editor, script and session repositories used by PreCheck |
| 9 | LD_SWE2_SAD_AccountPrivacy.md | - | SAD of F01: technical log store used for the override line |
| 10 | Android Developers: Kotlin coroutines on Android | - | Dispatchers and structured concurrency for the scan and the collectors |
| 11 | Android Developers: StateFlow and SharedFlow | - | Flows used for the report, the phase, the saved events and the UiState |
| 12 | LD_SWE2_SAD_LiveSessionLifecycle.md | - | SAD of F10: the start flow (`PreLiveViewModel`, `LiveEngine.beginPrecheck`) that calls the gate and opens the dialog (A-SP-28) |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F04-nnn` in `docs/SWE.2/QA/PreCheck_QA_Log.md`, the shared ports carry the `A-SP-nn` of the shared ports log, and the interfaces that belong to other functions and are not yet in `shared_ports.md` are open questions `Q-if-F04-nn`.

Section 3 gives the dynamic architecture: for the initialization and for each of the 27 scenarios of the 4 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-PreCheck-01 — Pre-check scan, marks, one-tap fixes and start gate (modules `live-engine` and `ui`)

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-PRECHECK | PreCheckPanel | UI | Compose Composable | Vẽ đánh dấu, popover, cảnh báo câu bắt buộc trên lớp tiền kiểm của S07 và hộp xác nhận bắt đầu do màn chủ (S08) gọi, trả kết quả qua callback (F04) | CMP-UI-PRECHECKVM, CMP-UI-TIMELINE |
| CMP-UI-PRECHECKVM | PreCheckViewModel | Presentation | Hilt ViewModel | Giữ UiState của lớp tiền kiểm S07 và của hộp xác nhận bắt đầu, đổi UiEvent thành lệnh quét, thay thế, chèn câu, dựng nội dung hộp và ghi override; không gọi cổng và không ghi pha (F04) | CMP-LIVE-PRE, CMP-UI-PRE-FIX, CMP-CORE-SESS, CMP-CORE-TIME |
| CMP-UI-SES-SCRIPTVM | ScriptEditorViewModel | Presentation | Hilt ViewModel | Khung biên tập S07 của F02; giữ văn bản đang gõ, gọi quét văn bản đang gõ để gợi ý trong dòng (không lưu) và lưu block khi người dùng bấm Lưu | CMP-LIVE-PRE, CMP-UI-SES-SCREDIT |
| CMP-UI-PRE-FIX | PreCheckFixer | Domain | Kotlin use case (pure edit) | Thay đúng chỗ được chạm hoặc chèn câu bắt buộc vào block rồi lưu qua trình biên tập của F02 (F04) | CMP-CORE-SCRIPT, CMP-CORE-SESS, CMP-UI-SES-SCREDIT |
| CMP-UI-SES-SCREDIT | ScriptEditor | Domain | Kotlin use case (pure) | Đường ghi kịch bản duy nhất của F02: lưu văn bản block đã sửa | CMP-CORE-SCRIPT |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin service | Chủ cổng SP-12: giữ báo cáo quét của phiên đang mở, kích hoạt quét, chuyển DRAFT sang READY, quyết định cổng bắt đầu và ghi override (F04) | CMP-LIVE-PRE-SCHED, CMP-LIVE-PRE-IDX, CMP-LIVE-PRE-SCAN, CMP-CORE-SCRIPT, CMP-CORE-SESS, CMP-DICT, CMP-MATCH, CMP-CORE-ACC-TECHLOG, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-LIVE-PRE-SCHED | ScanScheduler | Domain | Kotlin component (coroutine timer) | Quyết định lúc quét: sửa tay chờ 300 ms và khởi động lại, các nguồn khác quét ngay, chỉ giữ một yêu cầu chờ | CMP-CORE-DISP |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | Domain | Kotlin component | Chờ cổng khởi động, nạp luật hiệu lực và dựng chỉ mục khi mở S07 (tối đa 3 giây), báo khi từ điển, gói hoặc từ khóa riêng đổi, giải phóng khi đóng | CMP-DICT, CMP-BILL-ENT, CMP-CORE-PKW, CMP-CORE-SESS, CMP-MATCH-RULES, CMP-MATCH, CMP-CORE-ASG, CMP-CORE-DISP |
| CMP-LIVE-PRE-SCAN | ScriptScanner | Domain | Kotlin component (pure) | Quét từng block bằng bộ so khớp, đo độ phủ câu bắt buộc trên cả kịch bản và lập báo cáo | CMP-MATCH |
| CMP-UI-CLK-COMPOSE | PanicTextComposer | Domain | Kotlin use case | Use case của trình soạn panic trên S07 (F09); gọi quét văn bản panic do người dùng nhập | CMP-LIVE-PRE |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine | Máy trạng thái phiên của F10; hỏi cổng FR-PRE-004 trong beginPrecheck và là bên duy nhất ghi READY sang PRECHECK (A-SP-28) | CMP-LIVE-PRE, CMP-CORE-SESS |
| CMP-UI-PRELIVEVM | PreLiveViewModel | Presentation | Hilt ViewModel | ViewModel luồng bắt đầu của F10: nhận StartRequested và GateDialogResult, gọi LiveEngine.beginPrecheck, giữ gateDialog và busy trong UiState (gỡ busy khi hộp hủy) và phát effect điều hướng | CMP-LIVE-ENGINE |
| CMP-UI-TIMELINE | TimelineScreen | UI | Compose Screen | Màn S08 của F06: nút Bắt đầu gửi StartRequested, vẽ hộp xác nhận của F04 khi gateDialog của F10 được đặt và gửi mọi kết quả của hộp về F10 | CMP-UI-PRELIVEVM, CMP-UI-PRECHECK |
| CMP-UI-SES-SCRIPT | ScriptEditorScreen | UI | Compose Screen | Khung biên tập S07 của F02; nhúng lớp tiền kiểm của F04 bằng một lệnh gọi có sessionId (A-SP-38) | CMP-UI-PRECHECK |
| CMP-MATCH | Matcher | Domain | Kotlin facade (pure) | Dựng chỉ mục, quét văn bản đã viết, đo độ phủ câu bắt buộc, báo trạng thái chỉ mục (F05) | — |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Kotlin component (pure) | Tính luật hiệu lực của phiên và hợp nhất từ khóa riêng (F05) | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room) | Cấp snapshot từ điển, phiên bản hiện hành và từng mục theo mã (F12) | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Cấp gói Free hoặc Pro của chủ phiên (F13) | — |
| CMP-CORE-PKW | PersonalKeywordStore | Data | Store (Room; local only) | Cấp từ khóa riêng của chủ hiện tại, không rời máy (F14) | — |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Cấp block của kịch bản, ghi block và phát sự kiện đã lưu (F02) | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Cấp bản ghi, cấu hình và pha của phiên, ghi pha mới (F02) | — |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) | Giữ dòng nhật ký kỹ thuật 30 ngày, không chứa nội dung người dùng (F01) | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cấp giờ hiện tại cho dấu thời gian của báo cáo và của mục override (Core) | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cấp dispatcher Default cho quét, chỉ mục và bộ đếm, dispatcher IO cho việc ghi log (Core) | — |
| CMP-CORE-ASG | AppStartGate | Core | Kotlin singleton | Báo khi chủ phiên, gói và từ khóa riêng đã nạp; trả ngay khi sẵn sàng, tối đa 2 giây (Core) | — |

#### Component Relationships: CM-PreCheck-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent | sync | UI gửi mọi thao tác của người dùng trên S07 dưới dạng UiEvent |
| R-02 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState, PreCheckViewModel.effects | event | StateFlow đẩy UiState về UI và kênh hiệu ứng một lần |
| R-03 | PreCheckViewModel | PreCheckService | PreCheckService.open, PreCheckService.close, PreCheckService.scanSession, PreCheckService.explain, PreCheckService.recordOverride | sync | Mở và đóng phiên tiền kiểm, quét khi mở S07, tra lý do, ghi override |
| R-04 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport | event | Flow báo cáo quét mới nhất của phiên |
| R-05 | PreCheckViewModel | PreCheckFixer | PreCheckFixer.replaceOccurrence, PreCheckFixer.insertMandatory | sync | Thay một chỗ được chạm hoặc chèn câu bắt buộc |
| R-06 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase | event | Flow pha phiên để bật nút bắt đầu từ READY |
| R-07 | ScriptEditorViewModel | PreCheckService | PreCheckService.scanText | sync | F02 quét văn bản đang gõ (chưa lưu) để gợi ý trong dòng; kết quả là Result, thất bại là "chưa kiểm", không lưu gì (A-SP-51) |
| R-08 | PanicTextComposer | PreCheckService | PreCheckService.scanText | sync | F09 quét văn bản của nút panic tùy chỉnh khi lưu ở trình soạn S07; Result thất bại là "chưa kiểm", không bao giờ là PASSED (A-SP-51) |
| R-09 | LiveEngine | PreCheckService | PreCheckService.gate | sync | F10 hỏi cổng FR-PRE-004 trong LiveEngine.beginPrecheck (A-SP-28) |
| R-10 | PreCheckService | ScanScheduler | ScanScheduler.submit, ScanScheduler.takePending, ScanScheduler.reset | sync | Gửi yêu cầu quét, lấy yêu cầu đang chờ khi hỏi cổng, xóa khi đóng |
| R-11 | ScanScheduler | PreCheckService | ScanScheduler.due | event | Flow các yêu cầu quét đã đến hạn |
| R-12 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure, RuleIndexHolder.current, RuleIndexHolder.release | sync | Lấy luật và chỉ mục (chờ đến khi sẵn sàng, tối đa 3 giây, trả Result), đọc không chờ, giải phóng |
| R-13 | PreCheckService | ScriptScanner | ScriptScanner.scan | sync | Dựng báo cáo từ block và chỉ mục |
| R-14 | PreCheckService | ScriptRepository | ScriptRepository.blocks | sync | Đọc block của kịch bản trước mỗi lần quét |
| R-15 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents | event | SharedFlow báo kịch bản hoặc block vừa được lưu |
| R-16 | PreCheckService | SessionRepository | SessionRepository.get, SessionRepository.updatePhase | sync | Đọc pha phiên và ghi DRAFT sang READY sau lần quét đầu |
| R-17 | PreCheckService | DictionaryStore | DictionaryStore.entry | sync | Tra lý do và nguồn chính sách theo mã mục |
| R-18 | PreCheckService | Matcher | Matcher.scanWritten | sync | Quét văn bản gõ dở của F02 và F09 bằng chỉ mục đang giữ |
| R-19 | PreCheckService | TechLogStore | TechLogStore.append | async | Ghi một dòng nhật ký override, không chờ kết quả |
| R-20 | PreCheckService | TimeSource | TimeSource.nowMs | sync | Lấy giờ cho scannedAtMs và atMs của override |
| R-21 | RuleIndexHolder | DictionaryStore | DictionaryStore.snapshot, DictionaryStore.activeVersion | sync | Đọc snapshot và phiên bản hiện hành của từ điển |
| R-22 | RuleIndexHolder | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói của chủ phiên cho RulesQuery.plan (A-SP-23) |
| R-23 | RuleIndexHolder | PersonalKeywordStore | PersonalKeywordStore.current | sync | Đọc từ khóa riêng hiện hành của chủ phiên |
| R-24 | RuleIndexHolder | SessionRepository | SessionRepository.get, SessionRepository.config | sync | Đọc dict_version đã ghim và cấu hình phiên cho RulesQuery |
| R-25 | RuleIndexHolder | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Tính luật hiệu lực của phiên (A-SP-06) |
| R-26 | RuleIndexHolder | Matcher | Matcher.buildIndex | sync | Dựng chỉ mục của riêng PreCheck (A-SP-04) |
| R-27 | ScriptScanner | Matcher | Matcher.scanWritten, Matcher.coverage, Matcher.indexStatus | sync | Quét từng block, đo độ phủ câu bắt buộc, đọc trạng thái chỉ mục |
| R-28 | PreCheckFixer | ScriptRepository | ScriptRepository.blocks | sync | Đọc văn bản hiện tại của block trước khi sửa |
| R-29 | PreCheckFixer | SessionRepository | SessionRepository.config | sync | Đọc sản phẩm của phiên để chọn block đích của câu bắt buộc |
| R-30 | PreCheckFixer | ScriptEditor | ScriptEditor.saveBlock | sync | Lưu văn bản block đã sửa qua đường ghi duy nhất của F02 |
| R-31 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock | sync | F02 ghi block và phát ScriptSavedEvent |
| R-32 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock | sync | F02 lưu văn bản block người dùng vừa sửa; sự kiện đã lưu kích hoạt quét |
| R-33 | PreCheckViewModel | TimeSource | TimeSource.nowMs | sync | Lấy giờ chạm nút tiếp tục để đóng dấu mục override |
| R-34 | ScriptEditorScreen | PreCheckPanel | PreCheckPanel.render, PreCheckPanel.markTransformation | sync | Khung S07 của F02 gọi Composable của lớp tiền kiểm bằng một lệnh gọi có sessionId (A-SP-38) và lấy phép biến đổi tô dấu của từng block (A-F04-204) |
| R-35 | TimelineScreen | PreCheckPanel | PreCheckPanel.renderGateDialog | sync | Màn S08 gọi Composable của hộp xác nhận khi `gateDialog` trong UiState của F10 được đặt (A-F04-126, A-SP-63) |
| R-36 | PreCheckPanel | TimelineScreen | GateDialogCallback.onResult | sync | Hộp trả CONFIRMED hoặc CANCELLED cho màn chủ qua callback (A-F04-126) |
| R-37 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent | sync | F06 gửi StartRequested và GateDialogResult (CONFIRMED, CANCELLED) cho F10 (A-SP-28, A-SP-63) |
| R-38 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects, PreLiveViewModel.uiState | event | F10 phát effect Navigate và đặt gateDialog trong UiState cho màn S08; hộp suy ra từ UiState (A-SP-63) |
| R-39 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck | sync | F10 mở tiền kiểm: lần đầu overridden = false, sau khi người dùng xác nhận thì overridden = true (A-SP-28) |
| R-40 | LiveEngine | SessionRepository | SessionRepository.updatePhase | sync | F10 ghi READY sang PRECHECK sau khi cổng cho phép; bên ghi duy nhất của bước này (A-SP-28) |
| R-41 | RuleIndexHolder | PreCheckService | RuleIndexHolder.changes | event | Holder báo khi phiên bản từ điển, gói hoặc từ khóa riêng đổi để service đặt lịch quét lại (A-F04-209) |
| R-42 | PreCheckService | AppDispatchers | AppDispatchers.default, AppDispatchers.io | sync | Chọn dispatcher Default cho quét và IO cho việc ghi log override (A-F04-200) |
| R-43 | ScanScheduler | AppDispatchers | AppDispatchers.default | sync | Chọn dispatcher Default cho bộ đếm 300 ms (A-F04-200) |
| R-44 | RuleIndexHolder | AppDispatchers | AppDispatchers.default | sync | Chọn dispatcher Default cho việc dựng chỉ mục (A-F04-200) |
| R-45 | RuleIndexHolder | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động trước khi đọc gói và từ khóa riêng lần đầu (A-SP-51) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 PreCheckService

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-PRE |
| Layer | Domain |
| Type | Kotlin service (no Android dependency) |
| Package | app.livedirector.live.precheck |

**Description:** The owner of shared port SP-12 and the entry point of the pre-check in module `live-engine`. While S07 is open it collects `ScriptRepository.savedEvents`, runs a scan when the scheduler says so, publishes the `PreCheckReport`, moves a DRAFT session with a scanned script to READY and decides the start gate of FR-PRE-004. It keeps the findings in RAM only (BR-004) and sends no network request. `open` is idempotent for the same session id. A scan that cannot run (index not Ready within 3 s, or the blocks cannot be read) gives a report marked as not checked and a `scanText` failure, never an empty clean result (A-SP-51, A-F04-203). `gate` takes the scan lock first, so it waits for a scan in progress and then compares the report with the current rule inputs (A-F04-209, A-F04-210).

**Responsibilities:**
- Publishes the report of the open session and scans on the saved-script events, on a change of the rule inputs and before a gate decision; the first scan of S07 is asked by the ViewModel through `scanSession` (A-F04-206)
- Moves a scanned DRAFT session to READY through `SessionRepository.updatePhase`
- Decides the gate (ALLOWED, BLOCKED, OVERRIDDEN) when `LiveEngine.beginPrecheck` asks (A-SP-28), also when S07 is closed (scan on demand, A-F04-208), and records the override without script content

**Required Permissions:** N/A

---

#### 2.2.1.2 ScanScheduler

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-PRE-SCHED |
| Layer | Domain |
| Type | Kotlin component (coroutine timer, no Android dependency) |
| Package | app.livedirector.live.precheck |

**Description:** Decides when a scan runs. A user edit restarts a 300 ms timer; the receipt of an AI result, an imported script or a template script, and a change of the rule inputs, is due at once. The first scan of S07 is not a trigger: the ViewModel asks for it with `scanSession` (A-F04-206). At most one trigger is pending, and the gate can take it to run the scan without waiting for the timer. It runs no scan itself.

**Responsibilities:**
- Restarts the 300 ms debounce for each user edit
- Releases every other trigger at once and keeps at most one pending
- Hands the pending trigger to the gate and clears it on close

**Required Permissions:** N/A

---

#### 2.2.1.3 RuleIndexHolder

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-PRE-IDX |
| Layer | Domain |
| Type | Kotlin component (holds the rule index of the open session) |
| Package | app.livedirector.live.precheck |

**Description:** Holds the effective rules and the rule index of the open session. It waits for `AppStartGate.await()` before it reads the plan and the personal keywords the first time, reads the dictionary snapshot, calls the resolver, builds the index on `AppDispatchers.default` and rebuilds it only when one of the three inputs changed. Every caller of `ensure` that arrives while a build runs joins the same build (one shared `Deferred`), so two calls never build two indexes; a caller is suspended for at most 3 s and then gets a failure result (IndexNotReady), which is the hold of A-SP-12 made bounded (A-F04-203, A-F04-211). It collects the three inputs and emits `changes` when one of them changes (A-F04-209).

**Responsibilities:**
- Loads the rules and builds the index when S07 opens (within 1 s), after the start gate is ready
- Rebuilds the index and emits `changes` when the dictionary version, the plan or the personal keywords changed
- Releases the index when S07 closes

**Required Permissions:** N/A

---

#### 2.2.1.4 ScriptScanner

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-PRE-SCAN |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.precheck |

**Description:** A pure function from the blocks of a script and the rule index to a `PreCheckReport`. It scans each block with the matcher, measures the coverage of each mandatory phrase on each block separately (a phrase never bridges two blocks) and lists a phrase as missing unless one block covers it completely (A-F04-207). It does no I/O.

**Responsibilities:**
- Scans each block and keeps the block id with each hit
- Measures mandatory coverage block by block and applies the 100% threshold
- Assembles the report with the index status, the block count and the dictionary version

**Required Permissions:** N/A

---

#### 2.2.1.5 PreCheckFixer

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PRE-FIX |
| Layer | Domain |
| Type | Kotlin use case (pure edit, no Android dependency) |
| Package | app.livedirector.ui.precheck.domain |

**Description:** Applies the two one-tap fixes of S07. It replaces only the tapped occurrence of a flagged phrase with the suggested replacement, or inserts the mandatory sentence as the last sentence of the block of the TPBVSK product. It reads the stored block text first and skips a fix whose range no longer matches; it saves through the script editor of F02, and the re-scan follows from the saved event.

**Responsibilities:**
- Replaces exactly one occurrence and leaves the other occurrences unchanged
- Chooses the target block of the mandatory sentence and inserts it as the last sentence
- Skips a stale fix (STALE_RANGE, BLOCK_MISSING, SAVE_FAILED) and returns `Skipped(reason)` to the ViewModel, which shows a message and rescans (A-F04-213)

**Required Permissions:** N/A

---

#### 2.2.1.6 PreCheckViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PRECHECKVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.precheck |

**Description:** Holds the `PreCheckUiState` of the pre-check layer of S07. It collects the latest report and the session phase, turns them into marks, mandatory warnings, the popover and the content of the confirmation dialog, and turns each `PreCheckUiEvent` into a call of the service or the fixer. It serves only the layer of S07 and the dialog: it does not ask the gate and does not write the phase. The dialog content is part of its UiState (`gateDialog`), so it survives a rotation; every way out of the dialog (continue, back, dismiss) ends in one `GateResult` effect for the host, and the host sends the result event `GateDialogResult` to F10, which clears `busy` or asks the gate again with `overridden = true` and writes READY to PRECHECK (A-SP-28, A-SP-63, A-F04-125, A-F04-212). After a fix it applies the same rule for every fix: `Applied` gives a provisional change of the touched range only and the next report replaces it; `Skipped` gives a message and a rescan (A-F04-213).

**Responsibilities:**
- Reduces the report and the phase into the UiState (marks, warnings, button state)
- Handles tap, replace, insert and dialog events (GateDialogRequested, ConfirmContinue, ConfirmBack, GateDialogDismissed)
- Builds the dialog content from the latest report, records the override on confirm and emits the effect GateResult

**Required Permissions:** N/A

---

#### 2.2.1.7 PreCheckPanel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PRECHECK |
| Layer | UI |
| Type | Compose Composable |
| Package | app.livedirector.ui.precheck |

**Description:** The pre-check layer drawn over the block text of the S07 editor of F02. It draws the marks by severity, the popover of a marked phrase, the mandatory phrase warning with the button "Chèn vào Block", and the confirmation dialog of the start. `ScriptEditorScreen` (F02) embeds the layer with `render(sessionId)` and applies `markTransformation(blockId)` to the text field of a block whose text equals the stored text; the marks are owned by F04 only (A-F04-204). `TimelineScreen` (F06) shows the dialog over S08 with `renderGateDialog(sessionId, callback)` while the F10 state `gateDialog` is set and receives CONFIRMED or CANCELLED through the callback (A-F04-126, A-F04-212). It claims no compliance anywhere (BR-005).

**Responsibilities:**
- Draws the marks, the popover and the mandatory warning from the UiState
- Shows the confirmation dialog with the counts and its two actions, and gives the result to the host through the callback
- Sends every user action to the ViewModel as a UiEvent

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

The callers of the ports of PreCheck (ScriptEditorViewModel, PanicTextComposer, LiveEngine) and the components that start the gate and host the dialog (PreLiveViewModel, TimelineScreen) are drawn only as callers; their own behavior belongs to F02, F09, F10 and F06 (A-F04-121, A-F04-125). S07 is hosted by `ScriptEditorScreen` of F02, which embeds `PreCheckPanel` with one call (A-SP-38).

| No. | Component Name | Component ID | Layer | Role in PreCheck function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | Matcher | CMP-MATCH | Domain | F05 facade: builds the PreCheck index, scans written text, measures mandatory coverage and reports the index status | LD_PreLiveCheck_UC_001: scan and mark the script<br>LD_PreLiveCheck_UC_003: measure the mandatory phrase |
| 2 | EffectiveRulesResolver | CMP-MATCH-RULES | Domain | F05 pure resolver: effective rules of the session with the personal keywords merged | LD_PreLiveCheck_UC_001: rules for the scan |
| 3 | DictionaryStore | CMP-DICT | Data | F12 provider of the snapshot, the active version and the entry (reason, source, replacement) by id | LD_PreLiveCheck_UC_001: load the rules<br>LD_PreLiveCheck_UC_002: read the reason and the source |
| 4 | EntitlementRepository | CMP-BILL-ENT | Data | F13 provider of the plan (a guest is always FREE) for `RulesQuery.plan` | LD_PreLiveCheck_UC_001: rules of the Free and Pro plan |
| 5 | PersonalKeywordStore | CMP-CORE-PKW | Data | F14 provider of the personal keywords of the current owner; never leaves the device | LD_PreLiveCheck_UC_001: mark a personal keyword<br>LD_PreLiveCheck_UC_002: popover of a personal keyword |
| 6 | ScriptRepository | CMP-CORE-SCRIPT | Data | F02 provider of the blocks and of the saved-script event that triggers a scan | LD_PreLiveCheck_UC_001: read blocks and react to a saved script<br>LD_PreLiveCheck_UC_002: store the replaced text |
| 7 | SessionRepository | CMP-CORE-SESS | Data | F02 provider of the session record, the configuration and the phase (DRAFT, READY, PRECHECK); PreCheck writes only DRAFT to READY, `LiveEngine` writes READY to PRECHECK | LD_PreLiveCheck_UC_001: DRAFT to READY<br>LD_PreLiveCheck_UC_004: READY to PRECHECK (written by LiveEngine) |
| 8 | TechLogStore | CMP-CORE-ACC-TECHLOG | Data | F01 technical log kept 30 days; receives one override line without script content | LD_PreLiveCheck_UC_004: write the override entry |
| 9 | TimeSource | CMP-CORE-TIME | Core | Core clock for `scannedAtMs` and for the time of the tap on the override | LD_PreLiveCheck_UC_001: stamp the report<br>LD_PreLiveCheck_UC_004: stamp the override |
| 10 | ScriptEditor | CMP-UI-SES-SCREDIT | Domain | F02 single write path of scripts; saves the fixed block text and makes `ScriptRepository` emit the saved event | LD_PreLiveCheck_UC_002: save the replaced text<br>LD_PreLiveCheck_UC_003: save the inserted sentence |
| 11 | ScriptEditorViewModel | CMP-UI-SES-SCRIPTVM | Presentation | F02 editor shell of S07; calls `PreCheckService.scanText` for the inline hint of typed text | None of this SRS |
| 12 | PanicTextComposer | CMP-UI-CLK-COMPOSE | Domain | F09 use case of the panic editor of S07; caller of `PreCheckService.scanText` for the text of a custom panic button (A-SP-38, Q-if-F09-06) | None of this SRS |
| 13 | LiveEngine | CMP-LIVE-ENGINE | Domain | F10 state machine; `beginPrecheck` calls `PreCheckService.gate` and, when the gate allows, writes READY to PRECHECK (the only writer, A-SP-28); PreCheck never injects it (A-SP-48) | LD_PreLiveCheck_UC_004: ask the gate again after the override and write PRECHECK |
| 14 | PreLiveViewModel | CMP-UI-PRELIVEVM | Presentation | F10 ViewModel of the start flow: receives StartRequested from S08, calls `LiveEngine.beginPrecheck`, sets `gateDialog` and `busy` in its UiState when the gate is BLOCKED, receives `GateDialogResult` and either calls again with overridden = true (CONFIRMED) or clears `gateDialog` and `busy` (CANCELLED) (A-SP-28, A-SP-63) | LD_PreLiveCheck_UC_004: start the pre-check from S08 |
| 15 | TimelineScreen | CMP-UI-TIMELINE | UI | F06 screen S08: the button "Bắt đầu" sends the event to F10; the screen shows the dialog of PreCheck while `gateDialog` of F10 is set and passes every result back to F10 as `GateDialogResult` | LD_PreLiveCheck_UC_004: tap the start control; host the dialog |
| 16 | ScriptEditorScreen | CMP-UI-SES-SCRIPT | UI | F02 editing frame of S07; embeds `PreCheckPanel` with one call (A-SP-38) and applies its mark transformation to the block text (A-F04-204) | LD_PreLiveCheck_UC_001: host of the pre-check layer |
| 17 | AppDispatchers | CMP-CORE-DISP | Core | Core provider of the Default and IO dispatchers used by the scan, the index build, the timer and the log append | LD_PreLiveCheck_UC_001: run the scan and the build off Main |
| 18 | AppStartGate | CMP-CORE-ASG | Core | Core gate that is ready when the owner id, the plan and the personal keywords are loaded; `await` returns at once when ready, otherwise after at most 2 s (A-SP-51) | LD_PreLiveCheck_UC_001: the first read of the plan and the personal keywords |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | PreCheckPanel | PreCheckViewModel | Presentation Dependency | Panel sends every user action of S07 as a UiEvent | UI to Presentation |
| 2 | PreCheckViewModel | PreCheckPanel | Flow Subscription | Panel collects the UiState and the one-shot effects | Presentation to UI (2 interfaces) |
| 3 | PreCheckViewModel | PreCheckService | UseCase Dependency | ViewModel opens and closes the session, scans, asks the reason and records the override | Presentation to Domain (module ui to live-engine; 5 interfaces) |
| 4 | PreCheckService | PreCheckViewModel | Flow Subscription | ViewModel collects the latest report of the session | Domain to Presentation |
| 5 | PreCheckViewModel | PreCheckFixer | UseCase Dependency | ViewModel asks for the replacement of one occurrence or the insertion of the mandatory sentence | Presentation to Domain (inside module ui; 2 interfaces) |
| 6 | SessionRepository | PreCheckViewModel | Flow Subscription | ViewModel collects the phase to enable the start control from READY | Data to Presentation (Domain-owned interface, A-SP-24) |
| 7 | ScriptEditorViewModel | PreCheckService | UseCase Dependency | F02 scans typed (not yet stored) text for the inline hint; a failure result means "not checked" | Presentation to Domain (SP-12) |
| 8 | PanicTextComposer | PreCheckService | UseCase Dependency | F09 scans the text of a custom panic button when the editor of S07 saves it | Domain to Domain (SP-12) |
| 9 | LiveEngine | PreCheckService | UseCase Dependency | F10 asks the start gate inside LiveEngine.beginPrecheck, on the first call and again with overridden = true | Domain to Domain (SP-12) |
| 10 | PreCheckService | ScanScheduler | UseCase Dependency | Service submits triggers, takes the pending one and clears the timer | Domain to Domain (inside live-engine; 3 interfaces) |
| 11 | ScanScheduler | PreCheckService | Flow Subscription | Service collects the triggers that are due | Domain to Domain (inside live-engine) |
| 12 | PreCheckService | RuleIndexHolder | UseCase Dependency | Service gets the rules and the index (bounded wait, Result), reads them without waiting, releases them | Domain to Domain (inside live-engine; 3 interfaces) |
| 13 | PreCheckService | ScriptScanner | UseCase Dependency | Service builds the report from the blocks and the index | Domain to Domain (inside live-engine) |
| 14 | PreCheckService | ScriptRepository | Repository Dependency | Service reads the blocks of the script before a scan | Domain to Data (Domain-owned interface, A-SP-24) |
| 15 | ScriptRepository | PreCheckService | Flow Subscription | Service collects the event emitted after a script or block is stored | Data to Domain (A-SP-03) |
| 16 | PreCheckService | SessionRepository | Repository Dependency | Service reads the phase and writes DRAFT to READY | Domain to Data (2 interfaces) |
| 17 | PreCheckService | DictionaryStore | Repository Dependency | Service reads one dictionary entry for the popover | Domain to Data (module live-engine to dict-store, A-SP-07) |
| 18 | PreCheckService | Matcher | UseCase Dependency | Service scans typed text with the index it holds | Domain to Domain (module live-engine to matcher) |
| 19 | PreCheckService | TechLogStore | Repository Dependency | Service appends one override line without waiting | Domain to Data (module live-engine to core) |
| 20 | PreCheckService | TimeSource | UseCase Dependency | Service reads the time for the report and the override | Domain to Core |
| 21 | RuleIndexHolder | DictionaryStore | Repository Dependency | Holder reads the snapshot and the active version | Domain to Data (2 interfaces) |
| 22 | RuleIndexHolder | EntitlementRepository | Repository Dependency | Holder reads the plan for the rules query | Domain to Data (module billing, A-SP-23) |
| 23 | RuleIndexHolder | PersonalKeywordStore | Repository Dependency | Holder reads the personal keywords of the owner | Domain to Data (module core) |
| 24 | RuleIndexHolder | SessionRepository | Repository Dependency | Holder reads the pinned dict_version and the session configuration | Domain to Data (2 interfaces) |
| 25 | RuleIndexHolder | EffectiveRulesResolver | UseCase Dependency | Holder resolves the effective rules of the session | Domain to Domain (module live-engine to matcher) |
| 26 | RuleIndexHolder | Matcher | UseCase Dependency | Holder builds the rule index | Domain to Domain (module live-engine to matcher) |
| 27 | ScriptScanner | Matcher | UseCase Dependency | Scanner scans each block, measures coverage and reads the index status | Domain to Domain (module live-engine to matcher; 3 interfaces) |
| 28 | PreCheckFixer | ScriptRepository | Repository Dependency | Fixer reads the stored text of a block before it edits | Presentation-side use case to Data (A-SP-24) |
| 29 | PreCheckFixer | SessionRepository | Repository Dependency | Fixer reads the session products to choose the target block | Presentation-side use case to Data |
| 30 | PreCheckFixer | ScriptEditor | UseCase Dependency | Fixer saves the edited block text through the single write path | Domain to Domain (inside module ui) |
| 31 | ScriptEditor | ScriptRepository | Repository Dependency | F02 editor stores the block text and the repository emits the saved event | Domain to Data |
| 32 | ScriptEditorViewModel | ScriptEditor | UseCase Dependency | F02 editor shell saves the block text the user typed; the saved event triggers the scan | Presentation to Domain (inside module ui) |
| 33 | PreCheckViewModel | TimeSource | UseCase Dependency | ViewModel reads the time of the tap for the override | Presentation to Core |
| 34 | ScriptEditorScreen | PreCheckPanel | Presentation Dependency | The editing frame of S07 invokes the pre-check layer Composable with the session id and applies the mark transformation of each block | UI to UI (A-SP-38, A-F04-204; 2 interfaces) |
| 35 | TimelineScreen | PreCheckPanel | Presentation Dependency | S08 invokes the Composable of the confirmation dialog while `gateDialog` of the F10 UiState is set | UI to UI (A-F04-126, A-SP-63) |
| 36 | PreCheckPanel | TimelineScreen | Callback Dependency | The dialog gives CONFIRMED or CANCELLED to the host screen through the callback | UI to UI (A-F04-126) |
| 37 | TimelineScreen | PreLiveViewModel | Presentation Dependency | F06 sends the events StartRequested and GateDialogResult | UI to Presentation (A-SP-28, A-SP-63) |
| 38 | PreLiveViewModel | TimelineScreen | Flow Subscription | F10 streams the effect Navigate and the UiState with `gateDialog` to S08 | Presentation to UI (A-SP-63; 2 interfaces) |
| 39 | PreLiveViewModel | LiveEngine | UseCase Dependency | F10 opens the pre-check: first call with overridden = false, second with true after the confirmation | Presentation to Domain (module ui to live-engine, A-SP-28) |
| 40 | LiveEngine | SessionRepository | Repository Dependency | F10 writes READY to PRECHECK after the gate allows; the only writer of this transition | Domain to Data (A-SP-03, A-SP-28) |
| 41 | RuleIndexHolder | PreCheckService | Flow Subscription | Service collects the change signal of the rule inputs | Domain to Domain (inside live-engine) |
| 42 | PreCheckService | AppDispatchers | UseCase Dependency | Service picks the Default dispatcher for the scan and the IO dispatcher for the log append | Domain to Core (2 interfaces) |
| 43 | ScanScheduler | AppDispatchers | UseCase Dependency | Scheduler picks the Default dispatcher for the 300 ms timer | Domain to Core |
| 44 | RuleIndexHolder | AppDispatchers | UseCase Dependency | Holder picks the Default dispatcher for the index build | Domain to Core |
| 45 | RuleIndexHolder | AppStartGate | UseCase Dependency | Holder waits for the start gate before the first read of the plan and the personal keywords | Domain to Core (A-SP-51) |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.live.precheck | `suspend PreCheckService.scanSession(sessionId: String): PreCheckReport` | PreCheckService | PreCheckViewModel | Scan the whole script now, wait for the rule index (at most 3 s), publish and return the report; when the index is not Ready in time or the blocks cannot be read the report is marked `notChecked` and holds no hit (A-F04-203) | DESIGNED A-SP-12 |
| 2 | app.livedirector.live.precheck | `suspend PreCheckService.scanText(sessionId: String, text: String): Result<List<MatchHit>>` | PreCheckService | ScriptEditorViewModel, PanicTextComposer | Scan one text with the index the service holds; waits for the index at most 3 s, then the failure IndexNotReady means "not checked": the caller never treats it as clean and a panic text is never saved as PASSED (A-SP-51, A-F04-202) | DESIGNED A-SP-12 |
| 3 | app.livedirector.live.precheck | `PreCheckService.latestReport(sessionId: String): Flow<PreCheckReport?>` | PreCheckService | PreCheckViewModel | Stream the latest report of the session (null before the first scan) | DESIGNED A-SP-12 |
| 4 | app.livedirector.live.precheck | `suspend PreCheckService.gate(sessionId: String): GateDecision` | PreCheckService | LiveEngine | Decide FR-PRE-004 for `LiveEngine.beginPrecheck`: take the scan lock (waits for a scan in progress), run a pending scan at once, rescan when no report is held or the held report was made with other rule inputs, then ALLOWED, BLOCKED or OVERRIDDEN (an override token that matches the held report gives OVERRIDDEN without a new scan); a report that is not checked gives BLOCKED; with S07 closed the service scans on demand and releases the index it built as soon as it has decided (A-F04-208, A-F04-209, A-F04-210) | DESIGNED A-SP-12 |
| 5 | app.livedirector.live.precheck | `suspend PreCheckService.recordOverride(sessionId: String, override: PreCheckOverride): Result<Unit>` | PreCheckService | PreCheckViewModel | Remember the override for the current scan and write one technical log entry | DESIGNED A-SP-12 |
| 6 | app.livedirector.live.precheck | `PreCheckService.open(sessionId: String): Unit` | PreCheckService | PreCheckViewModel | Start the pre-check of a session when S07 opens: collect saved events and rule-input changes and load the rule index; a second call for the same session id does nothing (A-F04-208) | DESIGNED A-F04-101 |
| 7 | app.livedirector.live.precheck | `PreCheckService.close(sessionId: String): Unit` | PreCheckService | PreCheckViewModel | Stop the pre-check when S07 closes: cancel the timer and the collectors, release the index and drop the report; the report that a gate scan holds for a closed S07 is not touched by `close`, the next `open` or `gate` replaces it (A-F04-208) | DESIGNED A-F04-101 |
| 8 | app.livedirector.live.precheck | `suspend PreCheckService.explain(entryId: String): HitExplanation?` | PreCheckService | PreCheckViewModel | Read the reason, the policy source and the replacement of a dictionary entry for the popover | DESIGNED A-F04-102 |
| 9 | app.livedirector.live.precheck | `ScanScheduler.submit(trigger: ScanTrigger): Unit` | ScanScheduler | PreCheckService | Register a scan trigger: restart the 300 ms timer for a user edit, due at once otherwise | DESIGNED A-F04-103 |
| 10 | app.livedirector.live.precheck | `ScanScheduler.due(): Flow<ScanTrigger>` | ScanScheduler | PreCheckService | Stream the triggers whose time has come, at most one pending at a time | DESIGNED A-F04-103 |
| 11 | app.livedirector.live.precheck | `ScanScheduler.takePending(): ScanTrigger?` | ScanScheduler | PreCheckService | Cancel the timer and return the pending trigger, or null | DESIGNED A-F04-103 |
| 12 | app.livedirector.live.precheck | `ScanScheduler.reset(): Unit` | ScanScheduler | PreCheckService | Drop the pending trigger and the timer | DESIGNED A-F04-103 |
| 13 | app.livedirector.live.precheck | `suspend RuleIndexHolder.ensure(sessionId: String): Result<ScanRules>` | RuleIndexHolder | PreCheckService | Wait for `AppStartGate.await()`, then return the rules and the index, building or rebuilding them first when needed; callers during a build join it; after 3 s or on a build error the failure is IndexNotReady or IndexBuildFailed (A-F04-203, A-F04-211) | DESIGNED A-F04-105 |
| 14 | app.livedirector.live.precheck | `RuleIndexHolder.current(): ScanRules?` | RuleIndexHolder | PreCheckService | Read the rules and the index without waiting; null while they load | DESIGNED A-F04-105 |
| 15 | app.livedirector.live.precheck | `RuleIndexHolder.release(): Unit` | RuleIndexHolder | PreCheckService | Drop the rules and the index to free memory | DESIGNED A-F04-105 |
| 16 | app.livedirector.live.precheck | `ScriptScanner.scan(sessionId: String, blocks: List<ScriptBlock>, rules: ScanRules, atMs: Long): PreCheckReport` | ScriptScanner | PreCheckService | Build the report: hits per block and missing mandatory phrases (pure) | DESIGNED A-F04-106 |
| 17 | app.livedirector.ui.precheck.domain | `suspend PreCheckFixer.replaceOccurrence(sessionId: String, item: PreCheckItem): FixResult` | PreCheckFixer | PreCheckViewModel | Replace only the tapped occurrence with the suggested replacement and save the block | DESIGNED A-F04-108 |
| 18 | app.livedirector.ui.precheck.domain | `suspend PreCheckFixer.insertMandatory(sessionId: String, missing: MissingMandatory): FixResult` | PreCheckFixer | PreCheckViewModel | Insert the mandatory sentence as the last sentence of the target block and save the block | DESIGNED A-F04-108 |
| 19 | app.livedirector.ui.precheck | `PreCheckViewModel.onEvent(event: PreCheckUiEvent): Unit` | PreCheckViewModel | PreCheckPanel | Receive one user action of the pre-check layer of S07 or of the confirmation dialog | DESIGNED A-F04-107 |
| 20 | app.livedirector.ui.precheck | `PreCheckViewModel.uiState(): StateFlow<PreCheckUiState>` | PreCheckViewModel | PreCheckPanel | Expose the state of the pre-check layer | DESIGNED A-F04-107 |
| 21 | app.livedirector.ui.precheck | `PreCheckViewModel.effects(): Flow<PreCheckUiEffect>` | PreCheckViewModel | PreCheckPanel | Stream one-shot effects (the result of the dialog, snackbar) | DESIGNED A-F04-107 |
| 22 | app.livedirector.matcher | `Matcher.buildIndex(rules: EffectiveRules): ForbiddenIndex` | Matcher | RuleIndexHolder | Build the in-memory rule index of the session (CPU-bound, not suspend; caller picks `AppDispatchers.default`) | DESIGNED A-SP-04 |
| 23 | app.livedirector.matcher | `Matcher.scanWritten(text: String, index: ForbiddenIndex): List<MatchHit>` | Matcher | ScriptScanner, PreCheckService | Find forbidden phrases in written text; hits carry character offsets on the original text | DESIGNED A-SP-04 |
| 24 | app.livedirector.matcher | `Matcher.coverage(text: String, phrase: MandatoryRule): CoverageResult` | Matcher | ScriptScanner | Measure how many syllables of a mandatory phrase the script contains in order | DESIGNED A-SP-04 |
| 25 | app.livedirector.matcher | `Matcher.indexStatus(index: ForbiddenIndex): IndexStatus` | Matcher | ScriptScanner | Tell "index not ready" from "no match" (an addition of F05) | DESIGNED A-F04-122 |
| 26 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | RuleIndexHolder | Calculate the effective rules of the session and merge the personal keywords (pure) | DESIGNED A-SP-06 |
| 27 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | RuleIndexHolder | Read the active dictionary snapshot | DESIGNED A-SP-07 |
| 28 | app.livedirector.dict | `DictionaryStore.activeVersion(): StateFlow<Int>` | DictionaryStore | RuleIndexHolder | Read the active dictionary version to detect a change without I/O | DESIGNED A-SP-07 |
| 29 | app.livedirector.dict | `suspend DictionaryStore.entry(entryId: String): RuleEntry?` | DictionaryStore | PreCheckService | Read one entry (reason, source, replacement) by its id | DESIGNED A-SP-07 |
| 30 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | RuleIndexHolder | Read the plan of the owner for `RulesQuery.plan` | DESIGNED A-SP-13 |
| 31 | app.livedirector.core.keywords | `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` | PersonalKeywordStore | RuleIndexHolder | Read the personal keywords of the current owner | DESIGNED A-SP-15 |
| 32 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | PreCheckService, PreCheckFixer | Read the blocks of the script of a session | DESIGNED A-SP-03 |
| 33 | app.livedirector.core.script | `ScriptRepository.savedEvents(): SharedFlow<ScriptSavedEvent>` | ScriptRepository | PreCheckService | Emit an event after a script or block is stored; collectors never block it | DESIGNED A-SP-03 |
| 34 | app.livedirector.core.session | `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | PreCheckService, RuleIndexHolder | Read the session record (phase and pinned dict_version) | DESIGNED A-SP-03 |
| 35 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | RuleIndexHolder, PreCheckFixer | Read platform, categories, session type and product snapshot of the session | DESIGNED A-SP-03 |
| 36 | app.livedirector.core.session | `SessionRepository.observePhase(sessionId: String): Flow<SessionPhase>` | SessionRepository | PreCheckViewModel | Observe the phase that enables the start control from READY | DESIGNED A-SP-03 |
| 37 | app.livedirector.core.session | `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` | SessionRepository | PreCheckService, LiveEngine | PreCheckService writes DRAFT to READY after the first scan; LiveEngine writes READY to PRECHECK after the gate allows (the only writer, A-SP-28); an illegal transition is rejected | DESIGNED A-SP-03 |
| 38 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | PreCheckService, PreCheckViewModel | Read the current time for `scannedAtMs` and the time of the tap on the override | DESIGNED A-SP-18 |
| 39 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | PreCheckService | Append one technical log line (kept 30 days, no user content) | DESIGNED A-SP-32 |
| 40 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.saveBlock(sessionId: String, blockId: String, text: String): Result<Unit>` | ScriptEditor | PreCheckFixer, ScriptEditorViewModel | Store the new text of one block through the single write path of F02 | DESIGNED A-SP-31 |
| 41 | app.livedirector.core.script | `suspend ScriptRepository.updateBlock(blockId: String, text: String): Result<Unit>` | ScriptRepository | ScriptEditor | Update the text of one block and emit `ScriptSavedEvent` | DESIGNED A-SP-31 |
| 42 | app.livedirector.live | `suspend LiveEngine.beginPrecheck(sessionId: String, overridden: Boolean = false): Result<GateDecision>` | LiveEngine | PreLiveViewModel | Ask the pre-check gate and write READY to PRECHECK when it allows the start; called again with `overridden = true` after the user confirms the dialog (the only writer of this transition) | DESIGNED A-SP-28 |
| 43 | app.livedirector.ui.prelive | `PreLiveViewModel.onEvent(event: PreLiveUiEvent): Unit` | PreLiveViewModel | TimelineScreen | Receive one user action of S09, the start action of S08 (StartRequested) or the result of the gate dialog (GateDialogResult: CONFIRMED, CANCELLED; every way out of the dialog sends it, A-SP-63) | DESIGNED A-SP-28 |
| 44 | app.livedirector.ui.prelive | `PreLiveViewModel.effects(): Flow<PreLiveUiEffect>` | PreLiveViewModel | TimelineScreen | Stream one-shot effects: navigation and snackbar; the dialog is not an effect, it is shown from `PreLiveUiState.gateDialog` (A-SP-63) | DESIGNED A-SP-28 |
| 45 | app.livedirector.ui.precheck | `PreCheckPanel.render(sessionId: String): Unit` | PreCheckPanel | ScriptEditorScreen | Draw the pre-check layer of S07 (Composable hosted by the editing frame) | DESIGNED A-SP-38 |
| 46 | app.livedirector.ui.precheck | `PreCheckPanel.renderGateDialog(sessionId: String, callback: GateDialogCallback): Unit` | PreCheckPanel | TimelineScreen | Draw the confirmation dialog of the start over S08 while the host state `gateDialog` is set, from `PreCheckUiState.gateDialog`; give every result (CONFIRMED, CANCELLED, dismissed = CANCELLED) to the host through the callback | DESIGNED A-SP-43 |
| 47 | app.livedirector.ui.precheck | `GateDialogCallback.onResult(result: GateDialogResult): Unit` | TimelineScreen | PreCheckPanel | Receive CONFIRMED or CANCELLED from the dialog; the host sends `PreLiveUiEvent.GateDialogResult(sessionId, result)` to F10 for both (A-SP-63) | DESIGNED A-SP-43 |
| 48 | app.livedirector.live.precheck | `RuleIndexHolder.changes(): Flow<Unit>` | RuleIndexHolder | PreCheckService | Emit when the active dictionary version, the plan or the personal keywords changed; the service submits the trigger RULES_CHANGED so the marks follow the new rules (A-F04-209) | DESIGNED A-F04-209 |
| 49 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | PreCheckService, ScanScheduler, RuleIndexHolder | Dispatcher for the scan, the 300 ms timer and the index build | DESIGNED A-SP-18 |
| 50 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | PreCheckService | Dispatcher for the append of the override log line | DESIGNED A-SP-18 |
| 51 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | RuleIndexHolder | Wait until the app start has loaded the plan and the personal keywords; returns at once when ready, otherwise after at most 2 s (the defaults are then used) | DESIGNED A-SP-51 |
| 52 | app.livedirector.ui.precheck | `PreCheckPanel.markTransformation(blockId: String): VisualTransformation` | PreCheckPanel | ScriptEditorScreen | Give the text field of a block the marks of the report as styled ranges; F02 applies it only while the field text equals the stored text (chưa kiểm chứng, A-F04-204) | DESIGNED A-F04-204 |
| 53 | app.livedirector.ui.prelive | `PreLiveViewModel.uiState(): StateFlow<PreLiveUiState>` | PreLiveViewModel | TimelineScreen | Expose `gateDialog` and `busy`: the host shows the dialog of PreCheck while `gateDialog` is set, so a rotation draws it again (A-SP-63) | DESIGNED A-SP-63 |

### 2.4.1 Data Types & Contracts

Types of the shared ports are defined in `shared_ports.md` section 2; the owner may extend them but never removes a field. Types added by F04 live in `app.livedirector.live.precheck` (module `live-engine`) or in `app.livedirector.ui.precheck` (module `ui`); they only add to the shared types (A-F04-123). The texts of the screen come from string resources except "Chèn vào Block" and "Bắt đầu Live" (A-F04-124). Rule models (`RuleEntry`, `MandatoryRule`, `MatchHit`, `CoverageResult`, `ForbiddenIndex`, `IndexStatus`) live in `app.livedirector.matcher.model`.

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| PreCheckReport (SP-12, extended) | sessionId: String, items: List<PreCheckItem>, mandatoryCoverage: List<CoverageResult>, indexReady: Boolean, scannedAtMs: Long; added by F04 (A-F04-106, A-F04-203, A-F04-209): missingMandatory: List<MissingMandatory>, blockCount: Int, dictVersion: Int, plan: Plan, personalFingerprint: Int (the rule inputs of the scan; the gate compares them with the current ones), notChecked: NotCheckedReason? (null when the script was checked; when set, items and missingMandatory are empty and are not to be read as "no finding") | rows 1, 3, 16 |
| NotCheckedReason (added by F04, A-F04-203) | enum INDEX_NOT_READY (the index was not Ready within 3 s), INDEX_BUILD_FAILED, BLOCKS_UNREADABLE | PreCheckReport, row 1 |
| ScanFailure (added by F04, A-F04-202) | the failure of `scanText` and `ensure`: IndexNotReady (after at most 3 s), IndexBuildFailed(cause: String) | rows 2, 13 |
| PreCheckItem (SP-12) | hit: MatchHit, blockId: String | PreCheckReport, row 17 |
| MissingMandatory (added by F04, A-F04-106) | phraseId: String, phrase: String (the full mandatory sentence, shown in the warning), category: String | PreCheckReport, row 18 |
| GateDecision (SP-12) | enum ALLOWED, BLOCKED, OVERRIDDEN | rows 4, 42 |
| PreCheckOverride (SP-12) | reason: String (a short code such as USER_CONFIRMED_START; never script text), atMs: Long | row 5 |
| HitExplanation (added by F04, A-F04-102) | entryId: String, rationale: String? (reason), sourceRef: String? (policy source), replacement: String? | row 8 |
| ScanTrigger (added by F04, A-F04-103, A-F04-206) | enum AI_RESULT, TEMPLATE, IMPORTED, USER_EDIT, RULES_CHANGED; only USER_EDIT waits 300 ms; the first scan of S07 is `scanSession` called by the ViewModel and the gate runs its own scan, so there is no trigger for opening S07 and none for the gate | rows 9 to 12 |
| ScanRules (added by F04, A-F04-105) | index: ForbiddenIndex, mandatory: List<MandatoryRule>, dictVersion: Int, plan: Plan, personalFingerprint: Int (hash of the personal list used to detect a change) | rows 13, 14, 16 |
| FixResult (added by F04, A-F04-108, A-F04-213) | sealed: Applied(blockId: String, newText: String), Skipped(reason: FixSkipReason); enum FixSkipReason STALE_RANGE (the stored text no longer matches the hit), BLOCK_MISSING, SAVE_FAILED; the ViewModel maps the reasons to the string keys `precheck_fix_stale`, `precheck_fix_block_missing`, `precheck_fix_save_failed` | rows 17, 18 |
| RuleEntry (SP-06, F05 extended) | entryId, phrase, variants, severity, replacement, matchMode, source and the fields added by F05; F04 reads `rationale: String?` and `sourceRef: String?` (columns `rationale` and `source_ref`; added to `RuleEntry` by F05 (F05 SAD 2.4.1), filled by F12) | row 29 |
| MatchHit (SP-04, F05 extended) | entryId, severity, matchedText, startChar, endChar (end exclusive, always set), replacement, source (DICTIONARY, PERSONAL), allowlisted (always false), basis | rows 2, 16, 23 |
| CoverageResult (SP-04, F05 extended) | phraseId, ratio, covered (true only when every syllable is found), matchedSyllables, phraseLength; F04 treats `covered = false` as missing (100% threshold, SRS Q16) | rows 16, 24 |
| ScriptBlock / ScriptSavedEvent (SP-03) | ScriptBlock(id, scriptId, orderIdx, blockType, productId?, text); ScriptSavedEvent(scriptId, sessionId, source: ScriptSource AI, TEMPLATE, MANUAL, IMPORTED) | rows 16, 32, 33 |
| LiveSessionRecord / SessionConfig / SessionPhase (SP-03, SP-02) | LiveSessionRecord(id, ownerId, title, platform, sessionType, categories, plannedMinutes, dictVersion, phase); SessionConfig(sessionId, sessionType, plannedMinutes, platform, categories, products: List<ProductRef>); SessionPhase enum DRAFT, READY, PRECHECK, LIVE and later | rows 34 to 37 |
| PreCheckUiState (added by F04, A-F04-107) | marks: List<MarkUi>, missingMandatory: List<MandatoryWarningUi>, popover: PopoverUi?, gateDialog: GateDialogUi? (the dialog is visible while this field is set, so it survives a rotation, A-SP-63), startEnabled: Boolean (phase is READY and the script was checked: the layer shows the start control as enabled; the tap belongs to S08 and F10, A-SP-28), scanned: Boolean (a report was received), notChecked: Boolean (the report is marked notChecked; the panel shows the string key `precheck_not_checked`, no mark and no clean sign) | rows 19, 20 |
| MarkUi | blockId: String, startChar: Int, endChar: Int, severity: Int, style: MarkStyle, personal: Boolean | PreCheckUiState |
| MarkStyle | enum RED_BACKGROUND (severity 3: background `#DC2626`, text `#FFFFFF`), YELLOW_BACKGROUND (severity 2: background `#FBBF24`, text `#000000`), GREY_YELLOW_UNDERLINE (severity 1: underline, no background); the codes are the SRS values (SRS Q5, Q10) and sit in string and colour resources | MarkUi |
| PopoverUi | item: PreCheckItem, personal: Boolean, rationale: String?, sourceRef: String?, replacement: String?, label: String? (the label "từ do bạn thêm" when the source of the hit is PERSONAL; when the entry id has no dictionary row, the other four are null and there is no replace button; a dictionary row raised by a personal keyword keeps the other four and the button, PROP-03/M4) | PreCheckUiState |
| MandatoryWarningUi | missing: MissingMandatory, showInsert: Boolean (the button "Chèn vào Block") | PreCheckUiState |
| GateDialogUi | severity3Count: Int, missingMandatoryCount: Int, notChecked: Boolean (the script could not be checked; the dialog shows the string key `gate_dialog_not_checked` and the same two actions); actions continue and go back to editing | PreCheckUiState |
| GateDialogResult (added by F04, A-F04-126) | enum CONFIRMED (the override was recorded), CANCELLED (the user went back to editing) | rows 46, 47 |
| GateDialogCallback (added by F04, A-F04-126) | fun interface with `onResult(result: GateDialogResult): Unit`, implemented by the host screen (TimelineScreen) | rows 46, 47 |
| PreLiveUiEvent / PreLiveUiEffect / PreLiveUiState (F10, A-SP-28, A-SP-63) | defined in the F10 SAD; F04 uses PreLiveUiEvent StartRequested(sessionId) and GateDialogResult(sessionId, result: GateDialogResult), PreLiveUiEffect Navigate(route, sessionId?), and the fields `gateDialog` and `busy` of PreLiveUiState; there is no effect that opens the dialog and no separate confirmed event any more: the dialog is drawn from the state `gateDialog`, and the only event of the result is GateDialogResult | rows 43, 44, 53 |
| PreCheckUiEvent (added by F04) | sealed: ScreenOpened(sessionId), ScreenClosed, MarkTapped(item), PopoverDismissed, ReplaceTapped, InsertMandatoryTapped(missing), GateDialogRequested(sessionId) (idempotent: a rotation sends it again and gets the same dialog), ConfirmContinue, ConfirmBack, GateDialogDismissed (back press or tap outside, handled as ConfirmBack, A-F04-212) | row 19 |
| PreCheckUiEffect (added by F04) | sealed: GateResult(result: GateDialogResult) (one per way out of the dialog; the host forwards it to F10), ShowSnackbar(messageKey: String) (keys of the skipped fixes) | row 21 |
| String keys added by F04 (A-F04-213, A-F04-203) | `precheck_fix_stale` = "Nội dung đã đổi, hãy chọn lại cụm từ."; `precheck_fix_block_missing` = "Không tìm thấy đoạn cần sửa."; `precheck_fix_save_failed` = "Chưa lưu được, hãy thử lại."; `precheck_not_checked` = "Chưa kiểm tra được kịch bản."; `gate_dialog_not_checked` = "Chưa kiểm tra được kịch bản. Bạn có muốn tiếp tục?"; these strings are not in the SRS (A-F04-214) | rows 19, 21 |
| Constants (A-F04-103, A-F04-106, A-F04-203) | DEBOUNCE_MS = 300, HOLD_RUN_MAX_MS = 100, FIRST_FRAME_BUDGET_MS = 500, INDEX_WAIT_MAX_MS = 3000 (a design budget, not measured), MANDATORY_COVERAGE_THRESHOLD = 1.0, TECHLOG_SOURCE = "precheck" | ScanScheduler, ScriptScanner, RuleIndexHolder, PreCheckService |
| Shared types used | AppDispatchers, Plan, Entitlement, Platform, SessionType: defined in `shared_ports.md` section 2 | rows 26, 30, 35, 49, 50 |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-SCRIPT-SCAN | 33, 6, 1 | A saved script or block makes `ScriptRepository` emit the event; the service collects it after `open`; the scan of a script loaded when S07 opens is `scanSession` (SRS Q13) |
| IF-PRECHECK-INPUT | 19, 43, 46, 47 | Every user action of S07 (edit, tap on a mark, replace, insert, dialog buttons, opening) reaches the ViewModel as a `PreCheckUiEvent`; the start tap of S08 reaches F10 as `PreLiveUiEvent.StartRequested` and the dialog is drawn on request of the host (A-SP-28) |
| IF-DICT-RULES | 26, 27, 28, 29, 34, 35 | Snapshot, version and session query go to the resolver; the entry by id gives the reason and the policy source |
| IF-PERSONAL-KEYWORDS | 26, 31 | The holder reads the current list and passes it to the resolver; the list stays in memory and is never written by PreCheck |
| IF-MATCH-REQUEST | 22, 23, 24 | Build the index, scan written text, measure mandatory coverage |
| IF-MATCH-RESULT | 23, 24, 25 | `MatchHit` list with offsets, `CoverageResult` and `IndexStatus`; PreCheck only uses these results |
| IF-PRECHECK-UI | 3, 20, 21, 44, 45, 52, 53 | The report and the phase become `PreCheckUiState`; effects carry the dialog result and messages; the layer is embedded by `render`, the marks reach the block text through `markTransformation`, and the dialog is shown while `gateDialog` of F10 is set |
| IF-LOCALDB | 32, 39, 40, 41 | Read blocks, store a fixed block through `ScriptEditor`, append the override line to the technical log |
| IF-PRECHECK-SESSION | 36, 37, 42 | Observe the phase; DRAFT to READY after the scan; READY to PRECHECK is written by `LiveEngine.beginPrecheck` at the start (A-SP-28) |
| IF-PRECHECK-RESULT | 4, 5, 42 | The gate decision that `LiveEngine.beginPrecheck` reads and the override record that the ViewModel writes before the session enters PRECHECK |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 4 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow. The callers shown in the scenarios are the components of 2.2; the fixture is the session s-001 with 6 script blocks, of which block b3 is the block of the TPBVSK product.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_PreCheck_INIT_SQ_001<br>
**Description:** DI creates the pre-check singletons, the app navigates to S07, the ViewModel subscribes the phase and the report, the service starts its collectors (saved-script events, due triggers, changes of the rule inputs) and the index load on open, the index load waits for the start gate, the ViewModel asks for the first scan of the stored script, and every collector is cancelled when the user leaves S07. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | ScriptRepository | SessionRepository | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not displayed | Not created | Not created | Not created | Not created | Not created | No collector of PreCheck | No collector of PreCheck | Plan and personal keywords loading or loaded by the app start |
| 1. Create the singletons | — | — | Created as a singleton; keeps the report of one open session at most<br>*Interface: Not needed* | Created as a singleton; holds one pending trigger at most<br>*Interface: Not needed* | Created as a singleton; builds nothing before S07 opens<br>*Interface: Not needed* | Created as a singleton; keeps no state between scans<br>*Interface: Not needed* | — | — | — |
| 2. Open S07 and subscribe the ViewModel | Compose the pre-check layer of S07<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Collect the UiState of the layer<br>*Interface: PreCheckViewModel.uiState* | Create the ViewModel and return the StateFlow<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | — | Subscribe the phase of the session<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | Return the Flow of the phase<br>*Interface: SessionRepository.observePhase* | — |
| ↳ | — | Subscribe the latest report<br>*Interface: PreCheckService.latestReport* | Return the Flow of the report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | — | Publish the first UiState: no mark, no warning, start control disabled (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Collect the one-shot effects<br>*Interface: PreCheckViewModel.effects* | Return the Flow of the effects<br>*Interface: PreCheckViewModel.effects* | — | — | — | — | — | — | — |
| 3. Open the session of the pre-check | Send the event ScreenOpened with the session id<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and open the session<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Open the pre-check of session s-001; a second call for the same session does nothing<br>*Interface: PreCheckService.open* | Start the collectors and the index load<br>*Interface: PreCheckService.open* | — | — | — | — | — | — |
| ↳ | — | — | Subscribe the saved-script events<br>*Interface: ScriptRepository.savedEvents* | — | — | — | Return the SharedFlow of the events<br>*Interface: ScriptRepository.savedEvents* | — | — |
| ↳ | — | — | Subscribe the due triggers<br>*Interface: ScanScheduler.due* | Return the Flow of the triggers<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| ↳ | — | — | Subscribe the changes of the rule inputs<br>*Interface: RuleIndexHolder.changes* | — | Return the Flow of the changes<br>*Interface: RuleIndexHolder.changes* | — | — | — | — |
| ↳ | — | — | Start the load of the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Load the rules and build the index in the background<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | — | — | Wait for the start gate before the first read of the plan and the personal keywords<br>*Interface: AppStartGate.await* | — | — | — | Return at once when ready, otherwise after 2 s at most<br>*Interface: AppStartGate.await* |
| 4. Ask the first scan of the stored script | — | Ask for one scan of the script now; it waits for the index and scans the stored blocks<br>*Interface: PreCheckService.scanSession* | Scan the whole script after the index is ready; the steps are in the scenarios of LD_PreLiveCheck_UC_001<br>*Interface: PreCheckService.scanSession* | — | — | — | — | — | — |
| 5. Leave S07 | Receive the back action<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Send the event ScreenClosed<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and close the session<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Close the pre-check of session s-001<br>*Interface: PreCheckService.close* | Cancel the collectors and free the memory<br>*Interface: PreCheckService.close* | — | — | — | — | — | — |
| ↳ | — | — | Drop the pending trigger<br>*Interface: ScanScheduler.reset* | Clear the timer and the trigger<br>*Interface: ScanScheduler.reset* | — | — | — | — | — |
| ↳ | — | — | Release the rules and the index<br>*Interface: RuleIndexHolder.release* | — | Drop the index<br>*Interface: RuleIndexHolder.release* | — | — | — | — |
| ↳ | — | — | Cancel the collector<br>*Interface: Not needed* | — | — | — | Collector cancelled<br>*Interface: Not needed* | — | — |
| ↳ | — | — | Cancel the collector of the changes<br>*Interface: Not needed* | — | Collector cancelled<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Cancel the collector<br>*Interface: Not needed* | — | — | — | — | — | Collector cancelled<br>*Interface: Not needed* | — |
| ↳ | — | Cancel the collector<br>*Interface: Not needed* | Collector cancelled<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Not displayed | Cleared; collectors cancelled | Singleton ready; no open session and no collector | Singleton ready; no pending trigger | Singleton ready; no index | Singleton ready; stateless | No collector of PreCheck | No collector of PreCheck | Unchanged |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreCheck_INIT_SQ_001

#### Sequence: LD_PreCheck_INIT_SQ_001 — Create the components, open S07, subscribe the collectors, ask the first scan and clean up on leaving   (Scenario: INIT)
Participants: P1=User · P2=System · P3=PreCheckPanel · P4=PreCheckViewModel · P5=PreCheckService · P6=ScanScheduler · P7=RuleIndexHolder · P8=ScriptScanner · P9=ScriptRepository · P10=SessionRepository · P11=AppStartGate
Input States: PreCheckPanel = Not displayed; PreCheckViewModel = Not created; PreCheckService = Not created; ScanScheduler = Not created; RuleIndexHolder = Not created; ScriptScanner = Not created; ScriptRepository = No collector of PreCheck; SessionRepository = No collector of PreCheck; AppStartGate = Plan and personal keywords loading or loaded by the app start
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | PreCheckService | create PreCheckService (singleton) | — | create |  | Trigger: System; thread=Main; takes the scheduler, the holder, the scanner and AppDispatchers by constructor; starts no collector (A-F04-120); Output: PreCheckService = Singleton ready; no open session and no collector |
| 2 | System | ScanScheduler | create ScanScheduler (singleton) | — | create |  | no timer yet; Output: ScanScheduler = Singleton ready; no pending trigger |
| 3 | System | RuleIndexHolder | create RuleIndexHolder (singleton) | — | create |  | holds no index; takes AppStartGate and AppDispatchers by constructor; Output: RuleIndexHolder = Singleton ready; no index |
| 4 | System | ScriptScanner | create ScriptScanner (singleton) | — | create |  | pure; Output: ScriptScanner = Singleton ready; stateless |
| 5 | System | PreCheckPanel | navigate to route script_edit(sessionId) | — | async |  | thread=Main |
| 5.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.uiState() | — → StateFlow<PreCheckUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 5.1.1 | PreCheckViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription) |
| 5.1.2 | PreCheckViewModel | PreCheckService | PreCheckService.latestReport(sessionId) | String → Flow<PreCheckReport?> | sync |  | collector registered (architectural subscription) |
| 5.1.3 | PreCheckViewModel | PreCheckViewModel | publish the first UiState: no mark, no warning, start control disabled (internal) | — | self |  |  |
| 5.2 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.effects() | — → Flow<PreCheckUiEffect> | sync |  | collector registered (architectural subscription) |
| 5.3 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ScreenOpened) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 5.3.1 | PreCheckViewModel | PreCheckService | PreCheckService.open(sessionId) | String → Unit | sync |  | main-safe; returns at once; idempotent: a second call for the same session id does nothing (A-F04-208) |
| 5.3.1.1 | PreCheckService | ScriptRepository | ScriptRepository.savedEvents() | — → SharedFlow<ScriptSavedEvent> | sync |  | collector registered (architectural subscription) |
| 5.3.1.2 | PreCheckService | ScanScheduler | ScanScheduler.due() | — → Flow<ScanTrigger> | sync |  | collector registered (architectural subscription) |
| 5.3.1.3 | PreCheckService | RuleIndexHolder | RuleIndexHolder.changes() | — → Flow<Unit> | sync |  | collector registered (architectural subscription); the signal makes the service submit RULES_CHANGED (A-F04-209) |
| 5.3.1.4 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | async |  | thread=Dispatchers.Default; loads the rules and builds the index, 1 s at most, without waiting (A-SP-12; a design budget, not measured); every later caller joins this build (A-F04-211) |
| 5.3.1.4.1 | RuleIndexHolder | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; waits until the app start has loaded the plan and the personal keywords, 2 s at most (A-SP-51, A-F04-203) |
| 5.3.2 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | async |  | suspend; called in viewModelScope after open: the first scan of S07 is asked by the ViewModel and no trigger is submitted for it (A-F04-206); it joins the index build, 3 s at most; the scan steps are in LD_PreLiveCheck_UC_001_SQ_008 and the failure branch in LD_PreLiveCheck_UC_001_SQ_012 |
| 6 | User | PreCheckPanel | leave S07 (back) | — | async |  | Trigger: Touch; exit sequence |
| 6.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ScreenClosed) | PreCheckUiEvent → Unit | sync |  | thread=Main; Output: PreCheckPanel = Not displayed |
| 6.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.close(sessionId) | String → Unit | sync |  | main-safe |
| 6.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.reset() | — → Unit | sync |  | drops the pending trigger and the timer |
| 6.1.1.2 | PreCheckService | RuleIndexHolder | RuleIndexHolder.release() | — → Unit | sync |  | frees the index RAM |
| 6.1.1.3 | PreCheckService | ScriptRepository | cancel the savedEvents collector | — | destroy |  | collector cancelled; Output: ScriptRepository = No collector of PreCheck |
| 6.1.1.4 | PreCheckService | RuleIndexHolder | cancel the changes collector | — | destroy |  | collector cancelled |
| 6.1.2 | PreCheckViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | viewModelScope is cleared; Output: SessionRepository = No collector of PreCheck |
| 6.1.3 | PreCheckViewModel | PreCheckService | cancel the latestReport collector | — | destroy |  | collector cancelled; Output: PreCheckViewModel = Cleared; collectors cancelled |

---

### 3.1.2 PreLiveCheck – Scan and Mark Script

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PreLiveCheck_UC_001<br>
**Description:** The SW shall scan the script of the session on the device for phrases of the effective dictionary rules whenever the AI returns a result or the user edits the script text, and shall mark each matched phrase according to its severity.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Scan Script and Mark Severity 3 Phrase When the AI Result Arrives

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_001<br>
**Description:** The AI script of 6 blocks is stored while the rule index is Ready; the saved event is due at once, the scan marks "cam kết khỏi 100%" with a red background, and the session moves from DRAFT to READY with the start control enabled. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open; no mark; start control disabled | UiState with no mark; startEnabled false | Session s-001 open; no report | No pending trigger | Index Ready with 312 terms, dictionary version 12 | Stateless | Stateless | AI script of 6 blocks arrives | Phase DRAFT | Clock running |
| 1. Store the AI script | — | — | — | — | — | — | — | Store the 6 blocks of the AI script after the server filter<br>*Interface: Not needed* | — | — |
| ↳ | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source AI<br>*Interface: ScriptRepository.savedEvents* | — | — |
| ↳ | — | — | Submit the trigger AI_RESULT<br>*Interface: ScanScheduler.submit* | Mark the trigger due at once<br>*Interface: ScanScheduler.submit* | — | — | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit AI_RESULT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — | — |
| 2. Load the rules | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules of 312 terms<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — | — |
| 3. Read the script and scan it | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* | — | — |
| ↳ | — | — | Read the time for the report<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the scan time<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | Send the 6 blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Scan the blocks and build the report<br>*Interface: ScriptScanner.scan* | — | — | — | — |
| ↳ | — | — | — | — | — | Scan the 6 blocks one by one (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | — | Send the text of one block and the index<br>*Interface: Matcher.scanWritten* | Return 1 hit in b3 and none in the other 5 blocks<br>*Interface: Matcher.scanWritten* | — | — | — |
| ↳ | — | — | — | — | — | Ask the status of the index<br>*Interface: Matcher.indexStatus* | Return READY<br>*Interface: Matcher.indexStatus* | — | — | — |
| 4. Publish the report and draw the mark | — | — | Publish the report: 1 item of severity 3 in block b3, indexReady true, nothing stored (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — | — |
| ↳ | — | Map the item to a MarkUi RED_BACKGROUND with offsets 13 to 30 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | Draw "cam kết khỏi 100%" with background #DC2626 and text #FFFFFF; show no compliance text (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Move the session to READY | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* | — |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* | — |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* | — |
| ↳ | Enable the start control<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 1 red mark on block b3; start control enabled; no compliance text | UiState with 1 mark RED_BACKGROUND; startEnabled true | Report with 1 item of severity 3; 0 violation events stored | — | Index unchanged | — | — | 6 blocks stored | Phase READY | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_001

#### Sequence: LD_PreLiveCheck_UC_001_SQ_001 — Scan the AI script, mark the severity 3 phrase red and move the session to READY   (Scenario: LD_PreLiveCheck_UC_001_SC_MAIN_001)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository · P10=SessionRepository · P11=TimeSource
Input States: PreCheckPanel = S07 open, no mark, start control disabled; PreCheckViewModel = UiState with no mark, startEnabled false; PreCheckService = Session s-001 open, no report; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms, dictionary version 12; ScriptScanner = Stateless; Matcher = Stateless; ScriptRepository = AI script of 6 blocks arrives; SessionRepository = Phase DRAFT; TimeSource = Clock running
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptRepository | store the AI script result as 6 blocks of session s-001 | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source AI; the collector never blocks the writer |
| 1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | main-safe; AI_RESULT is not debounced (A-F04-104) |
| 1.1.1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts here (NFR LD_NFR_PERFORMANCE_141) |
| 1.1.1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index Ready, so no wait; main-safe; Output: RuleIndexHolder = Index unchanged |
| 1.1.1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = 6 blocks stored |
| 1.1.1.1.3 | PreCheckService | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.1.1.1.4 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.4.1 | ScriptScanner | ScriptScanner | scan the 6 blocks one by one (internal) | — | self | loop [6 blocks] |  |
| 1.1.1.1.4.1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | pure; 1 hit in block b3: entry T-017, severity 3, offsets 13 to 30 |
| 1.1.1.1.4.1.2 | — | — | — | — | — | end |  |
| 1.1.1.1.4.2 | ScriptScanner | Matcher | Matcher.indexStatus(index) | ForbiddenIndex → IndexStatus | sync |  | READY |
| 1.1.1.1.5 | PreCheckService | PreCheckService | publish the report: 1 item of severity 3 in block b3, indexReady true, nothing stored (internal) | — | self |  | findings stay in RAM only (BR-004) |
| 1.1.1.1.6 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.1.1.6.1 | PreCheckViewModel | PreCheckViewModel | map the item to a MarkUi RED_BACKGROUND with offsets 13 to 30 (internal) | — | self |  |  |
| 1.1.1.1.6.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame with the mark ends the 500 ms budget |
| 1.1.1.1.6.2.1 | PreCheckPanel | PreCheckPanel | draw "cam kết khỏi 100%" with background #DC2626 and text #FFFFFF; show no compliance text (internal) | — | self |  |  |
| 1.1.1.1.7 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.1.1.8 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; the script has 6 blocks, so the scan counts as complete; Output: PreCheckService = Report with 1 item of severity 3; 0 violation events stored |
| 1.1.1.1.8.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.1.1.8.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = 1 red mark on block b3; start control enabled; no compliance text; Output: PreCheckViewModel = UiState with 1 mark RED_BACKGROUND; startEnabled true |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Scan Edited Text 300 ms After the Last Edit

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_002<br>
**Description:** The user types "cam kết khỏi 100%" into block b3; the typed text gets an inline hint only, nothing is stored and no mark is drawn; when the user taps Save the saved event restarts a 300 ms timer, the scan runs when it ends, the stored phrase gets a red background through the mark transformation, and the session stays READY. Trigger: Touch

| Step | ScriptEditorScreen | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Editor of S07 shows block b3 | No mark; start control enabled | startEnabled true | Editor of F02 shows block b3 | Idle | Session s-001 open; report with 0 items | No pending trigger | Index Ready with 312 terms | — | — | Script of 6 blocks stored | Phase READY |
| 1. Type the text | — | — | — | Receive the typed text of block b3<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask the inline scan of the typed text<br>*Interface: PreCheckService.scanText* | — | Scan the text for the hint only; nothing is stored<br>*Interface: PreCheckService.scanText* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | — | — | — | Send the typed text and the index<br>*Interface: Matcher.scanWritten* | — | — | — | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — |
| ↳ | — | — | — | Show the inline hint only; the report of PreCheck stays as it is and no mark is drawn from the typed text (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 2. Save the edit | — | — | — | Receive the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Send the new text of b3<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b3<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* | — |
| ↳ | — | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* | — |
| 3. Wait 300 ms after the last save | — | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Wait 300 ms without another save (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| 4. Scan the script | — | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — |
| ↳ | — | — | — | — | — | Publish the report with 1 item; phase stays as it is (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 5. Mark the stored phrase | — | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark RED_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| ↳ | Apply the transformation with background #DC2626 and text #FFFFFF on offsets 13 to 30, because the field text equals the stored text<br>*Interface: PreCheckPanel.markTransformation* | Hand the mark transformation of block b3 to the editing frame<br>*Interface: PreCheckPanel.markTransformation* | — | — | — | — | — | — | — | — | — | — |
| 6. Keep the phase READY | — | — | — | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase READY<br>*Interface: SessionRepository.get* |
| ↳ | — | — | — | — | — | The phase is READY, so no phase is written and the start control stays enabled (A-F04-112) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Block b3 drawn with the phrase marked | 1 red mark on block b3; start control still enabled | — | Hint shown while typing; text stored after Save | — | Report with 1 item of severity 3 | No pending trigger after the scan | — | — | — | Block b3 updated | Phase READY; no write |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_002

#### Sequence: LD_PreLiveCheck_UC_001_SQ_002 — Hint while typing, scan 300 ms after the save and mark the stored phrase red while READY   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=PreCheckPanel · P4=PreCheckViewModel · P5=ScriptEditorViewModel · P6=ScriptEditor · P7=PreCheckService · P8=ScanScheduler · P9=RuleIndexHolder · P10=ScriptScanner · P11=Matcher · P12=ScriptRepository · P13=SessionRepository
Input States: ScriptEditorScreen = Editor of S07 shows block b3; PreCheckPanel = No mark, start control enabled; PreCheckViewModel = startEnabled true; ScriptEditorViewModel = Editor of F02 shows block b3; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 0 items; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = Script of 6 blocks stored; SessionRepository = Phase READY
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | type a sentence with "cam kết khỏi 100%" into block b3 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | ScriptEditorViewModel | PreCheckService | PreCheckService.scanText(sessionId, text) | String, String → Result<List<MatchHit>> | sync |  | suspend; main-safe; 300 ms after the last keystroke; inline hint only: nothing is stored and no mark is drawn from typed text (A-F04-205); a failure result would mean "not checked" (A-SP-51) |
| 1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; the three inputs are unchanged, so the index is reused |
| 1.1.2 | PreCheckService | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in the typed text: severity 3, offsets 13 to 30 |
| 1.2 | ScriptEditorViewModel | ScriptEditorViewModel | show the inline hint only; the report of PreCheck stays as it is and no mark is drawn from the typed text (internal) | — | self |  | Output: PreCheckService = Session s-001 open; report with 0 items (unchanged) |
| 2 | User | ScriptEditorViewModel | tap Save on block b3 | — | async |  | Trigger: Touch; thread=Main; the text is stored on this tap (A-F04-205) |
| 2.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 2.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 2.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 2.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer (A-F04-103); the source MANUAL maps to USER_EDIT |
| 2.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another save (internal) | — | self |  | the wait is not counted in the 500 ms budget |
| 2.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; 300 ms after the last save; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the scan |
| 2.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; the three inputs are unchanged, so the index is reused |
| 2.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b3 updated |
| 2.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 2.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b3: severity 3, offsets 13 to 30 |
| 2.1.1.1.1.2.4 | PreCheckService | PreCheckService | publish the report with 1 item; phase stays as it is (internal) | — | self |  |  |
| 2.1.1.1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 2.1.1.1.1.2.5.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame with the mark ends the 500 ms budget |
| 2.1.1.1.1.2.5.1.1 | PreCheckPanel | ScriptEditorScreen | PreCheckPanel.markTransformation(blockId) | String → VisualTransformation | async |  | thread=Main; the editing frame asks it for block b3 when it recomposes and applies it only while the field text equals the stored text, which holds after the save; offsets 13 to 30 get background #DC2626 and text #FFFFFF (A-F04-204; chưa kiểm chứng); Output: PreCheckPanel = 1 red mark on block b3; start control still enabled |
| 2.1.1.1.1.2.6 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe; Output: SessionRepository = Phase READY; no write |
| 2.1.1.1.1.2.7 | PreCheckService | PreCheckService | the phase is READY, so no phase is written and the start control stays enabled (A-F04-112) (internal) | — | self |  | Output: PreCheckService = Report with 1 item of severity 3 |

##### 3.1.2.2.2 Mark Severity 2 Phrase With Yellow Background

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_003<br>
**Description:** The user types "tốt nhất" into block b2 on a Pro plan and taps Save; the scan 300 ms after the save returns a severity 2 hit and the phrase gets a yellow background with black text; the session stays READY. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No mark; start control enabled | startEnabled true | Editor of F02 shows block b2 | Idle | Session s-001 open; report with 0 items | No pending trigger | Index Ready with 312 terms of the Pro rule set (severity 2 terms exist only there) | — | — | Script of 6 blocks stored |
| 1. Save the edit | — | — | Receive the typed text of block b2 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of b2<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b2<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* |
| 2. Wait 300 ms and scan | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another edit (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — |
| ↳ | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached Pro rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b2<br>*Interface: Matcher.scanWritten* | Return the hit "tốt nhất" of severity 2<br>*Interface: Matcher.scanWritten* | — |
| 3. Mark the phrase yellow | — | — | — | — | Publish the report with 1 item of severity 2 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | — | Map severity 2 to YELLOW_BACKGROUND with offsets 12 to 20 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Draw "tốt nhất" with background #FBBF24 and text #000000<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark YELLOW_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 1 yellow mark on block b2; start control still enabled | — | — | — | Report with 1 item of severity 2 | No pending trigger after the scan | — | — | — | Block b2 updated |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_003

#### Sequence: LD_PreLiveCheck_UC_001_SQ_003 — Mark a severity 2 phrase with a yellow background   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository
Input States: PreCheckPanel = No mark, start control enabled; PreCheckViewModel = startEnabled true; ScriptEditorViewModel = Editor of F02 shows block b2; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 0 items; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms of the Pro rule set (severity 2 terms exist only there); ScriptRepository = Script of 6 blocks stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | type a sentence with "tốt nhất" into block b2 and tap Save | — | async |  | Trigger: Touch; thread=Main; the text is stored on the tap (A-F04-205) |
| 1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another edit (internal) | — | self |  |  |
| 1.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the scan |
| 1.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b2 updated |
| 1.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b2: entry T-044 "tốt nhất", severity 2, offsets 12 to 20 |
| 1.1.1.1.1.2.4 | PreCheckService | PreCheckService | publish the report with 1 item of severity 2 (internal) | — | self |  |  |
| 1.1.1.1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 1 item of severity 2 |
| 1.1.1.1.1.2.5.1 | PreCheckViewModel | PreCheckViewModel | map severity 2 to YELLOW_BACKGROUND with offsets 12 to 20 (internal) | — | self |  |  |
| 1.1.1.1.1.2.5.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = 1 yellow mark on block b2; start control still enabled |

##### 3.1.2.2.3 Mark Severity 1 Phrase With Underline

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_004<br>
**Description:** The user types a severity 1 term into block b4 on a Pro plan and taps Save; the scan 300 ms after the save returns a severity 1 hit and the phrase gets a grey-yellow underline without a background; the session stays READY. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No mark; start control enabled | startEnabled true | Editor of F02 shows block b4 | Idle | Session s-001 open; report with 0 items | No pending trigger | Index Ready with 312 terms of the Pro rule set (severity 1 terms exist only there) | — | — | Script of 6 blocks stored |
| 1. Save the edit | — | — | Receive the typed text of block b4 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of b4<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b4<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* |
| 2. Wait 300 ms and scan | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another edit (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — |
| ↳ | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached Pro rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b4<br>*Interface: Matcher.scanWritten* | Return the hit of severity 1<br>*Interface: Matcher.scanWritten* | — |
| 3. Underline the phrase | — | — | — | — | Publish the report with 1 item of severity 1 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | — | Map severity 1 to GREY_YELLOW_UNDERLINE, no background (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Draw a grey-yellow underline and no background<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark GREY_YELLOW_UNDERLINE<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 1 underlined phrase in block b4 and no background; start control still enabled | — | — | — | Report with 1 item of severity 1 | No pending trigger after the scan | — | — | — | Block b4 updated |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_004

#### Sequence: LD_PreLiveCheck_UC_001_SQ_004 — Mark a severity 1 phrase with a grey-yellow underline   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository
Input States: PreCheckPanel = No mark, start control enabled; PreCheckViewModel = startEnabled true; ScriptEditorViewModel = Editor of F02 shows block b4; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 0 items; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms of the Pro rule set (severity 1 terms exist only there); ScriptRepository = Script of 6 blocks stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | type a sentence with a severity 1 term into block b4 and tap Save | — | async |  | Trigger: Touch; thread=Main; the text is stored on the tap (A-F04-205) |
| 1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another edit (internal) | — | self |  |  |
| 1.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the scan |
| 1.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b4 updated |
| 1.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b4: entry T-091, severity 1 |
| 1.1.1.1.1.2.4 | PreCheckService | PreCheckService | publish the report with 1 item of severity 1 (internal) | — | self |  |  |
| 1.1.1.1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 1 item of severity 1 |
| 1.1.1.1.1.2.5.1 | PreCheckViewModel | PreCheckViewModel | map severity 1 to GREY_YELLOW_UNDERLINE, no background (internal) | — | self |  |  |
| 1.1.1.1.1.2.5.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = 1 underlined phrase in block b4 and no background; start control still enabled |

##### 3.1.2.2.4 Not Mark a Phrase in an Allowlisted Context

###### 3.1.2.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_005<br>
**Description:** The user types "không cam kết 100%" into block b3 and taps Save; the matcher finds the banned term inside the allowlisted context and returns no hit, so the scan 300 ms after the save marks nothing and the session stays READY. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No mark; start control enabled | startEnabled true | Editor of F02 shows block b3 | Idle | Session s-001 open; report with 0 items | No pending trigger | Index Ready; the allowlist holds the context "không cam kết 100%" | — | — | Script of 6 blocks stored |
| 1. Save the edit | — | — | Receive the typed text of block b3 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of b3<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b3<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* |
| 2. Wait 300 ms and scan | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another edit (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — |
| ↳ | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return an empty list<br>*Interface: Matcher.scanWritten* | — |
| 3. Show no mark | — | — | — | — | Publish the report with 0 items; the PreCheck code does not filter again (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | Draw the sentence without any mark<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with no mark<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | No mark in the sentence; start control still enabled | — | — | — | Report with 0 items | No pending trigger after the scan | — | — | — | Block b3 updated |

###### 3.1.2.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_005

#### Sequence: LD_PreLiveCheck_UC_001_SQ_005 — Leave a banned term unmarked inside an allowlisted context   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository
Input States: PreCheckPanel = No mark, start control enabled; PreCheckViewModel = startEnabled true; ScriptEditorViewModel = Editor of F02 shows block b3; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 0 items; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready, the allowlist holds the context "không cam kết 100%"; ScriptRepository = Script of 6 blocks stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | type "không cam kết 100%" into block b3 and tap Save | — | async |  | Trigger: Touch; thread=Main; the text is stored on the tap (A-F04-205) |
| 1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another edit (internal) | — | self |  |  |
| 1.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the scan |
| 1.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b3 updated |
| 1.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | the match sits inside the allowlist context, so the matcher drops it (SRS Q4 data, F05 SAD 2.4.1) |
| 1.1.1.1.1.2.4 | PreCheckService | PreCheckService | publish the report with 0 items; the PreCheck code does not filter again (internal) | — | self |  |  |
| 1.1.1.1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 0 items |
| 1.1.1.1.1.2.5.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = No mark in the sentence; start control still enabled |

##### 3.1.2.2.5 Show No Marks and No Compliance Claim When the Script Has No Findings

###### 3.1.2.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_006<br>
**Description:** The AI script has no phrase of the effective rules; the scan returns an empty report, the panel shows no mark and no text that claims compliance, and the session moves from DRAFT to READY. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open; no mark; start control disabled | startEnabled false | Session s-001 open; no report | No pending trigger | Index Ready with 312 terms | — | — | AI script of 5 blocks arrives | Phase DRAFT |
| 1. Store the AI script | — | — | — | — | — | — | — | Store the 5 blocks of the AI script<br>*Interface: Not needed* | — |
| ↳ | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source AI<br>*Interface: ScriptRepository.savedEvents* | — |
| ↳ | — | — | Submit the trigger AI_RESULT<br>*Interface: ScanScheduler.submit* | Mark the trigger due at once<br>*Interface: ScanScheduler.submit* | — | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit AI_RESULT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| 2. Scan all sentences | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 5 blocks<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Send the 5 blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Scan all sentences and build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | Scan the 5 blocks one by one (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | — | — | Send the text of one block<br>*Interface: Matcher.scanWritten* | Return an empty list<br>*Interface: Matcher.scanWritten* | — | — |
| 3. Show no mark and no claim | — | — | Publish the report with 0 items, indexReady true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | Draw the text with no mark<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 0 marks and 0 warnings<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | Show no text that states or implies compliance with a policy or the law (BR-005, SRS Q12) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 4. Move the session to READY | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* |
| ↳ | Enable the start control<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | No mark; no text about compliance with a policy or a law; start control enabled | UiState with 0 marks; startEnabled true | Report with 0 items and scan completed | — | — | — | — | — | Phase READY |

###### 3.1.2.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_006

#### Sequence: LD_PreLiveCheck_UC_001_SQ_006 — Show no marks and no compliance claim, then move the session to READY   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository · P10=SessionRepository
Input States: PreCheckPanel = S07 open, no mark, start control disabled; PreCheckViewModel = startEnabled false; PreCheckService = Session s-001 open, no report; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = AI script of 5 blocks arrives; SessionRepository = Phase DRAFT
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptRepository | store the AI script result as 5 blocks of session s-001 | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source AI |
| 1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | AI_RESULT is not debounced |
| 1.1.1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts |
| 1.1.1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index Ready |
| 1.1.1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.1.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.3.1 | ScriptScanner | ScriptScanner | scan the 5 blocks one by one (internal) | — | self | loop [5 blocks] |  |
| 1.1.1.1.3.1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | no phrase of the effective rules in this block |
| 1.1.1.1.3.1.2 | — | — | — | — | — | end |  |
| 1.1.1.1.4 | PreCheckService | PreCheckService | publish the report with 0 items, indexReady true (internal) | — | self |  |  |
| 1.1.1.1.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.1.1.5.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget |
| 1.1.1.1.5.1.1 | PreCheckPanel | PreCheckPanel | show no text that states or implies compliance with a policy or the law (BR-005, SRS Q12) (internal) | — | self |  |  |
| 1.1.1.1.6 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.1.1.7 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; scan completed on 5 blocks; Output: PreCheckService = Report with 0 items and scan completed |
| 1.1.1.1.7.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.1.1.7.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = No mark; no text about compliance with a policy or a law; start control enabled; Output: PreCheckViewModel = UiState with 0 marks; startEnabled true |

##### 3.1.2.2.6 Scan the Script While the Device Is Offline

###### 3.1.2.2.6.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_006<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_007<br>
**Description:** The device has no network; the user types "cam kết khỏi 100%" into block b3 and taps Save, the scan 300 ms later marks it red, and the whole path reads only local data, so no network request is sent. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | DictionaryStore | EntitlementRepository | PersonalKeywordStore | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No mark; start control enabled | — | Editor of F02 shows block b3; device offline | Idle | Session s-001 open; report with 0 items | No pending trigger | Index Ready with 312 terms built from the local dictionary | — | — | Local dictionary version 12 | Cached plan PRO | 0 personal keywords | Script of 6 blocks stored |
| 1. Save the edit | — | — | Receive the typed text of block b3 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of b3<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b3<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* |
| 2. Wait 300 ms | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another edit (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — | — | — |
| 3. Check the local inputs of the index | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules after the checks<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the active dictionary version<br>*Interface: DictionaryStore.activeVersion* | — | — | Return 12, equal to the build<br>*Interface: DictionaryStore.activeVersion* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the cached plan<br>*Interface: EntitlementRepository.current* | — | — | — | Return PRO, equal to the build<br>*Interface: EntitlementRepository.current* | — | — |
| ↳ | — | — | — | — | — | — | Read the personal keywords<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list, equal to the build<br>*Interface: PersonalKeywordStore.current* | — |
| 4. Scan and mark | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — | — | — |
| ↳ | Draw the phrase with background #DC2626; 0 network requests<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark RED_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | 1 red mark on block b3; 0 network requests sent | — | — | — | Report with 1 item of severity 3 | No pending trigger after the scan | Index reused; no rebuild | — | — | — | — | — | — |

###### 3.1.2.2.6.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_007

#### Sequence: LD_PreLiveCheck_UC_001_SQ_007 — Scan and mark the script on the device while it is offline   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_006)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=DictionaryStore · P12=EntitlementRepository · P13=PersonalKeywordStore · P14=ScriptRepository
Input States: PreCheckPanel = No mark, start control enabled; ScriptEditorViewModel = Editor of F02 shows block b3, device offline; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 0 items; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms built from the local dictionary; DictionaryStore = Local dictionary version 12; EntitlementRepository = Cached plan PRO; PersonalKeywordStore = 0 personal keywords; ScriptRepository = Script of 6 blocks stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | type a sentence with "cam kết khỏi 100%" into block b3 and tap Save | — | async |  | Trigger: Touch; thread=Main; network = none; the text is stored on the tap (A-F04-205) |
| 1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe; local Room write |
| 1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another edit (internal) | — | self |  |  |
| 1.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the scan |
| 1.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; compares three in-memory values, so no I/O and no network |
| 1.1.1.1.1.2.1.1 | RuleIndexHolder | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | StateFlow value; local |
| 1.1.1.1.1.2.1.2 | RuleIndexHolder | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | StateFlow value; the cached plan is used offline |
| 1.1.1.1.1.2.1.3 | RuleIndexHolder | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | StateFlow value; local, never sent; Output: RuleIndexHolder = Index reused; no rebuild |
| 1.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | pure; 1 hit in b3: severity 3, offsets 13 to 30 |
| 1.1.1.1.1.2.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 1 item of severity 3 |
| 1.1.1.1.1.2.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = 1 red mark on block b3; 0 network requests sent |

##### 3.1.2.2.7 Scan a Script Loaded From a Template or a Previous Session When S07 Opens

###### 3.1.2.2.7.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_007<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_008<br>
**Description:** The user opens S07 for a DRAFT session whose script came from a template; opening starts the index load, then the ViewModel asks for one scan of the loaded script, the phrase is marked red and the session moves to READY. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not displayed | Created for the route; startEnabled false | No open session | No pending trigger | No index | — | — | Template script of 6 blocks stored earlier | Phase DRAFT |
| 1. Open S07 and start the index load | Compose the pre-check layer of S07<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Send the event ScreenOpened<br>*Interface: PreCheckViewModel.onEvent* | Receive the event<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Open the pre-check of session s-001<br>*Interface: PreCheckService.open* | Start the collectors and the index load<br>*Interface: PreCheckService.open* | — | — | — | — | — | — |
| ↳ | — | — | Start loading the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Build the index in the background<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| 2. Scan the loaded script | — | Ask for one scan of the loaded script<br>*Interface: PreCheckService.scanSession* | Scan now and publish the report<br>*Interface: PreCheckService.scanSession* | — | — | — | — | — | — |
| ↳ | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* | — | — | — | — | — |
| ↳ | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the rules when the build ends<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks of the template script<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — |
| 3. Draw the mark | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | Draw the phrase with background #DC2626<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark RED_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| 4. Move the session to READY | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* |
| ↳ | Enable the start control<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | 1 red mark on block b3; start control enabled | — | Session s-001 open; report with 1 item of severity 3 | No pending trigger | Index Ready with 312 terms | — | — | — | Phase READY |

###### 3.1.2.2.7.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_008

#### Sequence: LD_PreLiveCheck_UC_001_SQ_008 — Scan a template or duplicated script when S07 opens   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_007)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository · P10=SessionRepository
Input States: PreCheckPanel = Not displayed; PreCheckViewModel = Created for the route, startEnabled false; PreCheckService = No open session; ScanScheduler = No pending trigger; RuleIndexHolder = No index; ScriptRepository = Template script of 6 blocks stored earlier; SessionRepository = Phase DRAFT
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | open S07 for session s-001, whose script comes from a template | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ScreenOpened) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.open(sessionId) | String → Unit | sync |  | main-safe; returns at once |
| 1.1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | async |  | thread=Dispatchers.Default; builds the index, 1 s at most (A-SP-12) |
| 1.1.2 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | sync |  | suspend; main-safe; one scan of the stored script (SRS Q13) |
| 1.1.2.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending; Output: ScanScheduler = No pending trigger |
| 1.1.2.2 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; joins the build that open started (one shared build, A-F04-211), 3 s at most; the wait is not counted in the 500 ms; Output: RuleIndexHolder = Index Ready with 312 terms |
| 1.1.2.3 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; the 500 ms budget starts |
| 1.1.2.4 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.2.4.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b3: severity 3, offsets 13 to 30 |
| 1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.2.5.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget |
| 1.1.2.6 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.2.7 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; the script has 6 blocks; Output: PreCheckService = Session s-001 open; report with 1 item of severity 3 |
| 1.1.2.7.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.2.7.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = 1 red mark on block b3; start control enabled |

##### 3.1.2.2.8 Scan a Script Imported From a File or Pasted Text Like a Typed Script

###### 3.1.2.2.8.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_008<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_009<br>
**Description:** The script imported from a .md file is stored as 3 blocks while the index is Ready; the saved event is due at once, the scan marks the phrase, and the start control stays disabled until the session moves to READY. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open; start control disabled | startEnabled false | Session s-001 open; no report | No pending trigger | Index Ready with 312 terms | — | — | Imported script of 3 blocks arrives | Phase DRAFT |
| 1. Store the imported script | — | — | — | — | — | — | — | Store the 3 blocks made by the F02 importer<br>*Interface: Not needed* | — |
| ↳ | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source IMPORTED<br>*Interface: ScriptRepository.savedEvents* | — |
| ↳ | — | — | Submit the trigger IMPORTED<br>*Interface: ScanScheduler.submit* | Mark the trigger due at once<br>*Interface: ScanScheduler.submit* | — | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit IMPORTED as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| 2. Scan the imported script | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 3 imported blocks<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Send the 3 blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | Send the text of block b2<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — |
| 3. Mark and keep the start disabled | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | Draw the red mark; the start control stays disabled<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark and the start disabled<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| 4. Move to READY and enable the start | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* |
| ↳ | Enable the start control after the scan<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | 1 red mark on block b2; start control enabled after the scan | startEnabled true | Report with 1 item of severity 3; same code path as a typed script | — | — | — | — | — | Phase READY |

###### 3.1.2.2.8.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_009

#### Sequence: LD_PreLiveCheck_UC_001_SQ_009 — Scan an imported script like a typed one and enable the start only after the scan   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_008)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository · P10=SessionRepository
Input States: PreCheckPanel = S07 open, start control disabled; PreCheckViewModel = startEnabled false; PreCheckService = Session s-001 open, no report; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = Imported script of 3 blocks arrives; SessionRepository = Phase DRAFT
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptRepository | store the script imported from a .md file as 3 blocks of session s-001 | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source IMPORTED |
| 1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | IMPORTED is not debounced and has no bypass (PROP-01/C1) |
| 1.1.1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts |
| 1.1.1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index Ready, no wait |
| 1.1.1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.1.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default; same call as for a typed script |
| 1.1.1.1.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b2: severity 3 |
| 1.1.1.1.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.1.1.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; startEnabled stays false because the phase is still DRAFT |
| 1.1.1.1.5 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.1.1.6 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; scan completed on 3 blocks; Output: PreCheckService = Report with 1 item of severity 3; same code path as a typed script |
| 1.1.1.1.6.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.1.1.6.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = 1 red mark on block b2; start control enabled after the scan; Output: PreCheckViewModel = startEnabled true |

##### 3.1.2.2.9 Mark a Personal Keyword With the Style of Its Level

###### 3.1.2.2.9.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_ALTERNATE_009<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_010<br>
**Description:** The user opens S07; the index load merges two personal keywords into the rules, "Shop Hoa Mai" of level 3 gets a red background and "nói thật là" of the default level 2 gets a yellow background, and the session moves to READY. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | RuleIndexHolder | ScriptScanner | Matcher | EffectiveRulesResolver | DictionaryStore | EntitlementRepository | PersonalKeywordStore | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not displayed | Created for the route; startEnabled false | No open session | No index | — | — | — | Snapshot version 12 | Plan PRO | 2 keywords: "Shop Hoa Mai" level 3 and "nói thật là" no level | Script of 6 blocks stored | Phase DRAFT |
| 1. Open S07 and load the rules with the personal keywords | Compose the pre-check layer of S07<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Send the event ScreenOpened<br>*Interface: PreCheckViewModel.onEvent* | Receive the event<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Open the pre-check of session s-001<br>*Interface: PreCheckService.open* | Start the collectors and the index load<br>*Interface: PreCheckService.open* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Start loading the rules and the index<br>*Interface: RuleIndexHolder.ensure* | Load the rules and build the index<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Read the pinned dictionary version<br>*Interface: SessionRepository.get* | — | — | — | — | — | — | — | Return the record with dict_version 12<br>*Interface: SessionRepository.get* |
| ↳ | — | — | — | Read the session configuration<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — | Return platform tiktok, category tpbvsk, type sales<br>*Interface: SessionRepository.config* |
| ↳ | — | — | — | Read the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with 312 terms<br>*Interface: DictionaryStore.snapshot* | — | — | — | — |
| ↳ | — | — | — | Read the plan of the owner<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the plan PRO<br>*Interface: EntitlementRepository.current* | — | — | — |
| ↳ | — | — | — | Read the personal keywords<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return "Shop Hoa Mai" level 3 and "nói thật là" without a level<br>*Interface: PersonalKeywordStore.current* | — | — |
| ↳ | — | — | — | Send the query, the snapshot and the 2 keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the effective rules with 314 terms<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | — | — | Send the effective rules<br>*Interface: Matcher.buildIndex* | — | Return the Ready index<br>*Interface: Matcher.buildIndex* | — | — | — | — | — | — |
| 2. Scan the script | — | Ask for one scan of the loaded script<br>*Interface: PreCheckService.scanSession* | Scan now and publish the report<br>*Interface: PreCheckService.scanSession* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | Return the rules that include the personal keywords<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Send the text of a block<br>*Interface: Matcher.scanWritten* | Return the personal hits of that block<br>*Interface: Matcher.scanWritten* | — | — | — | — | — | — |
| 3. Mark by level | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Map severity 3 to RED_BACKGROUND and severity 2 to YELLOW_BACKGROUND, both with personal = true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Draw "Shop Hoa Mai" red and "nói thật là" yellow<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 2 marks<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| 4. Move the session to READY | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* |
| ↳ | Enable the start control<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | 1 red mark and 1 yellow mark; start control enabled | — | Report with 2 items of source PERSONAL | Index Ready with 314 terms | — | — | — | — | — | List unchanged; never sent | — | Phase READY |

###### 3.1.2.2.9.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_010

#### Sequence: LD_PreLiveCheck_UC_001_SQ_010 — Mark personal keywords with the style of their level   (Scenario: LD_PreLiveCheck_UC_001_SC_ALTERNATE_009)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=RuleIndexHolder · P6=ScriptScanner · P7=Matcher · P8=EffectiveRulesResolver · P9=DictionaryStore · P10=EntitlementRepository · P11=PersonalKeywordStore · P12=ScriptRepository · P13=SessionRepository
Input States: PreCheckPanel = Not displayed; PreCheckViewModel = Created for the route, startEnabled false; PreCheckService = No open session; RuleIndexHolder = No index; DictionaryStore = Snapshot version 12; EntitlementRepository = Plan PRO; PersonalKeywordStore = 2 keywords: "Shop Hoa Mai" level 3 and "nói thật là" no level; ScriptRepository = Script of 6 blocks stored; SessionRepository = Phase DRAFT
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | open S07 for session s-001 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ScreenOpened) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.open(sessionId) | String → Unit | sync |  | main-safe; returns at once |
| 1.1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | async |  | thread=Dispatchers.Default |
| 1.1.1.1.1 | RuleIndexHolder | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend |
| 1.1.1.1.2 | RuleIndexHolder | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | suspend |
| 1.1.1.1.3 | RuleIndexHolder | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; Room read |
| 1.1.1.1.4 | RuleIndexHolder | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | StateFlow value |
| 1.1.1.1.5 | RuleIndexHolder | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | StateFlow value; local, never sent (PROP-01/C2); Output: PersonalKeywordStore = List unchanged; never sent |
| 1.1.1.1.6 | RuleIndexHolder | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; level 3 kept, missing level becomes the default 2 |
| 1.1.1.1.7 | RuleIndexHolder | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  | pure; thread=Dispatchers.Default |
| 1.1.2 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | sync |  | suspend; main-safe |
| 1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; the index is Ready after the load; the 500 ms budget starts; Output: RuleIndexHolder = Index Ready with 314 terms |
| 1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 2 hits: "Shop Hoa Mai" source PERSONAL severity 3 in b1, "nói thật là" source PERSONAL severity 2 in b2 |
| 1.1.2.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.2.4.1 | PreCheckViewModel | PreCheckViewModel | map severity 3 to RED_BACKGROUND and severity 2 to YELLOW_BACKGROUND, both with personal = true (internal) | — | self |  | A-F04-117 |
| 1.1.2.4.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget |
| 1.1.2.5 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.2.6 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; Output: PreCheckService = Report with 2 items of source PERSONAL |
| 1.1.2.6.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.2.6.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = 1 red mark and 1 yellow mark; start control enabled |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Restart the Debounce When Edits Arrive Within 300 ms

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_011<br>
**Description:** The user saves the same sentence twice 200 ms apart (two taps on Save); the second saved event cancels the pending timer, one scan runs 300 ms after the second edit, and the phrase is marked red. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No mark; start control enabled | — | Editor of F02 shows block b3 | Idle | Session s-001 open | Pending scan = yes, due 300 ms after the first edit | Index Ready with 312 terms | — | — | Script of 6 blocks stored |
| 1. First save starts the timer | — | — | Receive the typed text of block b3 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the text of the first edit<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b3<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit the event of the first edit<br>*Interface: ScriptRepository.savedEvents* |
| ↳ | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| 2. Second save cancels the pending scan | — | — | Receive the typed text of block b3 and the tap on Save<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the text of the second edit<br>*Interface: ScriptEditor.saveBlock* | Store the text of block b3<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit the event of the second edit<br>*Interface: ScriptRepository.savedEvents* |
| ↳ | — | — | — | — | Submit the trigger USER_EDIT again<br>*Interface: ScanScheduler.submit* | Cancel the pending timer and start a new one<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| ↳ | — | — | — | — | — | Cancel the timer due at t = 300 ms and wait 300 ms again, due at t = 500 ms (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the only scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due once<br>*Interface: ScanScheduler.due* | — | — | — | — |
| 3. Run the single scan | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks with the second text<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | Draw the phrase with background #DC2626<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark RED_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 1 red mark on block b3 | — | — | — | Report with 1 item of severity 3 | No pending trigger; exactly 1 scan ran | — | — | — | Block b3 holds the text of the second edit |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_011

#### Sequence: LD_PreLiveCheck_UC_001_SQ_011 — Restart the debounce when a second edit arrives within 300 ms   (Scenario: LD_PreLiveCheck_UC_001_SC_EDGE_001)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository
Input States: PreCheckPanel = No mark, start control enabled; ScriptEditorViewModel = Editor of F02 shows block b3; ScriptEditor = Idle; PreCheckService = Session s-001 open; ScanScheduler = Pending scan = yes, due 300 ms after the first edit; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = Script of 6 blocks stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | ScriptEditorViewModel | tap Save after typing "cam kết khỏi 10" into block b3 (first save, t = 0 ms) | — | async |  | Trigger: Touch; thread=Main; the text is stored on the tap (A-F04-205) |
| 1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT; the timer is due at t = 300 ms |
| 2 | User | ScriptEditorViewModel | tap Save after completing the text to "cam kết khỏi 100%" (second save, t = 200 ms) | — | async |  | Trigger: Touch; thread=Main; the text is stored on the tap (A-F04-205) |
| 2.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe |
| 2.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 2.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 2.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | restart debounce: only the latest edit counts (A-F04-103) |
| 2.1.1.1.1.1 | ScanScheduler | ScanScheduler | cancel the timer due at t = 300 ms and wait 300 ms again, due at t = 500 ms (internal) | — | self |  | the first scan never runs |
| 2.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; emitted once, 300 ms after the second edit; the 500 ms budget starts; Output: ScanScheduler = No pending trigger; exactly 1 scan ran |
| 2.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 2.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b3 holds the text of the second edit |
| 2.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 2.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b3: severity 3, offsets 13 to 30 |
| 2.1.1.1.1.2.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 1 item of severity 3 |
| 2.1.1.1.1.2.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = 1 red mark on block b3 |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Hold the Scan While the Rule Index Is Loading

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_012<br>
**Description:** The AI script arrives while the index is still loading; the scan is held with no mark, the session stays DRAFT, and after the index is Ready the held scan runs once, marks the phrase red and moves the session to READY. If the index is not Ready within 3 s or the build fails, the scan ends as not checked: the panel shows the notice "Chưa kiểm tra được kịch bản.", no mark and no clean sign, and the session stays DRAFT. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | EffectiveRulesResolver | DictionaryStore | EntitlementRepository | PersonalKeywordStore | ScriptRepository | SessionRepository | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open; no mark; start control disabled | startEnabled false | Session s-001 open; no report | No pending trigger | Index Loading, build started when S07 opened (Free plan) | — | — | — | Snapshot version 12 | Plan FREE | 0 personal keywords | AI script of 6 blocks arrives | Phase DRAFT | Plan and personal keywords loaded |
| 1. Receive the AI script while the index loads | — | — | — | — | — | — | — | — | — | — | — | Store the 6 blocks of the AI script<br>*Interface: Not needed* | — | — |
| ↳ | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | — | — | — | — | Emit ScriptSavedEvent with source AI<br>*Interface: ScriptRepository.savedEvents* | — | — |
| ↳ | — | — | Submit the trigger AI_RESULT<br>*Interface: ScanScheduler.submit* | Mark the trigger due at once<br>*Interface: ScanScheduler.submit* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit AI_RESULT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — | — | — | — | — | — |
| 2. Hold the scan until the index is Ready | — | — | Hold the scan: no report is published, so the UiState keeps no mark, the phase stays DRAFT and the start stays disabled (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for the rules and the index; the call joins the build that open started<br>*Interface: RuleIndexHolder.ensure* | — | Hold the caller until the build ends, 3 s at most<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Wait for the start gate before the first read of the plan and the personal keywords<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | Return at once because the start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | — | Read the pinned dictionary version<br>*Interface: SessionRepository.get* | — | — | — | — | — | — | — | Return the record with dict_version 12<br>*Interface: SessionRepository.get* | — |
| ↳ | — | — | — | — | Read the session configuration<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — | Return platform tiktok, category tpbvsk, type sales<br>*Interface: SessionRepository.config* | — |
| ↳ | — | — | — | — | Read the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — |
| ↳ | — | — | — | — | Read the plan of the owner<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the plan FREE<br>*Interface: EntitlementRepository.current* | — | — | — | — |
| ↳ | — | — | — | — | Read the personal keywords<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* | — | — | — |
| ↳ | — | — | — | — | Send the query, the snapshot and the personal list<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the effective rules with 118 terms<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Send the effective rules<br>*Interface: Matcher.buildIndex* | — | Return the Ready index<br>*Interface: Matcher.buildIndex* | — | — | — | — | — | — | — |
| 3. Run the held scan once (alt: the rules came back within 3 s) | — | — | The rules came back: read the blocks and scan once (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* | — | — |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — | — | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the first report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Draw the phrase with background #DC2626<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark RED_BACKGROUND<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Move the session to READY | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | — | — | — | — | Return the record with phase DRAFT<br>*Interface: SessionRepository.get* | — |
| ↳ | — | — | Request DRAFT to READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* | — |
| ↳ | — | Receive the phase READY<br>*Interface: SessionRepository.observePhase* | — | — | — | — | — | — | — | — | — | — | Emit the phase READY<br>*Interface: SessionRepository.observePhase* | — |
| ↳ | Enable the start control<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with startEnabled true<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Alternative: the index is not Ready within 3 s or the build fails | — | — | The rules did not come back (IndexNotReady or IndexBuildFailed): publish a report marked notChecked with no item and no missing phrase; the phase is not written (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Receive the report marked notChecked<br>*Interface: PreCheckService.latestReport* | Emit the report marked notChecked<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive the UiState with notChecked true<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with notChecked true, no mark and start control disabled<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Show the notice "Chưa kiểm tra được kịch bản." (key precheck_not_checked), no mark and no sign of a clean script (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | After the held scan 1 red mark and start control enabled; in the alternative the notice, no mark and start control disabled | — | Held scan ran once; report with 1 item of severity 3; in the alternative a report marked notChecked | No pending trigger | Index Ready with 118 terms of severity 3; in the alternative no Ready index | — | — | — | — | — | — | — | Phase READY; in the alternative Phase DRAFT | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_001_SQ_012

#### Sequence: LD_PreLiveCheck_UC_001_SQ_012 — Hold the scan while the rule index loads, run it once when Ready or end as not checked   (Scenario: LD_PreLiveCheck_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=EffectiveRulesResolver · P10=DictionaryStore · P11=EntitlementRepository · P12=PersonalKeywordStore · P13=ScriptRepository · P14=SessionRepository · P15=AppStartGate
Input States: PreCheckPanel = S07 open, no mark, start control disabled; PreCheckViewModel = startEnabled false; PreCheckService = Session s-001 open, no report; ScanScheduler = No pending trigger; RuleIndexHolder = Index Loading, build started when S07 opened (Free plan); DictionaryStore = Snapshot version 12; EntitlementRepository = Plan FREE; PersonalKeywordStore = 0 personal keywords; ScriptRepository = AI script of 6 blocks arrives; SessionRepository = Phase DRAFT; AppStartGate = Plan and personal keywords loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptRepository | store the AI script result as 6 blocks of session s-001 | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source AI |
| 1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | AI_RESULT is not debounced |
| 1.1.1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; Output: ScanScheduler = No pending trigger |
| 1.1.1.1.1 | PreCheckService | PreCheckService | hold the scan: no report is published, so the UiState keeps no mark, the phase stays DRAFT and the start stays disabled (internal) | — | self |  | no error is shown while the wait lasts (A-F04-118) |
| 1.1.1.1.2 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; the index is Loading, so the call joins the build that open started (one shared build, A-F04-211); 3 s at most (a design budget, not measured) |
| 1.1.1.1.2.1 | RuleIndexHolder | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once because the app start is ready; otherwise it waits 2 s at most (A-SP-51) |
| 1.1.1.1.2.2 | RuleIndexHolder | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend |
| 1.1.1.1.2.3 | RuleIndexHolder | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | suspend |
| 1.1.1.1.2.4 | RuleIndexHolder | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; Room read |
| 1.1.1.1.2.5 | RuleIndexHolder | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | StateFlow value; read after the start gate, so it is the loaded plan |
| 1.1.1.1.2.6 | RuleIndexHolder | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | StateFlow value; read after the start gate, so it is the loaded list |
| 1.1.1.1.2.7 | RuleIndexHolder | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; Free plan keeps severity 3 terms only |
| 1.1.1.1.2.8 | RuleIndexHolder | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  | pure; thread=Dispatchers.Default; Output: RuleIndexHolder = Index Ready with 118 terms of severity 3 |
| 1.1.1.1.3 | PreCheckService | PreCheckService | check the result of ensure (internal) | — | self | alt [ensure returned the rules within 3 s] | A-F04-203 |
| 1.1.1.1.3.1 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; runs once, at most 100 ms after the index is Ready |
| 1.1.1.1.3.2 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.3.2.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b3: severity 3, offsets 13 to 30 |
| 1.1.1.1.3.3 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.1.1.3.3.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame with the mark ends the 500 ms budget |
| 1.1.1.1.3.4 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe |
| 1.1.1.1.3.5 | PreCheckService | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; Output: PreCheckService = Held scan ran once; report with 1 item of severity 3 |
| 1.1.1.1.3.5.1 | SessionRepository | PreCheckViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main; Output: SessionRepository = Phase READY |
| 1.1.1.1.3.5.1.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckPanel = After the held scan 1 red mark and start control enabled |
| 1.1.1.1.3.6 | — | — | — | — | — | else [ensure failed: IndexNotReady after 3 s or IndexBuildFailed] | the build is not abandoned: a later scan joins it or starts a new one |
| 1.1.1.1.3.7 | PreCheckService | PreCheckService | publish a report marked notChecked (INDEX_NOT_READY or INDEX_BUILD_FAILED) with no item and no missing phrase; the phase is not written (internal) | — | self |  | A-F04-203, A-SP-51; a scan that cannot run is never read as clean |
| 1.1.1.1.3.8 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); the report is marked notChecked |
| 1.1.1.1.3.8.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; notChecked = true, no mark, start control disabled |
| 1.1.1.1.3.8.1.1 | PreCheckPanel | PreCheckPanel | show the notice "Chưa kiểm tra được kịch bản." (key precheck_not_checked), no mark and no sign of a clean script (internal) | — | self |  | string not in the SRS (A-F04-214); Output: PreCheckPanel = Notice, no mark, start control disabled; Output: SessionRepository = Phase DRAFT if the index failed |
| 1.1.1.1.3.9 | — | — | — | — | — | end |  |

---

### 3.1.3 PreLiveCheck – Review and Replace Flagged Phrase

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PreLiveCheck_UC_002<br>
**Description:** The SW shall show the reason, the policy source and the suggested replacement of a marked phrase when the user taps the mark, and shall replace the marked phrase with the suggested replacement when the user taps the replace button once.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Show Popover When the User Taps a Marked Phrase

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_001<br>
**Description:** The user taps the red phrase "cam kết khỏi 100%"; the ViewModel reads the reason, the policy source and the replacement of entry T-017 from the local dictionary and the panel shows a popover with exactly these four components. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | DictionaryStore |
| --- | --- | --- | --- | --- |
| Input State | S07 open; 1 red mark on block b3 | UiState with 1 mark; no popover | Session s-001 open; report with 1 item (entry T-017) | Local dictionary version 12 holds entry T-017 |
| 1. Tap the marked phrase | Receive the tap on the mark<br>*Interface: Not needed* | — | — | — |
| ↳ | Send the event MarkTapped with the item<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and look for the explanation<br>*Interface: PreCheckViewModel.onEvent* | — | — |
| 2. Read the entry from the local dictionary | — | Ask for the explanation of entry T-017<br>*Interface: PreCheckService.explain* | Look up the entry in the local dictionary<br>*Interface: PreCheckService.explain* | — |
| ↳ | — | — | Ask for the entry T-017<br>*Interface: DictionaryStore.entry* | Return the entry with rationale, source_ref and replacement<br>*Interface: DictionaryStore.entry* |
| ↳ | — | — | Build the HitExplanation with the reason, the policy source and the replacement (internal)<br>*Interface: Not needed* | — |
| 3. Show the popover | — | Build the PopoverUi with the 4 components: reason, policy source, replacement and replace button (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with the popover<br>*Interface: PreCheckViewModel.uiState* | — | — |
| ↳ | Show the popover next to the phrase: reason, policy source, replacement "hỗ trợ cải thiện, hiệu quả tùy cơ địa" and the replace button (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Popover next to the phrase with reason, policy source, replacement and replace button | UiState with 1 popover for entry T-017 | Report unchanged | Unchanged |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_001

#### Sequence: LD_PreLiveCheck_UC_002_SQ_001 — Show the popover with reason, policy source, replacement and the replace button   (Scenario: LD_PreLiveCheck_UC_002_SC_MAIN_001)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=DictionaryStore
Input States: PreCheckPanel = S07 open, 1 red mark on block b3; PreCheckViewModel = UiState with 1 mark, no popover; PreCheckService = Session s-001 open, report with 1 item (entry T-017); DictionaryStore = Local dictionary version 12 holds entry T-017
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the marked phrase "cam kết khỏi 100%" in block b3 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(MarkTapped(item)) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.explain(entryId) | String → HitExplanation? | sync |  | suspend; main-safe |
| 1.1.1.1 | PreCheckService | DictionaryStore | DictionaryStore.entry(entryId) | String → RuleEntry? | sync |  | suspend; thread=Dispatchers.IO (Room); local, no network; Output: DictionaryStore = Unchanged |
| 1.1.1.2 | PreCheckService | PreCheckService | build the HitExplanation with the reason, the policy source and the replacement (internal) | — | self |  | A-F04-102; Output: PreCheckService = Report unchanged |
| 1.1.2 | PreCheckViewModel | PreCheckViewModel | build the PopoverUi with the 4 components: reason, policy source, replacement and replace button (internal) | — | self |  | SRS Q14 |
| 1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 popover for entry T-017 |
| 1.1.3.1 | PreCheckPanel | PreCheckPanel | show the popover next to the phrase: reason, policy source, replacement "hỗ trợ cải thiện, hiệu quả tùy cơ địa" and the replace button (internal) | — | self |  | Output: PreCheckPanel = Popover next to the phrase with reason, policy source, replacement and replace button |

##### 3.1.3.1.2 Replace the Marked Phrase With One Tap

###### 3.1.3.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_002_SC_MAIN_002<br>
**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_002<br>
**Description:** The user taps the replace button; the fixer checks the stored text, replaces the phrase in block b3 and the editor saves it, the popover closes and the red mark of the replaced range is dropped (provisional), the saved event starts the scan 300 ms later and the new report with 0 items for the replaced phrase is the single source of the marks. If the fixer returns Skipped (the block is gone, the stored text changed or the save failed), the popover closes, a message is shown and the script is scanned again so the marks follow the stored text. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckFixer | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Popover of entry T-017 displayed on block b3 | UiState with 1 mark and 1 popover | Idle | Idle | Session s-001 open; report with 1 item | No pending trigger | Index Ready with 312 terms | — | — | Block b3 holds "…cam kết khỏi 100%…" at offsets 13 to 30 |
| 1. Tap the replace button | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Send the event ReplaceTapped<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and call the fixer<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Replace in the block and save | — | Send the item of the tapped mark<br>*Interface: PreCheckFixer.replaceOccurrence* | Replace the tapped range and save<br>*Interface: PreCheckFixer.replaceOccurrence* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the stored text of block b3<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | Check that block b3 exists and holds the phrase at offsets 13 to 30, then replace only that range with the suggested replacement (alt: the check passes) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of block b3<br>*Interface: ScriptEditor.saveBlock* | Store the block text<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* |
| 3. Scan again 300 ms after the save | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another save (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — |
| ↳ | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks with the replacement<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return no hit<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | — | — | — | Publish the report with 0 items for the replaced phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState from the report: 0 marks<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| 4. Close the popover and drop the mark (Applied) | — | The fixer returned Applied: close the popover and remove the red mark of the replaced range; this is provisional and the next report replaces it (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState without popover and mark<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | Close the popover and draw block b3 without the red mark (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Alternative: the fixer returned Skipped | — | — | The block is missing, the stored text at the range differs or the save failed: nothing is changed and Skipped is returned (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Receive the effect and show the message<br>*Interface: PreCheckViewModel.effects* | Emit the effect ShowSnackbar with the key of the reason and close the popover<br>*Interface: PreCheckViewModel.effects* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask for one scan of the script now so that the marks follow the stored text<br>*Interface: PreCheckService.scanSession* | — | — | Scan the whole script and publish the report; the steps are the ones of step 3<br>*Interface: PreCheckService.scanSession* | — | — | — | — | — |
| → Output State | Popover closed; no red mark on block b3 | UiState with 0 marks and no popover | — | — | Report with 0 items for the replaced phrase | No pending trigger after the re-scan | — | — | — | Block b3 holds "hỗ trợ cải thiện, hiệu quả tùy cơ địa" instead of the phrase |

###### 3.1.3.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_002

#### Sequence: LD_PreLiveCheck_UC_002_SQ_002 — Replace the marked phrase with one tap, save the block and scan again, or show why the fix was skipped   (Scenario: LD_PreLiveCheck_UC_002_SC_MAIN_002)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckFixer · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository
Input States: PreCheckPanel = Popover of entry T-017 displayed on block b3; PreCheckViewModel = UiState with 1 mark and 1 popover; PreCheckFixer = Idle; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 1 item; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = Block b3 holds "…cam kết khỏi 100%…" at offsets 13 to 30
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the replace button in the popover | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ReplaceTapped) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckFixer | PreCheckFixer.replaceOccurrence(sessionId, item) | String, PreCheckItem → FixResult | sync |  | suspend; main-safe; returns Applied(blockId, newText) or Skipped(reason) (A-F04-108, A-F04-213) |
| 1.1.1.1 | PreCheckFixer | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.2 | PreCheckFixer | PreCheckFixer | check that block b3 exists and its stored text holds the phrase at offsets 13 to 30, then replace only that range with the suggested replacement (internal) | — | self | alt [block found and the range still matches] | A-F04-108; the range holds "cam kết khỏi 100%" and the replacement is "hỗ trợ cải thiện, hiệu quả tùy cơ địa" |
| 1.1.1.2.1 | PreCheckFixer | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe; the save must end within 1000 ms (SRS Q15); a failure result makes the fixer return Skipped(SAVE_FAILED) |
| 1.1.1.2.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.2.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL; Output: ScriptRepository = Block b3 holds "hỗ trợ cải thiện, hiệu quả tùy cơ địa" instead of the phrase |
| 1.1.1.2.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.2.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another save (internal) | — | self |  | the wait is not counted in the 500 ms budget |
| 1.1.1.2.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; 300 ms after the save; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the re-scan |
| 1.1.1.2.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; the three inputs are unchanged, so the index is reused |
| 1.1.1.2.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.2.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.2.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | no hit in b3: the replacement holds no forbidden phrase |
| 1.1.1.2.1.1.1.1.2.4 | PreCheckService | PreCheckService | publish the report with 0 items for the replaced phrase (internal) | — | self |  | Output: PreCheckService = Report with 0 items for the replaced phrase |
| 1.1.1.2.1.1.1.1.2.5 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); this report is the single source of the marks |
| 1.1.1.2.1.1.1.1.2.5.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the UiState follows the report: 0 marks |
| 1.1.1.2.2 | — | — | — | — | — | else [block missing, range changed or save failed] | nothing is saved, so no saved event and no re-scan follow |
| 1.1.1.2.3 | PreCheckFixer | PreCheckFixer | return Skipped(BLOCK_MISSING), Skipped(STALE_RANGE) or Skipped(SAVE_FAILED); the stored block is left as it is (internal) | — | self |  | A-F04-213; BLOCK_MISSING: the block is gone; STALE_RANGE: the stored text at the range differs from the hit; SAVE_FAILED: saveBlock returned a failure |
| 1.1.1.2.4 | — | — | — | — | — | end |  |
| 1.1.2 | PreCheckViewModel | PreCheckViewModel | handle the FixResult (internal) | — | self | alt [the fixer returned Applied] | A-F04-213: one rule for every fix; Applied is a provisional change of the touched range only, the next report is the single source |
| 1.1.2.1 | PreCheckViewModel | PreCheckViewModel | close the popover and remove the red mark of the replaced range (internal) | — | self |  | provisional until the report of the re-scan arrives |
| 1.1.2.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 0 marks and no popover |
| 1.1.2.2.1 | PreCheckPanel | PreCheckPanel | close the popover and draw block b3 without the red mark (internal) | — | self |  | Output: PreCheckPanel = Popover closed; no red mark on block b3 |
| 1.1.2.3 | — | — | — | — | — | else [the fixer returned Skipped(reason)] | reason STALE_RANGE shows the key precheck_fix_stale, BLOCK_MISSING shows precheck_fix_block_missing, SAVE_FAILED shows precheck_fix_save_failed (strings not in the SRS, A-F04-214) |
| 1.1.2.4 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect ShowSnackbar(messageKey); the popover closes and no mark is removed |
| 1.1.2.5 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | sync |  | suspend; main-safe; scans the whole script now (ensure, blocks, scan and publish as in step 1.1.1.2.1.1.1.1.2) so that the marks match the stored text |
| 1.1.2.6 | — | — | — | — | — | end |  |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Show the Label Instead of Dictionary Data in the Popover of a Personal Keyword

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_003<br>
**Description:** The user taps the marked personal keyword "Shop Hoa Mai"; the ViewModel looks the entry id up, finds no dictionary row, builds a popover with the label "từ do bạn thêm" only and offers no replace button. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | DictionaryStore |
| --- | --- | --- | --- | --- |
| Input State | S07 open; 1 red mark on "Shop Hoa Mai" in block b1 | UiState with 1 mark of source PERSONAL; no popover | Session open; report with 1 item of the personal keyword | No row for the id of the personal keyword |
| 1. Tap the personal keyword | Receive the tap on the mark<br>*Interface: Not needed* | — | — | — |
| ↳ | Send the event MarkTapped with the item<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and read the source of the hit<br>*Interface: PreCheckViewModel.onEvent* | — | — |
| 2. Look the entry up | — | Ask for the explanation of the entry id<br>*Interface: PreCheckService.explain* | 1. Look up the id in the local dictionary<br>2. Return no explanation<br>*Incoming Interface: PreCheckService.explain*<br>*Outgoing Interface: DictionaryStore.entry* | Return no row for the id<br>*Interface: DictionaryStore.entry* |
| 3. Build the label popover | — | Source is PERSONAL and there is no dictionary row: build the popover with the label "từ do bạn thêm" only, no replace button (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with the label popover<br>*Interface: PreCheckViewModel.uiState* | — | — |
| ↳ | Show the popover with the label "từ do bạn thêm" only; state nothing about a law or a platform policy (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Popover with the label "từ do bạn thêm" and nothing else | UiState with 1 popover of source PERSONAL | Report unchanged | Unchanged |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_003

#### Sequence: LD_PreLiveCheck_UC_002_SQ_003 — Show only the label "từ do bạn thêm" for a personal keyword   (Scenario: LD_PreLiveCheck_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=DictionaryStore
Input States: PreCheckPanel = S07 open, 1 red mark on "Shop Hoa Mai" in block b1; PreCheckViewModel = UiState with 1 mark of source PERSONAL, no popover; DictionaryStore = No row for the id of the personal keyword
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the marked phrase "Shop Hoa Mai" in block b1 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(MarkTapped(item)) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.explain(entryId) | String → HitExplanation? | sync |  | suspend; main-safe; a personal keyword keeps its own id as entry id |
| 1.1.1.1 | PreCheckService | DictionaryStore | DictionaryStore.entry(entryId) | String → RuleEntry? | sync |  | suspend; local, no network; returns null for the id of a personal keyword (A-F04-216) |
| 1.1.2 | PreCheckViewModel | PreCheckViewModel | source is PERSONAL and the explanation is null: build the popover with the label "từ do bạn thêm" only, no replace button (internal) | — | self |  | no reason, no policy source, no replacement; with an explanation the popover would be full and also carry the label (PROP-03/M4) |
| 1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 popover of source PERSONAL |
| 1.1.3.1 | PreCheckPanel | PreCheckPanel | show the popover with the label "từ do bạn thêm" only; state nothing about a law or a platform policy (internal) | — | self |  | BR-005; Output: PreCheckPanel = Popover with the label "từ do bạn thêm" and nothing else |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Replace Only the Tapped Occurrence When the Phrase Appears Twice

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_004<br>
**Description:** Block b3 holds the phrase twice, at offsets 13 to 30 and 60 to 77; the user taps replace on the first one, the fixer replaces that range only, and the second stays red at its shifted offsets 80 to 97 (provisional; the re-scan 300 ms later confirms it). If the fixer returns Skipped, the popover closes, a message is shown and the script is scanned again so that both marks follow the stored text. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckFixer | ScriptEditor | PreCheckService | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Popover of the first occurrence displayed; 2 red marks on block b3 | UiState with 2 marks and 1 popover (first occurrence) | Idle | Idle | Session s-001 open; report with 2 items | Block b3 holds the phrase at offsets 13 to 30 and 60 to 77 |
| 1. Tap replace on the first occurrence | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Send the event ReplaceTapped<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and call the fixer<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — |
| 2. Replace one range only | — | Send the item of the first occurrence<br>*Interface: PreCheckFixer.replaceOccurrence* | Replace that range and save<br>*Interface: PreCheckFixer.replaceOccurrence* | — | — | — |
| ↳ | — | — | Read the stored text of block b3<br>*Interface: ScriptRepository.blocks* | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | Check offsets 13 to 30, then replace only them with the 37-character replacement; the second phrase moves by 20 characters and is not touched (alt: the check passes) (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Send the new text of block b3<br>*Interface: ScriptEditor.saveBlock* | Store the block text<br>*Interface: ScriptEditor.saveBlock* | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* |
| 3. Keep the second mark (Applied) | — | Close the popover, drop the first mark, shift the second mark by 20 characters to 80 to 97; this is provisional (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 mark<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — |
| ↳ | Close the popover; draw only the second occurrence with the red background (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Alternative: the fixer returned Skipped | — | — | The block is missing, the stored text at the range differs or the save failed: nothing is changed and Skipped is returned (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive the effect and show the message<br>*Interface: PreCheckViewModel.effects* | Emit the effect ShowSnackbar with the key of the reason and close the popover<br>*Interface: PreCheckViewModel.effects* | — | — | — | — |
| ↳ | — | Ask for one scan of the script now so that both marks follow the stored text<br>*Interface: PreCheckService.scanSession* | — | — | Scan the whole script and publish the report<br>*Interface: PreCheckService.scanSession* | — |
| ↳ | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the new report with 2 items<br>*Interface: PreCheckService.latestReport* | — |
| → Output State | Popover closed; 1 red mark remains, on the second occurrence | UiState with 1 mark at offsets 80 to 97 | — | — | — | Block b3 holds the replacement first and the original phrase second |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_002_SQ_004

#### Sequence: LD_PreLiveCheck_UC_002_SQ_004 — Replace only the tapped occurrence when the phrase appears twice, or show why the fix was skipped   (Scenario: LD_PreLiveCheck_UC_002_SC_EDGE_001)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckFixer · P5=ScriptEditor · P6=PreCheckService · P7=ScriptRepository
Input States: PreCheckPanel = Popover of the first occurrence displayed, 2 red marks on block b3; PreCheckViewModel = UiState with 2 marks and 1 popover (first occurrence); PreCheckFixer = Idle; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 2 items; ScriptRepository = Block b3 holds the phrase at offsets 13 to 30 and 60 to 77
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the replace button in the popover of the first occurrence | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ReplaceTapped) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckFixer | PreCheckFixer.replaceOccurrence(sessionId, item) | String, PreCheckItem → FixResult | sync |  | suspend; main-safe; returns Applied(blockId, newText) or Skipped(reason) (A-F04-213) |
| 1.1.1.1 | PreCheckFixer | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.2 | PreCheckFixer | PreCheckFixer | check offsets 13 to 30, then replace only them with the 37-character replacement; the second phrase moves by 20 characters and is not touched (internal) | — | self | alt [block found and the range still matches] | the replacement is applied once, never with replace-all (SRS Q15) |
| 1.1.1.2.1 | PreCheckFixer | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe; a failure result makes the fixer return Skipped(SAVE_FAILED) |
| 1.1.1.2.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO; Output: ScriptRepository = Block b3 holds the replacement first and the original phrase second |
| 1.1.1.2.2 | — | — | — | — | — | else [block missing, range changed or save failed] | nothing is saved |
| 1.1.1.2.3 | PreCheckFixer | PreCheckFixer | return Skipped(BLOCK_MISSING), Skipped(STALE_RANGE) or Skipped(SAVE_FAILED); the stored block is left as it is (internal) | — | self |  | A-F04-213 |
| 1.1.1.2.4 | — | — | — | — | — | end |  |
| 1.1.2 | PreCheckViewModel | PreCheckViewModel | handle the FixResult (internal) | — | self | alt [the fixer returned Applied] | A-F04-213: Applied is a provisional change of the touched range only |
| 1.1.2.1 | PreCheckViewModel | PreCheckViewModel | close the popover, drop the first mark, shift the second mark by 20 characters to 80 to 97 (internal) | — | self |  | the second mark was at 60 to 77; the re-scan 300 ms after the saved event confirms the position, as in the main scenario of this use case |
| 1.1.2.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 mark at offsets 80 to 97 |
| 1.1.2.2.1 | PreCheckPanel | PreCheckPanel | close the popover; draw only the second occurrence with the red background (internal) | — | self |  | Output: PreCheckPanel = Popover closed; 1 red mark remains, on the second occurrence |
| 1.1.2.3 | — | — | — | — | — | else [the fixer returned Skipped(reason)] | reason STALE_RANGE shows the key precheck_fix_stale, BLOCK_MISSING shows precheck_fix_block_missing, SAVE_FAILED shows precheck_fix_save_failed (strings not in the SRS, A-F04-214) |
| 1.1.2.4 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect ShowSnackbar(messageKey); the popover closes and both marks stay until the new report |
| 1.1.2.5 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | sync |  | suspend; main-safe; scans the whole script now so that both marks match the stored text |
| 1.1.2.5.1 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); the report has 2 items; the UiState follows it |
| 1.1.2.6 | — | — | — | — | — | end |  |

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 PreLiveCheck – Warn and Insert Missing Mandatory Phrase

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PreLiveCheck_UC_003<br>
**Description:** The SW shall warn the user when a mandatory phrase required by the session is missing from the script, and shall insert the phrase into a block when the user taps the button "Chèn vào Block".

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Warn When the Script Lacks the TPBVSK Mandatory Phrase

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_001<br>
**Description:** A scan completes on a script that lacks the mandatory phrase; the coverage is 7 of 17 syllables, so the scanner lists the phrase as missing and the panel shows a warning with the full sentence and the button "Chèn vào Block". Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No warning | UiState with no warning | Session s-001 open; report without warning | Timer of the last edit ends | Index Ready; the rules hold 1 mandatory phrase of category tpbvsk | — | — | Script of 6 blocks without the mandatory sentence | Phase READY |
| 1. Scan completes | — | — | — | Fire the debounce timer<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| ↳ | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the rules with 1 mandatory phrase M-TPBVSK-01<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | Send the text of each block and the mandatory phrase<br>*Interface: Matcher.coverage* | Return ratio 0.412 and covered false for every block; block b3 is the best with 7 of 17<br>*Interface: Matcher.coverage* | — | — |
| ↳ | — | — | — | — | — | Covered is false, so list the phrase as missing: the threshold is 100% (internal)<br>*Interface: Not needed* | — | — | — |
| 2. Warn | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the report with 1 missing phrase<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | — | Build the MandatoryWarningUi with the full sentence and showInsert true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with 1 warning<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | Show the warning with the full sentence and the button "Chèn vào Block" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the phase of the session<br>*Interface: SessionRepository.get* | — | — | — | — | — | Return the record with phase READY; no phase is written<br>*Interface: SessionRepository.get* |
| → Output State | Warning with the full sentence and the button "Chèn vào Block" | UiState with 1 MandatoryWarningUi | Report with 1 missing mandatory phrase | — | — | — | — | — | Phase READY; no write |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_001

#### Sequence: LD_PreLiveCheck_UC_003_SQ_001 — Warn that the TPBVSK mandatory phrase is missing and offer "Chèn vào Block"   (Scenario: LD_PreLiveCheck_UC_003_SC_MAIN_001)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository · P10=SessionRepository
Input States: PreCheckPanel = No warning; PreCheckViewModel = UiState with no warning; PreCheckService = Session s-001 open, report without warning; ScanScheduler = Timer of the last edit ends; RuleIndexHolder = Index Ready, the rules hold 1 mandatory phrase of category tpbvsk; ScriptRepository = Script of 6 blocks without the mandatory sentence; SessionRepository = Phase READY
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScanScheduler | the 300 ms timer of the last edit ends | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts |
| 1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.3.1 | ScriptScanner | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | the text of each block against the 17 syllables of the sentence, a phrase never bridges two blocks (A-F04-207); the best block (b3) has 7 of 17 found, so covered is false for every block |
| 1.1.3.2 | ScriptScanner | ScriptScanner | covered is false, so list the phrase as missing: the threshold is 100% (internal) | — | self |  | SRS Q16 |
| 1.1.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.4.1 | PreCheckViewModel | PreCheckViewModel | build the MandatoryWarningUi with the full sentence and showInsert true (internal) | — | self |  |  |
| 1.1.4.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckViewModel = UiState with 1 MandatoryWarningUi |
| 1.1.4.2.1 | PreCheckPanel | PreCheckPanel | show the warning with the full sentence and the button "Chèn vào Block" (internal) | — | self |  | the sentence is "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; Output: PreCheckPanel = Warning with the full sentence and the button "Chèn vào Block" |
| 1.1.5 | PreCheckService | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | suspend; main-safe; Output: PreCheckService = Report with 1 missing mandatory phrase; Output: SessionRepository = Phase READY; no write |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Insert the Mandatory Phrase Into a Block With One Tap

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_002<br>
**Description:** The user taps "Chèn vào Block"; the fixer appends the sentence as the last sentence of block b3 of the TPBVSK product, the editor saves it, the warning stays and the insert button is disabled while the re-scan is pending, and the scan 300 ms later finds the sentence and removes the warning. If the fixer returns Skipped (no block of the product, or the save failed), a message is shown and the script is scanned again. Trigger: Touch

| Step | PreCheckPanel | PreCheckViewModel | PreCheckFixer | ScriptEditor | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Warning with the button "Chèn vào Block" displayed | UiState with 1 MandatoryWarningUi | Idle | Idle | Session s-001 open; report with 1 missing phrase | No pending trigger | Index Ready; 1 mandatory phrase | — | — | Script of 6 blocks; block b3 belongs to product p1 | Session products: p1 Collagen X, category tpbvsk |
| 1. Tap the insert button | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Send the event with the missing phrase<br>*Interface: PreCheckViewModel.onEvent* | Receive the event and call the fixer<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| 2. Insert as the last sentence of the product block | — | Send the missing mandatory phrase<br>*Interface: PreCheckFixer.insertMandatory* | Insert it and save the block<br>*Interface: PreCheckFixer.insertMandatory* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the products of the session<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — | Return product p1 of category tpbvsk<br>*Interface: SessionRepository.config* |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | Return the 6 blocks; the last block of product p1 is b3<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | Append the mandatory sentence as a new last sentence of block b3 (alt: a block of the product is found) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Send the new text of block b3<br>*Interface: ScriptEditor.saveBlock* | Store the block text<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the update of the block<br>*Interface: ScriptRepository.updateBlock* | — | — | — | — | — | Update the row and commit<br>*Interface: ScriptRepository.updateBlock* | — |
| ↳ | — | — | — | — | Receive the event of session s-001<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | Emit ScriptSavedEvent with source MANUAL<br>*Interface: ScriptRepository.savedEvents* | — |
| ↳ | — | — | — | — | Submit the trigger USER_EDIT<br>*Interface: ScanScheduler.submit* | Start the timer of 300 ms<br>*Interface: ScanScheduler.submit* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Wait 300 ms without another save (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | — | Receive the trigger and start the re-scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — | — |
| 3. Re-scan finds the sentence | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — | — |
| ↳ | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks with the new sentence<br>*Interface: ScriptRepository.blocks* | — |
| ↳ | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — | — |
| ↳ | — | — | — | — | — | — | — | Send the text of each block and the mandatory phrase<br>*Interface: Matcher.coverage* | Return ratio 1.0 and covered true for block b3<br>*Interface: Matcher.coverage* | — | — |
| 4. Remove the warning | — | Receive the report<br>*Interface: PreCheckService.latestReport* | — | — | Emit the report without missing phrases<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — | — |
| ↳ | Remove the warning and the button<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with no warning<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| 5. Keep the warning meanwhile (Applied) | — | The fixer returned Applied: keep the warning and disable the insert button as "rescan pending" until the next report arrives (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Show the warning with the insert button disabled<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with the warning kept and the button disabled<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| 6. Alternative: the fixer returned Skipped | — | — | No block of the product exists or the save failed: nothing is changed and Skipped is returned (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Receive the effect and show the message<br>*Interface: PreCheckViewModel.effects* | Emit the effect ShowSnackbar with the key of the reason<br>*Interface: PreCheckViewModel.effects* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Ask for one scan of the script now so that the warning matches the stored text<br>*Interface: PreCheckService.scanSession* | — | — | Scan the whole script and publish the report<br>*Interface: PreCheckService.scanSession* | — | — | — | — | — | — |
| → Output State | Warning removed after the re-scan | UiState with no warning | — | — | Report with 0 missing phrases (coverage 17 of 17) | No pending trigger after the re-scan | — | — | — | Block b3 ends with the mandatory sentence | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_002

#### Sequence: LD_PreLiveCheck_UC_003_SQ_002 — Insert the mandatory sentence into the product block with one tap, or show why the fix was skipped   (Scenario: LD_PreLiveCheck_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckFixer · P5=ScriptEditor · P6=PreCheckService · P7=ScanScheduler · P8=RuleIndexHolder · P9=ScriptScanner · P10=Matcher · P11=ScriptRepository · P12=SessionRepository
Input States: PreCheckPanel = Warning with the button "Chèn vào Block" displayed; PreCheckViewModel = UiState with 1 MandatoryWarningUi; PreCheckFixer = Idle; ScriptEditor = Idle; PreCheckService = Session s-001 open, report with 1 missing phrase; ScanScheduler = No pending trigger; RuleIndexHolder = Index Ready, 1 mandatory phrase; ScriptRepository = Script of 6 blocks, block b3 belongs to product p1; SessionRepository = Session products: p1 Collagen X, category tpbvsk
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the button "Chèn vào Block" in the warning | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(InsertMandatoryTapped(missing)) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | PreCheckFixer | PreCheckFixer.insertMandatory(sessionId, missing) | String, MissingMandatory → FixResult | sync |  | suspend; main-safe; returns Applied(blockId, newText) or Skipped(reason) (A-F04-213) |
| 1.1.1.1 | PreCheckFixer | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | suspend; main-safe |
| 1.1.1.2 | PreCheckFixer | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.3 | PreCheckFixer | PreCheckFixer | append the mandatory sentence as a new last sentence of block b3 (internal) | — | self | alt [a block of the product is found] | A-F04-108; SRS Q18 |
| 1.1.1.3.1 | PreCheckFixer | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | suspend; main-safe; a failure result makes the fixer return Skipped(SAVE_FAILED) |
| 1.1.1.3.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.1.3.1.1.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit after commit; source MANUAL |
| 1.1.1.3.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.submit(trigger) | ScanTrigger → Unit | sync |  | USER_EDIT restarts the 300 ms timer |
| 1.1.1.3.1.1.1.1.1 | ScanScheduler | ScanScheduler | wait 300 ms without another save (internal) | — | self |  |  |
| 1.1.1.3.1.1.1.1.2 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts; Output: ScanScheduler = No pending trigger after the re-scan |
| 1.1.1.3.1.1.1.1.2.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.1.3.1.1.1.1.2.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe; Output: ScriptRepository = Block b3 ends with the mandatory sentence |
| 1.1.1.3.1.1.1.1.2.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.3.1.1.1.1.2.3.1 | ScriptScanner | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | the text of each block against the 17 syllables; block b3 now covers 17 of 17 (A-F04-207) |
| 1.1.1.3.1.1.1.1.2.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 0 missing phrases (coverage 17 of 17) |
| 1.1.1.3.1.1.1.1.2.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the warning stays until this re-scan result arrives; Output: PreCheckPanel = Warning removed after the re-scan; Output: PreCheckViewModel = UiState with no warning |
| 1.1.1.3.2 | — | — | — | — | — | else [no block of the product or the save failed] | nothing is saved, so no saved event and no re-scan follow |
| 1.1.1.3.3 | PreCheckFixer | PreCheckFixer | return Skipped(BLOCK_MISSING) or Skipped(SAVE_FAILED); the stored blocks are left as they are (internal) | — | self |  | A-F04-213; STALE_RANGE does not apply to an insertion |
| 1.1.1.3.4 | — | — | — | — | — | end |  |
| 1.1.2 | PreCheckViewModel | PreCheckViewModel | handle the FixResult (internal) | — | self | alt [the fixer returned Applied] | A-F04-213: Applied changes nothing on screen except the state of the insert button; the next report is the single source |
| 1.1.2.1 | PreCheckViewModel | PreCheckViewModel | keep the warning and disable the insert button as "rescan pending" until the next report arrives (internal) | — | self |  | no second tap can insert the sentence twice |
| 1.1.2.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; warning kept, insert button disabled until the report of the re-scan |
| 1.1.2.3 | — | — | — | — | — | else [the fixer returned Skipped(reason)] | reason STALE_RANGE shows the key precheck_fix_stale, BLOCK_MISSING shows precheck_fix_block_missing, SAVE_FAILED shows precheck_fix_save_failed (strings not in the SRS, A-F04-214) |
| 1.1.2.4 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect ShowSnackbar(messageKey); the warning stays and the button stays enabled |
| 1.1.2.5 | PreCheckViewModel | PreCheckService | PreCheckService.scanSession(sessionId) | String → PreCheckReport | sync |  | suspend; main-safe; scans the whole script now so that the warning matches the stored text |
| 1.1.2.6 | — | — | — | — | — | end |  |

##### 3.1.4.2.2 Not Warn When the Script Already Contains the Mandatory Phrase

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_003<br>
**Description:** A scan completes on a script that already holds the TPBVSK sentence; the coverage is 17 of 17, nothing is listed as missing, and the panel shows neither the warning nor the button "Chèn vào Block". Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No warning | — | Session s-001 open | Timer of the last edit ends | Index Ready; the rules hold 1 mandatory phrase of category tpbvsk | — | — | Script of 6 blocks that contains the mandatory sentence |
| 1. Scan completes | — | — | — | Fire the debounce timer<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — | — |
| ↳ | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the rules with 1 mandatory phrase<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | Send the text of each block and the mandatory phrase<br>*Interface: Matcher.coverage* | Return ratio 1.0 and covered true for block b3<br>*Interface: Matcher.coverage* | — |
| 2. Show no warning | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the report with 0 missing phrases<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | Show no warning and no button "Chèn vào Block"<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with no warning<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — |
| → Output State | No warning and no button "Chèn vào Block" | — | Report with 0 missing phrases | — | — | — | — | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_003

#### Sequence: LD_PreLiveCheck_UC_003_SQ_003 — Show no warning when the script already contains the mandatory phrase   (Scenario: LD_PreLiveCheck_UC_003_SC_ALTERNATE_002)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=Matcher · P9=ScriptRepository
Input States: PreCheckPanel = No warning; PreCheckService = Session s-001 open; ScanScheduler = Timer of the last edit ends; RuleIndexHolder = Index Ready, the rules hold 1 mandatory phrase of category tpbvsk; ScriptRepository = Script of 6 blocks that contains the mandatory sentence
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScanScheduler | the 300 ms timer of the last edit ends | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts |
| 1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.3.1 | ScriptScanner | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | 17 of 17 syllables found in order |
| 1.1.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 0 missing phrases |
| 1.1.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = No warning and no button "Chèn vào Block" |

##### 3.1.4.2.3 Not Warn When the Session Does Not Require the TPBVSK Mandatory Phrase

###### 3.1.4.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_003_SC_ALTERNATE_003<br>
**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_004<br>
**Description:** The session has no TPBVSK product, so the effective rules hold no mandatory phrase; the scanner has nothing to measure, the report lists nothing as missing, and the panel shows no warning. Trigger: System

| Step | PreCheckPanel | PreCheckViewModel | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No warning | — | Session s-001 open | Timer of the last edit ends | Index Ready; the rules hold 0 mandatory phrases (category is not tpbvsk) | — | Script of 6 blocks without the TPBVSK sentence |
| 1. Scan completes | — | — | — | Fire the debounce timer<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive the trigger and start the scan<br>*Interface: ScanScheduler.due* | Emit USER_EDIT as due<br>*Interface: ScanScheduler.due* | — | — | — |
| ↳ | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the rules with 0 mandatory phrases<br>*Interface: RuleIndexHolder.ensure* | — | — |
| ↳ | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — |
| ↳ | — | — | — | — | — | The rules hold no mandatory phrase, so no coverage is measured and nothing is listed as missing (internal)<br>*Interface: Not needed* | — |
| 2. Show no warning | — | Receive the report<br>*Interface: PreCheckService.latestReport* | Emit the report with 0 missing phrases<br>*Interface: PreCheckService.latestReport* | — | — | — | — |
| ↳ | Show no warning and no button for the TPBVSK sentence<br>*Interface: PreCheckViewModel.uiState* | Emit the UiState with no warning<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — |
| → Output State | No warning and no button "Chèn vào Block" | — | Report with 0 missing phrases | — | — | — | — |

###### 3.1.4.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_003_SQ_004

#### Sequence: LD_PreLiveCheck_UC_003_SQ_004 — Show no warning when the session does not require the mandatory phrase   (Scenario: LD_PreLiveCheck_UC_003_SC_ALTERNATE_003)
Participants: P1=System · P2=PreCheckPanel · P3=PreCheckViewModel · P4=PreCheckService · P5=ScanScheduler · P6=RuleIndexHolder · P7=ScriptScanner · P8=ScriptRepository
Input States: PreCheckPanel = No warning; PreCheckService = Session s-001 open; ScanScheduler = Timer of the last edit ends; RuleIndexHolder = Index Ready, the rules hold 0 mandatory phrases (category is not tpbvsk); ScriptRepository = Script of 6 blocks without the TPBVSK sentence
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScanScheduler | the 300 ms timer of the last edit ends | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 1.1 | ScanScheduler | PreCheckService | ScanScheduler.due() | — → ScanTrigger | async |  | thread=Dispatchers.Default; the 500 ms budget starts |
| 1.1.1 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.2 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.3 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.3.1 | ScriptScanner | ScriptScanner | the rules hold no mandatory phrase, so no coverage is measured and nothing is listed as missing (internal) | — | self |  | A-F04-106 |
| 1.1.4 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel); Output: PreCheckService = Report with 0 missing phrases |
| 1.1.4.1 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; the first frame ends the 500 ms budget; Output: PreCheckPanel = No warning and no button "Chèn vào Block" |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 PreLiveCheck – Confirm Start Live With Unresolved Findings

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PreLiveCheck_UC_004<br>
**Description:** The SW shall show a confirmation dialog when the user taps the button "Bắt đầu Live" while a severity 3 phrase remains in the script or a mandatory phrase is missing, shall allow the user to override and continue to the pre-live checklist, and shall log the override.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Show Confirmation Dialog When a Severity 3 Phrase Remains

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_001<br>
**Description:** The user taps "Bắt đầu" on S08 after leaving S07, so PreCheck is closed; PreLiveViewModel asks LiveEngine, the gate scans the script on demand (it builds the index, decides BLOCKED because 2 severity 3 phrases remain and releases the index), no phase is written, PreLiveViewModel sets gateDialog in its UiState, the host draws the dialog of PreCheck with the number 2 and two actions, and the session stays READY. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel | LiveEngine | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 shown; start control enabled | No dialog shown | Created in the session flow graph; no start in progress | Not holding a dialog | READY | Session s-001 closed (S07 was left); no report held | No pending trigger | No index held | Stateless | Stateless | Script of 6 blocks with 2 phrases of severity 3 |
| 1. Tap the start control | Receive the tap on the start control<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 2. Ask the gate through LiveEngine | Send the event StartRequested<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the event, set busy and ask LiveEngine to open the pre-check<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask LiveEngine to open the pre-check with overridden = false<br>*Interface: LiveEngine.beginPrecheck* | — | Ask the gate before any phase is written<br>*Interface: LiveEngine.beginPrecheck* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Ask the gate decision of FR-PRE-004<br>*Interface: PreCheckService.gate* | Take the scan lock, then decide from a scan made on demand<br>*Interface: PreCheckService.gate* | — | — | — | — | — |
| 3. Scan the script on demand (S07 is closed) | — | — | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* | — | — | — | — |
| ↳ | — | — | — | — | — | Ask for the rules and the index; none is held, so they are built now<br>*Interface: RuleIndexHolder.ensure* | — | Return the rules of 312 terms after the build<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | — | Send the text of each block and the index<br>*Interface: Matcher.scanWritten* | Return 2 hits of severity 3 in the 6 blocks<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | — | — | — | — | Keep the report with 2 items of severity 3 in RAM and decide BLOCKED because 2 phrases of severity 3 remain and no override is recorded (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Release the index built for this call<br>*Interface: RuleIndexHolder.release* | — | Drop the index<br>*Interface: RuleIndexHolder.release* | — | — | — |
| ↳ | — | — | — | — | The gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Show the confirmation dialog from the state | — | — | The decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Receive the UiState with gateDialog set and show the dialog of PreCheck<br>*Interface: PreLiveViewModel.uiState* | — | Emit the UiState with gateDialog<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | Show the dialog of PreCheck and give it the callback of the host<br>*Interface: PreCheckPanel.renderGateDialog* | Draw the dialog from the UiState and ask the ViewModel for its content<br>*Interface: PreCheckPanel.renderGateDialog* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogRequested<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event and build the content of the dialog<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Read the report held for the dialog with first()<br>*Interface: PreCheckService.latestReport* | — | Return the report of the gate scan<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | — | — | — | Count 2 phrases of severity 3 and 0 missing sentences and build the GateDialogUi (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState with the dialog<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | — | Show the dialog with the number 2 and the actions continue and go back to editing (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Dialog of PreCheck drawn while gateDialog is set, with a callback | Dialog with the number 2 and the actions continue and go back to editing | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 GateDialogUi | READY; no phase written | Report of the gate scan held with 2 items of severity 3; no override recorded | No pending trigger | Index released; none held | — | — | Script unchanged |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_001

#### Sequence: LD_PreLiveCheck_UC_004_SQ_001 — Block the start with a confirmation dialog while severity 3 phrases remain   (Scenario: LD_PreLiveCheck_UC_004_SC_MAIN_001)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel · P6=LiveEngine · P7=PreCheckService · P8=ScanScheduler · P9=RuleIndexHolder · P10=ScriptScanner · P11=Matcher · P12=ScriptRepository
Input States: TimelineScreen = S08 shown, start control enabled; PreCheckPanel = No dialog shown; PreLiveViewModel = Created in the session flow graph, no start in progress; PreCheckViewModel = Not holding a dialog; LiveEngine = READY; PreCheckService = Session s-001 closed (S07 was left), no report held; ScanScheduler = No pending trigger; RuleIndexHolder = No index held; ScriptScanner = Stateless; Matcher = Stateless; ScriptRepository = Script of 6 blocks with 2 phrases of severity 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 ("Bắt đầu Live" in the SRS wording) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(StartRequested) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main; busy is set until the gate lets the start go on or the dialog result arrives (A-SP-28, A-SP-63) |
| 1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = false; the only writer of READY to PRECHECK (A-SP-28) |
| 1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe; takes the scan lock first, so it waits for a scan in progress (A-F04-210) |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending: S07 is closed and the scheduler was reset; Output: ScanScheduler = No pending trigger |
| 1.1.1.1.2 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; S07 is closed, so no index is held and the rules and the index are built now, 3 s at most (a design budget, not measured); the build steps are the ones of the exception scenario of LD_PreLiveCheck_UC_001 (A-F04-208) |
| 1.1.1.1.3 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.1.4 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default |
| 1.1.1.1.4.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 2 hits of severity 3 in the 6 blocks |
| 1.1.1.1.5 | PreCheckService | PreCheckService | keep the report with 2 items of severity 3 in RAM and decide BLOCKED because 2 phrases of severity 3 remain and no override is recorded (internal) | — | self |  | A-F04-109, A-F04-208; the report holds no script text and is replaced by the next open or gate |
| 1.1.1.1.6 | PreCheckService | RuleIndexHolder | RuleIndexHolder.release() | — → Unit | sync |  | frees the index built for this call because S07 is closed; Output: RuleIndexHolder = Index released; none held |
| 1.1.1.2 | LiveEngine | LiveEngine | the gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal) | — | self |  | phase stays READY (A-SP-28); Output: LiveEngine = READY; no phase written |
| 1.1.2 | PreLiveViewModel | PreLiveViewModel | the decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal) | — | self |  | A-SP-63; no effect is emitted for the dialog |
| 1.1.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is set, so the host draws the dialog from the state (A-SP-63); Output: PreLiveViewModel = gateDialog set; busy kept; waiting for the dialog result |
| 1.1.3.1 | TimelineScreen | PreCheckPanel | PreCheckPanel.renderGateDialog(sessionId, callback) | String, GateDialogCallback → Unit | sync |  | thread=Main; A-F04-126; Output: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with a callback |
| 1.1.3.1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(GateDialogRequested) | PreCheckUiEvent → Unit | sync |  | thread=Main; idempotent: a rotation sends it again and gets the same dialog (A-F04-212) |
| 1.1.3.1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.latestReport(sessionId) | String → Flow<PreCheckReport?> | sync |  | read the report with first(): the gate scan holds it for the dialog (A-F04-208); Output: PreCheckService = Report of the gate scan held with 2 items of severity 3; no override recorded |
| 1.1.3.1.1.2 | PreCheckViewModel | PreCheckViewModel | count 2 phrases of severity 3 and 0 missing sentences and build the GateDialogUi (internal) | — | self |  |  |
| 1.1.3.1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 GateDialogUi |
| 1.1.3.1.1.3.1 | PreCheckPanel | PreCheckPanel | show the dialog with the number 2 and the actions continue and go back to editing (internal) | — | self |  | no phase is written; the session stays READY; Output: PreCheckPanel = Dialog with the number 2 and the actions continue and go back to editing |

##### 3.1.5.1.2 Override and Continue to the Pre-Live Checklist

###### 3.1.5.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_MAIN_002<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_002<br>
**Description:** The user taps continue in the dialog; the service remembers the override and appends one log line without script text, the dialog hands the result CONFIRMED to the host, the host sends GateDialogResult to PreLiveViewModel, which asks LiveEngine again with overridden = true; the gate matches the override with the held report and returns OVERRIDDEN, LiveEngine writes PRECHECK and the checklist opens. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel | LiveEngine | PreCheckService | ScanScheduler | SessionRepository | TechLogStore | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Dialog of PreCheck drawn while gateDialog is set, with the callback | Dialog displayed with the number 2 | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 GateDialogUi | READY | Session s-001 closed; the report of the gate scan is held with 2 items of severity 3; no override | No pending trigger | Phase READY | Technical log writable | Clock running |
| 1. Tap continue | — | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event ConfirmContinue<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event and record the override<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — |
| 2. Record the override | — | — | — | Read the time of the tap<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the tap time<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Send the override with reason and tap time<br>*Interface: PreCheckService.recordOverride* | — | Remember the override first, then log<br>*Interface: PreCheckService.recordOverride* | — | — | — | — |
| ↳ | — | — | — | — | — | Remember the override for the report held now, before any log write (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | — | Send one log line<br>*Interface: TechLogStore.append* | — | — | Write the line, kept 30 days<br>*Interface: TechLogStore.append* | — |
| 3. Close the dialog and give the result to the host | — | — | — | Clear gateDialog of the ViewModel and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState with no dialog<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — |
| ↳ | — | Receive the effect and call the callback of the host with CONFIRMED<br>*Interface: PreCheckViewModel.effects* | — | Emit the effect GateResult with CONFIRMED<br>*Interface: PreCheckViewModel.effects* | — | — | — | — | — | — |
| ↳ | Receive the result CONFIRMED<br>*Interface: GateDialogCallback.onResult* | Call the callback of the host with CONFIRMED<br>*Interface: GateDialogCallback.onResult* | — | — | — | — | — | — | — | — |
| 4. Give the result to F10, ask the gate again and request PRECHECK | Send the event GateDialogResult with CONFIRMED<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result CONFIRMED and open the pre-check again with the override<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask LiveEngine to open the pre-check with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | — | Ask the gate again<br>*Interface: LiveEngine.beginPrecheck* | — | — | — | — | — |
| ↳ | — | — | — | — | Ask the gate decision again<br>*Interface: PreCheckService.gate* | Take the scan lock, then decide from the held report and the override<br>*Interface: PreCheckService.gate* | — | — | — | — |
| ↳ | — | — | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* | — | — | — |
| ↳ | — | — | — | — | — | The override matches the report, so decide OVERRIDDEN without a new scan (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Request READY to PRECHECK (the gate returned OVERRIDDEN)<br>*Interface: SessionRepository.updatePhase* | — | — | Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — |
| ↳ | Receive the effect and open the checklist<br>*Interface: PreLiveViewModel.effects* | — | Emit the effect Navigate to the pre-live checklist<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — |
| ↳ | Receive the UiState without gateDialog and stop drawing the dialog<br>*Interface: PreLiveViewModel.uiState* | — | Clear gateDialog and busy and emit the UiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | Dialog closed; navigation to the pre-live checklist requested | Dialog closed | gateDialog and busy cleared; Navigate effect emitted | UiState with no dialog | PRECHECK | Override remembered for the report held at its scan time | No pending trigger | Phase PRECHECK | 1 new entry without script text | — |

###### 3.1.5.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_002

#### Sequence: LD_PreLiveCheck_UC_004_SQ_002 — Override, log one entry, request PRECHECK and show the checklist   (Scenario: LD_PreLiveCheck_UC_004_SC_MAIN_002)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel · P6=LiveEngine · P7=PreCheckService · P8=ScanScheduler · P9=SessionRepository · P10=TechLogStore · P11=TimeSource
Input States: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with the callback; PreCheckPanel = Dialog displayed with the number 2; PreLiveViewModel = gateDialog set, busy kept, waiting for the dialog result; PreCheckViewModel = UiState with 1 GateDialogUi; LiveEngine = READY; PreCheckService = Session s-001 closed, the report of the gate scan is held with 2 items of severity 3, no override; ScanScheduler = No pending trigger; SessionRepository = Phase READY; TechLogStore = Technical log writable; TimeSource = Clock running
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the action to continue in the dialog | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ConfirmContinue) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.1.2 | PreCheckViewModel | PreCheckService | PreCheckService.recordOverride(sessionId, override) | String, PreCheckOverride → Result<Unit> | sync |  | suspend; main-safe; reason USER_CONFIRMED_START |
| 1.1.2.1 | PreCheckService | PreCheckService | remember the override for the report held now, before any log write (internal) | — | self |  | A-F04-109 |
| 1.1.2.2 | PreCheckService | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | async |  | thread=Dispatchers.IO; one line from source "precheck" with counts only (sev3 = 2, missing = 0), no script text and no phrase (BR-004, A-F04-113); not awaited; Output: TechLogStore = 1 new entry without script text |
| 1.1.3 | PreCheckViewModel | PreCheckViewModel | clear gateDialog of the ViewModel and close the dialog (internal) | — | self |  | the dialog is drawn from the UiState (A-SP-63) |
| 1.1.4 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main |
| 1.1.5 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect GateResult(CONFIRMED); Output: PreCheckViewModel = UiState with no dialog |
| 1.1.5.1 | PreCheckPanel | TimelineScreen | GateDialogCallback.onResult(result) | GateDialogResult → Unit | sync |  | thread=Main; A-F04-126; Output: PreCheckPanel = Dialog closed |
| 1.1.5.1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(GateDialogResult) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, CONFIRMED); thread=Main (A-SP-28, A-SP-63) |
| 1.1.5.1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = true (A-SP-28) |
| 1.1.5.1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe; takes the scan lock first (A-F04-210) |
| 1.1.5.1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending |
| 1.1.5.1.1.1.1.2 | PreCheckService | PreCheckService | the override matches the report, so decide OVERRIDDEN without a new scan (internal) | — | self |  | A-F04-109, A-F04-208; Output: PreCheckService = Override remembered for the report held at its scan time |
| 1.1.5.1.1.1.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; written by LiveEngine only (A-SP-28); Output: SessionRepository = Phase PRECHECK |
| 1.1.5.1.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | thread=Main; Navigate("prelive", sessionId) is performed by AppNavHost; Output: PreLiveViewModel = gateDialog and busy cleared; Navigate effect emitted |
| 1.1.5.1.1.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is null, so the host stops drawing the dialog; Output: TimelineScreen = Dialog closed; navigation to the pre-live checklist requested |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Show Confirmation Dialog When a Mandatory Phrase Is Missing

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_003<br>
**Description:** The script has no severity 3 phrase but lacks the TPBVSK sentence; the gate decides BLOCKED, PreLiveViewModel sets gateDialog, the host draws the dialog with the number 1 of missing mandatory phrases and two actions, and the session stays READY. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel | LiveEngine | PreCheckService | ScanScheduler |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 shown; start control enabled | No dialog shown | Created in the session flow graph; no start in progress | UiState with 1 MandatoryWarningUi; no dialog | READY | Session s-001 open; report with 0 items of severity 3 and 1 missing phrase | No pending trigger |
| 1. Tap the start control | Receive the tap on the start control<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Ask the gate through LiveEngine | Send the event StartRequested<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the event, set busy and ask LiveEngine to open the pre-check<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — |
| ↳ | — | — | Ask LiveEngine to open the pre-check with overridden = false<br>*Interface: LiveEngine.beginPrecheck* | — | Ask the gate before any phase is written<br>*Interface: LiveEngine.beginPrecheck* | — | — |
| ↳ | — | — | — | — | Ask the gate decision of FR-PRE-004<br>*Interface: PreCheckService.gate* | Take the scan lock, then decide from the latest scan<br>*Interface: PreCheckService.gate* | — |
| ↳ | — | — | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* |
| ↳ | — | — | — | — | — | The report has 0 items of severity 3 and 1 missing mandatory phrase, so decide BLOCKED (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | The gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal)<br>*Interface: Not needed* | — | — |
| 3. Show the confirmation dialog from the state | — | — | The decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Receive the UiState with gateDialog set and show the dialog of PreCheck<br>*Interface: PreLiveViewModel.uiState* | — | Emit the UiState with gateDialog<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — |
| ↳ | Show the dialog of PreCheck and give it the callback of the host<br>*Interface: PreCheckPanel.renderGateDialog* | Draw the dialog from the UiState and ask the ViewModel for its content<br>*Interface: PreCheckPanel.renderGateDialog* | — | — | — | — | — |
| ↳ | — | Send the event GateDialogRequested<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event and build the content of the dialog<br>*Interface: PreCheckViewModel.onEvent* | — | — | — |
| ↳ | — | — | — | Read the report with first()<br>*Interface: PreCheckService.latestReport* | — | Return the report used by the gate<br>*Interface: PreCheckService.latestReport* | — |
| ↳ | — | — | — | Count 0 phrases of severity 3 and 1 missing sentence and build the GateDialogUi (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState with the dialog<br>*Interface: PreCheckViewModel.uiState* | — | — | — |
| ↳ | — | Show the dialog with the number 1 of missing mandatory phrases and the actions continue and go back to editing (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Dialog of PreCheck drawn while gateDialog is set, with a callback | Dialog with the number 1 of missing mandatory phrases and the actions continue and go back to editing | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 GateDialogUi | READY; no phase written | No override recorded | No pending trigger |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_003

#### Sequence: LD_PreLiveCheck_UC_004_SQ_003 — Block the start with a dialog when the mandatory phrase is missing   (Scenario: LD_PreLiveCheck_UC_004_SC_ALTERNATE_001)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel · P6=LiveEngine · P7=PreCheckService · P8=ScanScheduler
Input States: TimelineScreen = S08 shown, start control enabled; PreCheckPanel = No dialog shown; PreLiveViewModel = Created in the session flow graph, no start in progress; PreCheckViewModel = UiState with 1 MandatoryWarningUi, no dialog; LiveEngine = READY; PreCheckService = Session s-001 open, report with 0 items of severity 3 and 1 missing phrase; ScanScheduler = No pending trigger
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 ("Bắt đầu Live" in the SRS wording) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(StartRequested) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main; busy is set until the gate lets the start go on or the dialog result arrives (A-SP-28, A-SP-63) |
| 1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = false; the only writer of READY to PRECHECK (A-SP-28) |
| 1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe; takes the scan lock first (A-F04-210) |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending; Output: ScanScheduler = No pending trigger |
| 1.1.1.1.2 | PreCheckService | PreCheckService | the report has 0 items of severity 3 and 1 missing mandatory phrase, so decide BLOCKED (internal) | — | self |  | A-F04-109 |
| 1.1.1.2 | LiveEngine | LiveEngine | the gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal) | — | self |  | phase stays READY (A-SP-28); Output: LiveEngine = READY; no phase written |
| 1.1.2 | PreLiveViewModel | PreLiveViewModel | the decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal) | — | self |  | A-SP-63; no effect is emitted for the dialog |
| 1.1.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is set, so the host draws the dialog from the state (A-SP-63); Output: PreLiveViewModel = gateDialog set; busy kept; waiting for the dialog result |
| 1.1.3.1 | TimelineScreen | PreCheckPanel | PreCheckPanel.renderGateDialog(sessionId, callback) | String, GateDialogCallback → Unit | sync |  | thread=Main; A-F04-126; Output: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with a callback |
| 1.1.3.1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(GateDialogRequested) | PreCheckUiEvent → Unit | sync |  | thread=Main; idempotent (A-F04-212) |
| 1.1.3.1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.latestReport(sessionId) | String → Flow<PreCheckReport?> | sync |  | read the report with first(): the open session holds it; Output: PreCheckService = No override recorded |
| 1.1.3.1.1.2 | PreCheckViewModel | PreCheckViewModel | count 0 phrases of severity 3 and 1 missing sentence and build the GateDialogUi (internal) | — | self |  |  |
| 1.1.3.1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 GateDialogUi |
| 1.1.3.1.1.3.1 | PreCheckPanel | PreCheckPanel | show the dialog with the number 1 of missing mandatory phrases and the actions continue and go back to editing (internal) | — | self |  | no phase is written; the session stays READY; Output: PreCheckPanel = Dialog with the number 1 of missing mandatory phrases and the actions continue and go back to editing |

##### 3.1.5.2.2 Cancel the Start and Return to Editing

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_004<br>
**Description:** The user taps go back to editing in the dialog; PreCheckViewModel only closes the dialog, writes no override, starts no scan and no gate call and tells the host CANCELLED; the host sends GateDialogResult with CANCELLED to PreLiveViewModel, which clears gateDialog and busy and calls nothing else; the marks, the warnings and the session phase stay as they were. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel |
| --- | --- | --- | --- | --- |
| Input State | Dialog of PreCheck drawn while gateDialog is set, with the callback | Dialog displayed; 2 red marks and 1 warning | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 GateDialogUi, 2 marks, 1 warning |
| 1. Tap go back | — | Receive the tap<br>*Interface: Not needed* | — | — |
| ↳ | — | Send the event ConfirmBack<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event<br>*Interface: PreCheckViewModel.onEvent* |
| 2. Close the dialog only | — | — | — | Close the dialog; call no override, no gate, no scan and no phase write (internal)<br>*Interface: Not needed* |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState without dialog<br>*Interface: PreCheckViewModel.uiState* |
| ↳ | — | Close the dialog; keep the marks and the warning as they were (internal)<br>*Interface: Not needed* | — | — |
| 3. Tell the host | — | Receive the effect<br>*Interface: PreCheckViewModel.effects* | — | Emit the effect GateResult with CANCELLED<br>*Interface: PreCheckViewModel.effects* |
| ↳ | Receive the result CANCELLED<br>*Interface: GateDialogCallback.onResult* | Call the callback of the host with CANCELLED<br>*Interface: GateDialogCallback.onResult* | — | — |
| 4. Give the result to F10 | Send the event GateDialogResult with CANCELLED<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result CANCELLED<br>*Interface: PreLiveViewModel.onEvent* | — |
| ↳ | — | — | Clear gateDialog and busy; call LiveEngine no more, so no gate call and no phase write (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive the UiState without gateDialog; stop drawing the dialog; the start control accepts a new tap<br>*Interface: PreLiveViewModel.uiState* | — | Emit the UiState with gateDialog null and busy false<br>*Interface: PreLiveViewModel.uiState* | — |
| → Output State | Dialog no longer shown; no start in progress | Dialog closed; 2 red marks and 1 warning unchanged | gateDialog and busy cleared; no start in progress | UiState with no dialog; marks and warning unchanged |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_004

#### Sequence: LD_PreLiveCheck_UC_004_SQ_004 — Go back to editing, clear the start state and keep every mark, warning and log unchanged   (Scenario: LD_PreLiveCheck_UC_004_SC_ALTERNATE_002)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel
Input States: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with the callback; PreCheckPanel = Dialog displayed, 2 red marks and 1 warning; PreLiveViewModel = gateDialog set, busy kept, waiting for the dialog result; PreCheckViewModel = UiState with 1 GateDialogUi, 2 marks, 1 warning
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the action to go back to editing in the dialog | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ConfirmBack) | PreCheckUiEvent → Unit | sync |  | thread=Main; a back press or a tap outside the dialog sends GateDialogDismissed and is handled the same way (A-F04-212) |
| 1.1.1 | PreCheckViewModel | PreCheckViewModel | close the dialog; call no override, no gate, no scan and no phase write (internal) | — | self |  | the session stays READY; no technical log entry |
| 1.1.2 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main |
| 1.1.2.1 | PreCheckPanel | PreCheckPanel | close the dialog; keep the marks and the warning as they were (internal) | — | self |  |  |
| 1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect GateResult(CANCELLED); Output: PreCheckViewModel = UiState with no dialog; marks and warning unchanged |
| 1.1.3.1 | PreCheckPanel | TimelineScreen | GateDialogCallback.onResult(result) | GateDialogResult → Unit | sync |  | thread=Main; A-F04-126; Output: PreCheckPanel = Dialog closed; 2 red marks and 1 warning unchanged |
| 1.1.3.1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(GateDialogResult) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, CANCELLED); thread=Main (A-SP-63) |
| 1.1.3.1.1.1 | PreLiveViewModel | PreLiveViewModel | clear gateDialog and busy; call LiveEngine no more, so no gate call and no phase write (internal) | — | self |  | the session stays READY; Output: PreLiveViewModel = gateDialog and busy cleared; no start in progress |
| 1.1.3.1.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is null and busy is false |
| 1.1.3.1.1.2.1 | TimelineScreen | TimelineScreen | receive the UiState without gateDialog; stop drawing the dialog; the start control accepts a new tap (internal) | — | self |  | Output: TimelineScreen = Dialog no longer shown; no start in progress |

##### 3.1.5.2.3 Continue Without Confirmation When No Blocking Finding Remains

###### 3.1.5.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_ALTERNATE_003<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_005<br>
**Description:** The script has no severity 3 phrase and holds the TPBVSK sentence; the gate decides ALLOWED, LiveEngine writes READY to PRECHECK at once, no dialog is shown and no override entry is written. Trigger: Touch

| Step | TimelineScreen | PreLiveViewModel | LiveEngine | PreCheckService | ScanScheduler | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 shown; start control enabled | Created in the session flow graph; no start in progress | READY | Session s-001 open; report with 0 items of severity 3 and 0 missing phrases | No pending trigger | Phase READY |
| 1. Tap the start control | Receive the tap on the start control<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Gate allows | Send the event StartRequested<br>*Interface: PreLiveViewModel.onEvent* | Receive the event and ask LiveEngine to open the pre-check<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — |
| ↳ | — | Ask LiveEngine to open the pre-check with overridden = false<br>*Interface: LiveEngine.beginPrecheck* | Ask the gate before any phase is written<br>*Interface: LiveEngine.beginPrecheck* | — | — | — |
| ↳ | — | — | Ask the gate decision of FR-PRE-004<br>*Interface: PreCheckService.gate* | Decide from the latest scan<br>*Interface: PreCheckService.gate* | — | — |
| ↳ | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* | — |
| ↳ | — | — | — | the report has 0 items of severity 3 and 0 missing phrases, so decide ALLOWED (internal)<br>*Interface: Not needed* | — | — |
| 3. Request PRECHECK without a dialog | — | — | Request READY to PRECHECK (the gate returned ALLOWED)<br>*Interface: SessionRepository.updatePhase* | — | — | Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* |
| ↳ | Receive the effect and open the checklist<br>*Interface: PreLiveViewModel.effects* | Emit the effect Navigate to the pre-live checklist<br>*Interface: PreLiveViewModel.effects* | — | — | — | — |
| → Output State | Navigation to the pre-live checklist requested; no dialog shown | Navigate effect emitted | — | No override recorded | — | Phase PRECHECK |

###### 3.1.5.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_005

#### Sequence: LD_PreLiveCheck_UC_004_SQ_005 — Allow the start without a dialog when no blocking finding remains   (Scenario: LD_PreLiveCheck_UC_004_SC_ALTERNATE_003)
Participants: P1=User · P2=TimelineScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=PreCheckService · P6=ScanScheduler · P7=SessionRepository
Input States: TimelineScreen = S08 shown, start control enabled; PreLiveViewModel = Created in the session flow graph, no start in progress; LiveEngine = READY; PreCheckService = Session s-001 open, report with 0 items of severity 3 and 0 missing phrases; ScanScheduler = No pending trigger; SessionRepository = Phase READY
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 ("Bắt đầu Live" in the SRS wording) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(StartRequested) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main; A-SP-28 |
| 1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = false (A-SP-28) |
| 1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending |
| 1.1.1.1.2 | PreCheckService | PreCheckService | the report has 0 items of severity 3 and 0 missing phrases, so decide ALLOWED (internal) | — | self |  | A-F04-109; Output: PreCheckService = No override recorded |
| 1.1.1.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; written by LiveEngine only (A-SP-28); no recordOverride call, so no log entry; Output: SessionRepository = Phase PRECHECK |
| 1.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | thread=Main; Navigate("prelive", sessionId) is performed by AppNavHost; Output: TimelineScreen = Navigation to the pre-live checklist requested; no dialog shown; Output: PreLiveViewModel = Navigate effect emitted |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Evaluate the Pending Scan Before Showing the Dialog

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_EDGE_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_006<br>
**Description:** A scan is pending because the last edit was 100 ms ago; the gate takes the scan lock (no scan is running), takes the pending trigger, scans at once without waiting for the timer, finds 1 severity 3 phrase and decides BLOCKED, and the dialog shows the number 1. Had a scan been running, the gate would have waited for it. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel | LiveEngine | PreCheckService | ScanScheduler | RuleIndexHolder | ScriptScanner | Matcher | ScriptRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 shown; start control enabled | No dialog shown; no mark yet for the new phrase | Created in the session flow graph; no start in progress | UiState with no mark | READY | Session s-001 open; report with 0 items; no scan running | Pending trigger USER_EDIT, due in 200 ms | Index Ready with 312 terms | — | — | Block b3 holds "cam kết khỏi 100%" saved 100 ms ago |
| 1. Tap the start control | Receive the tap on the start control<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 2. Run the pending scan now | Send the event StartRequested<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the event, set busy and ask LiveEngine to open the pre-check<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask LiveEngine to open the pre-check with overridden = false<br>*Interface: LiveEngine.beginPrecheck* | — | Ask the gate before any phase is written<br>*Interface: LiveEngine.beginPrecheck* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Ask the gate decision of FR-PRE-004<br>*Interface: PreCheckService.gate* | Take the scan lock (free, no scan is running), then scan first because a trigger is pending<br>*Interface: PreCheckService.gate* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return USER_EDIT and cancel the timer<br>*Interface: ScanScheduler.takePending* | — | — | — | — |
| ↳ | — | — | — | — | — | Ask for the rules and the index<br>*Interface: RuleIndexHolder.ensure* | — | Return the cached rules<br>*Interface: RuleIndexHolder.ensure* | — | — | — |
| ↳ | — | — | — | — | — | Read the blocks of the script<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the 6 blocks with the new text<br>*Interface: ScriptRepository.blocks* |
| ↳ | — | — | — | — | — | Send the blocks, the rules and the time<br>*Interface: ScriptScanner.scan* | — | — | Build the report<br>*Interface: ScriptScanner.scan* | — | — |
| ↳ | — | — | — | — | — | — | — | — | Send the text of block b3<br>*Interface: Matcher.scanWritten* | Return the hit "cam kết khỏi 100%"<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | — | — | — | — | Publish the report with 1 item, then decide BLOCKED from this fresh report (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Receive the report and update the mark<br>*Interface: PreCheckService.latestReport* | — | Emit the fresh report<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | — | — | — | — | The gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Show the confirmation dialog from the state | — | — | The decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Receive the UiState with gateDialog set and show the dialog of PreCheck<br>*Interface: PreLiveViewModel.uiState* | — | Emit the UiState with gateDialog<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | Show the dialog of PreCheck and give it the callback of the host<br>*Interface: PreCheckPanel.renderGateDialog* | Draw the dialog from the UiState and ask the ViewModel for its content<br>*Interface: PreCheckPanel.renderGateDialog* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogRequested<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event and build the content of the dialog<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Read the report with first()<br>*Interface: PreCheckService.latestReport* | — | Return the report used by the gate<br>*Interface: PreCheckService.latestReport* | — | — | — | — | — |
| ↳ | — | — | — | Count 1 phrase of severity 3 and build the GateDialogUi (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState with the dialog<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | — | Show the red mark and the dialog with the number 1 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Dialog of PreCheck drawn while gateDialog is set, with a callback | Red mark and dialog with the number 1 | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 mark and 1 GateDialogUi | READY; no phase written | Report with 1 item of severity 3 | No pending trigger; timer cancelled | — | — | — | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_006

#### Sequence: LD_PreLiveCheck_UC_004_SQ_006 — Run the pending scan at once before the dialog   (Scenario: LD_PreLiveCheck_UC_004_SC_EDGE_001)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel · P6=LiveEngine · P7=PreCheckService · P8=ScanScheduler · P9=RuleIndexHolder · P10=ScriptScanner · P11=Matcher · P12=ScriptRepository
Input States: TimelineScreen = S08 shown, start control enabled; PreCheckPanel = No dialog shown, no mark yet for the new phrase; PreLiveViewModel = Created in the session flow graph, no start in progress; PreCheckViewModel = UiState with no mark; LiveEngine = READY; PreCheckService = Session s-001 open, report with 0 items, no scan running; ScanScheduler = Pending trigger USER_EDIT, due in 200 ms; RuleIndexHolder = Index Ready with 312 terms; ScriptRepository = Block b3 holds "cam kết khỏi 100%" saved 100 ms ago
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 100 ms after the last edit ("Bắt đầu Live" in the SRS wording) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(StartRequested) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main; busy is set (A-SP-28, A-SP-63) |
| 1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = false (A-SP-28) |
| 1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe; takes the scan lock first: no scan is running, so it goes on at once; a running scan would be waited for and the pending trigger read afterwards (A-F04-210) |
| 1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | cancels the timer that had 200 ms left (A-F04-109); Output: ScanScheduler = No pending trigger; timer cancelled |
| 1.1.1.1.2 | PreCheckService | RuleIndexHolder | RuleIndexHolder.ensure(sessionId) | String → Result<ScanRules> | sync |  | suspend; index reused |
| 1.1.1.1.3 | PreCheckService | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; main-safe |
| 1.1.1.1.4 | PreCheckService | ScriptScanner | ScriptScanner.scan(sessionId, blocks, rules, atMs) | String, List<ScriptBlock>, ScanRules, Long → PreCheckReport | sync |  | pure; thread=Dispatchers.Default; the 500 ms budget starts at the tap |
| 1.1.1.1.4.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | 1 hit in b3: severity 3, offsets 13 to 30 |
| 1.1.1.1.5 | PreCheckService | PreCheckService | publish the report with 1 item, then decide BLOCKED from this fresh report (internal) | — | self |  | A-F04-109 |
| 1.1.1.1.6 | PreCheckService | PreCheckViewModel | PreCheckService.latestReport(sessionId) | String → PreCheckReport? | async |  | thread=Main (collector of the ViewModel) |
| 1.1.1.2 | LiveEngine | LiveEngine | the gate returned BLOCKED: write no phase and return the decision BLOCKED to the caller (internal) | — | self |  | phase stays READY (A-SP-28); Output: LiveEngine = READY; no phase written |
| 1.1.2 | PreLiveViewModel | PreLiveViewModel | the decision is BLOCKED: set gateDialog in the UiState and keep busy until the dialog result arrives (internal) | — | self |  | A-SP-63; no effect is emitted for the dialog |
| 1.1.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is set, so the host draws the dialog from the state (A-SP-63); Output: PreLiveViewModel = gateDialog set; busy kept; waiting for the dialog result |
| 1.1.3.1 | TimelineScreen | PreCheckPanel | PreCheckPanel.renderGateDialog(sessionId, callback) | String, GateDialogCallback → Unit | sync |  | thread=Main; A-F04-126; Output: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with a callback |
| 1.1.3.1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(GateDialogRequested) | PreCheckUiEvent → Unit | sync |  | thread=Main; idempotent (A-F04-212) |
| 1.1.3.1.1.1 | PreCheckViewModel | PreCheckService | PreCheckService.latestReport(sessionId) | String → Flow<PreCheckReport?> | sync |  | read the report with first(): it is the fresh report of the gate scan; Output: PreCheckService = Report with 1 item of severity 3 |
| 1.1.3.1.1.2 | PreCheckViewModel | PreCheckViewModel | count 1 phrase of severity 3 and build the GateDialogUi (internal) | — | self |  |  |
| 1.1.3.1.1.3 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main; Output: PreCheckViewModel = UiState with 1 mark and 1 GateDialogUi |
| 1.1.3.1.1.3.1 | PreCheckPanel | PreCheckPanel | show the red mark and the dialog with the number 1 (internal) | — | self |  | no phase is written; the session stays READY; Output: PreCheckPanel = Red mark and dialog with the number 1 |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Continue When the Override Log Cannot Be Written

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PreLiveCheck_UC_004_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_007<br>
**Description:** The user taps continue while the technical log cannot be written; the service remembers the override, the log write fails in the background and is dropped, the result CONFIRMED reaches PreLiveViewModel as GateDialogResult, and the start goes on to PRECHECK without waiting for the entry. Trigger: Touch

| Step | TimelineScreen | PreCheckPanel | PreLiveViewModel | PreCheckViewModel | LiveEngine | PreCheckService | ScanScheduler | SessionRepository | TechLogStore | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Dialog of PreCheck drawn while gateDialog is set, with the callback | Dialog displayed with the number 2 | gateDialog set; busy kept; waiting for the dialog result | UiState with 1 GateDialogUi | READY | Session s-001 open; report with 2 items of severity 3; no override | No pending trigger | Phase READY | Technical log not writable | Clock running |
| 1. Tap continue | — | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event ConfirmContinue<br>*Interface: PreCheckViewModel.onEvent* | — | Receive the event and record the override<br>*Interface: PreCheckViewModel.onEvent* | — | — | — | — | — | — |
| 2. Record the override while the log fails | — | — | — | Read the time of the tap<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the tap time<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Send the override with reason and tap time<br>*Interface: PreCheckService.recordOverride* | — | Remember the override first, then try to log<br>*Interface: PreCheckService.recordOverride* | — | — | — | — |
| ↳ | — | — | — | — | — | Remember the override for the report held now, before any log write (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | — | Send one log line<br>*Interface: TechLogStore.append* | — | — | Fail to write the line<br>*Interface: TechLogStore.append* | — |
| ↳ | — | — | — | — | — | — | — | — | The write fails with an I/O error; the line is not stored (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | — | The failure is caught in the background coroutine: no retry, no error for the user, the start goes on (SRS Q22) (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Close the dialog and give the result to the host | — | — | — | Clear gateDialog of the ViewModel and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the UiState<br>*Interface: PreCheckViewModel.uiState* | — | Emit the UiState with no dialog<br>*Interface: PreCheckViewModel.uiState* | — | — | — | — | — | — |
| ↳ | — | Receive the effect and call the callback of the host with CONFIRMED<br>*Interface: PreCheckViewModel.effects* | — | Emit the effect GateResult with CONFIRMED<br>*Interface: PreCheckViewModel.effects* | — | — | — | — | — | — |
| ↳ | Receive the result CONFIRMED<br>*Interface: GateDialogCallback.onResult* | Call the callback of the host with CONFIRMED<br>*Interface: GateDialogCallback.onResult* | — | — | — | — | — | — | — | — |
| 4. Give the result to F10, ask the gate again and request PRECHECK | Send the event GateDialogResult with CONFIRMED<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result CONFIRMED and open the pre-check again with the override<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask LiveEngine to open the pre-check with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | — | Ask the gate again<br>*Interface: LiveEngine.beginPrecheck* | — | — | — | — | — |
| ↳ | — | — | — | — | Ask the gate decision again<br>*Interface: PreCheckService.gate* | Take the scan lock, then decide from the held report and the override<br>*Interface: PreCheckService.gate* | — | — | — | — |
| ↳ | — | — | — | — | — | Take the pending trigger<br>*Interface: ScanScheduler.takePending* | Return null<br>*Interface: ScanScheduler.takePending* | — | — | — |
| ↳ | — | — | — | — | — | The override matches the report, so decide OVERRIDDEN although the entry was not stored (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Request READY to PRECHECK (the gate returned OVERRIDDEN)<br>*Interface: SessionRepository.updatePhase* | — | — | Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — |
| ↳ | Receive the effect and open the checklist<br>*Interface: PreLiveViewModel.effects* | — | Emit the effect Navigate to the pre-live checklist<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — |
| ↳ | Receive the UiState without gateDialog and stop drawing the dialog<br>*Interface: PreLiveViewModel.uiState* | — | Clear gateDialog and busy and emit the UiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | Dialog closed; navigation to the pre-live checklist requested | Dialog closed | gateDialog and busy cleared; Navigate effect emitted | UiState with no dialog | PRECHECK | Override remembered; log entry not stored; no error shown | No pending trigger | Phase PRECHECK | 0 new entries | — |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PreLiveCheck_UC_004_SQ_007

#### Sequence: LD_PreLiveCheck_UC_004_SQ_007 — Continue to PRECHECK when the override log cannot be written   (Scenario: LD_PreLiveCheck_UC_004_SC_EXCEPTION_001)
Participants: P1=User · P2=TimelineScreen · P3=PreCheckPanel · P4=PreLiveViewModel · P5=PreCheckViewModel · P6=LiveEngine · P7=PreCheckService · P8=ScanScheduler · P9=SessionRepository · P10=TechLogStore · P11=TimeSource
Input States: TimelineScreen = Dialog of PreCheck drawn while gateDialog is set, with the callback; PreCheckPanel = Dialog displayed with the number 2; PreLiveViewModel = gateDialog set, busy kept, waiting for the dialog result; PreCheckViewModel = UiState with 1 GateDialogUi; LiveEngine = READY; PreCheckService = Session s-001 open, report with 2 items of severity 3, no override; ScanScheduler = No pending trigger; SessionRepository = Phase READY; TechLogStore = Technical log not writable; TimeSource = Clock running
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreCheckPanel | tap the action to continue in the dialog | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreCheckPanel | PreCheckViewModel | PreCheckViewModel.onEvent(ConfirmContinue) | PreCheckUiEvent → Unit | sync |  | thread=Main |
| 1.1.1 | PreCheckViewModel | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.1.2 | PreCheckViewModel | PreCheckService | PreCheckService.recordOverride(sessionId, override) | String, PreCheckOverride → Result<Unit> | sync |  | suspend; main-safe; reason USER_CONFIRMED_START |
| 1.1.2.1 | PreCheckService | PreCheckService | remember the override for the report held now, before any log write (internal) | — | self |  | A-F04-109 |
| 1.1.2.2 | PreCheckService | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | async |  | thread=Dispatchers.IO; not awaited (A-F04-110) |
| 1.1.2.2.1 | TechLogStore | TechLogStore | the write fails with an I/O error; the line is not stored (internal) | — | self |  | Output: TechLogStore = 0 new entries |
| 1.1.2.3 | PreCheckService | PreCheckService | the failure is caught in the background coroutine: no retry, no error for the user, the start goes on (SRS Q22) (internal) | — | self |  | the override is not stored |
| 1.1.3 | PreCheckViewModel | PreCheckViewModel | clear gateDialog of the ViewModel and close the dialog (internal) | — | self |  | the dialog is drawn from the UiState (A-SP-63) |
| 1.1.4 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.uiState() | — → PreCheckUiState | async |  | thread=Main |
| 1.1.5 | PreCheckViewModel | PreCheckPanel | PreCheckViewModel.effects() | — → PreCheckUiEffect | async |  | thread=Main; effect GateResult(CONFIRMED); Output: PreCheckViewModel = UiState with no dialog |
| 1.1.5.1 | PreCheckPanel | TimelineScreen | GateDialogCallback.onResult(result) | GateDialogResult → Unit | sync |  | thread=Main; A-F04-126; Output: PreCheckPanel = Dialog closed |
| 1.1.5.1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(GateDialogResult) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, CONFIRMED); thread=Main (A-SP-28, A-SP-63) |
| 1.1.5.1.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | suspend; main-safe; overridden = true (A-SP-28) |
| 1.1.5.1.1.1.1 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | suspend; main-safe; takes the scan lock first (A-F04-210) |
| 1.1.5.1.1.1.1.1 | PreCheckService | ScanScheduler | ScanScheduler.takePending() | — → ScanTrigger? | sync |  | none pending |
| 1.1.5.1.1.1.1.2 | PreCheckService | PreCheckService | the override matches the report, so decide OVERRIDDEN although the entry was not stored (internal) | — | self |  | A-F04-109; Output: PreCheckService = Override remembered; log entry not stored; no error shown |
| 1.1.5.1.1.1.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | A-SP-03; written by LiveEngine only (A-SP-28); the start does not wait for the log entry; Output: SessionRepository = Phase PRECHECK |
| 1.1.5.1.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | thread=Main; Navigate("prelive", sessionId) is performed by AppNavHost; Output: PreLiveViewModel = gateDialog and busy cleared; Navigate effect emitted |
| 1.1.5.1.1.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; gateDialog is null, so the host stops drawing the dialog; Output: TimelineScreen = Dialog closed; navigation to the pre-live checklist requested |


## 3.2 Software Modes

PreCheck is a service that is active only while S07 is open for one session. The modes below are the states of its service, of the scan, and of the gate; they decide what the panel shows and what a call returns. The session phases (DRAFT, READY, PRECHECK, LIVE, ENDED) belong to F02 and F10; PreCheck writes only DRAFT to READY, through `SessionRepository.updatePhase` (A-F04-112); READY to PRECHECK is written by `LiveEngine.beginPrecheck` of F10 after the gate allows the start (A-SP-28, A-F04-125).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Closed | S07 is not open; the service exists as a singleton, holds no collector, no timer and no rule index of its own | The process starts (INIT), or `PreCheckService.close` ran | `PreCheckService.open(sessionId)`, or `PreCheckService.gate(sessionId)` | `latestReport` answers the report that a gate scan holds for that session, otherwise `null`; `scanText` fails with IndexNotReady because there is no index; `gate` is called from S08 and works on demand: it builds the index (3 s at most), reads the blocks, scans, decides, releases the index at once and keeps the report in RAM (under 0.2 MB, no script text) so that the dialog reads it with `first()` and the confirmed override finds its report; the next `open` or `gate` replaces that report; a second `gate` whose override token matches it decides OVERRIDDEN without a new scan (A-F04-101, A-F04-120, A-F04-208, Q-beh-F04-11) |
| Index loading | The panel is open and the rule index of the session is being built | `open` started `RuleIndexHolder.ensure` | `ensure` returns a Ready index; the target is 1 s for 300 terms (not measured) | A scan trigger is held by the suspended `ensure`: no mark, no error and no empty report that could read as "no match"; `latestReport` keeps its last value (null on the first open); a gate request or a `scanSession` call waits for the index at most 3 s (then the Not checked mode); the scan runs once when the index is Ready (A-F04-118, A-F04-203) |
| Idle | The index is Ready and no trigger is pending | The index is Ready and the last scan finished, or the panel was just opened with no change | A scan trigger arrives, a rule input changes (`RuleIndexHolder.changes` makes the service submit RULES_CHANGED, A-F04-209), or `close` | The last report is shown; the collectors of `ScriptRepository.savedEvents`, `ScanScheduler.due` and `RuleIndexHolder.changes` wait; nothing runs on the CPU |
| Debounce pending | One user edit waits for the 300 ms timer | `ScanScheduler.submit(USER_EDIT)` | The timer ends and `due` emits the trigger, a new edit restarts the timer, or `takePending` takes it for the gate | The previous marks stay on screen; a new edit within 300 ms restarts the timer; the other triggers do not wait (A-F04-103) |
| Scanning | One scan of all blocks runs on `AppDispatchers.default` | `due` emitted a trigger and the index is Ready, or the gate asked for a scan now | The report is published | `ScriptScanner.scan` reads the blocks, matches each block, measures the coverage of each mandatory phrase block by block and assembles the report; a scan that has started is never cancelled: a second trigger waits for it, so reports are published in order, and `collectLatest` only drops a trigger that is replaced before its scan starts; the gate takes the same lock, so it waits for the scan in progress (A-F04-114, A-F04-210, A-F04-211) |
| Not checked | The report of the open session is marked `notChecked` | `ensure` fails (IndexNotReady after 3 s, IndexBuildFailed) or the blocks cannot be read | A later scan succeeds (a trigger, a rule input change or `scanSession`), or `close` | The panel shows "Chưa kiểm tra được kịch bản" (key `precheck_not_checked`) with no mark and no clean sign; the start control is disabled; `scanText` fails with IndexNotReady (callers show "chưa kiểm" and never treat the text as clean); `gate` answers BLOCKED and the dialog shows the not-checked variant with the same two actions (an override is still possible and is logged); nothing is stored; the session phase is not written to READY (A-SP-51, A-F04-203) |
| Session DRAFT | The session has not been scanned with at least 1 block | `open` of a session in DRAFT | The first scan with `blockCount` at least 1 | The panel shows marks after the scan, but the start control stays disabled; `PreCheckService` writes READY after the first scan (A-F04-112) |
| Session READY, no blocking finding | The session is READY, the report has 0 severity 3 hits and 0 missing mandatory phrases | A scan with a clean result, or a fix or an edit that removes the last blocking finding | A scan with a blocking finding, or the start request | The start control is enabled; the gate answers ALLOWED without a dialog (A-F04-109) |
| Session READY, blocking finding | The session is READY and the report has at least 1 severity 3 hit or at least 1 missing mandatory phrase | A scan with a blocking finding | A fix or an edit that clears every blocking finding, or the start request | The marks and the mandatory warning stay on screen; the gate answers BLOCKED unless the override token matches the report (A-F04-109) |
| Gate dialog | The confirmation dialog of the start is open; it is visible while `PreLiveUiState.gateDialog` of F10 and `PreCheckUiState.gateDialog` are set | `LiveEngine.beginPrecheck` got BLOCKED from the gate and F10 set `gateDialog` | The user taps continue, taps back, or dismisses the dialog (back press, tap outside); a rotation is not a way out | Continue records the override and gives CONFIRMED to the host, which sends `GateDialogResult` to F10; F10 calls `beginPrecheck` again with `overridden = true`, the gate answers OVERRIDDEN and LiveEngine writes READY to PRECHECK; back and dismiss close the dialog, give CANCELLED to the host, F10 clears `gateDialog` and `busy`, and every mark, warning and log stays unchanged; a rotation redraws the dialog from the two UiStates and sends no result (A-SP-63, A-F04-109, A-F04-110, A-F04-125, A-F04-212) |
| Plan FREE | The rules of the session are narrowed by the plan | `RulesQuery.plan` is FREE at the index load (A-SP-23) | The owner changes plan and the index is rebuilt | The index holds the severity 3 terms and the mandatory phrases; severity 1 and 2 terms are not marked; the personal keywords are not narrowed (F05 SAD 3.2) |
| Plan PRO | The rules of the session hold all severities | `RulesQuery.plan` is PRO | The owner changes plan | The index holds the severity 1 to 3 terms that pass the filters of the rules |
| Offline | The device has no network | The device loses the network at any time | The network returns | Behavior is the same as online: the scan uses the dictionary snapshot on the device and calls no network function; no mode switch is needed (A-F04-119) |

## 3.3 Concurrency Model

`PreCheckService` owns one `CoroutineScope` (SupervisorJob) that lives from `open` to `close`; every collector and every scan runs in it, and `close` cancels it; a second `open` for the same session id does nothing (A-F04-114, A-F04-208). The Composable and the ViewModel call only main-safe functions: the service functions that read data are `suspend` and switch to their own dispatcher, so Main never waits for the scan, the index build or the database. Thread names use the dispatchers of `AppDispatchers`.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main (`AppDispatchers.main`) | PreCheckPanel, PreCheckViewModel | Dispatchers.Main | High (frame of the UI) | Each touch event, each collected report, phase and effect; each frame | `PreCheckUiState` (StateFlow), the one-shot `PreCheckUiEffect` channel, the popover and dialog state | The ViewModel is the single writer of the UiState; the Composable only reads it; the effect channel is consumed once |
| Default (`AppDispatchers.default`) | PreCheckService (scope and collectors), ScanScheduler, RuleIndexHolder, ScriptScanner, Matcher (index build, scan, coverage), EffectiveRulesResolver | Dispatchers.Default | Normal; the scan must reach the first frame within 500 ms at p95 (LD_NFR_PERFORMANCE_141) | Once when S07 opens (index build); once per scan trigger; the 300 ms timer of a user edit; the gate asks for a scan at the start tap | The ForbiddenIndex reference of the holder; the latest `PreCheckReport` (StateFlow); the pending trigger of the scheduler; the override token | The index is immutable and swapped through an atomic reference by `RuleIndexHolder`; one `Mutex` makes scans run one at a time and `gate` takes it before it reads the report, so it waits for a scan in progress (A-F04-210); `collectLatest` drops a trigger that is replaced before its scan starts, a scan that has started runs to the end (A-F04-211); concurrent `ensure` calls join one build held in a `Deferred` and each caller stops waiting after 3 s (A-F04-203); the report is published with StateFlow, which keeps the latest value; the pending trigger and the override token are guarded by the same Mutex (A-F04-114) |
| IO (`AppDispatchers.io`) | ScriptRepository, SessionRepository, DictionaryStore, PersonalKeywordStore, TechLogStore (their own switch to IO) | Dispatchers.IO | Normal | Reading blocks, the snapshot, the personal keywords and the session; writing the phase and the block text; appending the override log line | The local database and the technical log file of the app | Each store owns its serialization (Room transactions, the append of the log store); PreCheck holds no lock while it waits for a store; the log append is started and not awaited (A-F04-110) |

## 3.4 Resource Usage

The SRS gives one time budget for this function: the first frame with the marks within 500 ms at p95 for a script of 300 sentences, without the debounce wait and the index load (LD_NFR_PERFORMANCE_141), and the index within 1 s when S07 opens (A-SP-12). The other figures below are estimates recorded as A-F04-115 and A-F04-116 and are not yet measured; the reference device is a 2019 mid-range phone with 3 GB RAM.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | PreCheckPanel, PreCheckViewModel | 2 | 1 | 15 | First frame at most 100 ms after the report is published (part of the 500 ms of LD_NFR_PERFORMANCE_141) | ASSUMPTION A-F04-115: the UiState holds the marks of up to 300 sentences; the Composable draws only the visible blocks; not measured |
| 2 | Default (scan) | PreCheckService, ScriptScanner, Matcher | 1 | 0 | 40 | 500 ms at p95 from the scan start to the first frame (LD_NFR_PERFORMANCE_141) | ASSUMPTION A-F04-115: the budget is read blocks at most 30 ms, scan of 300 sentences at most 250 ms, mapping to marks at most 20 ms, first frame at most 100 ms and the margin 100 ms; it runs once per edit and the CPU is released at the end; not measured |
| 3 | Default (index build) | RuleIndexHolder, EffectiveRulesResolver, Matcher.buildIndex | 3 | 0 | 35 | Index Ready within 1 s when S07 opens for 300 terms (A-SP-12) | ASSUMPTION A-F04-116: runs once per open and once per change of the dictionary version, the plan or the personal keywords; the builder arrays are freed after the index is frozen; not measured |
| 4 | Held by the holder | ForbiddenIndex | 3 | 0 | 0 | 10 MB per index for 1,500 rules (LD_NFR_RESOURCE_151); released at `close` | ASSUMPTION A-F04-116: about 3 MB for 300 terms; the guardian of F08 holds a second index only in LIVE, so two indexes can exist only when S07 stays open at the start; a gate scan on a closed S07 releases its own index as soon as it has decided (A-F04-208, Q-beh-F04-10) |
| 5 | Held by the service | PreCheckReport | 0.2 | 0 | 0 | Findings in RAM only (BR-004); dropped at `close` (a report kept for the dialog after a gate scan on a closed S07 is replaced by the next `open` or `gate`) | ASSUMPTION A-F04-116: at most about 300 hits and 300 blocks of metadata, under 0.2 MB; the text of the script is not copied into the report |
| 6 | IO | ScriptRepository, SessionRepository, TechLogStore | 0.5 | 1 | 10 | No I/O on Main; none on the hot path of the live guardian | ASSUMPTION A-F04-116: one read of the blocks per scan, one write per fix, one log line per override |
| 7 | Total | All components of the function | 10 | 2 | 40 | 10 MB for the index (LD_NFR_RESOURCE_151) | Steady values are summed; Peak values are not summed (the maximum is shown) because the build, the scan and the frame do not run at the same time; the module uses no network, no microphone and no battery-relevant sensor |
