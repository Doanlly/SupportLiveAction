Software Architectural Design

LiveTeleprompter

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 6 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: record the single owner of the fixed-pace proposal (A-SP-29) and the rehearsal start<br>Section 2: add the owner row TeleprompterEngine.startRehearsal, the consumers RehearsalController and LiveEngine of sentences() and the consumer RehearsalController of stop(), the consumer row AsrEngine.state and the start in the fixed pace when the ASR state is FAILED (A-SP-46); add RehearsalController as a RELATED component<br>Section 3: update the software modes for the rehearsal start | Alignment with decisions A-SP-26..A-SP-42 (A-SP-29, A-SP-30) | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: one-way dependency without LiveEngine injection (A-SP-48), no ASR control by the teleprompter (A-SP-55), start order (A-SP-54), report without `position()` (A-SP-49)<br>Section 2: new RELATED components LiveStateHolder, CheckpointWriter and RehearsalViewModel; ReportRepository removed; LiveEngine starts and stops the ASR; status UNAVAILABLE for a failed start; key decoding rules; sentence split rules; MediaSession thread and extra calls; direction of the media callback fixed<br>Section 3: INIT with the start in the fixed pace and the failed start; return to the voice and the failed ASR start without ASR calls of this function; end of script and stale advance of the fixed pace; session state through LiveStateHolder; step limits of the INIT references; `Output:` lines of the matrices; software modes | 2026-12-21 PROP-02 and review fixes | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 PROP-03<br>U3: the sentences already read are scrolled out of view (no `readColorArgb`); the last sentence of a finished script stays in the reading zone in the main text color<br>U1: `TeleprompterUiState.fontSizeSp` is `Int?` (null = default of the screen orientation) | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 Teleprompter – Follow the Speaker's Voice](#312-teleprompter--follow-the-speakers-voice)
    - [3.1.3 Teleprompter – Pause and Resume Scrolling With Smart Pause](#313-teleprompter--pause-and-resume-scrolling-with-smart-pause)
    - [3.1.4 Teleprompter – Keep the Position Across a Panic Popup](#314-teleprompter--keep-the-position-across-a-panic-popup)
    - [3.1.5 ScrollFallback – Switch Between Voice Following and Fixed-Pace Scrolling](#315-scrollfallback--switch-between-voice-following-and-fixed-pace-scrolling)
    - [3.1.6 ScrollFallback – Control Reading by Touch](#316-scrollfallback--control-reading-by-touch)
    - [3.1.7 HandsFree – Control Reading With Headset or Remote Keys](#317-handsfree--control-reading-with-headset-or-remote-keys)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F07 LiveTeleprompter of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of LiveTeleprompter: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 6 usecases and 32 scenarios of its SRS. LiveTeleprompter shows the script on screen S10, scrolls it by the voice of the seller so that the current sentence stays in the reading zone (top 1/3 of the screen), pauses the scroll when the seller talks off-script (Smart Pause), offers a fixed-pace scroll when the ASR fails, lets the seller step and pause by touch, by the keys of a Bluetooth headset or remote and by the volume keys, and returns to the same sentence when a panic popup is closed. It works fully on the device and needs no network.

Design rules that govern the implementation:
- Scroll budget: from the alignment result that completes a sentence to the last frame of the scroll the budget is 500 ms (p95) (NFR-PERF-002); a manual action (tap, hold, media key, volume key, popup close) takes effect within 200 ms. The engine loop runs on the Default dispatcher and never on the matcher thread of the Guardian.
- The engine owns one input queue and one consumer coroutine: every ASR text, error, phase, key, gesture, popup event and timer signal is processed in order, so the state needs no lock.
- The teleprompter never changes the session phase itself: it publishes a scroll mode and LiveEngine commits the phase (A-F07-112). It never starts or stops the ASR: only LiveEngine and InterruptionHandler of LiveSessionLifecycle call `AsrEngine.start` and `AsrEngine.stop` (A-SP-55, A-F07-207). The teleprompter reads `AsrEngine.state()` and publishes its status. The teleprompter is the only owner of the fixed-pace proposal: it counts the ASR errors (3 in 60 seconds) and shows the proposal on S10. When the user chooses the fixed pace it publishes the scroll mode TIMER_FALLBACK; LiveEngine writes the phase FALLBACK first and then stops the ASR. When the user chooses the voice it publishes the scroll mode VOICE as a request; LiveEngine starts the ASR (at most 2 seconds) and commits LIVE only after the ASR runs; the teleprompter leaves the fixed pace when `AsrEngine.state()` is LISTENING. LiveSessionLifecycle keeps its 2-second restart loop of the ASR, which does not restart the ASR while the phase is FALLBACK, ENDED or PAUSED_MANUAL and ignores the ASR state IDLE then (A-SP-29, A-SP-55, A-F07-128).
- The teleprompter matches nothing itself: alignment, the matched run and the completed sentence come from ScriptAligner (F05); the cursor only moves forward except by a manual step (BR-006).
- Nothing is stored: no audio and no transcript (BR-004); the position is published to LiveEngine, to CheckpointWriter (checkpoint) and to RehearsalViewModel (rehearsal). The report reads no position: the progress of each block travels in `EndedHandover.blockProgress`, which LiveEngine builds from `sentences()` and the last position before it stops the engines (A-SP-44, A-SP-49, A-F07-202).
- The dependencies point one way: LiveEngine calls the teleprompter and the teleprompter never injects LiveEngine. It reads the session phase from `LiveStateReader` (provider LiveStateHolder) and reports back only by its flows `position`, `sentences`, `status` and `notices` (A-SP-48, A-F07-201).
- Start order of LIVE (A-SP-54): LiveEngine starts the foreground service, arms the Guardian, starts this engine, starts the director clock, starts the ASR and only then commits and publishes LIVE. At `start` the phase is therefore still PRECHECK and the ASR state is IDLE, or FAILED when the user accepted the fixed pace on S09 (A-SP-46). A failed start leaves the session LIVE without the teleprompter (A-F07-206).
- The hard constraints C-1..C-4 are not touched: no AI service, no payment, no data of other apps, and the teleprompter sends no network request. The teleprompter only scrolls and reminds the position; the app never claims that a session is compliant (BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật.").

## 1.2 Scope
The SAD covers FR-LIVE-002 (scroll the next sentence into the reading zone when the current sentence is completed), FR-LIVE-003 (Smart Pause after 3 seconds without a matching token and resume on 3 consecutive matched syllables in the window of the next 2 sentences), FR-LIVE-004 (fixed-pace scroll of 80 to 200 words per minute, proposal after 3 ASR errors in 60 seconds, tap on the upper or lower half to step, hold to pause), FR-LIVE-011 (return to the current sentence when the panic popup is closed), FR-LIVE-012 (media keys and, when the option is ON, volume keys), AC-LIVE-002, AC-LIVE-012 and NFR-PERF-002, realized by the usecases LD_Teleprompter_UC_001..003, LD_ScrollFallback_UC_001..002 and LD_HandsFree_UC_001. The target modules are `live-engine` (engine, helpers, key adapter) and `ui` (the teleprompter pane of S10).

Components in scope (MAIN): TeleprompterPane, TeleprompterPresenter, TeleprompterEngine, SentencePlanner, SmartPauseMonitor, FixedPaceScroller, AsrErrorWindow and MediaKeyHandler. TeleprompterEngine and MediaKeyHandler are the owners of the shared port SP-09; the pane contract of TeleprompterPane and TeleprompterPresenter follows A-SP-21.

Boundary with other functions and systems:
- LiveSessionLifecycle (F10) owns the screen S10 (LiveScreen, LiveViewModel), the session state machine (LiveEngine), the ASR (AsrEngine) and the checkpoint; they appear here as RELATED components. LiveEngine starts and stops the teleprompter, maps its scroll mode to the session phase, is the only caller of `AsrEngine.start` and `AsrEngine.stop` (A-SP-55) and goes on without the teleprompter when its start fails (A-SP-54); RehearsalController starts it with `startRehearsal` for the voice rehearsal of S14, and both read `sentences()` as the single source of the sentence split (A-SP-30).
- TextMatcher (F05) owns the alignment (ScriptAligner); the teleprompter reads the cursor, the matched run and the completed sentence only.
- LiveDirectorClock (F09) owns the panic buttons and the popup; PanicController calls `TeleprompterEngine.holdForPopup`. LiveGuardian (F08) keeps listening in PAUSED_MANUAL and Smart Pause and pauses itself in FALLBACK, from the session phase.
- AppSettings (F14) owns the display settings (text size, mirror, main text color, line spacing) and the volume-key option; they are read once at attach time. SessionSetup (F02) owns the script and the session record.
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. Android APIs: `MediaSession` (media buttons of a Bluetooth headset or remote), the key hook of the foreground screen S10 (volume keys; LiveScreen keeps the focus of its root and calls `TeleprompterPane.onVolumeKey`, A-F07-204), Compose pointer input and lazy list scrolling for the pane; no permission is added (A-F07-115).

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Teleprompter | The F07 function that shows the script on S10 and scrolls it by voice, by fixed pace, by touch or by keys |
| 2 | Reading zone | The top 1/3 of the screen where the current sentence is placed |
| 3 | Current sentence / read sentence | The sentence in the reading zone / a completed sentence before it, scrolled out of view and not displayed (PROP-03/U3) |
| 4 | Reading cursor | The pair (sentence, syllables read) computed by ScriptAligner; it only moves forward except by a manual step (BR-006) |
| 5 | Token | An alignment result with 3 or more consecutive matched syllables; it restarts the 3-second window |
| 6 | Smart Pause | The sub-state in which the scroll is paused after 3 seconds without a token; the session stays LIVE and the ASR keeps running |
| 7 | Fixed pace (FALLBACK) | The scroll by words per minute (80 to 200, default 120) without ASR; the sentence stays words x 60 / pace seconds |
| 8 | Fallback proposal | The block on S10 that offers the fixed pace after 3 ASR errors in 60 seconds; the session stays LIVE until the user chooses |
| 9 | Scroll mode | `TeleprompterPosition.mode` (VOICE, TIMER_FALLBACK, MANUAL, HELD) that LiveEngine maps to a session phase |
| 10 | Hold | Tap and hold of at least 500 ms or the Play/Pause key: pause or resume (toggle) |
| 11 | Media keys | Play/Pause, Next and Previous of a paired Bluetooth headset or remote (AVRCP or HID) |
| 12 | Pane | One part of screen S10 with its own UiState and presenter (A-SP-21); the teleprompter pane is TeleprompterPane with TeleprompterPresenter |
| 13 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 14 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-LIVE-002..004, FR-LIVE-011, FR-LIVE-012, AC-LIVE-002, AC-LIVE-012, NFR-PERF-002, BR-005, BR-006) |
| 2 | LD_SWE1_LiveTeleprompter_SRS.md | 0.3 | SWE.1 requirements of this function: 6 usecases, 32 scenarios, with the PROP-03 package applied |
| 3 | LiveTeleprompter_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q21 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | LiveTeleprompter_QA_Log.md | - | SWE.2 assumptions (A-F07-nnn) and open questions of this SAD |
| 7 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, Channel, SharedFlow and StateFlow, main-safe suspend functions |
| 8 | Android Developers: MediaSession | - | MediaSession, MediaSession.Callback.onMediaButtonEvent, media button handling |
| 9 | Android Developers: Jetpack Compose pointer input and lazy lists | - | Pointer input for taps and holds, LazyListState scrolling |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types and the UI keys (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F07-nnn` in `docs/SWE.2/QA/LiveTeleprompter_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 32 scenarios of the 6 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

The QA log also holds the open points: interface agreements with other functions as `Q-if-F07-01..09` (F05, F09, F10, F14), requests to change the shared ports as `Q-des-F07-01..03`, behavior questions as `Q-beh-F07-09..15` and specification questions as `Q-spec-F07-14..17` (Q-spec-F07-17 asks the SRS owner for the edge PAUSED_MANUAL to PAUSED_INTERRUPTED, SRS-CR). Design decisions that no section cites by number are also there: the start failure of the engine (A-F07-118), the drawing details of the pane (A-F07-120), privacy (A-F07-123), the intake of the ASR text (A-F07-125) and the use by the voice rehearsal of F10 (A-F07-126).
# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-LiveTeleprompter-01 — Teleprompter pane, voice following, fixed-pace fallback and hands-free control on screen S10

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-TPR | TeleprompterPane | UI | Composable | Vẽ kịch bản, vùng đọc 1/3 trên, các nút chọn chế độ/tốc độ, khối đề xuất và thông báo; nhận chạm nửa trên/dưới, chạm giữ và phím âm lượng | CMP-UI-TPRPRES |
| CMP-UI-TPRPRES | TeleprompterPresenter | Presentation | Presenter | Gom sentences, position, status, notices và cài đặt hiển thị thành TeleprompterUiState (luồng Main); chuyển sự kiện cử chỉ sang engine | CMP-LIVE-TPR, CMP-CORE-SET, CMP-CORE-DISP |
| CMP-LIVE-TPR | TeleprompterEngine | Domain | Kotlin engine (pure) | Điều phối cuộn theo giọng, Smart Pause, cuộn đều, bước câu thủ công, giữ vị trí khi popup/gián đoạn; phát vị trí và trạng thái; chỉ đọc AsrEngine.state, không gọi AsrEngine.start/stop (A-SP-55); chạy cả cho diễn tập S14 qua startRehearsal | CMP-LIVE-KEYS, CMP-LIVE-TPR-PLAN, CMP-LIVE-TPR-SPM, CMP-LIVE-TPR-PACE, CMP-LIVE-TPR-ERR, CMP-ASR, CMP-CORE-LSH, CMP-MATCH-ALIGN, CMP-CORE-SCRIPT, CMP-LIVE-CKPT, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-LIVE-TPR-PLAN | SentencePlanner | Domain | Kotlin component (pure) | Tách khối kịch bản thành các câu (≤200 ký tự) và đếm từ mỗi câu | — |
| CMP-LIVE-TPR-SPM | SmartPauseMonitor | Domain | Kotlin component (pure) | Đếm 3 giây từ token khớp gần nhất và phát tín hiệu hết hạn | — |
| CMP-LIVE-TPR-PACE | FixedPaceScroller | Domain | Kotlin component (pure) | Hẹn giờ cuộn đều theo WPM: thời gian một câu = số từ × 60 / WPM, tạm dừng, tiếp tục, đổi tốc độ | — |
| CMP-LIVE-TPR-ERR | AsrErrorWindow | Domain | Kotlin component (pure) | Đếm lỗi ASR trong cửa sổ trượt 60 giây (tính cả biên) | — |
| CMP-LIVE-KEYS | MediaKeyHandler | Data | Adapter (MediaSession) | Giữ một MediaSession đang hoạt động (callback đăng ký với Handler của Main), chỉ nhận ACTION_DOWN không lặp, đổi phím play/pause, next, previous của tai nghe/remote thành luồng MediaKeyEvent | PLT-MEDIASESS |
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Màn S10 (F10): ghép pane, truyền TeleprompterUiState, giữ focus của gốc màn hình và chuyển phím âm lượng cho pane | CMP-UI-LIVEVM, CMP-UI-TPR |
| CMP-UI-LIVEVM | LiveViewModel | Presentation | Hilt ViewModel; composes the pane states into `LiveUiState` | ViewModel của S10 (F10): tạo presenter, ghép trạng thái, gửi attach/detach | CMP-UI-TPRPRES |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine; writes the phase through LiveStateWriter | Máy trạng thái phiên (F10): start/stop, ánh xạ mode cuộn sang pha phiên, bên duy nhất gọi AsrEngine.start/stop (A-SP-55), ghi pha qua LiveStateWriter (A-SP-48) | CMP-LIVE-TPR, CMP-CORE-SESS, CMP-CORE-LSH, CMP-ASR |
| CMP-LIVE-PANIC | PanicController | Domain | Kotlin component | Panic (F09): gọi holdForPopup khi mở/đóng popup | CMP-LIVE-TPR |
| CMP-LIVE-REH | RehearsalController | Domain | Kotlin component (pure, no Android dependency) | Điều khiển diễn tập S14 (F10): gọi startRehearsal, đọc sentences và dừng bằng stop | CMP-LIVE-TPR |
| CMP-MATCH-ALIGN | ScriptAligner | Domain | Kotlin component (pure) | Căn chỉnh kịch bản thuần Kotlin (F05) | — |
| CMP-ASR | AsrEngine | Data | Kotlin interface + adapters (SpeechRecognizerAdapter, SherpaOnnxAdapter) | Nhận dạng giọng nói (F10): text, lỗi, trạng thái; LiveEngine gọi start/stop | — |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Kịch bản của phiên (F02) | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Pha phiên (F02): updatePhase do LiveEngine gọi | — |
| CMP-LIVE-CKPT | CheckpointStore | Data | Repository (Room) | Checkpoint (F10): câu đã lưu để khôi phục | — |
| CMP-LIVE-LSL-CKPTW | CheckpointWriter | Domain | Kotlin component (pure, no Android dependency) | Checkpoint (F10): thu position() mỗi 5 giây để lưu câu đang đọc | CMP-LIVE-TPR |
| CMP-UI-REHEARSEVM | RehearsalViewModel | Presentation | Hilt ViewModel | Diễn tập S14 (F10): thu position() để hiện câu đang đọc | CMP-LIVE-TPR |
| CMP-CORE-SET | AppSettingsStore | Data | Store (DataStore) | Cài đặt hiển thị (F14) | — |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton (implements LiveStateReader, LiveStateWriter, LiveActivityGate) | Giữ pha phiên: LiveEngine ghi qua LiveStateWriter, engine con đọc qua LiveStateReader, không ai tiêm LiveEngine (A-SP-48) | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface (nowMs, elapsedNanos) | Đồng hồ hệ thống (core) | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object (main, io, default, matcher = Default.limitedParallelism(1)) | Bộ dispatcher (core) | — |
| PLT-MEDIASESS | MediaSession | Platform | Android framework API | API Android: phiên media nhận phím media | CMP-LIVE-KEYS |

#### Component Relationships: CM-LiveTeleprompter-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | LiveEngine | TeleprompterEngine | TeleprompterEngine.start | sync | LiveEngine khởi động teleprompter sau Guardian và trước ASR, trước khi pha LIVE được ghi (A-SP-54) |
| R-02 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position | event | StateFlow vị trí đọc và mode cuộn |
| R-03 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position | event | StateFlow vị trí đọc và mode cuộn |
| R-04 | TeleprompterEngine | CheckpointWriter | TeleprompterEngine.position | event | StateFlow vị trí đọc và mode cuộn; CheckpointWriter ghi checkpoint mỗi 5 giây |
| R-05 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup | sync | PanicController báo popup mở/đóng |
| R-06 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture | sync | Presenter chuyển cử chỉ cho engine, xếp hàng rồi trả về |
| R-07 | MediaKeyHandler | TeleprompterEngine | MediaKeyHandler.keys | event | Flow phím media, engine là bên thu |
| R-08 | TeleprompterEngine | SentencePlanner | SentencePlanner.plan | sync | Tách câu và đếm từ khi start |
| R-09 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart | sync | Đặt lại cửa sổ 3 giây |
| R-10 | SmartPauseMonitor | TeleprompterEngine | SmartPauseMonitor.expired | event | Flow tín hiệu hết hạn 3 giây |
| R-11 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.start | sync | Bắt đầu hẹn giờ cuộn đều |
| R-12 | FixedPaceScroller | TeleprompterEngine | FixedPaceScroller.advances | event | Flow chỉ số câu kế tiếp hoặc tín hiệu hết kịch bản |
| R-13 | TeleprompterEngine | AsrErrorWindow | AsrErrorWindow.record | sync | Đếm mỗi lỗi ASR |
| R-14 | TeleprompterEngine | MediaKeyHandler | MediaKeyHandler.activate | sync | Kích hoạt MediaSession khi start |
| R-15 | MediaKeyHandler | MediaSession | MediaSession.setCallback | sync | Đăng ký callback phím media với Handler của Main |
| R-16 | MediaSession | MediaKeyHandler | MediaSession.onMediaButtonEvent | event | Platform gọi callback với intent phím media |
| R-17 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state | event | StateFlow trạng thái pane, LiveViewModel là bên thu |
| R-18 | LiveViewModel | TeleprompterPresenter | TeleprompterPresenter.onEvent | sync | Sự kiện pane: attach/detach và cử chỉ |
| R-19 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent | sync | Sự kiện pane: attach/detach và cử chỉ |
| R-20 | LiveViewModel | LiveScreen | LiveViewModel.uiState | event | StateFlow LiveUiState về màn hình |
| R-21 | LiveScreen | TeleprompterPane | TeleprompterPane.render | sync | Màn hình gọi Composable của pane |
| R-22 | AsrEngine | TeleprompterEngine | AsrEngine.partials | event | Flow partial, teleprompter là bên thu |
| R-23 | TeleprompterEngine | RehearsalViewModel | TeleprompterEngine.position | event | StateFlow vị trí đọc cho diễn tập S14 |
| R-24 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state | event | StateFlow pha phiên; engine đọc qua LiveStateReader, không tiêm LiveEngine (A-SP-48) |
| R-25 | TeleprompterEngine | ScriptAligner | ScriptAligner.align | sync | Căn chỉnh từng văn bản ASR |
| R-26 | TeleprompterEngine | ScriptRepository | ScriptRepository.blocks | sync | Đọc khối kịch bản khi start |
| R-27 | LiveEngine | SessionRepository | SessionRepository.updatePhase | sync | LiveEngine ghi pha phiên |
| R-28 | TeleprompterEngine | CheckpointStore | CheckpointStore.latest | sync | Đọc câu đã lưu khi start |
| R-29 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display | sync | Đọc cài đặt hiển thị khi attach |
| R-30 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos | sync | Đọc đồng hồ đơn điệu |
| R-31 | TeleprompterPresenter | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho Presenter |
| R-32 | TeleprompterEngine | AppDispatchers | AppDispatchers.default | sync | Dispatcher Default cho engine |
| R-33 | TeleprompterEngine | LiveEngine | TeleprompterEngine.sentences | event | StateFlow danh sách câu, nguồn tách câu duy nhất (A-SP-30); LiveEngine đọc cuối phiên để dựng blockProgress (A-SP-44) |
| R-34 | TeleprompterEngine | RehearsalController | TeleprompterEngine.sentences | event | StateFlow danh sách câu cho diễn tập S14 (A-SP-30) |
| R-35 | RehearsalController | TeleprompterEngine | TeleprompterEngine.startRehearsal | sync | RehearsalController khởi động teleprompter cho diễn tập, không kiểm pha và không ghi sự kiện (A-SP-30) |
| R-36 | RehearsalController | TeleprompterEngine | TeleprompterEngine.stop | sync | RehearsalController dừng teleprompter khi diễn tập kết thúc hoặc ngay sau khi đọc danh sách câu (A-SP-30) |
| R-37 | AsrEngine | TeleprompterEngine | AsrEngine.state | event | StateFlow trạng thái ASR: FAILED lúc start thì bắt đầu ở cuộn đều (A-SP-46); LISTENING hoặc FAILED sau yêu cầu về giọng nói quyết định việc rời cuộn đều (A-SP-55) |
| R-38 | LiveScreen | TeleprompterPane | TeleprompterPane.onVolumeKey | sync | Màn hình hỏi pane trong key hook của S10 xem phím âm lượng có bị tiêu thụ không (A-F07-204) |
| R-39 | LiveEngine | LiveStateHolder | LiveStateWriter.publish | sync | LiveEngine là bên duy nhất ghi pha qua LiveStateWriter (A-SP-48) |
| R-40 | LiveEngine | AsrEngine | AsrEngine.stop | sync | LiveEngine dừng ASR sau khi đã ghi pha FALLBACK (A-SP-55) |
| R-41 | LiveEngine | AsrEngine | AsrEngine.start | sync | LiveEngine khởi động ASR (tối đa 2 giây) khi mode VOICE yêu cầu về giọng nói, rồi mới ghi pha LIVE (A-SP-55) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 TeleprompterPane

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TPR |
| Layer | UI |
| Type | Composable (script list, controls, proposal block, notice) |
| Package | app.livedirector.ui.live.teleprompter |

**Description:** The teleprompter pane of screen S10. It draws the sentences from the TeleprompterUiState that LiveScreen passes in (or the message `teleprompter_unavailable` when the engine could not start, A-F07-206): the current sentence in the reading zone (top 1/3), no sentence already read (it is scrolled out of view, PROP-03/U3), the main text color and the line spacing chosen by the user, the controls of the fixed-pace scroll (each touch area at least 64 dp x 64 dp), the fallback proposal and the notice. It turns touches into gesture events: a tap on the upper or lower half, a hold of at least 500 ms, the control taps; it also decides whether a volume key is consumed: LiveScreen keeps the focus of the S10 root, receives the volume keys in its key hook and asks `onVolumeKey`; the key steps the script on ACTION_DOWN without repeat and is consumed on every action of the key when the option is ON (A-F07-203, A-F07-204). Texts are string resources (A-F07-117).

**Responsibilities:**
- Draws the script (no line already read) and the controls from TeleprompterUiState
- Scrolls the current sentence to the reading zone within the 150 ms budget
- Turns touches and volume keys into gesture events

**Required Permissions:** N/A

---

#### 2.2.1.2 TeleprompterPresenter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TPRPRES |
| Layer | Presentation |
| Type | Presenter (pane state reducer) |
| Package | app.livedirector.ui.live.teleprompter |

**Description:** Pane presenter of the teleprompter, created by LiveViewModel. It collects the sentences, the position, the status and the notices of TeleprompterEngine, reads the display settings once at attach time, reduces them to TeleprompterUiState on the Main dispatcher, runs the 5-second display timer of the notice and forwards the gesture events of the pane to TeleprompterEngine.

**Responsibilities:**
- Reduces engine flows and display settings to TeleprompterUiState
- Forwards gesture events to the engine without blocking Main
- Runs the display timer of the notice

**Required Permissions:** N/A

---

#### 2.2.1.3 TeleprompterEngine

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-TPR |
| Layer | Domain |
| Type | Kotlin engine (pure, no Android dependency) |
| Package | app.livedirector.live.teleprompter |

**Description:** The teleprompter core and owner of the shared port SP-09. It processes every input (ASR text, ASR error, session phase, media key, gesture, popup hold, timer) one at a time on a single consumer coroutine, asks ScriptAligner for the reading position, decides the scroll, switches between following the voice and the fixed pace, and publishes the position (with the scroll mode that LiveEngine maps to a session phase), the status and the notices. It never starts or stops the ASR: when the user changes mode it publishes the scroll mode as a request, LiveEngine acts on the ASR and the engine follows `AsrEngine.state()` (A-SP-55, A-F07-207). It reads the session phase from `LiveStateReader`, never from LiveEngine (A-SP-48). `startRehearsal(sessionId)` runs the same engine for the voice rehearsal of S14 (F10): it loads and splits the script and registers the collectors like `start`, but checks no session phase, restores no checkpoint position and writes no event (A-SP-30, A-F07-127). At `start` the engine reads `AsrEngine.state()`; when it is FAILED (no ASR engine could start on S09 and the user accepted the fixed-pace scroll there, A-SP-46) the engine begins in the scroll mode TIMER_FALLBACK instead of following the voice, starts no Smart Pause window and does not treat the first LIVE phase as a return to the voice (A-F07-129, A-F07-208). When the script is empty or cannot be read, `start` returns a failure, publishes the status UNAVAILABLE once and stays stopped (A-F07-118, A-F07-206).

**Responsibilities:**
- Follows the voice: scroll on completed sentence, Smart Pause and resume
- Runs fixed-pace, manual steps, popup hold and session-phase hold
- Publishes position, status and notices; requests the voice or the fixed pace through the scroll mode and follows `AsrEngine.state()`; never calls `AsrEngine.start` or `AsrEngine.stop` (A-SP-55)
- Starts for the rehearsal of S14 with `startRehearsal` and publishes the sentence list that LiveEngine and RehearsalController read
- Begins in the fixed pace (TIMER_FALLBACK) when `AsrEngine.state()` is FAILED at `start` (A-SP-46); publishes UNAVAILABLE when `start` fails (A-F07-206)

**Required Permissions:** N/A

---

#### 2.2.1.4 SentencePlanner

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-TPR-PLAN |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.teleprompter |

**Description:** Turns the script blocks of the session into the list of sentences that ScriptAligner and the pane use, each sentence at most 200 characters, and counts the words of each sentence (a word is a run of characters between spaces) for the fixed pace. It is a pure function, called once when the teleprompter starts. A sentence ends at `.`, `!`, `?` or a line break only when the mark is followed by a space or by the end of the block, the mark is not a dot between two digits ("3.5", "199.000đ") and the word before the dot is not in the list of Vietnamese abbreviations (TP, ThS, TS, GS, PGS, Mr, Mrs, Dr, v.v, vd); a run of marks ("...", "?!", "!!") counts as one mark (A-F07-205).

**Responsibilities:**
- Splits script blocks into sentences of at most 200 characters, keeping numbers and abbreviations inside one sentence
- Counts the words of each sentence

**Required Permissions:** N/A

---

#### 2.2.1.5 SmartPauseMonitor

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-TPR-SPM |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.teleprompter |

**Description:** Holds the 3-second window of the Smart Pause. `restart` starts a new window from the given monotonic time, `cancel` stops it, and `expired` emits one signal when the window runs out without a restart. It never reads the ASR text and holds no sentence position.

**Responsibilities:**
- Measures the 3-second window since the last matching token
- Emits the expiry signal once per window

**Required Permissions:** N/A

---

#### 2.2.1.6 FixedPaceScroller

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-TPR-PACE |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.teleprompter |

**Description:** Timer of the fixed-pace scroll. For each sentence it waits (words x 60 / words per minute) seconds and then emits the index of the next sentence; pausing keeps the remaining time, resuming continues with it, and a new pace rescales the remaining time. After the last sentence it emits the sentence count as the end signal and arms no further timer (A-F07-210). The pace is kept inside 80 to 200 words per minute in steps of 10 (default 120).

**Responsibilities:**
- Times the display of each sentence from its word count and the pace
- Keeps the remaining time across pause and resume
- Emits the next sentence index when the time is up

**Required Permissions:** N/A

---

#### 2.2.1.7 AsrErrorWindow

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-TPR-ERR |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.teleprompter |

**Description:** Counts the ASR errors of the last 60 seconds. An error counts while its age is at most 60 seconds, so a third error exactly 60 seconds after the first still gives 3; every error code counts once. `reset` sets the count to 0.

**Responsibilities:**
- Counts the ASR errors in the sliding 60-second window
- Resets the count on dismiss or on entering FALLBACK

**Required Permissions:** N/A

---

#### 2.2.1.8 MediaKeyHandler

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-KEYS |
| Layer | Data |
| Type | Adapter (PLT-MEDIASESS; interface in live-engine) |
| Package | app.livedirector.live.keys |

**Description:** Adapter between the Android MediaSession and the teleprompter. While the teleprompter runs it keeps one MediaSession active so that the Play/Pause, Next and Previous keys of a paired Bluetooth headset or remote reach the app, decodes the key code of each media button intent and emits a MediaKeyEvent. Only ACTION_DOWN with repeatCount 0 is decoded; the ACTION_UP of a handled key is dropped and the callback returns true for both actions so that the default handling does not run; the key codes PLAY_PAUSE, HEADSETHOOK, PLAY and PAUSE give PLAY_PAUSE (a toggle), NEXT gives NEXT and PREVIOUS gives PREVIOUS, every other code returns false (A-F07-203). `activate` may be called from the Default dispatcher; the adapter creates the MediaSession and registers the callback with a Handler of the Main looper (A-F07-216). Volume keys do not pass here: they are captured by the foreground screen (A-F07-116).

**Responsibilities:**
- Activates and releases the MediaSession with the teleprompter
- Decodes media button intents (ACTION_DOWN without repeat) into MediaKeyEvent
- Emits the key events without blocking the Main thread

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in LiveTeleprompter function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveScreen | CMP-UI-LIVE | UI | Screen S10 that composes the panes; it collects the LiveUiState of LiveViewModel, passes `teleprompter` to TeleprompterPane and owns the key hook of S10: it keeps the focus of its root, receives the volume keys and asks `TeleprompterPane.onVolumeKey` (A-F07-204) | LD_Teleprompter_UC_001: draw the script<br>LD_ScrollFallback_UC_002: carry the touches<br>LD_HandsFree_UC_001: offer the volume keys |
| 2 | LiveViewModel | CMP-UI-LIVEVM | Presentation | Composes the pane states into LiveUiState; it creates TeleprompterPresenter, collects its state and sends the attach and detach events | LD_Teleprompter_UC_001: carry the pane state to the screen<br>LD_ScrollFallback_UC_001: carry the proposal and the controls |
| 3 | LiveEngine | CMP-LIVE-ENGINE | Domain | Starts and stops the teleprompter (after the Guardian and before the ASR, A-SP-54), reads its sentence list and last position at the end of the session to build `EndedHandover.blockProgress`, maps its scroll mode to the session phase (VOICE to LIVE, MANUAL to PAUSED_MANUAL, TIMER_FALLBACK to FALLBACK, HELD changes no phase), writes the phase through `LiveStateWriter`, stops the ASR after it wrote FALLBACK, starts the ASR before it commits LIVE on a return to the voice, never restarts the ASR while the phase is FALLBACK, ENDED or PAUSED_MANUAL (A-SP-29, A-SP-55) and goes on without the teleprompter when `start` fails (A-SP-54) | LD_Teleprompter_UC_001: pause on PAUSED_INTERRUPTED, resume on LIVE<br>LD_ScrollFallback_UC_001: commit FALLBACK and stop the ASR, start the ASR and commit LIVE<br>LD_ScrollFallback_UC_002: commit PAUSED_MANUAL |
| 4 | LiveStateHolder | CMP-CORE-LSH | Core | Singleton of `core` that holds the session phase: LiveEngine writes it through `LiveStateWriter.publish` and the teleprompter reads it through `LiveStateReader.state` without injecting LiveEngine (A-SP-48) | LD_Teleprompter_UC_001: pause on PAUSED_INTERRUPTED, resume on LIVE<br>LD_ScrollFallback_UC_001: carry the committed phase back to the engine |
| 5 | PanicController | CMP-LIVE-PANIC | Domain | Opens and closes the panic popup and calls `TeleprompterEngine.holdForPopup`; it appears as the caller of the popup hold | LD_Teleprompter_UC_003: hold the position while the popup is displayed and return when it is closed |
| 6 | ScriptAligner | CMP-MATCH-ALIGN | Domain | Computes the reading position from the ASR text and moves it by one sentence on request; the teleprompter only receives the result | LD_Teleprompter_UC_001: align the text<br>LD_Teleprompter_UC_002: return the matched run<br>LD_ScrollFallback_UC_002: step one sentence |
| 7 | AsrEngine | CMP-ASR | Data | Source of the partial, final text, errors and state; started and stopped only by LiveEngine and InterruptionHandler (A-SP-55); the teleprompter reads its state: FAILED at start means the start in the fixed pace (A-SP-46), LISTENING or FAILED after a voice request decides the return | LD_Teleprompter_UC_001: deliver the text<br>LD_ScrollFallback_UC_001: report errors and state; stopped and started by LiveEngine |
| 8 | ScriptRepository | CMP-CORE-SCRIPT | Data | Gives the script blocks of the session, read once at start | LD_Teleprompter_UC_001: load the script |
| 9 | SessionRepository | CMP-CORE-SESS | Data | Stores the session phase; LiveEngine commits the phase that the scroll mode asks for | LD_ScrollFallback_UC_001: commit FALLBACK and LIVE<br>LD_ScrollFallback_UC_002: commit PAUSED_MANUAL and LIVE |
| 10 | CheckpointStore | CMP-LIVE-CKPT | Data | Gives the latest checkpoint of the session so that a restored session starts at the saved sentence | LD_Teleprompter_UC_001: restore the sentence after a crash |
| 11 | CheckpointWriter | CMP-LIVE-LSL-CKPTW | Domain | F10 component that collects `position()` every 5 seconds and writes the checkpoint with the sentence index (A-F07-202) | LD_Teleprompter_UC_001: restore the sentence after a crash |
| 12 | RehearsalViewModel | CMP-UI-REHEARSEVM | Presentation | F10 ViewModel of S14 that collects `position()` to show the sentence of the rehearsal; it appears in no sequence of this SAD because the SRS of F07 has no rehearsal scenario | None of this SRS |
| 13 | AppSettingsStore | CMP-CORE-SET | Data | Gives the display settings (main text color, line spacing, text size, mirror, volume-key option), read once at attach time | LD_Teleprompter_UC_001: apply the chosen color and spacing<br>LD_HandsFree_UC_001: tell whether volume keys step the script |
| 14 | TimeSource | CMP-CORE-TIME | Core | Gives the monotonic time for the 3-second window, the 60-second window and the pause accounting | LD_Teleprompter_UC_002: measure the 3 seconds<br>LD_ScrollFallback_UC_001: measure the 60 seconds |
| 15 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Default dispatcher of the engine and the Main dispatcher of the presenter | LD_Teleprompter_UC_001: pick the dispatcher of each step |
| 16 | MediaSession | PLT-MEDIASESS | Platform | Android media session that receives the media button events of the Bluetooth headset or remote while it is active | LD_HandsFree_UC_001: deliver the Play/Pause, Next and Previous keys |
| 17 | RehearsalController | CMP-LIVE-REH | Domain | F10 controller of the voice rehearsal on S14: starts the teleprompter with `startRehearsal`, reads `sentences()` and stops it; it appears in no sequence of this SAD because the SRS of F07 has no rehearsal scenario | None of this SRS |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveEngine | TeleprompterEngine | UseCase Dependency | LiveEngine starts the teleprompter after the Guardian is armed and before the ASR and the phase LIVE (A-SP-54) | Domain to Domain |
| 2 | TeleprompterEngine | TeleprompterPresenter | Flow Subscription | Presenter, LiveEngine, CheckpointWriter and RehearsalViewModel collect the position (StateFlow) | Domain to Presentation |
| 3 | TeleprompterEngine | LiveEngine | Flow Subscription | Presenter, LiveEngine, CheckpointWriter and RehearsalViewModel collect the position (StateFlow) | Domain to Domain |
| 4 | TeleprompterEngine | CheckpointWriter | Flow Subscription | Presenter, LiveEngine, CheckpointWriter and RehearsalViewModel collect the position (StateFlow); the report reads no position (A-SP-49) | Domain to Domain |
| 5 | PanicController | TeleprompterEngine | UseCase Dependency | PanicController tells the teleprompter that the popup opened or closed | Domain to Domain |
| 6 | TeleprompterPresenter | TeleprompterEngine | UseCase Dependency | Presenter forwards a gesture to the engine (queued, returns at once) | Presentation to Domain |
| 7 | MediaKeyHandler | TeleprompterEngine | Flow Subscription | Engine collects the media key events (Flow) | Data to Domain |
| 8 | TeleprompterEngine | SentencePlanner | UseCase Dependency | Engine builds the sentence plan at start | Domain to Domain |
| 9 | TeleprompterEngine | SmartPauseMonitor | UseCase Dependency | Engine restarts the Smart Pause window on a matching token or a manual step | Domain to Domain |
| 10 | SmartPauseMonitor | TeleprompterEngine | Flow Subscription | Engine collects the expiry signal (Flow) | Domain to Domain |
| 11 | TeleprompterEngine | FixedPaceScroller | UseCase Dependency | Engine starts the fixed-pace timer | Domain to Domain |
| 12 | FixedPaceScroller | TeleprompterEngine | Flow Subscription | Engine collects the advance signals (Flow) | Domain to Domain |
| 13 | TeleprompterEngine | AsrErrorWindow | UseCase Dependency | Engine counts each ASR error | Domain to Domain |
| 14 | TeleprompterEngine | MediaKeyHandler | UseCase Dependency | Engine activates the key adapter at start | Domain to Data |
| 15 | MediaKeyHandler | MediaSession | Platform API Dependency | Adapter registers its callback | Data to Platform |
| 16 | MediaSession | MediaKeyHandler | Callback Dependency | The platform calls the adapter callback with the media button intent | Platform to Data |
| 17 | TeleprompterPresenter | LiveViewModel | Flow Subscription | LiveViewModel collects the pane state (StateFlow) | Presentation to Presentation |
| 18 | LiveViewModel | TeleprompterPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | Presentation to Presentation |
| 19 | TeleprompterPane | TeleprompterPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | UI to Presentation |
| 20 | LiveViewModel | LiveScreen | Flow Subscription | Screen collects the composed S10 state (StateFlow) | Presentation to UI |
| 21 | LiveScreen | TeleprompterPane | Presentation Dependency | Screen invokes the pane Composable with its state and handler (UI to UI) | UI to UI |
| 22 | AsrEngine | TeleprompterEngine | Flow Subscription | Engine collects the partial text (SharedFlow) | Data to Domain |
| 23 | TeleprompterEngine | RehearsalViewModel | Flow Subscription | RehearsalViewModel collects the position to show the sentence of the rehearsal (StateFlow, A-SP-30) | Domain to Presentation |
| 24 | LiveStateHolder | TeleprompterEngine | Flow Subscription | Engine collects the session phase from LiveStateReader (StateFlow, A-SP-48) | Core to Domain |
| 25 | TeleprompterEngine | ScriptAligner | UseCase Dependency | Engine aligns each ASR text (Default dispatcher) | Domain to Domain |
| 26 | TeleprompterEngine | ScriptRepository | Repository Dependency | Engine reads the script blocks at start | Domain to Data |
| 27 | LiveEngine | SessionRepository | Repository Dependency | LiveEngine commits the phase | Domain to Data |
| 28 | TeleprompterEngine | CheckpointStore | Repository Dependency | Engine reads the saved sentence at start | Domain to Data |
| 29 | TeleprompterPresenter | AppSettingsStore | Repository Dependency | Presenter reads the display settings | Presentation to Data |
| 30 | TeleprompterEngine | TimeSource | UseCase Dependency | Engine reads the monotonic clock | Domain to Core |
| 31 | TeleprompterPresenter | AppDispatchers | UseCase Dependency | Presenter uses the Main dispatcher | Presentation to Core |
| 32 | TeleprompterEngine | AppDispatchers | UseCase Dependency | Engine runs its input loop on the Default dispatcher | Domain to Core |
| 33 | TeleprompterEngine | LiveEngine | Flow Subscription | LiveEngine collects the sentence list, the single source of the split (StateFlow, A-SP-30) | Domain to Domain |
| 34 | TeleprompterEngine | RehearsalController | Flow Subscription | RehearsalController collects the sentence list instead of splitting the script itself (StateFlow, A-SP-30) | Domain to Domain |
| 35 | RehearsalController | TeleprompterEngine | UseCase Dependency | RehearsalController starts the teleprompter for the voice rehearsal; no phase check and no event written (A-SP-30) | Domain to Domain |
| 36 | RehearsalController | TeleprompterEngine | UseCase Dependency | RehearsalController stops the teleprompter when the rehearsal ends or right after it has read the sentence list (A-SP-30) | Domain to Domain |
| 37 | AsrEngine | TeleprompterEngine | Flow Subscription | Engine collects the ASR state: FAILED at start means the start in the fixed pace (A-SP-46); LISTENING or FAILED after a voice request decides the return (A-SP-55) | Data to Domain |
| 38 | LiveScreen | TeleprompterPane | Presentation Dependency | Screen asks the pane in its key hook whether a volume key is consumed (UI to UI, A-F07-204) | UI to UI |
| 39 | LiveEngine | LiveStateHolder | UseCase Dependency | LiveEngine publishes the committed phase through LiveStateWriter, the only writer (A-SP-48) | Domain to Core |
| 40 | LiveEngine | AsrEngine | UseCase Dependency | LiveEngine stops the ASR after it wrote the phase FALLBACK (A-SP-55) | Domain to Data |
| 41 | LiveEngine | AsrEngine | UseCase Dependency | LiveEngine starts the ASR (at most 2 seconds) when the mode VOICE asks for the return, then commits LIVE (A-SP-55) | Domain to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.live.teleprompter | `suspend TeleprompterEngine.start(sessionId: String): Result<Unit>` | TeleprompterEngine | LiveEngine | Start the teleprompter for the session: load and split the script, restore the position, register the collectors; when `AsrEngine.state()` is FAILED the engine begins in the scroll mode TIMER_FALLBACK (A-SP-46) | DESIGNED A-SP-09 |
| 2 | app.livedirector.live.teleprompter | `TeleprompterEngine.stop(): Unit` | TeleprompterEngine | LiveEngine, RehearsalController | Stop the teleprompter and cancel its collectors and timers | DESIGNED A-SP-09 |
| 3 | app.livedirector.live.teleprompter | `TeleprompterEngine.position(): StateFlow<TeleprompterPosition>` | TeleprompterEngine | TeleprompterPresenter, LiveEngine, CheckpointWriter, RehearsalViewModel | Publish the reading position and the scroll mode; the report does not read it (A-SP-49) | DESIGNED A-SP-09 |
| 4 | app.livedirector.live.teleprompter | `TeleprompterEngine.holdForPopup(open: Boolean): Unit` | TeleprompterEngine | PanicController | Hold the position while a panic popup is displayed and return to it when the popup is closed | DESIGNED A-SP-09 |
| 5 | app.livedirector.live.teleprompter | `TeleprompterEngine.onGesture(gesture: TeleprompterGesture): Unit` | TeleprompterEngine | TeleprompterPresenter | Receive one gesture command (step, hold toggle, mode choice, pace, proposal choice) | DESIGNED A-SP-09 |
| 6 | app.livedirector.live.keys | `MediaKeyHandler.keys(): Flow<MediaKeyEvent>` | MediaKeyHandler | TeleprompterEngine | Stream the media key events of the headset or remote | DESIGNED A-SP-09 |
| 7 | app.livedirector.live.teleprompter | `TeleprompterEngine.sentences(): StateFlow<List<SentenceUnit>>` | TeleprompterEngine | TeleprompterPresenter, RehearsalController, LiveEngine | Publish the sentences of the script once after the start; the single source of the sentence split for the pane, the rehearsal of F10 and LiveEngine (A-SP-30) | DESIGNED A-F07-103 |
| 8 | app.livedirector.live.teleprompter | `TeleprompterEngine.status(): StateFlow<TeleprompterStatus>` | TeleprompterEngine | TeleprompterPresenter | Publish the run state (UNAVAILABLE after a failed start), the pace, the proposal flag, the voice-pending flag and the script-finished flag | DESIGNED A-F07-103 |
| 9 | app.livedirector.live.teleprompter | `TeleprompterEngine.notices(): SharedFlow<TeleprompterNotice>` | TeleprompterEngine | TeleprompterPresenter | Publish a one-shot notice (the ASR could not start) | DESIGNED A-F07-103 |
| 10 | app.livedirector.live.teleprompter | `SentencePlanner.plan(blocks: List<ScriptBlock>): SentencePlan` | SentencePlanner | TeleprompterEngine | Split the script blocks into sentences of at most 200 characters (rules of A-F07-205) and count their words | DESIGNED A-F07-104 |
| 11 | app.livedirector.live.teleprompter | `SmartPauseMonitor.restart(nowNanos: Long): Unit` | SmartPauseMonitor | TeleprompterEngine | Start a new 3-second window from the given time | DESIGNED A-F07-105 |
| 12 | app.livedirector.live.teleprompter | `SmartPauseMonitor.cancel(): Unit` | SmartPauseMonitor | TeleprompterEngine | Stop the window (hold, fixed pace, popup, script finished) | DESIGNED A-F07-105 |
| 13 | app.livedirector.live.teleprompter | `SmartPauseMonitor.expired(): Flow<Unit>` | SmartPauseMonitor | TeleprompterEngine | Emit one signal when the window runs out without a restart | DESIGNED A-F07-105 |
| 14 | app.livedirector.live.teleprompter | `FixedPaceScroller.start(wordCounts: List<Int>, fromIndex: Int, wpm: Int, nowNanos: Long): Unit` | FixedPaceScroller | TeleprompterEngine | Start the fixed pace from a sentence at the given pace | DESIGNED A-F07-106 |
| 15 | app.livedirector.live.teleprompter | `FixedPaceScroller.pause(nowNanos: Long): Unit` | FixedPaceScroller | TeleprompterEngine | Pause the timer and keep the remaining time of the sentence | DESIGNED A-F07-106 |
| 16 | app.livedirector.live.teleprompter | `FixedPaceScroller.resume(nowNanos: Long): Unit` | FixedPaceScroller | TeleprompterEngine | Resume the timer with the remaining time | DESIGNED A-F07-106 |
| 17 | app.livedirector.live.teleprompter | `FixedPaceScroller.setWpm(wpm: Int, nowNanos: Long): Unit` | FixedPaceScroller | TeleprompterEngine | Change the pace (80 to 200, step 10) and rescale the remaining time | DESIGNED A-F07-106 |
| 18 | app.livedirector.live.teleprompter | `FixedPaceScroller.cancel(): Unit` | FixedPaceScroller | TeleprompterEngine | Stop the timer | DESIGNED A-F07-106 |
| 19 | app.livedirector.live.teleprompter | `FixedPaceScroller.advances(): Flow<Int>` | FixedPaceScroller | TeleprompterEngine | Emit the index of the next sentence when the time of the current one is up, and the sentence count after the last sentence (end signal, A-F07-210); the engine drops an advance whose index is not the cursor + 1 | DESIGNED A-F07-106 |
| 20 | app.livedirector.live.teleprompter | `AsrErrorWindow.record(nowNanos: Long): Int` | AsrErrorWindow | TeleprompterEngine | Record one ASR error and return the number of errors in the last 60 seconds | DESIGNED A-F07-107 |
| 21 | app.livedirector.live.teleprompter | `AsrErrorWindow.reset(): Unit` | AsrErrorWindow | TeleprompterEngine | Set the error count to 0 | DESIGNED A-F07-107 |
| 22 | app.livedirector.live.keys | `MediaKeyHandler.activate(): Unit` | MediaKeyHandler | TeleprompterEngine | Create the MediaSession, register its callback with a Handler of the Main looper, set the flags and the playback state and activate it; callable from the Default dispatcher (A-F07-216) | DESIGNED A-F07-108 |
| 23 | app.livedirector.live.keys | `MediaKeyHandler.deactivate(): Unit` | MediaKeyHandler | TeleprompterEngine | Deactivate and release the MediaSession | DESIGNED A-F07-108 |
| 24 | android.media.session | `MediaSession.setCallback(callback: MediaSession.Callback, handler: Handler): Unit` | MediaSession | MediaKeyHandler | Register the callback that receives the media button events, delivered on the Handler of the Main looper | ANDROID |
| 25 | android.media.session | `MediaSession.setActive(active: Boolean): Unit` | MediaSession | MediaKeyHandler | Activate or deactivate the session so that it receives the media buttons | ANDROID |
| 26 | android.media.session | `MediaSession.release(): Unit` | MediaSession | MediaKeyHandler | Release the session | ANDROID |
| 27 | app.livedirector.live.keys | `MediaSession.onMediaButtonEvent(mediaButtonIntent: Intent): Boolean` | MediaKeyHandler | MediaSession | Callback `MediaSession.Callback.onMediaButtonEvent`: receive one media button intent; thread=Main; decode only ACTION_DOWN with repeatCount 0 and return true for DOWN and UP of a handled key (A-F07-203); the nested callback class is written without its prefix in this table | ANDROID |
| 28 | app.livedirector.ui.live.teleprompter | `TeleprompterPresenter.state(): StateFlow<TeleprompterUiState>` | TeleprompterPresenter | LiveViewModel | Expose the teleprompter pane state that LiveViewModel composes into LiveUiState | DESIGNED A-SP-21 |
| 29 | app.livedirector.ui.live.teleprompter | `TeleprompterPresenter.onEvent(event: TeleprompterUiEvent): Unit` | TeleprompterPresenter | LiveViewModel, TeleprompterPane | Receive the pane events: attach and detach forwarded by LiveViewModel, gestures sent by the pane through the handler that LiveViewModel binds | DESIGNED A-SP-21 |
| 30 | app.livedirector.ui.live | `LiveViewModel.uiState(): StateFlow<LiveUiState>` | LiveViewModel | LiveScreen | Expose the composed S10 state (field `teleprompter` is the teleprompter pane state); interface owned by F10 and assumed here | DESIGNED A-SP-21 |
| 31 | app.livedirector.ui.live.teleprompter | `TeleprompterPane.render(state: TeleprompterUiState, onEvent: TeleprompterEventHandler): Unit` | TeleprompterPane | LiveScreen | Draw the teleprompter pane (Composable invoked by LiveScreen); the handler is bound by LiveViewModel to `TeleprompterPresenter.onEvent` | DESIGNED A-F07-101 |
| 32 | app.livedirector.ui.live.teleprompter | `TeleprompterPane.onVolumeKey(state: TeleprompterUiState, key: VolumeKey, onEvent: TeleprompterEventHandler): Boolean` | TeleprompterPane | LiveScreen | Decide in the key hook of LiveScreen whether a volume key is consumed (true on every action of the key only when the volume-key option is ON) and send the step gesture on ACTION_DOWN without repeat (A-F07-203, A-F07-204) | DESIGNED A-F07-102 |
| 33 | app.livedirector.asr | `AsrEngine.partials(): Flow<AsrPartial>` | AsrEngine | TeleprompterEngine | Receive the ASR partial text of the speech | DESIGNED A-SP-01 |
| 34 | app.livedirector.asr | `AsrEngine.finals(): Flow<AsrFinal>` | AsrEngine | TeleprompterEngine | Receive the ASR final text of an utterance | DESIGNED A-SP-01 |
| 35 | app.livedirector.asr | `AsrEngine.errors(): Flow<AsrError>` | AsrEngine | TeleprompterEngine | Receive the ASR errors to count them in the 60-second window | DESIGNED A-SP-01 |
| 36 | app.livedirector.asr | `AsrEngine.stop(): Unit` | AsrEngine | LiveEngine | Stop the ASR after LiveEngine wrote the phase FALLBACK, and cancel a start that comes late; the teleprompter never calls it (A-SP-55) | DESIGNED A-SP-01 |
| 37 | app.livedirector.asr | `suspend AsrEngine.start(config: AsrConfig): Result<Unit>` | AsrEngine | LiveEngine | Start the ASR when the scroll mode VOICE asks for the return to the voice, before LiveEngine commits LIVE; the engine waits at most 2 seconds and publishes the state FAILED when the start fails or runs out; the teleprompter never calls it (A-SP-55) | DESIGNED A-SP-01 |
| 38 | app.livedirector.core.gate | `LiveStateReader.state(): StateFlow<LiveSessionState>` | LiveStateHolder | TeleprompterEngine | Follow the session phase without injecting LiveEngine: hold on PAUSED_INTERRUPTED, resume on LIVE after an interruption, stop on ENDED, ignore every other value and the echo of its own request (A-F07-211) | DESIGNED A-SP-48 |
| 39 | app.livedirector.matcher.align | `ScriptAligner.align(request: AlignRequest): AlignResult` | ScriptAligner | TeleprompterEngine | Align the recent ASR text to the script from the current cursor | DESIGNED A-SP-05 |
| 40 | app.livedirector.matcher.align | `ScriptAligner.step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult` | ScriptAligner | TeleprompterEngine | Move the cursor one sentence back or forward (clamped at the ends) | DESIGNED A-SP-05 |
| 41 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | TeleprompterEngine | Read the script blocks of the session | DESIGNED A-SP-03 |
| 42 | app.livedirector.core.session | `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` | SessionRepository | LiveEngine | Commit the session phase that the scroll mode asks for | DESIGNED A-SP-03 |
| 43 | app.livedirector.live.checkpoint | `suspend CheckpointStore.latest(sessionId: String): Checkpoint?` | CheckpointStore | TeleprompterEngine | Read the latest checkpoint to restore the sentence after a crash; interface owned by F10, signature to be confirmed | DESIGNED A-SP-30 |
| 44 | app.livedirector.core.settings | `AppSettingsStore.display(): StateFlow<DisplaySettings>` | AppSettingsStore | TeleprompterPresenter | Read the display settings once at attach time (A-F07-117) | DESIGNED A-SP-15 |
| 45 | app.livedirector.core.time | `TimeSource.elapsedNanos(): Long` | TimeSource | TeleprompterEngine | Read the monotonic time for the windows and the pause accounting | DESIGNED A-SP-18 |
| 46 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | TeleprompterPresenter | Dispatcher of the presenter work | DESIGNED A-SP-18 |
| 47 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | TeleprompterEngine | Dispatcher of the single consumer coroutine of the engine | DESIGNED A-SP-18 |
| 48 | app.livedirector.live.teleprompter | `suspend TeleprompterEngine.startRehearsal(sessionId: String): Result<Unit>` | TeleprompterEngine | RehearsalController | Start the teleprompter for the voice rehearsal of S14: load and split the script and register the collectors; no session-phase check and no event written | DESIGNED A-SP-30 |
| 49 | app.livedirector.asr | `AsrEngine.state(): StateFlow<AsrState>` | AsrEngine | TeleprompterEngine | Read the ASR state at the start and collect it afterwards: FAILED at the start means that no engine could start, so the engine begins in the scroll mode TIMER_FALLBACK (A-SP-46); LISTENING after a voice request ends the fixed pace, FAILED withdraws the request (A-SP-55) | DESIGNED A-SP-01 |
| 50 | app.livedirector.core.gate | `LiveStateWriter.publish(state: LiveSessionState): Unit` | LiveStateHolder | LiveEngine | Publish the committed phase to the holder, the only writer of the phase (A-SP-48) | DESIGNED A-SP-48 |
| 51 | android.media.session | `MediaSession.setFlags(flags: Int): Unit` | MediaSession | MediaKeyHandler | Set FLAG_HANDLES_MEDIA_BUTTONS (needed on API 28 to 32, deprecated from API 33) so that the session gets the media buttons (A-F07-216, not verified on a device) | ANDROID |
| 52 | android.media.session | `MediaSession.setPlaybackState(state: PlaybackState): Unit` | MediaSession | MediaKeyHandler | Set a PAUSED playback state with no position so that the system routes the media buttons to the session while no sound plays (A-F07-216, not verified on a device) | ANDROID |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| TeleprompterPosition (SP-09, owner F07) | sentenceIndex: Int, syllableOffset: Int, mode: ScrollMode (VOICE, TIMER_FALLBACK, MANUAL, HELD). Mapping used by LiveEngine (A-F07-112): VOICE gives LIVE, MANUAL gives PAUSED_MANUAL, TIMER_FALLBACK gives FALLBACK, HELD never commits a phase (popup hold or PAUSED_INTERRUPTED hold). A change of mode is a request: on TIMER_FALLBACK LiveEngine writes FALLBACK and then stops the ASR; on VOICE while the phase is FALLBACK it starts the ASR and commits LIVE only when the ASR runs (A-SP-55, A-F07-207) | TeleprompterEngine.position |
| TeleprompterGesture (F07) | enum STEP_BACK, STEP_FORWARD, TOGGLE_HOLD, CHOOSE_FIXED_PACE, CHOOSE_VOICE, PACE_UP, PACE_DOWN, ACCEPT_PROPOSAL, DISMISS_PROPOSAL (type named by SP-09, fields defined here, A-F07-114) | TeleprompterEngine.onGesture, TeleprompterUiEvent |
| MediaKeyEvent (F07) | key: MediaKey (PLAY_PAUSE, NEXT, PREVIOUS), receivedAtNanos: Long (type named by SP-09, fields defined here, A-F07-115); emitted only for ACTION_DOWN with repeatCount 0 (A-F07-203) | MediaKeyHandler.keys |
| VolumeKey (F07) | button: VolumeButton (UP, DOWN), action: KeyAction (DOWN, UP), repeatCount: Int; the pane steps only on action DOWN with repeatCount 0 and consumes every action when the option is ON (A-F07-203) | TeleprompterPane.onVolumeKey |
| TeleprompterStatus (F07) | run: TeleprompterRun (FOLLOWING, SMART_PAUSED, HELD, FIXED_PACE, FIXED_PACE_PAUSED, POPUP_HOLD, UNAVAILABLE), paceWpm: Int (80..200, default 120), proposalShown: Boolean, voicePending: Boolean (true from the choice of the voice until `AsrEngine.state()` is LISTENING or FAILED, at most 2,4 seconds), scriptFinished: Boolean | TeleprompterEngine.status |
| TeleprompterNotice (F07) | kind: NoticeKind (ASR_START_FAILED), atNanos: Long | TeleprompterEngine.notices |
| SentencePlan (F07) | sentences: List<SentenceUnit>, wordCounts: List<Int> (words per sentence; a word is a run of characters between spaces) | SentencePlanner.plan |
| TeleprompterUiState (pane state of LiveUiState, owner F07) | sentences: List<String>, currentIndex: Int, scriptFinished: Boolean, mainColorArgb: Int (default #FFFFFF), backgroundArgb: Int (#000000), lineSpacing: Float, fontSizeSp: Int? (null = the user has not chosen a size: the pane draws at 40 sp in portrait and 48 sp in landscape, the constants of `DisplaySettings`, PROP-03/U1), mirror: Boolean, fixedPace: Boolean (true in FIXED_PACE and FIXED_PACE_PAUSED: the pace controls are drawn), paceWpm: Int, paceUpEnabled: Boolean, paceDownEnabled: Boolean, proposalShown: Boolean, voicePending: Boolean (the choice of the voice is disabled), unavailable: Boolean (the teleprompter could not start), notice: NoticeKind?, volumeKeysEnabled: Boolean | TeleprompterPresenter.state, TeleprompterPane.render, TeleprompterPane.onVolumeKey |
| TeleprompterUiEvent | sealed: PaneAttached(sessionId: String), PaneDetached, Gesture(gesture: TeleprompterGesture) | TeleprompterPresenter.onEvent |
| TeleprompterEventHandler | function type (event: TeleprompterUiEvent) -> Unit; LiveViewModel binds it to `TeleprompterPresenter.onEvent` (A-F07-101) | TeleprompterPane.render, TeleprompterPane.onVolumeKey |
| TeleprompterError | sealed: ScriptEmpty, ScriptUnavailable(cause: String) | Result.failure of TeleprompterEngine.start |
| Checkpoint (owner F10) | sessionId: String, phase: SessionPhase, sentenceIndex: Int, elapsedSec: Int, severity1: Int, severity2: Int, severity3: Int, writtenAtMs: Long; only `sentenceIndex` is used here | CheckpointStore.latest |
| Shared types used | AsrPartial, AsrFinal, AsrError, AsrConfig, LiveSessionState, SessionPhase, ScriptBlock, SentenceUnit, AlignCursor, AlignRequest, AlignResult, StepDirection, DisplaySettings, LiveUiState: defined in `shared_ports.md` section 2 | The interfaces of the consumed ports |

UI texts: the SRS gives no label for the controls, the fallback proposal or the notice (SRS Q14, Q-spec-F07-12). The pane uses these resource keys; the texts are written by the UI design, not invented here (A-F07-117):

| Key | Text | Shown when |
| --- | --- | --- |
| teleprompter_choose_fixed_pace | (no SRS text) | Control that switches to the fixed-pace scroll, touch area at least 64 dp x 64 dp |
| teleprompter_choose_voice | (no SRS text) | Control that returns to following the voice (shown in FALLBACK) |
| teleprompter_pace_up, teleprompter_pace_down | (no SRS text) | Controls that raise or lower the pace by 10 words per minute; the raise control is disabled at 200 and the lower control at 80 |
| teleprompter_proposal_accept, teleprompter_proposal_dismiss | (no SRS text) | The two choices of the fallback proposal |
| teleprompter_notice_asr_start_failed | (no SRS text) | Notice that following the voice could not start |
| teleprompter_unavailable | "Teleprompter không khả dụng" (string not in the SRS, A-F07-206) | Message in the pane area when `start` failed; the session stays LIVE |

Colors (SRS 3.1 Condition 5, PROP-01/B0 and B3): background `#000000`; main text `#FFFFFF` (default), `#FFF59D` ("Vàng nhạt") or `#A5D6A7` ("Xanh lá nhạt"); a sentence already read is scrolled out of view (PROP-03/U3). Line spacing factors "Gọn" 1,0, "Vừa" 1,3, "Rộng" 1,6. Fixed pace 80 to 200 words per minute, step 10, default 120. Hold gesture: at least 500 ms. Budgets: scroll after a completed sentence at most 500 ms (p95); manual action (tap, hold, media key, popup close) at most 200 ms; display of the proposal, of the mode change and of the notice at most 500 ms.

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-ASR-TEXT | 33, 34 | Partial and final text are collected by TeleprompterEngine on the Default dispatcher and passed to ScriptAligner |
| IF-ASR-CONTROL | 20, 21, 35, 36, 37, 49 | The teleprompter counts the errors of the last 60 seconds for the proposal and reads the ASR state; LiveEngine stops the ASR after FALLBACK is written and starts it within 2 seconds on the return (A-SP-55) |
| IF-ALIGN-REQUEST | 39, 40 | Alignment request from the ASR text and the one-sentence step request of tap, hold-free keys and volume keys |
| IF-ALIGN-RESULT | 11, 13, 39, 40 | The cursor, the consecutive matched syllables (token when 3 or more) and the completed sentence decide the scroll and the Smart Pause |
| IF-UI-GESTURE | 5, 14, 15, 16, 17, 18, 19, 29, 32 | Taps, holds and control taps become TeleprompterGesture commands; the fixed-pace timer executes the pace commands |
| IF-UI-TELEPROMPTER | 3, 7, 8, 9, 10, 28, 30, 31 | Current sentence, read color, proposal, notice and controls reach S10 through the pane state |
| IF-TELEPROMPTER-SESSION-STATE | 1, 2, 3, 38, 42, 43, 48, 50 | The scroll mode asks LiveEngine for PAUSED_MANUAL, FALLBACK and LIVE; the engine holds on PAUSED_INTERRUPTED and restores the saved sentence; the rehearsal starts the engine with `startRehearsal`, without a phase check and without an event |
| IF-MEDIA-KEYS | 6, 22, 23, 24, 25, 26, 27, 32, 51, 52 | Media keys come through MediaSession and MediaKeyHandler; volume keys through the foreground screen and the pane |
| IF-PANIC-POPUP | 4 | PanicController reports the popup open and close; the engine holds and restores the position |
| IF-APP-SETTINGS | 44 | Main text color, line spacing and the volume-key option are read once at attach time |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 6 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_LiveTeleprompter_INIT_SQ_001<br>
**Description:** S10 opens for a LIVE session. The teleprompter pane attaches and the engine starts: it loads and splits the script, restores the sentence, registers its collectors and the media session. At the end both release them. Trigger: System

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SentencePlanner | SmartPauseMonitor | FixedPaceScroller | MediaKeyHandler | AsrEngine | ScriptRepository | CheckpointStore | AppSettingsStore | LiveStateHolder | TimeSource | AppDispatchers | MediaSession |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 not displayed | — | Not created | Not created | Session in PRECHECK, teleprompter not started | Stopped, no collector | — | — | — | No media session | State IDLE (FAILED after the fixed pace was accepted on S09) | — | — | — | Phase PRECHECK | — | — | — |
| 1. Open S10 and attach the pane | 1. Show S10 and collect the LiveUiState<br>2. Collect the composed S10 state<br>*Interface: LiveViewModel.uiState* | — | 1. Provide the S10 state with the pane states<br>2. Create the presenter and bind the handler<br>3. Collect the pane state<br>4. Forward the attach event<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: TeleprompterPresenter.onEvent* | 1. Provide the pane state flow<br>2. Receive PaneAttached<br>3. Request the Main dispatcher<br>4. Read the display settings<br>5. Collect the sentences<br>6. Collect the position<br>7. Collect the status<br>8. Collect the notices<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Outgoing Interface: AppDispatchers.main*<br>*Outgoing Interface: AppSettingsStore.display*<br>*Outgoing Interface: TeleprompterEngine.sentences*<br>*Outgoing Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.notices* | — | 1. Provide the sentence flow<br>2. Provide the position flow<br>3. Provide the status flow<br>4. Provide the notice flow<br>*Interface: TeleprompterEngine.sentences*<br>*Interface: TeleprompterEngine.position*<br>*Interface: TeleprompterEngine.status*<br>*Interface: TeleprompterEngine.notices* | — | — | — | — | — | — | — | Return the DisplaySettings<br>*Interface: AppSettingsStore.display* | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| 2. Start the teleprompter | — | — | — | — | 1. Start the engines in the order of A-SP-54: Guardian armed, then the teleprompter<br>2. Request the start for the session<br>*Interface: TeleprompterEngine.start* | 1. Start loading<br>2. Request the Default dispatcher<br>*Incoming Interface: TeleprompterEngine.start*<br>*Outgoing Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* | — |
| 3. Load the script and restore the sentence | — | — | — | — | — | 1. Read the script blocks of the session<br>2. Emit the status UNAVAILABLE and return the failure when the script is empty or cannot be read<br>3. Split the blocks into sentences<br>4. Read the latest checkpoint<br>5. Read the ASR state<br>6. Start Following at the reading position, or the fixed pace when the ASR state is FAILED<br>7. Read the monotonic time and start the pace timer in the fixed pace<br>*Incoming Interface: AsrEngine.state*<br>*Outgoing Interface: ScriptRepository.blocks*<br>*Outgoing Interface: SentencePlanner.plan*<br>*Outgoing Interface: CheckpointStore.latest*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.start* | Return the SentencePlan<br>*Interface: SentencePlanner.plan* | — | Start the timer when the run begins in the fixed pace<br>*Interface: FixedPaceScroller.start* | — | Return the state<br>*Interface: AsrEngine.state* | Return the blocks<br>*Interface: ScriptRepository.blocks* | Return the checkpoint or null<br>*Interface: CheckpointStore.latest* | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — | — |
| 4. Register the collectors and the media session | — | — | — | — | — | 1. Collect the partial text<br>2. Collect the final text<br>3. Collect the ASR errors<br>4. Collect the session phase from LiveStateReader<br>5. Collect the media key events<br>6. Collect the expiry signal<br>7. Collect the advance signals<br>8. Activate the media key adapter<br>9. Read the monotonic time and start the first window when the run is Following<br>*Interface: AsrEngine.partials*<br>*Interface: AsrEngine.finals*<br>*Interface: AsrEngine.errors*<br>*Interface: LiveStateReader.state*<br>*Interface: MediaKeyHandler.keys*<br>*Interface: SmartPauseMonitor.expired*<br>*Interface: FixedPaceScroller.advances*<br>*Interface: MediaKeyHandler.activate*<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: SmartPauseMonitor.restart* | — | 1. Provide the expiry flow<br>2. Start a 3-second window<br>*Interface: SmartPauseMonitor.expired*<br>*Interface: SmartPauseMonitor.restart* | Provide the advance flow<br>*Interface: FixedPaceScroller.advances* | 1. Provide the key flow<br>2. Create the media session, from any dispatcher<br>3. Register the callback with a Handler of the Main looper<br>4. Set the flags and the paused playback state<br>5. Activate the session<br>*Incoming Interface: MediaKeyHandler.keys*<br>*Incoming Interface: MediaKeyHandler.activate*<br>*Outgoing Interface: MediaSession.setCallback*<br>*Outgoing Interface: MediaSession.setFlags*<br>*Outgoing Interface: MediaSession.setPlaybackState*<br>*Outgoing Interface: MediaSession.setActive* | 1. Provide the partial flow<br>2. Provide the final flow<br>3. Provide the error flow<br>*Interface: AsrEngine.partials*<br>*Interface: AsrEngine.finals*<br>*Interface: AsrEngine.errors* | — | — | — | Provide the session phase<br>*Interface: LiveStateReader.state* | Return the time<br>*Interface: TimeSource.elapsedNanos* | — | 1. Keep the callback and its Handler<br>2. Keep the flags and the playback state<br>3. Receive the media buttons<br>*Interface: MediaSession.setCallback*<br>*Interface: MediaSession.setFlags*<br>*Interface: MediaSession.setPlaybackState*<br>*Interface: MediaSession.setActive* |
| 5. Publish the first state and draw it | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Draw the script with sentence 1 in the reading zone on the black background<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the sentences<br>2. Receive the position<br>3. Receive the status<br>4. Reduce the first pane state<br>5. Publish the new TeleprompterUiState with sentence 1 as the current sentence<br>*Incoming Interface: TeleprompterEngine.sentences*<br>*Incoming Interface: TeleprompterEngine.position*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterPresenter.state* | — | 1. Emit the sentences of the script<br>2. Emit the first position<br>3. Emit the first status<br>*Interface: TeleprompterEngine.sentences*<br>*Interface: TeleprompterEngine.position*<br>*Interface: TeleprompterEngine.status* | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. The session ends and the teleprompter is stopped | — | — | — | — | 1. Take the sentences and the last position for the block progress, publish ENDED and stop the ASR<br>2. Request the stop of the teleprompter<br>*Interface: TeleprompterEngine.stop* | 1. Stop following<br>2. Cancel the ASR collectors, the ASR state collector and the voice-request timer<br>3. Stop the 3-second window<br>4. Stop the pace timer<br>5. Release the media key adapter<br>6. Cancel the phase collector<br>*Incoming Interface: TeleprompterEngine.stop*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: FixedPaceScroller.cancel*<br>*Outgoing Interface: MediaKeyHandler.deactivate* | — | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | Cancel the timer<br>*Interface: FixedPaceScroller.cancel* | 1. Deactivate and release the media session<br>2. Deactivate the session<br>3. Release the session<br>*Incoming Interface: MediaKeyHandler.deactivate*<br>*Outgoing Interface: MediaSession.setActive*<br>*Outgoing Interface: MediaSession.release* | Stop emitting text to the teleprompter<br>*Interface: Not needed* | — | — | — | — | — | — | 1. Stop receiving the media buttons<br>2. Free the session<br>*Interface: MediaSession.setActive*<br>*Interface: MediaSession.release* |
| 7. Leave S10 | 1. Leave S10 and cancel the LiveUiState collector<br>2. Cancel the collector<br>*Interface: Not needed* | — | 1. Cancel the pane collectors<br>2. Forward the detach event<br>*Interface: TeleprompterPresenter.onEvent* | 1. Receive PaneDetached<br>2. Cancel the engine collectors<br>*Interface: TeleprompterPresenter.onEvent* | — | Stop publishing to the pane<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S10 shown with sentence 1 in the reading zone, left at the end | — | — | Attached, after exit detached | — | Following at sentence 1 (FixedPace when the ASR state is FAILED), after exit Stopped; Stopped with the status UNAVAILABLE when the script is empty or unreadable | — | — | — | Media session active, after exit released | — | — | — | — | — | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveTeleprompter_INIT_SQ_001

#### Sequence: LD_LiveTeleprompter_INIT_SQ_001 — Attach the pane, start the teleprompter and release both at the end   (Scenario: INIT)
Participants: P1=User · P2=System · P3=LiveScreen · P4=TeleprompterPane · P5=LiveViewModel · P6=TeleprompterPresenter · P7=LiveEngine · P8=TeleprompterEngine · P9=SentencePlanner · P10=SmartPauseMonitor · P11=FixedPaceScroller · P12=MediaKeyHandler · P13=AsrEngine · P14=ScriptRepository · P15=CheckpointStore · P16=AppSettingsStore · P17=LiveStateHolder · P18=TimeSource · P19=AppDispatchers · P20=MediaSession
Input States: LiveScreen = S10 not displayed; LiveViewModel = Not created; TeleprompterPresenter = Not created; LiveEngine = Session in PRECHECK, teleprompter not started; TeleprompterEngine = Stopped, no collector; MediaKeyHandler = No media session; AsrEngine = State IDLE (FAILED after the fixed pace was accepted on S09); LiveStateHolder = Phase PRECHECK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveScreen | open screen S10 for the session | — | async |  | Trigger: System, thread=Main |
| 1.1 | LiveScreen | LiveViewModel | LiveViewModel.uiState() | — → StateFlow<LiveUiState> | sync |  | collector registered (architectural subscription), thread=Main |
| 1.1.1 | LiveViewModel | LiveViewModel | create the teleprompter pane presenter for the session and bind the pane event handler to it (internal) | — | self |  | the presenter lives as long as the ViewModel, the handler calls TeleprompterPresenter.onEvent (A-F07-101) |
| 1.1.2 | LiveViewModel | TeleprompterPresenter | TeleprompterPresenter.state() | — → StateFlow<TeleprompterUiState> | sync |  | collector registered (architectural subscription) |
| 1.1.3 | LiveViewModel | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent PaneAttached(sessionId) |
| 1.1.3.1 | TeleprompterPresenter | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the pane work |
| 1.1.3.2 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | current value read once: main color, line spacing, text size, mirror, volume-key option; AppSettings rejects writes while LIVE (A-F07-117) |
| 1.1.3.3 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.sentences() | — → StateFlow<List<SentenceUnit>> | sync |  | collector registered (architectural subscription) |
| 1.1.3.4 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | collector registered (architectural subscription) |
| 1.1.3.5 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.status() | — → StateFlow<TeleprompterStatus> | sync |  | collector registered (architectural subscription) |
| 1.1.3.6 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.notices() | — → SharedFlow<TeleprompterNotice> | sync |  | collector registered (architectural subscription) |
| 2 | System | LiveEngine | the session starts: LiveEngine starts the engines in the order of A-SP-54 (Guardian armed, then this teleprompter, then the clock, the ASR and the phase LIVE) | — | async |  | Trigger: System, transition owned by F10 |
| 2.1 | LiveEngine | TeleprompterEngine | TeleprompterEngine.start(sessionId) | String → Result<Unit> | sync |  | suspend call, returns Result<Unit>; the phase is still PRECHECK and the ASR is not started (A-SP-54) |
| 2.1.1 | TeleprompterEngine | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the input loop of the engine runs on this dispatcher (A-F07-122) |
| 2.1.2 | TeleprompterEngine | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside the repository |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the blocks: none, or the read failed (internal) | — | self | alt [the script is empty or cannot be read] | A-F07-118, A-F07-206: the teleprompter is unavailable and the session goes on without it |
| 2.1.3.1 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run UNAVAILABLE emitted once; `start` returns Result.failure(TeleprompterError) and LiveEngine writes TechLogStore and goes on without the teleprompter (A-SP-54); Output: TeleprompterEngine = Stopped, no collector, status UNAVAILABLE |
| 2.1.3.2 | — | — | — | — | — | end | the rows that follow run only when the script is available |
| 2.1.4 | TeleprompterEngine | SentencePlanner | SentencePlanner.plan(blocks) | List<ScriptBlock> → SentencePlan | sync |  | pure function, each sentence at most 200 characters, the words are counted for the fixed pace (A-F07-104) |
| 2.1.5 | TeleprompterEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | main-safe suspend call, null for a new session and the saved sentence after a crash (A-F07-121) |
| 2.1.6 | TeleprompterEngine | AsrEngine | AsrEngine.state() | — → StateFlow<AsrState> | sync |  | collector registered (architectural subscription) and current value read once: IDLE here because the ASR starts after the teleprompter (A-SP-54), FAILED after the user accepted the fixed pace on S09 (A-SP-46); this engine never starts or stops the ASR (A-SP-55) |
| 2.1.7 | TeleprompterEngine | TeleprompterEngine | place the cursor at sentence 1 or at the saved sentence and keep the sentences (internal) | — | self |  | A-F07-121 |
| 2.1.8 | TeleprompterEngine | TeleprompterEngine | choose the first run from the ASR state (internal) | — | self | alt [the ASR state is not FAILED] | A-F07-129, A-F07-209 |
| 2.1.8.1 | TeleprompterEngine | TeleprompterEngine | set the run Following and the scroll mode VOICE (internal) | — | self |  | Output: TeleprompterEngine = Following, scroll mode VOICE |
| 2.1.8.2 | — | — | — | — | — | else [the ASR state is FAILED] | no ASR engine could start and the user accepted the fixed pace on S09 (A-SP-46) |
| 2.1.8.3 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic start of the first sentence time |
| 2.1.8.4 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.start(wordCounts, fromIndex, wpm, nowNanos) | List<Int>, Int, Int, Long → Unit | sync |  | from the start sentence at the default pace of 120 words per minute (A-F07-106) |
| 2.1.8.5 | TeleprompterEngine | TeleprompterEngine | set the run FixedPace, the scroll mode TIMER_FALLBACK and the pace 120, open no Smart Pause window and show no proposal (internal) | — | self |  | Output: TeleprompterEngine = FixedPace, scroll mode TIMER_FALLBACK; the first LIVE phase that LiveEngine publishes later is not a return to the voice (A-F07-208); LiveEngine writes the phase FALLBACK from the mode |
| 2.1.8.6 | — | — | — | — | — | end |  |
| 2.1.9 | TeleprompterEngine | AsrEngine | AsrEngine.partials() | — → Flow<AsrPartial> | sync |  | collector registered (architectural subscription), runs on the Default dispatcher |
| 2.1.10 | TeleprompterEngine | AsrEngine | AsrEngine.finals() | — → Flow<AsrFinal> | sync |  | collector registered (architectural subscription), runs on the Default dispatcher |
| 2.1.11 | TeleprompterEngine | AsrEngine | AsrEngine.errors() | — → Flow<AsrError> | sync |  | collector registered (architectural subscription), counted by AsrErrorWindow |
| 2.1.12 | TeleprompterEngine | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered (architectural subscription), runs on the Default dispatcher; the engine reads the phase from the holder and injects no LiveEngine (A-SP-48); the current value PRECHECK changes nothing |
| 2.1.13 | TeleprompterEngine | MediaKeyHandler | MediaKeyHandler.keys() | — → Flow<MediaKeyEvent> | sync |  | collector registered (architectural subscription) |
| 2.1.14 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.expired() | — → Flow<Unit> | sync |  | collector registered (architectural subscription) |
| 2.1.15 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.advances() | — → Flow<Int> | sync |  | collector registered (architectural subscription) |
| 2.1.16 | TeleprompterEngine | MediaKeyHandler | MediaKeyHandler.activate() | — → Unit | sync |  | creates the session and registers the callback; callable from the Default dispatcher, the adapter itself passes the Main looper (A-F07-115, A-F07-216) |
| 2.1.16.1 | MediaKeyHandler | MediaSession | MediaSession.setCallback(callback, handler) | MediaSession.Callback, Handler → Unit | sync |  | the callback is delivered on the Handler of the Main looper, so the call does not need the Main thread (A-F07-216) |
| 2.1.16.2 | MediaKeyHandler | MediaSession | MediaSession.setFlags(flags) | Int → Unit | sync |  | FLAG_HANDLES_MEDIA_BUTTONS, needed on API 28 to 32, not verified on a device (A-F07-216, Q-beh-F07-09) |
| 2.1.16.3 | MediaKeyHandler | MediaSession | MediaSession.setPlaybackState(state) | PlaybackState → Unit | sync |  | state PAUSED without a position so that the system routes the media buttons while no sound plays, not verified on a device (A-F07-216) |
| 2.1.16.4 | MediaKeyHandler | MediaSession | MediaSession.setActive(active) | Boolean → Unit | sync |  | active = true, the session receives the media buttons while it is the most recently active (SRS 5.2.1, Q-beh-F07-09); Output: MediaKeyHandler = media session active |
| 2.1.17 | TeleprompterEngine | TeleprompterEngine | open the first 3-second window only when the run is Following (internal) | — | self | alt [the run is Following] | in the fixed pace no Smart Pause window runs (A-F07-209) |
| 2.1.17.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | the 3-second window counts from the start when no token has arrived (SRS Q6) |
| 2.1.17.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | first 3-second window |
| 2.1.17.3 | — | — | — | — | — | end |  |
| 2.1.18 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.sentences() | — → List<SentenceUnit> | async |  | thread=Main (collector registered above), once after the start |
| 2.1.19 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, sentence 1 after 0 syllables, mode VOICE |
| 2.1.20 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, pace 120 |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce sentences, position, status and the display settings into the first TeleprompterUiState with the chosen colors and spacing (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, first frame; Output: LiveScreen = S10 shown with sentence 1 in the reading zone |
| 4 | System | LiveEngine | the session ends: LiveEngine takes the sentences and the last position for the block progress, stops the ASR, publishes ENDED and then stops the engines (A-SP-54) | — | async |  | Trigger: System, exit sequence |
| 4.1 | LiveEngine | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | Output: TeleprompterEngine = Stopped |
| 4.1.1 | TeleprompterEngine | AsrEngine | cancel the partials, finals, errors and ASR state collectors and the voice-request timer | — | destroy |  | collectors and the timer cancelled before `stop` returns, so no late result changes the stopped engine (A-F07-211) |
| 4.1.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | the window and its collector end |
| 4.1.3 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.cancel() | — → Unit | sync |  | the pace timer and its collector end |
| 4.1.4 | TeleprompterEngine | MediaKeyHandler | MediaKeyHandler.deactivate() | — → Unit | sync |  | the key collector is cancelled first |
| 4.1.4.1 | MediaKeyHandler | MediaSession | MediaSession.setActive(active) | Boolean → Unit | sync |  | active = false |
| 4.1.4.2 | MediaKeyHandler | MediaSession | MediaSession.release() | — → Unit | sync |  | the session object is released; Output: MediaKeyHandler = media session released |
| 4.1.5 | TeleprompterEngine | LiveStateHolder | cancel the state collector | — | destroy |  | collector cancelled |
| 5 | User | LiveScreen | leave S10 | — | async |  | Trigger: Touch, exit sequence, thread=Main; Output: LiveScreen = S10 left |
| 5.1 | LiveScreen | LiveViewModel | cancel the LiveUiState collector (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 5.1.1 | LiveViewModel | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent PaneDetached |
| 5.1.1.1 | TeleprompterPresenter | TeleprompterEngine | cancel the sentences, position, status and notices collectors | — | destroy |  | collectors cancelled, Output: TeleprompterPresenter = Detached |

---

### 3.1.2 Teleprompter – Follow the Speaker's Voice

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Teleprompter_UC_001<br>
**Description:** The SW shall scroll the script on the Live Mode screen so that the sentence the speaker is reading stays in the reading zone (top 1/3 of the screen), by following the reading position reported by the speech alignment, fully on the device.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Scroll the Next Sentence Into the Reading Zone When a Sentence Is Completed

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_001<br>
**Description:** The seller finishes sentence 2 by saying "sản phẩm mới". ScriptAligner reports sentence 2 completed, sentence 3 scrolls into the reading zone, sentence 2 scrolls out of view and the session stays LIVE. Trigger: Voice

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Pane state shows sentence 2 as current and sentence 1 as read | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | — | — |
| 1. Speak and align the text | — | — | — | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 3 after 0 syllables, completed sentence 2, 3 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới", the last 3 unread syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the scroll | — | — | — | Receive the position<br>*Interface: TeleprompterEngine.position* | 1. Find a token and the completed sentence 2<br>2. Restart the Smart Pause window<br>3. Move the current sentence to sentence 3<br>4. Emit the position of sentence 3<br>*Interface: SmartPauseMonitor.restart*<br>*Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | — |
| 3. Scroll on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentences 1 and 2 as read and sentence 3 as current<br>2. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — |
| → Output State | — | Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view | — | — | Following, cursor sentence 3 after 0 syllables, 1 sentence scrolled | Window restarted at the token | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_001

#### Sequence: LD_Teleprompter_UC_001_SQ_001 — Scroll the next sentence into the reading zone when a sentence is completed   (Scenario: LD_Teleprompter_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=AsrEngine · P10=TimeSource
Input States: TeleprompterPresenter = Pane state shows sentence 2 as current and sentence 1 as read; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "sản phẩm mới" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: 3 consecutive syllables make a token and sentence 2 is completed, so sentence 3 becomes the current sentence (internal) | — | self | alt [a sentence is completed and a next sentence exists] | A-F07-105, A-F07-109 and SRS Q8: the cursor only moves forward (BR-006) |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window; Output: SmartPauseMonitor = Window restarted at the token |
| 2.1.3.2 | TeleprompterEngine | TeleprompterEngine | set the cursor to sentence 3 after 0 syllables, keep the run Following and publish the position (internal) | — | self |  | Output: sentence 3 is current, 1 sentence scrolled, session stays LIVE |
| 2.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 2.1.3.4 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, the 500 ms budget ends at the last frame of the scroll (p95); Output: TeleprompterPane = Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Follow a 20-Sentence Script Read in Order in a Quiet Room

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_002<br>
**Description:** In a quiet room the seller reads the 20 sentences in order. Each completed sentence scrolls the next one into the reading zone and the last sentence stays. At least 18 of 20 scroll on time and none is more than 1 sentence off. Trigger: Voice

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Following, cursor sentence 1 after 0 syllables, script of 20 sentences | — | Script of 20 sentences, ambient noise below 45 dBA | — | — |
| 1. Read sentences 1 to 19 in order | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence n+1 into the reading zone<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Mark sentence n as read and sentence n+1 as current<br>3. Publish the new TeleprompterUiState with sentence n+1 as the current sentence<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Move to sentence n+1 after the completed sentence n<br>5. Restart the Smart Pause window<br>6. Emit the position of sentence n+1<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return the AlignResult: cursor sentence n+1 after 0 syllables, completed sentence n, 3 or more consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text of the last syllables of sentence n<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Finish the last sentence | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Keep sentence 20 in the reading zone in #FFFFFF<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Receive the status<br>3. Mark sentence 20 as read<br>4. Publish the new TeleprompterUiState with the script finished, sentence 20 still in the reading zone<br>*Incoming Interface: TeleprompterEngine.position*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Find the script finished at the last sentence<br>5. Stop the 3-second window<br>6. Keep the last sentence in the reading zone<br>7. Emit the position at the end of the script<br>8. Emit the status with scriptFinished<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.status* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | Return the AlignResult: cursor at the end of sentence 20, completed sentence 20, script finished<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text of the last syllables of sentence 20<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | After sentence n is completed, sentence n+1 in the reading zone | — | — | Following, cursor at the end of sentence 20, 19 sentences scrolled | — | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_002

#### Sequence: LD_Teleprompter_UC_001_SQ_002 — Follow a 20-sentence script read in order in a quiet room   (Scenario: LD_Teleprompter_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=AsrEngine · P10=TimeSource
Input States: TeleprompterEngine = Following, cursor sentence 1 after 0 syllables, script of 20 sentences; ScriptAligner = Script of 20 sentences, ambient noise below 45 dBA
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | read sentence n of the script aloud, one sentence after another | — | async | loop [for each sentence n from 1 to 19] | Trigger: Voice, ambient noise below 45 dBA |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: a token and sentence n completed, so sentence n+1 becomes the current sentence (internal) | — | self | alt [a sentence is completed and a next sentence exists] | the same rule as LD_Teleprompter_UC_001_SC_MAIN_001, offset 0 sentences |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window |
| 2.1.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE |
| 2.1.3.2.1 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: sentence n+1 current, sentences 1 to n read (internal) | — | self |  | thread=Main |
| 2.1.3.2.1.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 2.1.3.2.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 2.1.3.2.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 2.1.3.2.1.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 500 ms (p95) per advance, at least 200 advances per reference device |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 2.2 | — | — | — | — | — | end |  |
| 3 | User | AsrEngine | read sentence 20 aloud | — | async |  | Trigger: Voice |
| 3.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: the last sentence is completed and the status is script finished (internal) | — | self | alt [the result reports script finished] | A-F07-119, SRS Q1: no sentence follows, the session stays LIVE until the user ends it |
| 3.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | nothing is left to follow, the 3-second window stops |
| 3.1.3.2 | TeleprompterEngine | TeleprompterEngine | keep the cursor at the end of sentence 20, mark the script finished and scroll nothing (internal) | — | self |  | Output: 0 sentences scrolled, session stays LIVE, 0 state changes; TeleprompterEngine = Following, cursor at the end of sentence 20, 19 sentences scrolled |
| 3.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), end of the script |
| 3.1.3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, scriptFinished = true |
| 3.1.3.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position and the status: sentence 20 current and read, script finished (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, no sentence follows; Output: TeleprompterPane = After sentence n is completed, sentence n+1 in the reading zone |

##### 3.1.2.2.2 Show the Chosen Main Text Color and Line Spacing While Following the Voice

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_003<br>
**Description:** The user chose the main text color "Vàng nhạt" and the line spacing "Rộng" before the session. When sentence 2 is completed, sentence 3 scrolls in with #FFF59D, sentence 2 scrolls out of view and the spacing is 1,6. Trigger: Voice

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Display settings read at attach: main color #FFF59D, line spacing 1,6 | Following, cursor sentence 2 after 5 syllables | — | — | — | — |
| 1. Speak and align the text | — | — | — | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 3 after 0 syllables, completed sentence 2, 3 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới", the last 3 unread syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the scroll | — | — | — | Receive the position<br>*Interface: TeleprompterEngine.position* | 1. Find a token and the completed sentence 2<br>2. Restart the Smart Pause window<br>3. Emit the position of sentence 3<br>*Interface: SmartPauseMonitor.restart*<br>*Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | — |
| 3. Scroll on S10 with the chosen style | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFF59D with line spacing 1,6<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Apply the chosen color and spacing to the new state<br>2. Publish the new TeleprompterUiState with sentence 3 in #FFF59D<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — |
| → Output State | — | Sentence 3 in #FFF59D, sentences 1 and 2 scrolled out of view, spacing 1,6 | — | — | Following, cursor sentence 3 after 0 syllables | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_003

#### Sequence: LD_Teleprompter_UC_001_SQ_003 — Show the chosen main text color and line spacing while following the voice   (Scenario: LD_Teleprompter_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=AsrEngine · P10=TimeSource
Input States: TeleprompterPresenter = Display settings read at attach: main color #FFF59D, line spacing 1,6; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached with the display settings main color #FFF59D and line spacing 1,6 |
| 2 | User | AsrEngine | say "sản phẩm mới" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: a token and sentence 2 completed, so sentence 3 becomes the current sentence (internal) | — | self | alt [a sentence is completed and a next sentence exists] | the scroll rule does not depend on the chosen color or spacing |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window |
| 2.1.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the position with the style read at attach: main color #FFF59D, line spacing 1,6, sentences 1 and 2 read and scrolled out of view (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 500 ms (p95) with the 1,6 spacing, the taller text block is measured on the reference devices; Output: TeleprompterPane = Sentence 3 in #FFF59D, sentences 1 and 2 scrolled out of view, spacing 1,6 |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Keep the Current Sentence While It Is Only Partly Read

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_004<br>
**Description:** The seller has read 7 of the 8 syllables of sentence 2. The result reports the cursor inside sentence 2 with no completed sentence, so the teleprompter does not scroll. Trigger: Voice

| Step | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Pane state shows sentence 2 as current | Following, cursor sentence 2 after 3 syllables | — | — | — | — |
| 1. Speak and align the text | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 2 after 7 syllables, no completed sentence, 4 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "giới thiệu sản phẩm", 4 syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Keep the sentence | 1. Receive the position<br>2. Find the same current sentence and emit nothing<br>*Interface: TeleprompterEngine.position* | 1. Find the cursor inside sentence 2 without completion<br>2. Restart the Smart Pause window<br>3. Move the cursor inside sentence 2<br>4. Emit the position of sentence 2 after 7 syllables<br>*Interface: SmartPauseMonitor.restart*<br>*Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | — |
| → Output State | TeleprompterUiState unchanged, no emission | Following, cursor sentence 2 after 7 syllables, 0 sentences scrolled | — | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_004

#### Sequence: LD_Teleprompter_UC_001_SQ_004 — Keep the current sentence while it is only partly read   (Scenario: LD_Teleprompter_UC_001_SC_EDGE_001)
Participants: P1=User · P2=TeleprompterPresenter · P3=TeleprompterEngine · P4=SmartPauseMonitor · P5=ScriptAligner · P6=AsrEngine · P7=TimeSource
Input States: TeleprompterPresenter = Pane state shows sentence 2 as current; TeleprompterEngine = Following, cursor sentence 2 after 3 syllables
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "giới thiệu sản phẩm" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: a token inside sentence 2 and no completed sentence, so the current sentence stays (internal) | — | self | alt [no sentence is completed and the cursor stays in the current sentence] | boundary of the scroll is the completed sentence, not the entry into it (SRS Q8) |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window |
| 2.1.3.2 | TeleprompterEngine | TeleprompterEngine | set the cursor to sentence 2 after 7 syllables and publish the position (internal) | — | self |  | Output: 0 sentences scrolled, sentence 3 not in the reading zone |
| 2.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE |
| 2.1.3.4 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the position: the current sentence is unchanged, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: 0 sentences scrolled, sentence 2 stays in #FFFFFF in the reading zone; TeleprompterPresenter = TeleprompterUiState unchanged, no emission |

##### 3.1.2.3.2 Keep the Last Sentence in the Reading Zone When the Script Is Finished

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_005<br>
**Description:** The seller completes sentence 3, the last one, and ScriptAligner reports script finished. Sentence 3 stays in the reading zone in #FFFFFF, nothing scrolls and the session stays LIVE. Trigger: Voice

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Following, cursor sentence 3 after 5 syllables | — | Script of 3 sentences, sentence 3 is the last | — | — |
| 1. Speak and align the text | — | — | — | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor at the end of sentence 3, completed sentence 3, script finished<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "điểm nổi bật", the last 3 unread syllables of sentence 3<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Keep the last sentence | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Keep sentence 3 in the reading zone in #FFFFFF<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Receive the status<br>3. Mark sentence 3 as read<br>4. Publish the new TeleprompterUiState with the script finished, sentence 3 still in the reading zone<br>*Incoming Interface: TeleprompterEngine.position*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Find the script finished at the last sentence<br>2. Stop the 3-second window<br>3. Keep the last sentence in the reading zone<br>4. Emit the position at the end of the script<br>5. Emit the status with scriptFinished<br>*Interface: SmartPauseMonitor.cancel*<br>*Interface: TeleprompterEngine.position*<br>*Interface: TeleprompterEngine.status* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | — | — | — |
| → Output State | — | Sentence 3 stays in the reading zone in #FFFFFF, no sentence below | — | — | Following, cursor at the end of the script, script finished | — | — | — | — |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_005

#### Sequence: LD_Teleprompter_UC_001_SQ_005 — Keep the last sentence in the reading zone when the script is finished   (Scenario: LD_Teleprompter_UC_001_SC_EDGE_002)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=AsrEngine · P10=TimeSource
Input States: TeleprompterEngine = Following, cursor sentence 3 after 5 syllables; ScriptAligner = Script of 3 sentences, sentence 3 is the last
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "điểm nổi bật" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: the last sentence is completed and the status is script finished (internal) | — | self | alt [the result reports script finished] | A-F07-119, SRS Q1: no sentence follows, the session stays LIVE until the user ends it |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | nothing is left to follow, the 3-second window stops |
| 2.1.3.2 | TeleprompterEngine | TeleprompterEngine | keep the cursor at the end of sentence 3, mark the script finished and scroll nothing (internal) | — | self |  | Output: 0 sentences scrolled, session stays LIVE, 0 state changes; TeleprompterEngine = Following, cursor at the end of the script, script finished |
| 2.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), end of the script |
| 2.1.3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, scriptFinished = true |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the position and the status: sentence 3 current and read, script finished (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, no sentence follows, nothing scrolls; Output: TeleprompterPane = Sentence 3 stays in the reading zone in #FFFFFF, no sentence below |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Hold the Current Sentence When the Session Is Interrupted

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_Teleprompter_UC_001_SQ_006<br>
**Description:** A call takes the microphone and the session moves to PAUSED_INTERRUPTED. The teleprompter holds sentence 2 without scrolling and, when the session returns to LIVE, continues from sentence 2 after 5 syllables. Trigger: System

| Step | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Session LIVE | Following, cursor sentence 2 after 5 syllables, session LIVE | — | — | — | — | — |
| 1. The session is interrupted | 1. Receive the status<br>2. Find no visible change and emit nothing<br>*Interface: TeleprompterEngine.status* | 1. Move the session to PAUSED_INTERRUPTED<br>2. Publish the phase PAUSED_INTERRUPTED<br>*Interface: LiveStateWriter.publish* | 1. Receive the phase<br>2. Decide to hold the sentence<br>3. Stop the 3-second window<br>4. Hold sentence 2 behind the interruption<br>5. Emit the status HELD<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: TeleprompterEngine.status* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | — | — | Keep the phase PAUSED_INTERRUPTED and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — |
| 2. The session returns to LIVE | Receive the status<br>*Interface: TeleprompterEngine.status* | 1. Move the session back to LIVE<br>2. Publish the phase LIVE<br>*Interface: LiveStateWriter.publish* | 1. Receive the phase<br>2. Decide to follow the voice again<br>3. Read the monotonic time<br>4. Restart the Smart Pause window<br>5. Follow the voice again from the held cursor<br>6. Emit the status FOLLOWING<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.status* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | Keep the phase LIVE and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 3. The first alignment after the return | 1. Receive the position<br>2. Reduce it into the pane state<br>*Interface: TeleprompterEngine.position* | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the held cursor<br>4. Accept the result: cursor sentence 3 after 0 syllables, sentence 2 completed<br>5. Restart the Smart Pause window<br>6. Emit the position of sentence 3<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return the AlignResult from the held cursor: cursor sentence 3 after 0 syllables, completed sentence 2, 0 sentences lost<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới"<br>*Interface: AsrEngine.partials* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | TeleprompterUiState unchanged during the interruption, sentence 3 current after the first alignment | Session LIVE again after PAUSED_INTERRUPTED | After the return and the first alignment: Following, cursor sentence 3 after 0 syllables, 0 sentences lost; during the interruption: Held (HELD), cursor sentence 2 after 5 syllables | — | 0 sentences lost | — | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_001_SQ_006

#### Sequence: LD_Teleprompter_UC_001_SQ_006 — Hold the current sentence when the session is interrupted   (Scenario: LD_Teleprompter_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=System · P3=TeleprompterPresenter · P4=LiveEngine · P5=TeleprompterEngine · P6=SmartPauseMonitor · P7=ScriptAligner · P8=AsrEngine · P9=LiveStateHolder · P10=TimeSource
Input States: LiveEngine = Session LIVE; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | System | LiveEngine | a call arrives and the microphone is taken, the ASR delivers no text | — | async |  | Trigger: System, detection and restart belong to F10 |
| 2.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the phase PAUSED_INTERRUPTED through the holder, the only writer (A-SP-48) |
| 2.1.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase PAUSED_INTERRUPTED |
| 3 | TeleprompterEngine | TeleprompterEngine | take the phase from the input queue: PAUSED_INTERRUPTED while Following (internal) | — | self | alt [the phase is PAUSED_INTERRUPTED] | thread=Dispatchers.Default, A-F07-113, SRS Q5 |
| 3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | no Smart Pause without text |
| 3.2 | TeleprompterEngine | TeleprompterEngine | remember the run Following, set the run Held and the scroll mode HELD, keep the cursor (internal) | — | self |  | Output: TeleprompterEngine = Held, cursor sentence 2 after 5 syllables, 0 sentences scrolled |
| 3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run HELD, no visible change on the pane |
| 3.4 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status HELD: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: 0 sentences scrolled during the interruption |
| 5 | System | LiveEngine | the call ends and the ASR restarts | — | async |  | Trigger: System, restart within 2 seconds belongs to F10; Output: LiveEngine = Session LIVE again after PAUSED_INTERRUPTED |
| 5.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the phase LIVE through the holder, the only writer (A-SP-48) |
| 5.1.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default, phase LIVE |
| 6 | TeleprompterEngine | TeleprompterEngine | take the phase from the input queue: LIVE while Held by the interruption (internal) | — | self | alt [the phase is LIVE and the run is Held by the interruption] | thread=Dispatchers.Default, SRS 2.3 scroll row 4 |
| 6.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 6.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the 3-second count starts again from the return to LIVE |
| 6.3 | TeleprompterEngine | TeleprompterEngine | restore the run Following and the scroll mode VOICE, keep the cursor (internal) | — | self |  | Output: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables |
| 6.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, no visible change |
| 6.5 | — | — | — | — | — | end |  |
| 7 | User | AsrEngine | read the next words of sentence 2 | — | async |  | Trigger: Voice |
| 7.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 7.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 7.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward; Output: ScriptAligner = 0 sentences lost |
| 7.1.3 | TeleprompterEngine | TeleprompterEngine | accept the result: sentence 2 is completed, so sentence 3 becomes the current sentence and 0 sentences are lost (internal) | — | self | alt [a sentence is completed and a next sentence exists] | A-F07-214: same convention as LD_Teleprompter_UC_001_SC_MAIN_001 on the same cursor and the same text; the alignment starts from the held cursor sentence 2 after 5 syllables, so the first accepted alignment loses no sentence |
| 7.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window |
| 7.1.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE, cursor sentence 3 after 0 syllables; Output: 0 sentences lost; TeleprompterPresenter = TeleprompterUiState unchanged during the interruption, sentence 3 current after the first alignment |
| 7.1.3.3 | — | — | — | — | — | end |  |

---

### 3.1.3 Teleprompter – Pause and Resume Scrolling With Smart Pause

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Teleprompter_UC_002<br>
**Description:** The SW shall pause the scrolling of the teleprompter when 3 seconds pass without a matching token while the speaker keeps talking off-script, and shall resume the scrolling when the speaker returns to the script with at least 3 consecutive matching syllables in the window of the next 2 sentences.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Pause the Teleprompter After 3 Seconds Without a Matching Token

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_Teleprompter_UC_002_SQ_001<br>
**Description:** The seller answers a viewer comment off-script. The ASR delivers text with 0 matching tokens, 3.0 seconds pass since the last token and the teleprompter enters SmartPaused. Sentence 1 stays in the reading zone and the session stays LIVE. Trigger: Voice

| Step | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Pane state shows sentence 1 as current | Following, cursor sentence 1 after 5 syllables, last matching token 3.0 seconds ago, session LIVE | 3-second window started at the last token | — | — | — |
| 1. Speak off-script | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Keep the cursor and let the window run on<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: not aligned, 0 consecutive matched syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "cảm ơn bạn đã hỏi, mình trả lời liền nhé", 0 matching tokens<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. The 3 seconds run out | 1. Receive the status<br>2. Find no visible change and emit nothing<br>*Interface: TeleprompterEngine.status* | 1. Receive the expiry signal in the input queue<br>2. Decide to pause the scroll by Smart Pause<br>3. Pause the scroll and keep sentence 1<br>4. Emit the status SMART_PAUSED<br>*Incoming Interface: SmartPauseMonitor.expired*<br>*Outgoing Interface: TeleprompterEngine.status* | 1. Run the window out<br>2. Emit the expiry signal<br>*Interface: SmartPauseMonitor.expired* | — | — | — |
| → Output State | TeleprompterUiState unchanged, no extra indicator | SmartPaused, cursor sentence 1 after 5 syllables, ASR keeps running | Window expired, 1 signal emitted | — | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_002_SQ_001

#### Sequence: LD_Teleprompter_UC_002_SQ_001 — Pause the teleprompter after 3 seconds without a matching token   (Scenario: LD_Teleprompter_UC_002_SC_MAIN_001)
Participants: P1=User · P2=TeleprompterPresenter · P3=TeleprompterEngine · P4=SmartPauseMonitor · P5=ScriptAligner · P6=AsrEngine · P7=TimeSource
Input States: TeleprompterPresenter = Pane state shows sentence 1 as current; TeleprompterEngine = Following, cursor sentence 1 after 5 syllables, last matching token 3.0 seconds ago, session LIVE; SmartPauseMonitor = 3-second window started at the last token
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | answer a viewer comment off-script "cảm ơn bạn đã hỏi, mình trả lời liền nhé" | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: 0 matching tokens, so the 3-second window is not restarted and the cursor stays (internal) | — | self |  | Output: cursor sentence 1 after 5 syllables, the ASR keeps running and the Guardian keeps listening |
| 3 | SmartPauseMonitor | SmartPauseMonitor | 3.0 seconds pass since the last token without a restart (internal) | — | self |  | the count includes the time without speech (SRS 3.2.2 business rule) |
| 3.1 | SmartPauseMonitor | TeleprompterEngine | SmartPauseMonitor.expired() | — → Unit | async |  | thread=Dispatchers.Default (collector registered in INIT), the signal is queued into the engine loop |
| 4 | TeleprompterEngine | TeleprompterEngine | take the expiry signal from the input queue while Following (internal) | — | self | alt [the window expired and the run is Following] | thread=Dispatchers.Default, A-F07-105, SRS Q6 |
| 4.1 | TeleprompterEngine | TeleprompterEngine | set the run SmartPaused, keep the cursor and the scroll mode VOICE, keep the ASR and the session phase as they are (internal) | — | self |  | Output: TeleprompterEngine = SmartPaused, session stays LIVE, 0 phase commits |
| 4.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run SMART_PAUSED, no visible indicator on the pane |
| 4.3 | — | — | — | — | — | end |  |
| 5 | TeleprompterPresenter | TeleprompterPresenter | reduce the status SMART_PAUSED: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 1 stays in the reading zone, 0 sentences scrolled, no extra indicator; TeleprompterPresenter = TeleprompterUiState unchanged, no extra indicator |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Resume Scrolling When the Speaker Returns in the Next Sentence

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Teleprompter_UC_002_SQ_002<br>
**Description:** The teleprompter is SmartPaused at sentence 1 after 5 syllables. The seller says "giới thiệu sản", 3 matched syllables of sentence 2. The teleprompter resumes and scrolls sentence 2 into the reading zone, sentence 1 scrolls out of view. Trigger: Voice

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | SmartPaused, cursor sentence 1 after 5 syllables, session LIVE | — | Script of 3 sentences, window of the next 2 sentences | — | — |
| 1. Speak the first words of sentence 2 | — | — | — | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 2 after 6 syllables, 3 consecutive matched syllables, no completed sentence<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "giới thiệu sản", 3 syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Resume and scroll | — | — | — | 1. Receive the status<br>2. Receive the position<br>*Interface: TeleprompterEngine.status*<br>*Interface: TeleprompterEngine.position* | 1. Find a token in sentence 2 while paused<br>2. Restart the Smart Pause window<br>3. Resume following and move to sentence 2<br>4. Emit the status FOLLOWING<br>5. Emit the position of sentence 2<br>*Interface: SmartPauseMonitor.restart*<br>*Interface: TeleprompterEngine.status*<br>*Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | — |
| 3. Scroll on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 2 into the reading zone in #FFFFFF and keep sentence 1 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentence 1 as read and sentence 2 as current<br>2. Publish the new TeleprompterUiState with sentence 2 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — |
| → Output State | — | Sentence 2 in the reading zone in #FFFFFF, sentence 1 scrolled out of view | — | — | Following, cursor sentence 2 after 6 syllables, 1 sentence scrolled | New window started at the token | — | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_002_SQ_002

#### Sequence: LD_Teleprompter_UC_002_SQ_002 — Resume scrolling when the speaker returns in the next sentence   (Scenario: LD_Teleprompter_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=AsrEngine · P10=TimeSource
Input States: TeleprompterEngine = SmartPaused, cursor sentence 1 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences, window of the next 2 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "giới thiệu sản" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: 3 consecutive syllables make a token inside the window of the next 2 sentences while SmartPaused, so resume and make sentence 2 the current sentence (internal) | — | self | alt [a token arrives while SmartPaused and the cursor is in the next sentence] | A-F07-105, SRS Q12: the minimum run is 3, the cursor only moves forward (BR-006) |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token starts a new 3-second window; Output: SmartPauseMonitor = New window started at the token |
| 2.1.3.2 | TeleprompterEngine | TeleprompterEngine | set the run Following, set the cursor to sentence 2 after 6 syllables (internal) | — | self |  | Output: TeleprompterEngine = Following, 1 sentence scrolled |
| 2.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, no visible indicator |
| 2.1.3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE, the pane update continues in the next top-level row |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 2, sentence 1 read (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, sentence 2 in the reading zone within 500 ms after the result (SRS Q12); Output: TeleprompterPane = Sentence 2 in the reading zone in #FFFFFF, sentence 1 scrolled out of view |

##### 3.1.3.2.2 Resume Without Scrolling When the Speaker Returns Inside the Current Sentence

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Teleprompter_UC_002_SQ_003<br>
**Description:** The teleprompter is SmartPaused at sentence 1 after 5 syllables. The seller says "phòng live của", 3 of the 4 unread syllables of sentence 1. The teleprompter resumes and sentence 1 stays in the reading zone. Trigger: Voice

| Step | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Pane state shows sentence 1 as current | SmartPaused, cursor sentence 1 after 5 syllables, session LIVE | — | — | — | — |
| 1. Speak the rest of sentence 1 | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 1 after 8 syllables, 3 consecutive matched syllables, no completed sentence<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "phòng live của", 3 of the 4 unread syllables of sentence 1<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Resume and keep the sentence | 1. Receive the status<br>2. Receive the position<br>3. Find the same current sentence and emit nothing<br>*Interface: TeleprompterEngine.status*<br>*Interface: TeleprompterEngine.position* | 1. Find a token in sentence 1 while paused<br>2. Restart the Smart Pause window<br>3. Resume following inside sentence 1<br>4. Emit the status FOLLOWING<br>5. Emit the position of sentence 1<br>*Interface: SmartPauseMonitor.restart*<br>*Interface: TeleprompterEngine.status*<br>*Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | — |
| → Output State | TeleprompterUiState unchanged, no emission | Following, cursor sentence 1 after 8 syllables, 0 sentences scrolled | New window started at the token | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_002_SQ_003

#### Sequence: LD_Teleprompter_UC_002_SQ_003 — Resume without scrolling when the speaker returns inside the current sentence   (Scenario: LD_Teleprompter_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=TeleprompterPresenter · P3=TeleprompterEngine · P4=SmartPauseMonitor · P5=ScriptAligner · P6=AsrEngine · P7=TimeSource
Input States: TeleprompterPresenter = Pane state shows sentence 1 as current; TeleprompterEngine = SmartPaused, cursor sentence 1 after 5 syllables, session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "phòng live của" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: 3 consecutive syllables make a token inside the current sentence while SmartPaused, so resume and keep sentence 1 (internal) | — | self | alt [a token arrives while SmartPaused and the cursor stays in the current sentence] | A-F07-105, SRS Q12: sentence 2 scrolls only after sentence 1 is completed |
| 2.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token starts a new 3-second window; Output: SmartPauseMonitor = New window started at the token |
| 2.1.3.2 | TeleprompterEngine | TeleprompterEngine | set the run Following, set the cursor to sentence 1 after 8 syllables (internal) | — | self |  | Output: TeleprompterEngine = Following, 0 sentences scrolled |
| 2.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, no visible indicator |
| 2.1.3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE, sentence 1 after 8 syllables |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the status and the position: the current sentence is unchanged, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 1 stays in #FFFFFF in the reading zone, 0 sentences scrolled; TeleprompterPresenter = TeleprompterUiState unchanged, no emission |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Stay Paused When Only 2 Consecutive Syllables Match

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_Teleprompter_UC_002_SQ_004<br>
**Description:** The teleprompter is SmartPaused at sentence 1 after 5 syllables. The seller says "phòng live", 2 matched syllables. The run of 2 is below the minimum of 3, so the teleprompter stays paused and counts no token. Trigger: Voice

| Step | TeleprompterPresenter | TeleprompterEngine | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- |
| Input State | — | SmartPaused, cursor sentence 1 after 5 syllables, session LIVE | Script of 3 sentences, minimum run 3 | — | — |
| 1. Speak 2 matching syllables | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | Return the AlignResult: not aligned, 2 consecutive matched syllables, minimum run 3<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "phòng live", 2 syllables of sentence 1<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Stay paused | Find no new data and emit nothing<br>*Interface: Not needed* | 1. Find no token and stay paused<br>2. Keep the paused state<br>*Interface: Not needed* | — | — | — |
| → Output State | TeleprompterUiState unchanged, no emission | SmartPaused, cursor sentence 1 after 5 syllables, 0 matching tokens counted | — | — | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_002_SQ_004

#### Sequence: LD_Teleprompter_UC_002_SQ_004 — Stay paused when only 2 consecutive syllables match   (Scenario: LD_Teleprompter_UC_002_SC_EDGE_001)
Participants: P1=User · P2=TeleprompterPresenter · P3=TeleprompterEngine · P4=ScriptAligner · P5=AsrEngine · P6=TimeSource
Input States: TeleprompterEngine = SmartPaused, cursor sentence 1 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences, minimum run 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | AsrEngine | say "phòng live" into the microphone | — | async |  | Trigger: Voice |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 2.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: a run of 2 is below the minimum of 3, so it is no token, the window is not restarted and the run stays SmartPaused (internal) | — | self | alt [the run of consecutive syllables is below 3 while SmartPaused] | A-F07-105, SRS Q6: the 2 syllables are not counted as a matching token |
| 2.1.3.1 | TeleprompterEngine | TeleprompterEngine | keep the run SmartPaused and the cursor at sentence 1 after 5 syllables (internal) | — | self |  | Output: TeleprompterEngine = SmartPaused, 0 sentences scrolled, 0 matching tokens counted |
| 2.1.3.2 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | no position or status was emitted, the TeleprompterUiState is unchanged and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 1 stays in the reading zone, 0 sentences scrolled; TeleprompterPresenter = TeleprompterUiState unchanged, no emission |

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 Teleprompter – Keep the Position Across a Panic Popup

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Teleprompter_UC_003<br>
**Description:** The SW shall keep the current sentence while a panic popup is displayed over the teleprompter, and shall return to that sentence and continue from the same position when the user closes the popup.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Return to the Current Sentence When the Panic Popup Is Closed

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_Teleprompter_UC_003_SQ_001<br>
**Description:** A panic popup is displayed over the teleprompter and the position is held at sentence 2 after 5 syllables. The user closes the popup, sentence 2 is in the reading zone within 200 ms and the next partial text "sản phẩm mới" completes sentence 2. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | PanicController | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Pane state shows sentence 2 as current and sentence 1 as read | Panic popup displayed | Held behind the popup, cursor sentence 2 after 5 syllables, session LIVE | — | — | — | — |
| 1. Close the popup | — | — | — | 1. Receive the position<br>2. Receive the status<br>3. Find the same state and emit nothing<br>*Interface: TeleprompterEngine.position*<br>*Interface: TeleprompterEngine.status* | 1. Close the panic popup<br>2. Tell the teleprompter that the popup closed<br>*Interface: TeleprompterEngine.holdForPopup* | 1. Queue the popup event<br>2. Decide to return to the held sentence<br>3. Read the monotonic time<br>4. Restart the Smart Pause window<br>5. Return to Following at the held cursor<br>6. Emit the position with the scroll mode VOICE<br>7. Emit the status FOLLOWING<br>*Incoming Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.status* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Continue the alignment | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Mark sentences 1 and 2 as read and sentence 3 as current<br>3. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterPresenter.state* | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Find a token and the completed sentence 2<br>5. Restart the Smart Pause window<br>6. Move the current sentence to sentence 3<br>7. Emit the position of sentence 3<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return the AlignResult: cursor sentence 3 after 0 syllables, completed sentence 2, 3 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới", the last 3 unread syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Sentence 2 shown at the close, then sentence 3 in the reading zone | — | — | — | Following, cursor sentence 3 after 0 syllables, 0 syllables lost at the return | New window started at the close | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_003_SQ_001

#### Sequence: LD_Teleprompter_UC_003_SQ_001 — Return to the current sentence when the panic popup is closed   (Scenario: LD_Teleprompter_UC_003_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=PanicController · P7=TeleprompterEngine · P8=SmartPauseMonitor · P9=ScriptAligner · P10=AsrEngine · P11=TimeSource
Input States: TeleprompterPresenter = Pane state shows sentence 2 as current and sentence 1 as read; PanicController = Panic popup displayed; TeleprompterEngine = Held behind the popup, cursor sentence 2 after 5 syllables, session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | PanicController | close the panic popup | — | async |  | Trigger: Touch, the 200 ms budget starts at the tap |
| 2.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = false, main-safe: the event is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the popup event from the input queue: popup closed, the run before the popup was Following (internal) | — | self | alt [popup closed and the run before the popup was Following] | thread=Dispatchers.Default |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the window counts again from the popup close (A-F07-105) |
| 3.3 | TeleprompterEngine | TeleprompterEngine | restore the run Following and the scroll mode VOICE, keep the cursor and drop the texts that arrived behind the popup (internal) | — | self |  | Output: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, 0 syllables lost |
| 3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE again, the same sentence and the same syllable offset as before the popup |
| 3.5 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING |
| 3.6 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position and the status: the same sentence 2 and the same read lines, the removal of the popup (F09) shows the pane with sentence 2 in the reading zone within 200 ms (internal) | — | self |  | thread=Main, Output: sentence 2 in #FFFFFF in the reading zone, sentence 1 scrolled out of view, 0 sentences scrolled, popup removed |
| 5 | User | AsrEngine | say "sản phẩm mới" into the microphone | — | async |  | Trigger: Voice, the microphone and the ASR kept running |
| 5.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 5.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 5.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 5.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: a token and sentence 2 completed, so sentence 3 becomes the current sentence (internal) | — | self | alt [a sentence is completed and a next sentence exists] | the same rule as LD_Teleprompter_UC_001_SC_MAIN_001 |
| 5.1.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the token restarts the 3-second window; Output: SmartPauseMonitor = New window started at the close |
| 5.1.3.2 | TeleprompterEngine | TeleprompterEngine | set the cursor to sentence 3 after 0 syllables and publish the position (internal) | — | self |  | Output: sentence 3 is current, 1 sentence scrolled, 0 syllables lost |
| 5.1.3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode VOICE, the pane update continues in the next top-level row |
| 5.1.3.4 | — | — | — | — | — | end |  |
| 6 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 6.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 6.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 500 ms (p95) after the result; Output: TeleprompterPane = Sentence 2 shown at the close, then sentence 3 in the reading zone |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Return to the Current Sentence and the Fixed Pace in FALLBACK

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Teleprompter_UC_003_SQ_002<br>
**Description:** In FALLBACK a panic popup is displayed and the fixed pace is held at sentence 2. The user closes the popup, sentence 2 is in the reading zone within 200 ms and the fixed-pace scroll continues at 120 words per minute. Trigger: Touch

| Step | TeleprompterPresenter | PanicController | TeleprompterEngine | FixedPaceScroller | TimeSource |
| --- | --- | --- | --- | --- | --- |
| Input State | — | Panic popup displayed | Held behind the popup, previous run FixedPace, sentence 2, 120 words per minute, session FALLBACK | Paused with 4.0 seconds left for sentence 2 (8 words at 120 words per minute) | — |
| 1. Close the popup | 1. Receive the position<br>2. Receive the status<br>3. Find the same state and emit nothing<br>*Interface: TeleprompterEngine.position*<br>*Interface: TeleprompterEngine.status* | 1. Close the panic popup<br>2. Tell the teleprompter that the popup closed<br>*Interface: TeleprompterEngine.holdForPopup* | 1. Queue the popup event<br>2. Decide to return to the held sentence and the pace<br>3. Read the monotonic time<br>4. Resume the pace timer with the remaining time<br>5. Return to the fixed pace at the held sentence<br>6. Emit the position with the scroll mode TIMER_FALLBACK<br>7. Emit the status FIXED_PACE<br>*Incoming Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.resume*<br>*Outgoing Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.status* | Continue the timer<br>*Interface: FixedPaceScroller.resume* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | TeleprompterUiState unchanged, sentence 2 in the reading zone | — | FixedPace, sentence 2, 120 words per minute, session stays FALLBACK, 0 phase commits | Running again with the remaining 4.0 seconds | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_003_SQ_002

#### Sequence: LD_Teleprompter_UC_003_SQ_002 — Return to the current sentence and the fixed pace in FALLBACK   (Scenario: LD_Teleprompter_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=TeleprompterPresenter · P3=PanicController · P4=TeleprompterEngine · P5=FixedPaceScroller · P6=TimeSource
Input States: PanicController = Panic popup displayed; TeleprompterEngine = Held behind the popup, previous run FixedPace, sentence 2, 120 words per minute, session FALLBACK; FixedPaceScroller = Paused with 4.0 seconds left for sentence 2 (8 words at 120 words per minute)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | PanicController | close the panic popup | — | async |  | Trigger: Touch, the 200 ms budget starts at the tap |
| 2.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = false, main-safe: the event is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the popup event from the input queue: popup closed, the run before the popup was FixedPace (internal) | — | self | alt [popup closed and the run before the popup was FixedPace] | thread=Dispatchers.Default, A-F07-112 |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the remaining time |
| 3.2 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.resume(nowNanos) | Long → Unit | sync |  | continues sentence 2 with the remaining 4.0 seconds at 120 words per minute, 0 sentences skipped or repeated |
| 3.3 | TeleprompterEngine | TeleprompterEngine | restore the run FixedPace and the scroll mode TIMER_FALLBACK, keep sentence 2 and the phase FALLBACK (internal) | — | self |  | Output: TeleprompterEngine = FixedPace, session stays FALLBACK, 0 phase commits |
| 3.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode TIMER_FALLBACK again, the same sentence 2 as before the popup |
| 3.5 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, pace 120 |
| 3.6 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position and the status: the same sentence 2 and the same pace, the removal of the popup (F09) shows the pane with sentence 2 in the reading zone within 200 ms (internal) | — | self |  | thread=Main, Output: sentence 2 in #FFFFFF in the reading zone, sentence 1 scrolled out of view, 0 sentences scrolled while the popup was displayed; TeleprompterPresenter = TeleprompterUiState unchanged, sentence 2 in the reading zone |

##### 3.1.4.2.2 Hold the Position While the Panic Popup Is Displayed

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Teleprompter_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Teleprompter_UC_003_SQ_003<br>
**Description:** The popup opens over the teleprompter at sentence 2 after 5 syllables. While it is displayed the seller says "sản phẩm mới", which completes sentence 2. The teleprompter drops the result and does not scroll sentence 3. Trigger: Voice

| Step | TeleprompterPresenter | PanicController | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Panic popup not yet displayed | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | — | — |
| 1. The popup opens | Receive the status<br>*Interface: TeleprompterEngine.status* | 1. Open the panic popup<br>2. Tell the teleprompter that the popup opened<br>*Interface: TeleprompterEngine.holdForPopup* | 1. Queue the popup event<br>2. Decide to hold the position behind the popup<br>3. Stop the 3-second window<br>4. Hold the position behind the popup<br>5. Emit the status POPUP_HOLD<br>*Incoming Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: TeleprompterEngine.status* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | — | — | — |
| 2. Speak while the popup is displayed | Find no new data and emit nothing<br>*Interface: Not needed* | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Drop the alignment result behind the popup<br>5. Keep the held position<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 3 after 0 syllables, completed sentence 2, 3 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới", the last 3 unread syllables of sentence 2<br>*Interface: AsrEngine.partials* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | TeleprompterUiState unchanged, sentence 2 stays current | — | Held behind the popup, cursor sentence 2 after 5 syllables, 0 sentences scrolled | Window cancelled at the popup opening | — | — | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Teleprompter_UC_003_SQ_003

#### Sequence: LD_Teleprompter_UC_003_SQ_003 — Hold the position while the panic popup is displayed   (Scenario: LD_Teleprompter_UC_003_SC_ALTERNATE_002)
Participants: P1=User · P2=TeleprompterPresenter · P3=PanicController · P4=TeleprompterEngine · P5=SmartPauseMonitor · P6=ScriptAligner · P7=AsrEngine · P8=TimeSource
Input States: PanicController = Panic popup not yet displayed; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | PanicController | tap a panic button, the popup opens over the teleprompter | — | async |  | Trigger: Touch, the popup itself belongs to F09 |
| 2.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = true, main-safe: the event is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the popup event from the input queue: popup opened while Following (internal) | — | self | alt [popup opened in Following or SmartPaused] | thread=Dispatchers.Default, A-F07-112 |
| 3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | no Smart Pause while the popup is displayed; Output: SmartPauseMonitor = Window cancelled at the popup opening |
| 3.2 | TeleprompterEngine | TeleprompterEngine | remember the run Following, set the run PopupHold and the scroll mode HELD, keep the cursor (internal) | — | self |  | Output: TeleprompterEngine = Held, cursor sentence 2 after 5 syllables, session phase not changed |
| 3.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run POPUP_HOLD, no visible change on the pane |
| 3.4 | — | — | — | — | — | end |  |
| 4 | User | AsrEngine | say "sản phẩm mới" while handling the situation of the popup | — | async |  | Trigger: Voice, the microphone and the ASR keep running |
| 4.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 4.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 4.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 4.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: the run is PopupHold, so the result is dropped and the cursor stays (internal) | — | self | alt [the run is PopupHold] | A-F07-112, SRS Q7: speech while the popup is displayed is not reading of the script |
| 4.1.3.1 | TeleprompterEngine | TeleprompterEngine | keep the cursor at sentence 2 after 5 syllables, keep the window cancelled and emit nothing (internal) | — | self |  | Output: TeleprompterEngine = Held, 0 sentences scrolled, session stays LIVE, 0 state changes |
| 4.1.3.2 | — | — | — | — | — | end |  |
| 5 | TeleprompterPresenter | TeleprompterPresenter | no position or status was emitted, the TeleprompterUiState is unchanged and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone behind the popup, 0 sentences scrolled; TeleprompterPresenter = TeleprompterUiState unchanged, sentence 2 stays current |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 ScrollFallback – Switch Between Voice Following and Fixed-Pace Scrolling

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScrollFallback_UC_001<br>
**Description:** The SW shall let the user switch the teleprompter from following the voice (LIVE) to fixed-pace scrolling without ASR (FALLBACK) and back, shall propose the switch when the ASR reports 3 errors within 60 seconds, and shall scroll at a fixed pace of 80 to 200 words per minute in FALLBACK.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Switch to Fixed-Pace Scrolling When the User Chooses Fallback

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_001<br>
**Description:** The user selects the fixed-pace scroll while the teleprompter follows the voice at sentence 2 after 5 syllables. The teleprompter asks for the fixed pace, LiveEngine writes FALLBACK and then stops the ASR, and the script scrolls at 120 words per minute from sentence 2, so sentence 3 comes after 4.0 seconds. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | FixedPaceScroller | AsrErrorWindow | AsrEngine | SessionRepository | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Controls drawn, fixed-pace choice with a touch area of at least 64 dp x 64 dp | — | — | Session LIVE | Following, cursor sentence 2 after 5 syllables, session LIVE, fallback proposal not shown or shown | — | — | — | Running, microphone active | — | — | — |
| 1. Choose the fixed-pace scroll | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | 1. Receive the tap on the choice<br>2. Send the gesture event to the presenter<br>3. Draw the pace controls at 120 words per minute and remove the proposal, sentence 2 stays in the reading zone in #FFFFFF<br>*Incoming Interface: TeleprompterPane.render*<br>*Outgoing Interface: TeleprompterPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Show the pace controls and remove the proposal<br>5. Publish the new TeleprompterUiState with the fixed-pace controls<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the position<br>2. Decide the phase change<br>3. Commit the phase FALLBACK<br>4. Publish the committed phase<br>5. Stop the ASR after the phase is written<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish*<br>*Outgoing Interface: AsrEngine.stop* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to leave the voice following<br>4. Stop the 3-second window<br>5. Reset the ASR error count<br>6. Read the monotonic time<br>7. Start the pace timer from sentence 2<br>8. Switch to the fixed pace at sentence 2<br>9. Emit the status FIXED_PACE<br>10. Emit the position with the scroll mode TIMER_FALLBACK<br>11. Receive the phase<br>12. Ignore the echo of the own request<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: AsrErrorWindow.reset*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.start*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | Start the timer of sentence 2<br>*Interface: FixedPaceScroller.start* | Set the count to 0<br>*Interface: AsrErrorWindow.reset* | Stop the recognition when LiveEngine asks, after the phase FALLBACK is written<br>*Interface: AsrEngine.stop* | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Sentence 2 times out | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Mark sentences 1 and 2 as read and sentence 3 as current<br>3. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterPresenter.state* | — | 1. Receive the advance in the input queue<br>2. Check that the index is the cursor + 1 and that a next sentence exists<br>3. Move the current sentence to sentence 3<br>4. Emit the position of sentence 3<br>*Incoming Interface: FixedPaceScroller.advances*<br>*Outgoing Interface: TeleprompterEngine.position* | — | 1. Run the time of sentence 2 out<br>2. Emit the index of the next sentence<br>*Interface: FixedPaceScroller.advances* | — | — | — | — | — |
| → Output State | — | Sentence 2 in the reading zone, then sentence 3 after 4.0 seconds | — | — | Session FALLBACK within 500 ms, ASR stopped by LiveEngine after the phase is written | FixedPace at 120 words per minute, sentence 2, proposal removed, ASR error count 0 | — | — | — | Stopped, no recognition runs | — | — | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_001

#### Sequence: LD_ScrollFallback_UC_001_SQ_001 — Switch to fixed-pace scrolling when the user chooses fallback   (Scenario: LD_ScrollFallback_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=LiveEngine · P7=TeleprompterEngine · P8=SmartPauseMonitor · P9=FixedPaceScroller · P10=AsrErrorWindow · P11=AsrEngine · P12=SessionRepository · P13=LiveStateHolder · P14=TimeSource
Input States: TeleprompterPane = Controls drawn, fixed-pace choice with a touch area of at least 64 dp x 64 dp; LiveEngine = Session LIVE; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE, fallback proposal not shown or shown; AsrEngine = Running, microphone active
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the fixed-pace choice on S10 | — | async |  | Trigger: Touch, thread=Main, the 500 ms budget starts at the tap |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(CHOOSE_FIXED_PACE), the pane maps the tap on the choice (a touch area of at least 64 dp x 64 dp) to CHOOSE_FIXED_PACE; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture CHOOSE_FIXED_PACE from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide to switch to the fixed pace: the gesture is CHOOSE_FIXED_PACE and the run is Following (internal) | — | self | alt [the gesture is CHOOSE_FIXED_PACE and the run is Following or SmartPaused] | A-F07-111, A-F07-114: choosing directly and accepting the proposal have the same result |
| 3.1.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | no Smart Pause in the fixed pace |
| 3.1.2 | TeleprompterEngine | AsrErrorWindow | AsrErrorWindow.reset() | — → Unit | sync |  | the count goes back to 0 on entering FALLBACK (A-F07-107) |
| 3.1.3 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic start of the first sentence time |
| 3.1.4 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.start(wordCounts, fromIndex, wpm, nowNanos) | List<Int>, Int, Int, Long → Unit | sync |  | from sentence 2 at 120 words per minute: 8 words x 60 / 120 = 4.0 seconds for sentence 2 (A-F07-106) |
| 3.1.5 | TeleprompterEngine | TeleprompterEngine | set the run FixedPace, the scroll mode TIMER_FALLBACK and the pace 120, remove the proposal and keep the cursor at sentence 2 (internal) | — | self |  | Output: TeleprompterEngine = FixedPace, 0 sentences scrolled at the switch, proposal removed |
| 3.1.6 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, pace 120, proposalShown = false |
| 3.1.7 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode TIMER_FALLBACK |
| 3.1.7.1 | LiveEngine | LiveEngine | map the scroll mode TIMER_FALLBACK to the session phase FALLBACK (internal) | — | self |  | HELD commits no phase (A-F07-112) |
| 3.1.7.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, FALLBACK within 500 ms |
| 3.1.7.3 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase FALLBACK through the holder, the only writer (A-SP-48) |
| 3.1.7.3.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase FALLBACK |
| 3.1.7.3.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase FALLBACK with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; a phase that no request produced matters only as PAUSED_INTERRUPTED, ENDED, or LIVE after an interruption (A-F07-211) |
| 3.1.7.4 | LiveEngine | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | after FALLBACK is written (A-SP-55), LiveEngine stops the ASR; the Guardian pauses because no text arrives; Output: AsrEngine = Stopped, F07 never calls AsrEngine.stop |
| 3.1.8 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status into TeleprompterUiState: pace controls with 120, proposal removed, sentence 2 stays current (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, within 500 ms after the choice (SRS Q13) |
| 5 | FixedPaceScroller | FixedPaceScroller | the time of sentence 2 runs out: 8 words x 60 / 120 = 4.0 seconds (internal) | — | self |  | thread=Dispatchers.Default timer coroutine of the scroller |
| 5.1 | FixedPaceScroller | TeleprompterEngine | FixedPaceScroller.advances() | — → Int | async |  | thread=Dispatchers.Default (collector registered in INIT), the index of sentence 3, queued into the engine loop |
| 6 | TeleprompterEngine | TeleprompterEngine | take the advance from the input queue while the run is FixedPace (internal) | — | self | alt [the advance index is the cursor + 1, the run is FixedPace and a next sentence exists] | thread=Dispatchers.Default; a stale advance (index not equal to the cursor + 1) or an advance in FixedPacePaused is dropped (A-F07-210) |
| 6.1 | TeleprompterEngine | TeleprompterEngine | set the cursor to sentence 3 after 0 syllables, keep FixedPace and the phase FALLBACK (internal) | — | self |  | Output: sentence 3 is current, 1 sentence scrolled, 4.0 seconds (+-10%) after the switch |
| 6.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode TIMER_FALLBACK, the pane update continues in the next top-level row |
| 6.3 | — | — | — | — | — | else [the advance is stale, or it is the end signal after the last sentence] |  |
| 6.4 | TeleprompterEngine | TeleprompterEngine | drop a stale advance; on the end signal (index = sentence count) keep the last sentence in the reading zone, mark the script finished and arm no timer (internal) | — | self |  | A-F07-210, SRS Q1: Output: 0 sentences scrolled by a stale advance, no index outside the list |
| 6.5 | — | — | — | — | — | end |  |
| 7 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 7.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 7.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 7.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 7.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 500 ms (p95) after the advance signal; Output: TeleprompterPane = Sentence 2 in the reading zone, then sentence 3 after 4.0 seconds |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Propose Fixed-Pace Scrolling After the Third ASR Error in 60 Seconds

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_002<br>
**Description:** Two ASR errors arrived at 0 s and 20 s. The third error arrives at 60 s, exactly 60 seconds after the first, so the count is 3 and the fallback proposal is displayed. The session stays LIVE and sentence 2 stays in the reading zone. Trigger: System

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | AsrErrorWindow | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Following, cursor sentence 2 after 5 syllables, ASR errors at 0 s and 20 s, no proposal | Count 2 in the last 60 seconds | Running, may restart on its own | — |
| 1. The third error arrives | — | — | — | Receive the status<br>*Interface: TeleprompterEngine.status* | 1. Receive the error in the input queue<br>2. Read the monotonic time<br>3. Record the error and count the last 60 seconds<br>4. Decide to propose the fixed pace<br>5. Mark the proposal as shown<br>6. Emit the status with the proposal<br>*Incoming Interface: AsrEngine.errors*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: AsrErrorWindow.record*<br>*Outgoing Interface: TeleprompterEngine.status* | Return the count 3<br>*Interface: AsrErrorWindow.record* | 1. Report the error<br>2. Emit the ASR error<br>*Interface: AsrEngine.errors* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Show the proposal | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Draw the fallback proposal with the choices switch to the fixed pace and dismiss, each at least 64 dp x 64 dp, sentence 2 stays in the reading zone<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Add the proposal block to the state<br>2. Publish the new TeleprompterUiState with the proposal<br>*Interface: TeleprompterPresenter.state* | — | — | — | — |
| → Output State | — | Fallback proposal with two choices, sentence 2 stays in the reading zone | — | — | Following, proposal shown, session stays LIVE, ASR keeps running | Count 3, the first error is exactly 60 seconds old and counts | — | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_002

#### Sequence: LD_ScrollFallback_UC_001_SQ_002 — Propose fixed-pace scrolling after the third ASR error in 60 seconds   (Scenario: LD_ScrollFallback_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=AsrErrorWindow · P8=AsrEngine · P9=TimeSource
Input States: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, ASR errors at 0 s and 20 s, no proposal; AsrErrorWindow = Count 2 in the last 60 seconds; AsrEngine = Running, may restart on its own
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | System | AsrEngine | the ASR reports its third error, 60 seconds after the first | — | async |  | Trigger: System, the restart of the ASR after an error belongs to F10 |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.errors() | — → AsrError | async |  | thread=Dispatchers.Default (collector registered in INIT), queued into the engine loop |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic time of the error |
| 2.1.2 | TeleprompterEngine | AsrErrorWindow | AsrErrorWindow.record(nowNanos) | Long → Int | sync |  | the first error is exactly 60 seconds old and still counts, so the count is 3 (A-F07-107, SRS Q16) |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the count: 3 errors in 60 seconds while Following and no proposal is shown, so show the proposal (internal) | — | self | alt [the count is at least 3, the run is Following or SmartPaused and no proposal is shown] | A-F07-107: the proposal stays until the user chooses |
| 2.1.3.1 | TeleprompterEngine | TeleprompterEngine | set proposalShown = true and keep the run, the cursor, the ASR and the session phase (internal) | — | self |  | Output: proposal shown, session stays LIVE, 0 state changes; TeleprompterEngine = Following, proposal shown, session stays LIVE, ASR keeps running |
| 2.1.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, proposalShown = true, run FOLLOWING |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | reduce the status into TeleprompterUiState: proposal block with two choices, sentence 2 stays current (internal) | — | self |  | thread=Main |
| 3.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 3.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, within 500 ms after the third error (SRS Q13); Output: TeleprompterPane = Fallback proposal with two choices, sentence 2 stays in the reading zone |

##### 3.1.5.2.2 Dismiss the Fallback Proposal and Keep Following the Voice

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_003<br>
**Description:** The fallback proposal is displayed with 3 ASR errors counted. The user dismisses it, the proposal is removed, the ASR keeps running in LIVE and the error count goes back to 0. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | AsrErrorWindow |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Fallback proposal displayed with two choices | — | — | Following, proposal shown, cursor sentence 2 after 5 syllables, session LIVE | Count 3 in the last 60 seconds |
| 1. Dismiss the proposal | — | 1. Receive the tap on the choice<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to remove the proposal and reset the count<br>4. Reset the ASR error count<br>5. Remove the proposal<br>6. Emit the status without the proposal<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: AsrErrorWindow.reset*<br>*Outgoing Interface: TeleprompterEngine.status* | Set the count to 0<br>*Interface: AsrErrorWindow.reset* |
| 2. Remove the proposal on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Remove the fallback proposal, sentence 2 stays in the reading zone in #FFFFFF<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Remove the proposal block from the state<br>2. Publish the new TeleprompterUiState without the proposal<br>*Interface: TeleprompterPresenter.state* | — | — |
| → Output State | — | Proposal removed, sentence 2 stays in the reading zone | — | — | Following, proposal not shown, ASR keeps running, session stays LIVE | Count 0, a new proposal only after 3 new errors in 60 seconds |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_003

#### Sequence: LD_ScrollFallback_UC_001_SQ_003 — Dismiss the fallback proposal and keep following the voice   (Scenario: LD_ScrollFallback_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=AsrErrorWindow
Input States: TeleprompterPane = Fallback proposal displayed with two choices; TeleprompterEngine = Following, proposal shown, cursor sentence 2 after 5 syllables, session LIVE; AsrErrorWindow = Count 3 in the last 60 seconds
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the dismiss choice of the fallback proposal | — | async |  | Trigger: Touch, thread=Main, the 500 ms budget starts at the tap |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(DISMISS_PROPOSAL), the pane maps the tap on the dismiss choice (a touch area of at least 64 dp x 64 dp) to DISMISS_PROPOSAL; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture DISMISS_PROPOSAL from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide to dismiss: the gesture is DISMISS_PROPOSAL and the proposal is shown (internal) | — | self | alt [the gesture is DISMISS_PROPOSAL and the proposal is shown] | A-F07-107, SRS Q16 |
| 3.1.1 | TeleprompterEngine | AsrErrorWindow | AsrErrorWindow.reset() | — → Unit | sync |  | the count goes back to 0, a new proposal needs 3 new errors in 60 seconds |
| 3.1.2 | TeleprompterEngine | TeleprompterEngine | set proposalShown = false and keep the run Following, the cursor, the ASR and the session phase (internal) | — | self |  | Output: proposal removed, session stays LIVE, ASR keeps running, 0 state changes |
| 3.1.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, proposalShown = false |
| 3.1.4 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status into TeleprompterUiState: no proposal block, sentence 2 stays current (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, within 500 ms after the tap; Output: TeleprompterPane = Proposal removed, sentence 2 stays in the reading zone |

##### 3.1.5.2.3 Return From Fixed-Pace Scrolling to Following the Voice

###### 3.1.5.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_004<br>
**Description:** The session is in FALLBACK with the fixed pace at 120 words per minute on sentence 2. The user selects to follow the voice. The teleprompter asks for the voice, LiveEngine starts the ASR within 2 seconds and commits LIVE, and the teleprompter leaves the fixed pace when the ASR state is LISTENING and follows the voice from the start of sentence 2. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | FixedPaceScroller | AsrEngine | SessionRepository | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Session FALLBACK | FixedPace at 120 words per minute, sentence 2, session FALLBACK | — | Running on sentence 2 | Stopped, microphone available | — | Phase FALLBACK | — |
| 1. Choose to follow the voice | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | 1. Receive the tap on the choice<br>2. Send the gesture event to the presenter<br>3. Disable the voice choice while the request is pending<br>*Incoming Interface: TeleprompterPane.render*<br>*Outgoing Interface: TeleprompterPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status with the pending flag<br>4. Publish the new TeleprompterUiState with the voice choice disabled<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the position with the scroll mode VOICE<br>2. Start the ASR before the phase changes (at most 2 seconds)<br>3. Commit the phase LIVE after the ASR runs<br>4. Publish the committed phase<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: AsrEngine.start*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to ask for the voice and keep the fixed pace running<br>4. Mark the voice request as pending and start the request timer<br>5. Emit the status with the pending flag<br>6. Emit the position with the scroll mode VOICE as the request<br>7. Receive the phase<br>8. Ignore the echo of the own request<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | — | — | 1. Start the recognition and return Result.success<br>2. Publish the state LISTENING<br>*Interface: AsrEngine.start*<br>*Interface: AsrEngine.state* | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — |
| 2. The ASR runs and the voice is followed | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Hide the pace controls, sentence 2 stays in the reading zone in #FFFFFF<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the status<br>2. Hide the pace controls and keep sentence 2<br>3. Publish the new TeleprompterUiState without the pace controls<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterPresenter.state* | — | 1. Receive the ASR state in the input queue<br>2. Decide to leave the fixed pace because the state is LISTENING and the request is pending<br>3. Stop the pace timer<br>4. Read the monotonic time<br>5. Restart the Smart Pause window<br>6. Follow the voice again from sentence 2<br>7. Emit the status FOLLOWING<br>*Incoming Interface: AsrEngine.state*<br>*Outgoing Interface: FixedPaceScroller.cancel*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.status* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Cancel the timer<br>*Interface: FixedPaceScroller.cancel* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | — | — | — | Session LIVE | Following, cursor sentence 2 after 0 syllables, 0 sentences scrolled at the switch | — | Stopped | Running and delivering text | — | — | — |

###### 3.1.5.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_004

#### Sequence: LD_ScrollFallback_UC_001_SQ_004 — Return from fixed-pace scrolling to following the voice   (Scenario: LD_ScrollFallback_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=LiveEngine · P7=TeleprompterEngine · P8=SmartPauseMonitor · P9=FixedPaceScroller · P10=AsrEngine · P11=SessionRepository · P12=LiveStateHolder · P13=TimeSource
Input States: LiveEngine = Session FALLBACK; TeleprompterEngine = FixedPace at 120 words per minute, sentence 2, session FALLBACK; FixedPaceScroller = Running on sentence 2; AsrEngine = Stopped, microphone available; LiveStateHolder = Phase FALLBACK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the follow-the-voice choice on S10 | — | async |  | Trigger: Touch, thread=Main, the ASR must run within 2 seconds after the tap (LiveEngine starts it) |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(CHOOSE_VOICE), the pane maps the tap on the choice (a touch area of at least 64 dp x 64 dp) to CHOOSE_VOICE; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture CHOOSE_VOICE from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide to ask for the voice: the gesture is CHOOSE_VOICE, the run is FixedPace or FixedPacePaused and no voice request is pending (internal) | — | self | alt [the gesture is CHOOSE_VOICE, the run is FixedPace or FixedPacePaused and no voice request is pending] | A-F07-111, A-F07-207: the return to LIVE is only by the user, never automatic when the ASR recovers (SRS 3.3.1.2.3 business rule); a second tap while the request is pending is ignored |
| 3.1.1 | TeleprompterEngine | TeleprompterEngine | mark the voice request as pending, keep the run FixedPace and the pace timer, start the request timer of 2,4 seconds in a child coroutine that only sends its signal into the queue (internal) | — | self |  | Output: TeleprompterEngine = FixedPace with a pending voice request, the fixed pace keeps scrolling meanwhile; the timer is a design budget (2 seconds of the ASR start plus 0,4 second), not measured |
| 3.1.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, voicePending = true, the pane disables the voice choice |
| 3.1.3 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode VOICE, a request while the phase is FALLBACK |
| 3.1.3.1 | LiveEngine | LiveEngine | map the scroll mode VOICE to the session phase LIVE but start the ASR first (internal) | — | self |  | HELD commits no phase (A-F07-112); the phase LIVE is committed only after the ASR runs (A-SP-55); Output: LiveEngine = Session LIVE |
| 3.1.3.2 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | suspend call of LiveEngine with the limit of 2 seconds, AsrConfig with its default values (A-SP-55); this engine does not call it |
| 3.1.3.2.1 | AsrEngine | TeleprompterEngine | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default (collector registered in INIT), state LISTENING, queued into the engine loop |
| 3.1.3.3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, LIVE after the ASR is running |
| 3.1.3.4 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase LIVE through the holder, the only writer (A-SP-48) |
| 3.1.3.4.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase LIVE |
| 3.1.3.4.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase LIVE with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; LIVE leaves the fixed pace only through the ASR state LISTENING (A-F07-211) |
| 3.1.4 | — | — | — | — | — | end |  |
| 4 | TeleprompterEngine | TeleprompterEngine | take the ASR state LISTENING from the input queue while the voice request is pending (internal) | — | self | alt [the ASR state is LISTENING and the voice request is pending] | thread=Dispatchers.Default, A-F07-207: the engine leaves the fixed pace only when the ASR runs |
| 4.1 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.cancel() | — → Unit | sync |  | the timer stops after the ASR is running, 0 sentences scrolled at the switch |
| 4.2 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 4.3 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the 3-second count starts at the return to LIVE |
| 4.4 | TeleprompterEngine | TeleprompterEngine | set the run Following and keep the scroll mode VOICE already published, clear voicePending, cancel the request timer, keep the cursor at the start of sentence 2 (internal) | — | self |  | Output: TeleprompterEngine = Following, cursor sentence 2 after 0 syllables, the next alignment starts from the start of sentence 2; the position is unchanged and StateFlow does not emit |
| 4.5 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, voicePending = false, the pace controls are hidden |
| 4.6 | — | — | — | — | — | end |  |
| 5 | TeleprompterPresenter | TeleprompterPresenter | reduce the status into TeleprompterUiState: no pace controls, the voice choice enabled again, sentence 2 stays current (internal) | — | self |  | thread=Main |
| 5.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 0 sentences scrolled at the switch |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Do Not Propose Fallback When the Third Error Arrives After 60 Seconds

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_005<br>
**Description:** Two ASR errors arrived at 0 s and 30 s. The third error arrives at 61 s, so the error at 0 s is 61 seconds old and outside the window. The count is 2, no proposal is displayed and the session stays LIVE. Trigger: System

| Step | TeleprompterPresenter | TeleprompterEngine | AsrErrorWindow | AsrEngine | TimeSource |
| --- | --- | --- | --- | --- | --- |
| Input State | — | Following, cursor sentence 2 after 5 syllables, ASR errors at 0 s and 30 s, no proposal | Count 2 in the last 60 seconds | — | — |
| 1. The third error arrives | Find no new data and emit nothing<br>*Interface: Not needed* | 1. Receive the error in the input queue<br>2. Read the monotonic time<br>3. Record the error and count the last 60 seconds<br>4. Decide not to propose<br>5. Keep the status<br>*Incoming Interface: AsrEngine.errors*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: AsrErrorWindow.record* | Return the count 2<br>*Interface: AsrErrorWindow.record* | 1. Report the error<br>2. Emit the ASR error<br>*Interface: AsrEngine.errors* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | TeleprompterUiState unchanged | Following, no proposal, session stays LIVE | Count 2 (errors at 30 s and 61 s) | — | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_005

#### Sequence: LD_ScrollFallback_UC_001_SQ_005 — Do not propose fallback when the third error arrives after 60 seconds   (Scenario: LD_ScrollFallback_UC_001_SC_EDGE_001)
Participants: P1=System · P2=TeleprompterPresenter · P3=TeleprompterEngine · P4=AsrErrorWindow · P5=AsrEngine · P6=TimeSource
Input States: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, ASR errors at 0 s and 30 s, no proposal; AsrErrorWindow = Count 2 in the last 60 seconds
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | System | AsrEngine | the ASR reports its third error, 61 seconds after the first | — | async |  | Trigger: System |
| 2.1 | AsrEngine | TeleprompterEngine | AsrEngine.errors() | — → AsrError | async |  | thread=Dispatchers.Default (collector registered in INIT), queued into the engine loop |
| 2.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic time of the error |
| 2.1.2 | TeleprompterEngine | AsrErrorWindow | AsrErrorWindow.record(nowNanos) | Long → Int | sync |  | the error at 0 s is 61 seconds old and falls out of the window, the count is 2 (A-F07-107, SRS Q16) |
| 2.1.3 | TeleprompterEngine | TeleprompterEngine | read the count: 2 errors are below the threshold of 3, so no proposal is shown (internal) | — | self | alt [the count is below 3] | Output: 0 proposals, session stays LIVE, 0 state changes |
| 2.1.3.1 | TeleprompterEngine | TeleprompterEngine | keep the status and publish nothing (internal) | — | self |  | the status is unchanged, so StateFlow does not emit; Output: TeleprompterEngine = Following, no proposal, session stays LIVE |
| 2.1.3.2 | — | — | — | — | — | end |  |
| 3 | TeleprompterPresenter | TeleprompterPresenter | no status was emitted, the TeleprompterUiState is unchanged and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: 0 proposals displayed, sentence 2 stays in the reading zone; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.5.3.2 Limit the Fixed Pace to 200 Words per Minute

###### 3.1.5.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_006<br>
**Description:** In FALLBACK the fixed pace is 190 words per minute on sentence 2. The user raises it by one step of 10. The pace becomes 200, the raise control is disabled and the scroll continues at 200, so an 8-word sentence stays 2.4 seconds. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | FixedPaceScroller | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Raise and lower controls enabled | — | — | FixedPace at 190 words per minute, sentence 2, session FALLBACK | Running on sentence 2 at 190 words per minute | — |
| 1. Raise the pace | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | 1. Receive the tap on the control<br>2. Send the gesture event to the presenter<br>3. Show 200 words per minute, disable the raise control and keep the lower control enabled, sentence 2 stays in the reading zone<br>*Incoming Interface: TeleprompterPane.render*<br>*Outgoing Interface: TeleprompterPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Set the pace to 200 and disable the raise control<br>5. Publish the new TeleprompterUiState with the pace 200 and the raise control disabled<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to raise the pace to 200<br>4. Read the monotonic time<br>5. Change the pace and rescale the remaining time<br>6. Keep the new pace<br>7. Emit the status with the pace 200<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.setWpm*<br>*Outgoing Interface: TeleprompterEngine.status* | Keep the new pace<br>*Interface: FixedPaceScroller.setWpm* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Raise control disabled, lower control enabled, sentence 2 in the reading zone | — | — | FixedPace at 200 words per minute, session stays FALLBACK | Running at 200 words per minute, remaining time rescaled | — |

###### 3.1.5.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_006

#### Sequence: LD_ScrollFallback_UC_001_SQ_006 — Limit the fixed pace to 200 words per minute   (Scenario: LD_ScrollFallback_UC_001_SC_EDGE_002)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=FixedPaceScroller · P8=TimeSource
Input States: TeleprompterPane = Raise and lower controls enabled; TeleprompterEngine = FixedPace at 190 words per minute, sentence 2, session FALLBACK; FixedPaceScroller = Running on sentence 2 at 190 words per minute
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the raise-pace control on S10 | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts at the tap |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(PACE_UP), the pane maps the tap on the raise control (a touch area of at least 64 dp x 64 dp) to PACE_UP; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture PACE_UP from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide to raise the pace by one step: the gesture is PACE_UP, the run is FixedPace and the pace 190 is below 200 (internal) | — | self | alt [the gesture is PACE_UP and the pace is below 200] | A-F07-106: range 80 to 200, step 10 |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now to rescale the remaining time |
| 3.1.2 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.setWpm(wpm, nowNanos) | Int, Long → Unit | sync |  | the pace 200 and the remaining time of sentence 2 rescaled, 8 words x 60 / 200 = 2.4 seconds per sentence |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | set the pace 200 and keep the run FixedPace, the cursor and the phase FALLBACK (internal) | — | self |  | Output: TeleprompterEngine = pace 200 words per minute, the raise step is no longer possible |
| 3.1.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, pace 200 |
| 3.1.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status into TeleprompterUiState: pace 200, raise control disabled because 200 is the maximum (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, within 200 ms after the tap; Output: TeleprompterPane = Raise control disabled, lower control enabled, sentence 2 in the reading zone |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Stay in Fixed-Pace Scrolling When the ASR Does Not Start on Return

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScrollFallback_UC_001_SQ_007<br>
**Description:** The user selected to follow the voice again and LiveEngine requested the ASR start. The ASR does not start within 2 seconds. LiveEngine stops the late start and keeps FALLBACK, the teleprompter withdraws its request when the ASR state is FAILED, keeps scrolling at 120 words per minute and displays one notice. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | LiveEngine | TeleprompterEngine | AsrEngine |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Session FALLBACK | FixedPace at 120 words per minute, sentence 2, session FALLBACK | Stopped, microphone available |
| 1. Choose to follow the voice and wait for the ASR | — | 1. Receive the tap on the choice<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status with the pending flag<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Receive the position with the scroll mode VOICE<br>2. Start the ASR (at most 2 seconds)<br>3. Stop the late start and keep the phase FALLBACK<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: AsrEngine.start*<br>*Outgoing Interface: AsrEngine.stop* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to ask for the voice and keep the fixed pace running<br>4. Mark the voice request as pending and start the request timer<br>5. Emit the status with the pending flag<br>6. Emit the position with the scroll mode VOICE as the request<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | 1. Do not return a result within 2 seconds<br>2. Stop the late start when LiveEngine asks<br>3. Publish the state FAILED<br>*Incoming Interface: AsrEngine.start*<br>*Incoming Interface: AsrEngine.stop*<br>*Outgoing Interface: AsrEngine.state* |
| 2. The request fails and the notice is shown | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Draw the notice that following the voice could not start, the fixed-pace scroll continues in the reading zone<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the status without the pending flag<br>2. Receive the notice<br>3. Add the notice to the state and start the display timer<br>4. Publish the new TeleprompterUiState with the notice<br>*Incoming Interface: TeleprompterEngine.status*<br>*Incoming Interface: TeleprompterEngine.notices*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the position with the scroll mode TIMER_FALLBACK again<br>2. Find the phase FALLBACK already written and change nothing<br>*Interface: TeleprompterEngine.position* | 1. Receive the ASR state FAILED in the input queue<br>2. Withdraw the request and clear the pending flag<br>3. Keep the fixed pace and prepare the notice<br>4. Emit the status without the pending flag<br>5. Emit the notice that following the voice could not start<br>6. Emit the position with the scroll mode TIMER_FALLBACK<br>*Incoming Interface: AsrEngine.state*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.notices*<br>*Outgoing Interface: TeleprompterEngine.position* | — |
| 3. The notice is removed | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Remove the notice, the fixed-pace scroll continues in the reading zone<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Clear the notice after 5 seconds<br>2. Remove the notice from the state<br>3. Publish the new TeleprompterUiState without the notice<br>*Interface: TeleprompterPresenter.state* | — | — | — |
| → Output State | — | Notice that following the voice could not start, then removed | — | Notice shown once and removed after 5 seconds | Session FALLBACK, ASR not running after the late start is stopped by LiveEngine | FixedPace at 120 words per minute, session stays FALLBACK, 0 sentences skipped, voicePending = false | Not running (state FAILED) |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_001_SQ_007

#### Sequence: LD_ScrollFallback_UC_001_SQ_007 — Stay in fixed-pace scrolling when the ASR does not start on return   (Scenario: LD_ScrollFallback_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=LiveEngine · P8=AsrEngine
Input States: TeleprompterEngine = FixedPace at 120 words per minute, sentence 2, session FALLBACK; AsrEngine = Stopped, start requested 2 seconds ago, no text delivered; LiveEngine = Session FALLBACK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the follow-the-voice choice on S10 | — | async |  | Trigger: Touch, thread=Main, the 2-second limit starts at the request (LiveEngine starts the ASR) |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(CHOOSE_VOICE), the pane maps the tap on the choice (a touch area of at least 64 dp x 64 dp) to CHOOSE_VOICE; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture CHOOSE_VOICE from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide to ask for the voice: the gesture is CHOOSE_VOICE, the run is FixedPace or FixedPacePaused and no voice request is pending (internal) | — | self | alt [the gesture is CHOOSE_VOICE, the run is FixedPace or FixedPacePaused and no voice request is pending] | A-F07-111, A-F07-207 |
| 3.1.1 | TeleprompterEngine | TeleprompterEngine | mark the voice request as pending, keep the run FixedPace and the pace timer, start the request timer of 2,4 seconds in a child coroutine that only sends its signal into the queue (internal) | — | self |  | Output: TeleprompterEngine = FixedPace with a pending voice request, the input loop and the fixed pace keep running |
| 3.1.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, voicePending = true |
| 3.1.3 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode VOICE, a request while the phase is FALLBACK |
| 3.1.3.1 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | suspend call of LiveEngine with the limit of 2 seconds, AsrConfig with its default values; no result arrives (A-SP-55) |
| 3.1.3.2 | LiveEngine | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | LiveEngine cancels the start that may still complete late, so the ASR does not run behind FALLBACK; the phase stays FALLBACK and LIVE is not committed (A-SP-29, A-SP-55); this engine does not call it |
| 3.1.3.2.1 | AsrEngine | TeleprompterEngine | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default (collector registered in INIT), state FAILED because the start failed or ran out after 2 seconds |
| 3.1.4 | — | — | — | — | — | end |  |
| 4 | TeleprompterEngine | TeleprompterEngine | take the ASR state FAILED from the input queue while the voice request is pending (internal) | — | self | alt [the ASR state is FAILED or the request timer signals, and the voice request is pending] | thread=Dispatchers.Default, SRS Q4: the session stays FALLBACK and the fixed pace is not interrupted; the timer of 2,4 seconds covers a start that reports no state (design budget) |
| 4.1 | TeleprompterEngine | TeleprompterEngine | withdraw the request: clear voicePending, cancel the request timer, keep the run FixedPace, the pace 120 and the phase FALLBACK, queue the notice ASR_START_FAILED (internal) | — | self |  | Output: TeleprompterEngine = FixedPace, session stays FALLBACK, 0 changes to LIVE, 0 sentences skipped |
| 4.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE, voicePending = false |
| 4.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.notices() | — → TeleprompterNotice | async |  | thread=Main (collector registered in INIT), notice ASR_START_FAILED, emitted once |
| 4.4 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode TIMER_FALLBACK again: the request is withdrawn and the phase FALLBACK already equals the mode, so LiveEngine changes nothing |
| 4.5 | — | — | — | — | — | end |  |
| 5 | TeleprompterPresenter | TeleprompterPresenter | reduce the notice into TeleprompterUiState: notice ASR_START_FAILED and start the 5-second display timer (internal) | — | self |  | thread=Main |
| 5.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 5.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 5.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, within 500 ms after the 2-second limit (SRS Q13) |
| 6 | TeleprompterPresenter | TeleprompterPresenter | the 5-second display timer of the notice runs out and the notice is cleared (internal) | — | self |  | thread=Main, the timer belongs to the presenter (A-F07-117), notices displayed = 1 |
| 7 | TeleprompterPresenter | TeleprompterPresenter | reduce the cleared notice into TeleprompterUiState without the notice (internal) | — | self |  | thread=Main; Output: TeleprompterPresenter = Notice shown once and removed after 5 seconds |
| 7.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 7.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 7.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 7.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, the fixed pace keeps scrolling, the user may try again; Output: TeleprompterPane = Notice that following the voice could not start, then removed |

---

### 3.1.6 ScrollFallback – Control Reading by Touch

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScrollFallback_UC_002<br>
**Description:** The SW shall let the user step the teleprompter back or forward by one sentence by tapping the upper or lower half of the screen, and pause or resume it by tapping and holding, in LIVE, PAUSED_MANUAL and FALLBACK state.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Step Forward One Sentence by Tapping the Lower Half

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_001<br>
**Description:** The seller taps the lower half of the screen while the teleprompter follows the voice at sentence 2 after 5 syllables. The reading position moves to the start of sentence 3, which scrolls into the reading zone within 200 ms, and the session stays LIVE. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Script drawn, sentence 2 in the reading zone, no panic button under the tap | — | — | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | — |
| 1. Tap the lower half | — | 1. Receive the tap<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the position<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Read the monotonic time<br>4. Step the reading position forward by one sentence<br>5. Move the cursor to the start of sentence 3<br>6. Restart the Smart Pause window<br>7. Emit the position of sentence 3<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.step*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return AlignResult at the start of sentence 3<br>*Interface: ScriptAligner.step* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Scroll on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentences 1 and 2 as read and sentence 3 as current<br>2. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — |
| → Output State | — | Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view | — | — | Following, cursor sentence 3 after 0 syllables, 1 sentence scrolled | Window restarted at the step | — | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_001

#### Sequence: LD_ScrollFallback_UC_002_SQ_001 — Step forward one sentence by tapping the lower half   (Scenario: LD_ScrollFallback_UC_002_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone, no panic button under the tap; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the lower half of the screen, below the horizontal middle line and not on a panic button | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts at the tap |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(STEP_FORWARD), the pane maps a tap below the middle line to STEP_FORWARD; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture STEP_FORWARD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | thread=Dispatchers.Default, the cursor is clamped at the first and the last sentence, no ASR text is needed |
| 3.3 | TeleprompterEngine | TeleprompterEngine | accept the result: cursor = start of sentence 3, drop the text in flight (internal) | — | self | alt [the cursor moved] | BR-006: a manual step is the only way the cursor goes back, the next alignment starts here (A-F07-110) |
| 3.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | a manual step counts as activity, the 3-second window restarts; Output: SmartPauseMonitor = Window restarted at the step |
| 3.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 3.3.3 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, sentence 3 in the reading zone within 200 ms after the tap (A-F07-114); Output: TeleprompterPane = Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Step Back One Sentence by Tapping the Upper Half

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_002<br>
**Description:** The seller taps the upper half of the screen while the teleprompter follows the voice at sentence 2 after 5 syllables. The reading position goes back to the start of sentence 1, the only way the cursor goes back, and sentence 1 scrolls into the reading zone within 200 ms. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Script drawn, sentence 2 in the reading zone, no panic button under the tap | — | — | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | — |
| 1. Tap the upper half | — | 1. Receive the tap<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the position<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Read the monotonic time<br>4. Step the reading position back by one sentence<br>5. Move the cursor to the start of sentence 1<br>6. Restart the Smart Pause window<br>7. Emit the position of sentence 1<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.step*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return AlignResult at the start of sentence 1<br>*Interface: ScriptAligner.step* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Scroll back on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 1 into the reading zone in #FFFFFF with no sentence above it<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentence 1 as current and no sentence as read<br>2. Publish the new TeleprompterUiState with sentence 1 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — |
| → Output State | — | Sentence 1 in the reading zone in #FFFFFF, no sentence shown as read | — | — | Following, cursor sentence 1 after 0 syllables, 1 sentence scrolled backward | Window restarted at the step | — | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_002

#### Sequence: LD_ScrollFallback_UC_002_SQ_002 — Step back one sentence by tapping the upper half   (Scenario: LD_ScrollFallback_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone, no panic button under the tap; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap the upper half of the screen, above the horizontal middle line and not on a panic button | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts at the tap |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(STEP_BACK), the pane maps a tap above the middle line to STEP_BACK; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture STEP_BACK from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | thread=Dispatchers.Default, the cursor is clamped at the first and the last sentence, no ASR text is needed |
| 3.3 | TeleprompterEngine | TeleprompterEngine | accept the result: cursor = start of sentence 1, drop the text in flight (internal) | — | self | alt [the cursor moved] | BR-006: a manual step is the only way the cursor goes back, the next alignment starts here (A-F07-110) |
| 3.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | a manual step counts as activity, the 3-second window restarts; Output: SmartPauseMonitor = Window restarted at the step |
| 3.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 3.3.3 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 1, no sentence read (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, sentence 1 in the reading zone within 200 ms after the tap (A-F07-114); Output: TeleprompterPane = Sentence 1 in the reading zone in #FFFFFF, no sentence shown as read |

##### 3.1.6.2.2 Pause the Teleprompter by Tap-and-Hold in LIVE

###### 3.1.6.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_003<br>
**Description:** The seller taps and holds the screen for at least 500 ms while the teleprompter follows the voice at sentence 2 after 5 syllables. The session moves to PAUSED_MANUAL within 200 ms, sentence 2 is held and the ASR keeps running, so a text that completes sentence 2 does not scroll. Trigger: Touch

| Step | TeleprompterPane | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | AsrEngine | SessionRepository | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Script drawn, sentence 2 in the reading zone | — | Session LIVE | Following, cursor sentence 2 after 5 syllables, session LIVE | — | — | — | Phase LIVE | — | — |
| 1. Tap and hold | 1. Receive the hold<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Find no visible change and emit nothing<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Receive the position<br>2. Decide the phase change<br>3. Commit the phase PAUSED_MANUAL<br>4. Publish the committed phase<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to pause by the user<br>4. Stop the 3-second window<br>5. Hold the current sentence<br>6. Emit the status HELD<br>7. Emit the position with the scroll mode MANUAL<br>8. Receive the phase<br>9. Ignore the echo of the own request<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | — | — | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | — |
| 2. Speak while paused | — | Find no new data and emit nothing<br>*Interface: Not needed* | — | 1. Receive the text in the input queue<br>2. Read the monotonic time<br>3. Align the text from the current cursor<br>4. Drop the alignment result during the pause<br>5. Keep the held position<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.align* | — | Return the AlignResult: cursor sentence 3 after 0 syllables, completed sentence 2, 3 consecutive syllables<br>*Interface: ScriptAligner.align* | 1. Recognize the speech<br>2. Emit the partial text "sản phẩm mới", the last 3 unread syllables of sentence 2<br>*Interface: AsrEngine.partials* | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | TeleprompterUiState unchanged | Session PAUSED_MANUAL within 200 ms | Held by the user, cursor sentence 2 after 5 syllables, ASR running | — | — | — | Phase PAUSED_MANUAL | — | — |

###### 3.1.6.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_003

#### Sequence: LD_ScrollFallback_UC_002_SQ_003 — Pause the teleprompter by tap-and-hold in LIVE   (Scenario: LD_ScrollFallback_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=TeleprompterPane · P3=TeleprompterPresenter · P4=LiveEngine · P5=TeleprompterEngine · P6=SmartPauseMonitor · P7=ScriptAligner · P8=AsrEngine · P9=SessionRepository · P10=LiveStateHolder · P11=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone; LiveEngine = Session LIVE; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; SessionRepository = Phase LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap and hold the screen for at least 500 ms | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts when the hold reaches 500 ms |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(TOGGLE_HOLD), the pane maps a hold of at least 500 ms, measured by the pane pointer-input timer, to TOGGLE_HOLD; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture TOGGLE_HOLD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is Following, so pause the reading (internal) | — | self | alt [the run is Following or SmartPaused] | A-F07-113, SRS Q2 |
| 3.1.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | the window is not needed while the reading is paused |
| 3.1.2 | TeleprompterEngine | TeleprompterEngine | set the run Held and the scroll mode MANUAL, keep the cursor, the ASR keeps running (internal) | — | self |  | Output: TeleprompterEngine = Held, cursor unchanged, ASR and Guardian keep running |
| 3.1.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run HELD, no visible change on the pane |
| 3.1.4 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode MANUAL |
| 3.1.4.1 | LiveEngine | LiveEngine | map the scroll mode MANUAL to the session phase PAUSED_MANUAL (internal) | — | self |  | HELD commits no phase (A-F07-112) |
| 3.1.4.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, PAUSED_MANUAL within 200 ms |
| 3.1.4.3 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase PAUSED_MANUAL through the holder, the only writer (A-SP-48) |
| 3.1.4.3.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase PAUSED_MANUAL |
| 3.1.4.3.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase PAUSED_MANUAL with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; a phase that no request produced matters only as PAUSED_INTERRUPTED, ENDED, or LIVE after an interruption (A-F07-211) |
| 3.1.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status HELD: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone, 0 sentences scrolled |
| 5 | User | AsrEngine | say "sản phẩm mới" while the session is paused | — | async |  | Trigger: Voice, the microphone and the ASR keep running |
| 5.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | thread=Dispatchers.Default (collector registered in INIT), the text is queued into the engine loop, the 500 ms budget starts when the result is received |
| 5.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 5.1.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | thread=Dispatchers.Default, windowed alignment from the current cursor (F05), the cursor of the result only moves forward |
| 5.1.3 | TeleprompterEngine | TeleprompterEngine | read the result: the run is Held by the user, so the result is dropped and the cursor stays (internal) | — | self | alt [the run is Held by the user] | A-F07-113, SRS Q2: the pause keeps the position, texts received during the pause are not applied afterwards |
| 5.1.3.1 | TeleprompterEngine | TeleprompterEngine | keep the cursor at sentence 2 after 5 syllables and emit nothing (internal) | — | self |  | Output: 0 sentences scrolled while PAUSED_MANUAL, the ASR keeps delivering text |
| 5.1.3.2 | — | — | — | — | — | end |  |
| 6 | TeleprompterPresenter | TeleprompterPresenter | no position or status was emitted, the TeleprompterUiState is unchanged and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone, 0 sentences scrolled; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.6.2.3 Resume the Teleprompter by Tap-and-Hold in PAUSED_MANUAL

###### 3.1.6.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_004<br>
**Description:** The session is in PAUSED_MANUAL with sentence 2 held. The seller taps and holds the screen for at least 500 ms. The session returns to LIVE within 200 ms and the teleprompter follows the voice from sentence 2 after 5 syllables, without applying the speech of the pause. Trigger: Touch

| Step | TeleprompterPane | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | SessionRepository | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Script drawn, sentence 2 in the reading zone | — | Session PAUSED_MANUAL | Held by the user, cursor sentence 2 after 5 syllables, session PAUSED_MANUAL | — | Phase PAUSED_MANUAL | — | — |
| 1. Tap and hold again | 1. Receive the hold<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Find no visible change and emit nothing<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Receive the position<br>2. Decide the phase change<br>3. Commit the phase LIVE<br>4. Publish the committed phase<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to resume by the user<br>4. Read the monotonic time<br>5. Restart the Smart Pause window<br>6. Resume following the voice from the held sentence<br>7. Emit the status FOLLOWING<br>8. Emit the position with the scroll mode VOICE<br>9. Receive the phase<br>10. Ignore the echo of the own request<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | TeleprompterUiState unchanged | Session LIVE within 200 ms | Following, cursor sentence 2 after 5 syllables, 0 sentences scrolled at the resume | — | Phase LIVE | — | — |

###### 3.1.6.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_004

#### Sequence: LD_ScrollFallback_UC_002_SQ_004 — Resume the teleprompter by tap-and-hold in PAUSED_MANUAL   (Scenario: LD_ScrollFallback_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=TeleprompterPane · P3=TeleprompterPresenter · P4=LiveEngine · P5=TeleprompterEngine · P6=SmartPauseMonitor · P7=SessionRepository · P8=LiveStateHolder · P9=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone; LiveEngine = Session PAUSED_MANUAL; TeleprompterEngine = Held by the user, cursor sentence 2 after 5 syllables, session PAUSED_MANUAL; SessionRepository = Phase PAUSED_MANUAL
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap and hold the screen for at least 500 ms | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts when the hold reaches 500 ms |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(TOGGLE_HOLD), the pane maps a hold of at least 500 ms, measured by the pane pointer-input timer, to TOGGLE_HOLD; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture TOGGLE_HOLD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is Held by the user, so resume the reading (internal) | — | self | alt [the run is Held by the user] | A-F07-113 |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.1.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the window counts from the resume (SRS 2.3, SM scroll row 4) |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | set the run Following and the scroll mode VOICE, keep the cursor; the texts received during the pause were dropped and are not applied (internal) | — | self |  | Output: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, 0 sentences scrolled |
| 3.1.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, no visible change on the pane |
| 3.1.5 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode VOICE |
| 3.1.5.1 | LiveEngine | LiveEngine | map the scroll mode VOICE to the session phase LIVE (internal) | — | self |  | HELD commits no phase (A-F07-112) |
| 3.1.5.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, LIVE within 200 ms |
| 3.1.5.3 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase LIVE through the holder, the only writer (A-SP-48) |
| 3.1.5.3.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase LIVE |
| 3.1.5.3.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase LIVE with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; a phase that no request produced matters only as PAUSED_INTERRUPTED, ENDED, or LIVE after an interruption (A-F07-211) |
| 3.1.6 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status FOLLOWING: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 in #FFFFFF in the reading zone, sentence 1 scrolled out of view, 0 sentences scrolled at the resume; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.6.2.4 Pause the Fixed-Pace Scroll by Tap-and-Hold in FALLBACK

###### 3.1.6.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_ALTERNATE_004<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_005<br>
**Description:** In FALLBACK the fixed pace runs at 120 words per minute on sentence 2, 1.0 second shown. The seller taps and holds for at least 500 ms. The pace timer pauses within 200 ms and keeps the remaining 3.0 seconds, and the session stays FALLBACK with no step to PAUSED_MANUAL. Trigger: Touch

| Step | TeleprompterPane | TeleprompterPresenter | TeleprompterEngine | FixedPaceScroller | TimeSource |
| --- | --- | --- | --- | --- | --- |
| Input State | Script drawn, sentence 2 in the reading zone, pace controls shown | — | FixedPace at 120 words per minute, sentence 2, session FALLBACK | Running on sentence 2, 1.0 second shown | — |
| 1. Tap and hold | 1. Receive the hold<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Find no visible change and emit nothing<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to pause the fixed pace<br>4. Read the monotonic time<br>5. Pause the pace timer and keep the remaining time<br>6. Pause without leaving FALLBACK<br>7. Emit the status FIXED_PACE_PAUSED<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.pause*<br>*Outgoing Interface: TeleprompterEngine.status* | Keep the remaining time<br>*Interface: FixedPaceScroller.pause* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | TeleprompterUiState unchanged | FixedPacePaused, sentence 2, 120 words per minute, session stays FALLBACK, 0 phase commits | Paused with 3.0 seconds left | — |

###### 3.1.6.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_005

#### Sequence: LD_ScrollFallback_UC_002_SQ_005 — Pause the fixed-pace scroll by tap-and-hold in FALLBACK   (Scenario: LD_ScrollFallback_UC_002_SC_ALTERNATE_004)
Participants: P1=User · P2=TeleprompterPane · P3=TeleprompterPresenter · P4=TeleprompterEngine · P5=FixedPaceScroller · P6=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone, pace controls shown; TeleprompterEngine = FixedPace at 120 words per minute, sentence 2, session FALLBACK; FixedPaceScroller = Running on sentence 2, 1.0 second shown
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap and hold the screen for at least 500 ms | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts when the hold reaches 500 ms |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(TOGGLE_HOLD), the pane maps a hold of at least 500 ms, measured by the pane pointer-input timer, to TOGGLE_HOLD; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture TOGGLE_HOLD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is FixedPace, so pause the scroll (internal) | — | self | alt [the run is FixedPace] | A-F07-113: in FALLBACK the pause is a sub-state, there is no step to PAUSED_MANUAL |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now to keep the remaining time of the sentence |
| 3.1.2 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.pause(nowNanos) | Long → Unit | sync |  | keeps the remaining 3.0 seconds of sentence 2 (1.0 second was shown) |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | set the run FixedPacePaused, keep the scroll mode TIMER_FALLBACK and the phase FALLBACK (internal) | — | self |  | Output: TeleprompterEngine = FixedPacePaused, session stays FALLBACK, 0 phase commits |
| 3.1.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE_PAUSED |
| 3.1.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status FIXED_PACE_PAUSED: the pace controls stay drawn, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone, 0 sentences scrolled during the pause; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.6.2.5 Resume the Fixed-Pace Scroll by Tap-and-Hold in FALLBACK

###### 3.1.6.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_ScrollFallback_UC_002_SC_ALTERNATE_005<br>
**Sequence ID:** LD_ScrollFallback_UC_002_SQ_006<br>
**Description:** In FALLBACK the fixed pace is paused on sentence 2 with 1.0 second already shown. The seller taps and holds for at least 500 ms. The timer resumes within 200 ms at 120 words per minute and sentence 3 scrolls in after the remaining 3.0 seconds. Trigger: Touch

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | FixedPaceScroller | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Script drawn, sentence 2 in the reading zone, pace controls shown | — | — | FixedPacePaused, sentence 2, 120 words per minute, session FALLBACK | Paused with 3.0 seconds left for sentence 2 | — |
| 1. Tap and hold | — | 1. Receive the hold<br>2. Send the gesture event to the presenter<br>*Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the status<br>4. Find no visible change and emit nothing<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Decide to resume the fixed pace<br>4. Read the monotonic time<br>5. Resume the pace timer with the remaining time<br>6. Resume without leaving FALLBACK<br>7. Emit the status FIXED_PACE<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: FixedPaceScroller.resume*<br>*Outgoing Interface: TeleprompterEngine.status* | Continue the timer<br>*Interface: FixedPaceScroller.resume* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. The remaining time runs out | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the position<br>2. Mark sentences 1 and 2 as read and sentence 3 as current<br>3. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterPresenter.state* | 1. Receive the advance in the input queue<br>2. Decide to scroll the next sentence<br>3. Move the current sentence to sentence 3<br>4. Emit the position of sentence 3<br>*Incoming Interface: FixedPaceScroller.advances*<br>*Outgoing Interface: TeleprompterEngine.position* | 1. Run the remaining time out<br>2. Emit the index of the next sentence<br>*Interface: FixedPaceScroller.advances* | — |
| → Output State | — | Sentence 3 in the reading zone in #FFFFFF | — | — | FixedPace, sentence 3 after the remaining 3.0 seconds, session stays FALLBACK | Running at 120 words per minute | — |

###### 3.1.6.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScrollFallback_UC_002_SQ_006

#### Sequence: LD_ScrollFallback_UC_002_SQ_006 — Resume the fixed-pace scroll by tap-and-hold in FALLBACK   (Scenario: LD_ScrollFallback_UC_002_SC_ALTERNATE_005)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=FixedPaceScroller · P8=TimeSource
Input States: TeleprompterPane = Script drawn, sentence 2 in the reading zone, pace controls shown; TeleprompterEngine = FixedPacePaused, sentence 2, 120 words per minute, session FALLBACK; FixedPaceScroller = Paused with 3.0 seconds left for sentence 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, collectors registered |
| 2 | User | TeleprompterPane | tap and hold the screen for at least 500 ms | — | async |  | Trigger: Touch, thread=Main, the 200 ms budget starts when the hold reaches 500 ms |
| 2.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(TOGGLE_HOLD), the pane maps a hold of at least 500 ms, measured by the pane pointer-input timer, to TOGGLE_HOLD; panic buttons take their own touches first (A-F07-114) |
| 2.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture TOGGLE_HOLD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is FixedPacePaused, so resume the scroll (internal) | — | self | alt [the run is FixedPacePaused] | A-F07-113 |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the remaining time |
| 3.1.2 | TeleprompterEngine | FixedPaceScroller | FixedPaceScroller.resume(nowNanos) | Long → Unit | sync |  | continues with the remaining 3.0 seconds at the same pace of 120 words per minute |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | set the run FixedPace, keep the scroll mode TIMER_FALLBACK and the phase FALLBACK (internal) | — | self |  | Output: TeleprompterEngine = FixedPace, session stays FALLBACK, 0 transitions to LIVE |
| 3.1.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FIXED_PACE |
| 3.1.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status FIXED_PACE: the pace controls stay drawn, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone, 0 sentences skipped |
| 5 | FixedPaceScroller | FixedPaceScroller | the remaining 3.0 seconds of sentence 2 run out, 4.0 seconds in total without the time paused (internal) | — | self |  | thread=Dispatchers.Default timer coroutine of the scroller |
| 5.1 | FixedPaceScroller | TeleprompterEngine | FixedPaceScroller.advances() | — → Int | async |  | thread=Dispatchers.Default (collector registered in INIT), the index of sentence 3, queued into the engine loop |
| 6 | TeleprompterEngine | TeleprompterEngine | take the advance from the input queue while the run is FixedPace (internal) | — | self | alt [the advance index is the cursor + 1, the run is FixedPace and a next sentence exists] | thread=Dispatchers.Default; a stale advance (index not equal to the cursor + 1) or an advance in FixedPacePaused is dropped (A-F07-210) |
| 6.1 | TeleprompterEngine | TeleprompterEngine | set the cursor to sentence 3 after 0 syllables, keep FixedPace and the phase FALLBACK (internal) | — | self |  | Output: sentence 3 is current, 0 sentences skipped, session stays FALLBACK |
| 6.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main, mode TIMER_FALLBACK, the pane update continues in the next top-level row |
| 6.3 | — | — | — | — | — | else [the advance is stale, or it is the end signal after the last sentence] |  |
| 6.4 | TeleprompterEngine | TeleprompterEngine | drop a stale advance; on the end signal (index = sentence count) keep the last sentence in the reading zone, mark the script finished and arm no timer (internal) | — | self |  | A-F07-210, SRS Q1: Output: 0 sentences scrolled by a stale advance, no index outside the list |
| 6.5 | — | — | — | — | — | end |  |
| 7 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 7.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 7.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 7.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 7.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 500 ms (p95) after the advance signal; Output: TeleprompterPane = Sentence 3 in the reading zone in #FFFFFF |

#### 3.1.6.3 Edge Scenario

*None defined.*

#### 3.1.6.4 Exception Scenario

*None defined.*

---

### 3.1.7 HandsFree – Control Reading With Headset or Remote Keys

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_HandsFree_UC_001<br>
**Description:** The SW shall let the user step the teleprompter by one sentence, and pause or resume it, with the media keys of a paired Bluetooth headset or remote, and with the volume keys when the user has turned that option on.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Step Forward One Sentence With the Next Key of a Bluetooth Remote

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_001<br>
**Description:** A Bluetooth remote is paired and S10 is in the foreground with sentence 2 after 5 syllables. The seller presses Next. The app receives the media button, the position moves to the start of sentence 3, which is in the reading zone within 200 ms (p95) of the key event. Trigger: MediaKey

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | MediaKeyHandler | TimeSource | MediaSession |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | Activated by the teleprompter start | — | Active, the remote is paired and connected |
| 1. Press Next on the remote | — | — | — | Receive the position<br>*Interface: TeleprompterEngine.position* | 1. Receive the key event in the input queue<br>2. Map the media key to a command<br>3. Read the monotonic time<br>4. Step the reading position forward by one sentence<br>5. Move the cursor to the start of sentence 3<br>6. Restart the Smart Pause window<br>7. Emit the position of sentence 3<br>*Incoming Interface: MediaKeyHandler.keys*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.step*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return AlignResult at the start of sentence 3<br>*Interface: ScriptAligner.step* | 1. Receive the intent<br>2. Decode the key code<br>3. Emit the key event NEXT<br>*Incoming Interface: MediaSession.onMediaButtonEvent*<br>*Outgoing Interface: MediaKeyHandler.keys* | Return the time<br>*Interface: TimeSource.elapsedNanos* | 1. Deliver the media key to the active session<br>2. Deliver the media button intent<br>*Interface: MediaSession.onMediaButtonEvent* |
| 2. Scroll on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentences 1 and 2 as read and sentence 3 as current<br>2. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — | — |
| → Output State | — | Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view | — | — | Following, cursor sentence 3 after 0 syllables, 1 sentence scrolled, session stays LIVE | Window restarted at the step | — | — | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_001

#### Sequence: LD_HandsFree_UC_001_SQ_001 — Step forward one sentence with the Next key of a Bluetooth remote   (Scenario: LD_HandsFree_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=MediaKeyHandler · P10=TimeSource · P11=MediaSession
Input States: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences; MediaKeyHandler = Activated by the teleprompter start; MediaSession = Active, the remote is paired and connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, MediaSession active |
| 2 | User | MediaSession | press the Next key on the Bluetooth headset or remote | — | async |  | Trigger: MediaKey, the Bluetooth link (AVRCP or HID) delivers the key to the system |
| 2.1 | MediaSession | MediaKeyHandler | MediaSession.onMediaButtonEvent(mediaButtonIntent) | Intent → Boolean | async |  | thread=Main (framework callback), the 200 ms budget starts when the app receives the event |
| 2.1.1 | MediaKeyHandler | MediaKeyHandler | decode the KeyEvent of the intent: KEYCODE_MEDIA_NEXT gives NEXT (internal) | — | self |  | thread=Main, only ACTION_DOWN with repeatCount 0 is decoded, ACTION_UP and repeats are dropped, the callback returns true for DOWN and UP of a handled key so the system does not pass it on (A-F07-203) |
| 2.1.2 | MediaKeyHandler | TeleprompterEngine | MediaKeyHandler.keys() | — → MediaKeyEvent | async |  | thread=Dispatchers.Default (collector registered in INIT), the event is queued into the engine loop |
| 3 | TeleprompterEngine | TeleprompterEngine | take the key event from the input queue and map NEXT to the step forward (internal) | — | self |  | thread=Dispatchers.Default, A-F07-115 |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | thread=Dispatchers.Default, the cursor is clamped at the first and the last sentence, no ASR text is needed |
| 3.3 | TeleprompterEngine | TeleprompterEngine | accept the result: cursor = start of sentence 3, drop the text in flight (internal) | — | self | alt [the cursor moved] | BR-006: a manual step is the only way the cursor goes back, the next alignment starts here (A-F07-110); Output: TeleprompterEngine = Following, cursor sentence 3 after 0 syllables, 1 sentence scrolled, session stays LIVE |
| 3.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | a manual step counts as activity, the 3-second window restarts; Output: SmartPauseMonitor = Window restarted at the step |
| 3.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 3.3.3 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 200 ms (p95) from the key event received by the app, at least 100 presses per reference device (A-F07-115); Output: TeleprompterPane = Sentence 3 in the reading zone in #FFFFFF, sentences 1 and 2 scrolled out of view |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Step Back One Sentence With the Previous Key

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_002<br>
**Description:** A Bluetooth remote is paired and S10 is in the foreground with sentence 2 after 5 syllables. The seller presses Previous. The position goes back to the start of sentence 1, which is in the reading zone within 200 ms, and the session stays LIVE. Trigger: MediaKey

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | MediaKeyHandler | TimeSource | MediaSession |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | Activated by the teleprompter start | — | Active, the remote is paired and connected |
| 1. Press Previous on the remote | — | — | — | Receive the position<br>*Interface: TeleprompterEngine.position* | 1. Receive the key event in the input queue<br>2. Map the media key to a command<br>3. Read the monotonic time<br>4. Step the reading position back by one sentence<br>5. Move the cursor to the start of sentence 1<br>6. Restart the Smart Pause window<br>7. Emit the position of sentence 1<br>*Incoming Interface: MediaKeyHandler.keys*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.step*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return AlignResult at the start of sentence 1<br>*Interface: ScriptAligner.step* | 1. Receive the intent<br>2. Decode the key code<br>3. Emit the key event PREVIOUS<br>*Incoming Interface: MediaSession.onMediaButtonEvent*<br>*Outgoing Interface: MediaKeyHandler.keys* | Return the time<br>*Interface: TimeSource.elapsedNanos* | 1. Deliver the media key to the active session<br>2. Deliver the media button intent<br>*Interface: MediaSession.onMediaButtonEvent* |
| 2. Scroll back on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 1 into the reading zone in #FFFFFF with no sentence above it<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentence 1 as current and no sentence as read<br>2. Publish the new TeleprompterUiState with sentence 1 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — | — |
| → Output State | — | Sentence 1 in the reading zone in #FFFFFF, no sentence shown as read | — | — | Following, cursor sentence 1 after 0 syllables, 1 sentence scrolled backward | Window restarted at the step | — | — | — | — |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_002

#### Sequence: LD_HandsFree_UC_001_SQ_002 — Step back one sentence with the Previous key   (Scenario: LD_HandsFree_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=MediaKeyHandler · P10=TimeSource · P11=MediaSession
Input States: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences; MediaKeyHandler = Activated by the teleprompter start; MediaSession = Active, the remote is paired and connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, MediaSession active |
| 2 | User | MediaSession | press the Previous key on the Bluetooth headset or remote | — | async |  | Trigger: MediaKey, the Bluetooth link (AVRCP or HID) delivers the key to the system |
| 2.1 | MediaSession | MediaKeyHandler | MediaSession.onMediaButtonEvent(mediaButtonIntent) | Intent → Boolean | async |  | thread=Main (framework callback), the 200 ms budget starts when the app receives the event |
| 2.1.1 | MediaKeyHandler | MediaKeyHandler | decode the KeyEvent of the intent: KEYCODE_MEDIA_PREVIOUS gives PREVIOUS (internal) | — | self |  | thread=Main, only ACTION_DOWN with repeatCount 0 is decoded, ACTION_UP and repeats are dropped, the callback returns true for DOWN and UP of a handled key so the system does not pass it on (A-F07-203) |
| 2.1.2 | MediaKeyHandler | TeleprompterEngine | MediaKeyHandler.keys() | — → MediaKeyEvent | async |  | thread=Dispatchers.Default (collector registered in INIT), the event is queued into the engine loop |
| 3 | TeleprompterEngine | TeleprompterEngine | take the key event from the input queue and map PREVIOUS to the step back (internal) | — | self |  | thread=Dispatchers.Default, A-F07-115 |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | thread=Dispatchers.Default, the cursor is clamped at the first and the last sentence, no ASR text is needed |
| 3.3 | TeleprompterEngine | TeleprompterEngine | accept the result: cursor = start of sentence 1, drop the text in flight (internal) | — | self | alt [the cursor moved] | BR-006: a manual step is the only way the cursor goes back, the next alignment starts here (A-F07-110); Output: TeleprompterEngine = Following, cursor sentence 1 after 0 syllables, 1 sentence scrolled backward |
| 3.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | a manual step counts as activity, the 3-second window restarts; Output: SmartPauseMonitor = Window restarted at the step |
| 3.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 3.3.3 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 1, no sentence read (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 200 ms from the key event received by the app (assumption of the same budget as Next); Output: TeleprompterPane = Sentence 1 in the reading zone in #FFFFFF, no sentence shown as read |

##### 3.1.7.2.2 Pause the Teleprompter With the Play/Pause Key

###### 3.1.7.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_003<br>
**Description:** A Bluetooth remote is paired and S10 is in the foreground with sentence 2 after 5 syllables. The seller presses Play/Pause. The session moves to PAUSED_MANUAL within 200 ms, sentence 2 is held and the ASR keeps running. Trigger: MediaKey

| Step | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | MediaKeyHandler | SessionRepository | LiveStateHolder | MediaSession |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Session LIVE | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Activated by the teleprompter start | Phase LIVE | — | Active, the remote is paired and connected |
| 1. Press Play/Pause on the remote | 1. Receive the status<br>2. Find no visible change and emit nothing<br>*Interface: TeleprompterEngine.status* | 1. Receive the position<br>2. Decide the phase change<br>3. Commit the phase PAUSED_MANUAL<br>4. Publish the committed phase<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the key event in the input queue<br>2. Map the media key to a command<br>3. Decide to pause by the user<br>4. Stop the 3-second window<br>5. Hold the current sentence<br>6. Emit the status HELD<br>7. Emit the position with the scroll mode MANUAL<br>8. Receive the phase<br>9. Ignore the echo of the own request<br>*Incoming Interface: MediaKeyHandler.keys*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: SmartPauseMonitor.cancel*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | Cancel the window<br>*Interface: SmartPauseMonitor.cancel* | 1. Receive the intent<br>2. Decode the key code<br>3. Emit the key event PLAY_PAUSE<br>*Incoming Interface: MediaSession.onMediaButtonEvent*<br>*Outgoing Interface: MediaKeyHandler.keys* | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Deliver the media key to the active session<br>2. Deliver the media button intent<br>*Interface: MediaSession.onMediaButtonEvent* |
| → Output State | TeleprompterUiState unchanged | Session PAUSED_MANUAL within 200 ms | Held by the user, cursor sentence 2 after 5 syllables, ASR running | — | — | Phase PAUSED_MANUAL | — | — |

###### 3.1.7.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_003

#### Sequence: LD_HandsFree_UC_001_SQ_003 — Pause the teleprompter with the Play/Pause key   (Scenario: LD_HandsFree_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=TeleprompterPresenter · P3=LiveEngine · P4=TeleprompterEngine · P5=SmartPauseMonitor · P6=MediaKeyHandler · P7=SessionRepository · P8=LiveStateHolder · P9=MediaSession
Input States: LiveEngine = Session LIVE; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; MediaKeyHandler = Activated by the teleprompter start; SessionRepository = Phase LIVE; MediaSession = Active, the remote is paired and connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, MediaSession active |
| 2 | User | MediaSession | press the Play/Pause key on the Bluetooth headset or remote | — | async |  | Trigger: MediaKey, the Bluetooth link (AVRCP or HID) delivers the key to the system |
| 2.1 | MediaSession | MediaKeyHandler | MediaSession.onMediaButtonEvent(mediaButtonIntent) | Intent → Boolean | async |  | thread=Main (framework callback), the 200 ms budget starts when the app receives the event |
| 2.1.1 | MediaKeyHandler | MediaKeyHandler | decode the KeyEvent of the intent: KEYCODE_MEDIA_PLAY_PAUSE gives PLAY_PAUSE (internal) | — | self |  | thread=Main, only ACTION_DOWN with repeatCount 0 is decoded, ACTION_UP and repeats are dropped, the callback returns true for DOWN and UP of a handled key so the system does not pass it on (A-F07-203) |
| 2.1.2 | MediaKeyHandler | TeleprompterEngine | MediaKeyHandler.keys() | — → MediaKeyEvent | async |  | thread=Dispatchers.Default (collector registered in INIT), the event is queued into the engine loop |
| 3 | TeleprompterEngine | TeleprompterEngine | take the key event from the input queue and map PLAY_PAUSE to the hold toggle (internal) | — | self |  | thread=Dispatchers.Default, A-F07-115 |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is Following, so pause the reading (internal) | — | self | alt [the run is Following or SmartPaused] | A-F07-113, SRS Q2 |
| 3.1.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.cancel() | — → Unit | sync |  | the window is not needed while the reading is paused |
| 3.1.2 | TeleprompterEngine | TeleprompterEngine | set the run Held and the scroll mode MANUAL, keep the cursor, the ASR keeps running (internal) | — | self |  | Output: TeleprompterEngine = Held, cursor unchanged, ASR and Guardian keep running |
| 3.1.3 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run HELD, no visible change on the pane |
| 3.1.4 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode MANUAL |
| 3.1.4.1 | LiveEngine | LiveEngine | map the scroll mode MANUAL to the session phase PAUSED_MANUAL (internal) | — | self |  | HELD commits no phase (A-F07-112); Output: LiveEngine = Session PAUSED_MANUAL within 200 ms |
| 3.1.4.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, PAUSED_MANUAL within 200 ms |
| 3.1.4.3 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase PAUSED_MANUAL through the holder, the only writer (A-SP-48) |
| 3.1.4.3.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase PAUSED_MANUAL |
| 3.1.4.3.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase PAUSED_MANUAL with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; a phase that no request produced matters only as PAUSED_INTERRUPTED, ENDED, or LIVE after an interruption (A-F07-211) |
| 3.1.5 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status HELD: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 stays in the reading zone, 0 sentences scrolled; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.7.2.3 Resume the Teleprompter With the Play/Pause Key

###### 3.1.7.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_004<br>
**Description:** The session is in PAUSED_MANUAL with sentence 2 held and a Bluetooth remote is connected. The seller presses Play/Pause. The session returns to LIVE within 200 ms and the teleprompter follows the voice from sentence 2 after 5 syllables, without applying the speech of the pause. Trigger: MediaKey

| Step | TeleprompterPresenter | LiveEngine | TeleprompterEngine | SmartPauseMonitor | MediaKeyHandler | SessionRepository | LiveStateHolder | TimeSource | MediaSession |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Session PAUSED_MANUAL | Held by the user, cursor sentence 2 after 5 syllables, session PAUSED_MANUAL | — | Activated by the teleprompter start | Phase PAUSED_MANUAL | — | — | Active, the remote is paired and connected |
| 1. Press Play/Pause again | 1. Receive the status<br>2. Find no visible change and emit nothing<br>*Interface: TeleprompterEngine.status* | 1. Receive the position<br>2. Decide the phase change<br>3. Commit the phase LIVE<br>4. Publish the committed phase<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the key event in the input queue<br>2. Map the media key to a command<br>3. Decide to resume by the user<br>4. Read the monotonic time<br>5. Restart the Smart Pause window<br>6. Resume following the voice from the held sentence<br>7. Emit the status FOLLOWING<br>8. Emit the position with the scroll mode VOICE<br>9. Receive the phase<br>10. Ignore the echo of the own request<br>*Incoming Interface: MediaKeyHandler.keys*<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.status*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | 1. Receive the intent<br>2. Decode the key code<br>3. Emit the key event PLAY_PAUSE<br>*Incoming Interface: MediaSession.onMediaButtonEvent*<br>*Outgoing Interface: MediaKeyHandler.keys* | Return Result.success<br>*Interface: SessionRepository.updatePhase* | Keep the committed phase and provide it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | Return the time<br>*Interface: TimeSource.elapsedNanos* | 1. Deliver the media key to the active session<br>2. Deliver the media button intent<br>*Interface: MediaSession.onMediaButtonEvent* |
| → Output State | TeleprompterUiState unchanged | Session LIVE within 200 ms | Following, cursor sentence 2 after 5 syllables, 0 sentences scrolled at the resume | — | — | Phase LIVE | — | — | — |

###### 3.1.7.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_004

#### Sequence: LD_HandsFree_UC_001_SQ_004 — Resume the teleprompter with the Play/Pause key   (Scenario: LD_HandsFree_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=TeleprompterPresenter · P3=LiveEngine · P4=TeleprompterEngine · P5=SmartPauseMonitor · P6=MediaKeyHandler · P7=SessionRepository · P8=LiveStateHolder · P9=TimeSource · P10=MediaSession
Input States: LiveEngine = Session PAUSED_MANUAL; TeleprompterEngine = Held by the user, cursor sentence 2 after 5 syllables, session PAUSED_MANUAL; MediaKeyHandler = Activated by the teleprompter start; SessionRepository = Phase PAUSED_MANUAL; MediaSession = Active, the remote is paired and connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached, teleprompter started, MediaSession active |
| 2 | User | MediaSession | press the Play/Pause key on the Bluetooth headset or remote | — | async |  | Trigger: MediaKey, the Bluetooth link (AVRCP or HID) delivers the key to the system |
| 2.1 | MediaSession | MediaKeyHandler | MediaSession.onMediaButtonEvent(mediaButtonIntent) | Intent → Boolean | async |  | thread=Main (framework callback), the 200 ms budget starts when the app receives the event |
| 2.1.1 | MediaKeyHandler | MediaKeyHandler | decode the KeyEvent of the intent: KEYCODE_MEDIA_PLAY_PAUSE gives PLAY_PAUSE (internal) | — | self |  | thread=Main, only ACTION_DOWN with repeatCount 0 is decoded, ACTION_UP and repeats are dropped, the callback returns true for DOWN and UP of a handled key so the system does not pass it on (A-F07-203) |
| 2.1.2 | MediaKeyHandler | TeleprompterEngine | MediaKeyHandler.keys() | — → MediaKeyEvent | async |  | thread=Dispatchers.Default (collector registered in INIT), the event is queued into the engine loop |
| 3 | TeleprompterEngine | TeleprompterEngine | take the key event from the input queue and map PLAY_PAUSE to the hold toggle (internal) | — | self |  | thread=Dispatchers.Default, A-F07-115 |
| 3.1 | TeleprompterEngine | TeleprompterEngine | decide the toggle: the run is Held by the user, so resume the reading (internal) | — | self | alt [the run is Held by the user] | A-F07-113 |
| 3.1.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.1.2 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | the window counts from the resume (SRS 2.3, SM scroll row 4) |
| 3.1.3 | TeleprompterEngine | TeleprompterEngine | set the run Following and the scroll mode VOICE, keep the cursor; the texts received during the pause were dropped and are not applied (internal) | — | self |  | Output: TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, 0 sentences scrolled |
| 3.1.4 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.status() | — → TeleprompterStatus | async |  | thread=Main, run FOLLOWING, no visible change on the pane |
| 3.1.5 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Dispatchers.Default (LiveEngine collector), scroll mode VOICE |
| 3.1.5.1 | LiveEngine | LiveEngine | map the scroll mode VOICE to the session phase LIVE (internal) | — | self |  | HELD commits no phase (A-F07-112); Output: LiveEngine = Session LIVE within 200 ms |
| 3.1.5.2 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the repository checks the transition against SRS 5.2, LIVE within 200 ms |
| 3.1.5.3 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | thread=Dispatchers.Default, LiveEngine publishes the committed phase LIVE through the holder, the only writer (A-SP-48) |
| 3.1.5.3.1 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT), phase LIVE |
| 3.1.5.3.1.1 | TeleprompterEngine | TeleprompterEngine | compare the phase LIVE with the scroll mode of the last request: equal, ignore the echo of the own request (internal) | — | self |  | the engine changes no state for a phase it asked for itself; a phase that no request produced matters only as PAUSED_INTERRUPTED, ENDED, or LIVE after an interruption (A-F07-211) |
| 3.1.6 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the status FOLLOWING: no visible indicator, the state equals the previous one and StateFlow does not emit (internal) | — | self |  | thread=Main, Output: sentence 2 in #FFFFFF in the reading zone, sentence 1 scrolled out of view, 0 sentences scrolled at the resume; TeleprompterPresenter = TeleprompterUiState unchanged |

##### 3.1.7.2.4 Step Forward One Sentence With the Volume Down Key When the Option Is On

###### 3.1.7.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_005<br>
**Description:** The volume-key option is ON and S10 is in the foreground with sentence 2 after 5 syllables. The seller presses Volume Down on the phone. The screen asks the pane, the pane consumes the key and sends the forward step, sentence 3 is in the reading zone within 200 ms and the media volume is unchanged. Trigger: MediaKey

| Step | LiveScreen | TeleprompterPane | LiveViewModel | TeleprompterPresenter | TeleprompterEngine | SmartPauseMonitor | ScriptAligner | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 in the foreground, the key dispatch active | Option volumeKeysEnabled = true in the state read at attach | — | — | Following, cursor sentence 2 after 5 syllables, session LIVE | — | Script of 3 sentences | — |
| 1. Press Volume Down | 1. Receive the key event in the key dispatch<br>2. Ask the pane about the key<br>*Interface: TeleprompterPane.onVolumeKey* | 1. Decide whether the key is consumed<br>2. Map Volume Down to the forward step<br>3. Send the gesture event to the presenter<br>4. Consume the key<br>*Incoming Interface: TeleprompterPane.onVolumeKey*<br>*Outgoing Interface: TeleprompterPresenter.onEvent* | — | 1. Receive the gesture event<br>2. Forward the gesture to the engine<br>3. Receive the position<br>*Incoming Interface: TeleprompterPresenter.onEvent*<br>*Incoming Interface: TeleprompterEngine.position*<br>*Outgoing Interface: TeleprompterEngine.onGesture* | 1. Queue the gesture<br>2. Take the gesture from the queue<br>3. Read the monotonic time<br>4. Step the reading position forward by one sentence<br>5. Move the cursor to the start of sentence 3<br>6. Restart the Smart Pause window<br>7. Emit the position of sentence 3<br>*Incoming Interface: TeleprompterEngine.onGesture*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: ScriptAligner.step*<br>*Outgoing Interface: SmartPauseMonitor.restart*<br>*Outgoing Interface: TeleprompterEngine.position* | Start a new 3-second window<br>*Interface: SmartPauseMonitor.restart* | Return AlignResult at the start of sentence 3<br>*Interface: ScriptAligner.step* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Scroll on S10 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: TeleprompterPane.render* | Scroll sentence 3 into the reading zone in #FFFFFF and keep sentences 1 and 2 scrolled out of view<br>*Interface: TeleprompterPane.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new teleprompter field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: TeleprompterPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Mark sentences 1 and 2 as read and sentence 3 as current<br>2. Publish the new TeleprompterUiState with sentence 3 as the current sentence<br>*Interface: TeleprompterPresenter.state* | — | — | — | — |
| → Output State | Media volume steps changed = 0 | Key consumed, sentence 3 in the reading zone, sentences 1 and 2 scrolled out of view | — | — | Following, cursor sentence 3 after 0 syllables, 1 sentence scrolled | — | — | — |

###### 3.1.7.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_005

#### Sequence: LD_HandsFree_UC_001_SQ_005 — Step forward one sentence with the Volume Down key when the option is on   (Scenario: LD_HandsFree_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane · P4=LiveViewModel · P5=TeleprompterPresenter · P6=TeleprompterEngine · P7=SmartPauseMonitor · P8=ScriptAligner · P9=TimeSource
Input States: LiveScreen = S10 in the foreground, the key dispatch active; TeleprompterPane = Option volumeKeysEnabled = true in the state read at attach; TeleprompterEngine = Following, cursor sentence 2 after 5 syllables, session LIVE; ScriptAligner = Script of 3 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached with the volume-key option ON, teleprompter started |
| 2 | User | LiveScreen | press the Volume Down key of the phone while S10 is in the foreground | — | async |  | Trigger: MediaKey, thread=Main, the key reaches the key dispatch of the foreground screen, the 200 ms budget starts at the key event (A-F07-116) |
| 2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.onVolumeKey(state, key, onEvent) | TeleprompterUiState, VolumeKey, TeleprompterEventHandler → Boolean | sync |  | thread=Main, the screen keeps the focus on the S10 root and forwards the key from its key preview to the pane; VolumeKey carries button, action and repeatCount, a step is made only for DOWN with repeatCount 0 and the Boolean result tells the screen whether the key is consumed, for DOWN and UP alike (A-F07-102, A-F07-203, A-F07-204); Output: LiveScreen = Media volume steps changed = 0 |
| 2.1.1 | TeleprompterPane | TeleprompterPane | read volumeKeysEnabled in the state: it is true, so map DOWN to STEP_FORWARD and consume the key (internal) | — | self | alt [volumeKeysEnabled is true] | A-F07-116, SRS Q19: Volume Down steps forward, Volume Up steps back |
| 2.1.1.1 | TeleprompterPane | TeleprompterPresenter | TeleprompterPresenter.onEvent(event) | TeleprompterUiEvent → Unit | sync |  | TeleprompterUiEvent.Gesture(STEP_FORWARD) |
| 2.1.1.1.1 | TeleprompterPresenter | TeleprompterEngine | TeleprompterEngine.onGesture(gesture) | TeleprompterGesture → Unit | sync |  | main-safe: the gesture is queued and the call returns at once |
| 2.1.1.2 | TeleprompterPane | TeleprompterPane | return true to the screen: the key is consumed and the system does not change the media volume (internal) | — | self |  | the pane keeps the key from the system (A-F07-203) |
| 2.1.1.3 | — | — | — | — | — | end |  |
| 3 | TeleprompterEngine | TeleprompterEngine | take the gesture STEP_FORWARD from the input queue (internal) | — | self |  | thread=Dispatchers.Default, single consumer coroutine of the engine |
| 3.1 | TeleprompterEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now for the Smart Pause window |
| 3.2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | thread=Dispatchers.Default, the cursor is clamped at the first and the last sentence, no ASR text is needed |
| 3.3 | TeleprompterEngine | TeleprompterEngine | accept the result: cursor = start of sentence 3, drop the text in flight (internal) | — | self | alt [the cursor moved] | BR-006: a manual step is the only way the cursor goes back, the next alignment starts here (A-F07-110) |
| 3.3.1 | TeleprompterEngine | SmartPauseMonitor | SmartPauseMonitor.restart(nowNanos) | Long → Unit | sync |  | a manual step counts as activity, the 3-second window restarts |
| 3.3.2 | TeleprompterEngine | TeleprompterPresenter | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main (collector registered in INIT), mode VOICE, the pane update continues in the next top-level row |
| 3.3.3 | — | — | — | — | — | end |  |
| 4 | TeleprompterPresenter | TeleprompterPresenter | reduce the position into TeleprompterUiState: current sentence 3, sentences 1 and 2 read (internal) | — | self |  | thread=Main |
| 4.1 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state() | — → TeleprompterUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new pane state (internal) | — | self |  | thread=Main |
| 4.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | thread=Main, 200 ms from the key event, a phone volume key only, a Bluetooth headset volume key may not reach the app (SRS Q20) |

##### 3.1.7.2.5 Leave the Volume Keys to the System When the Option Is Off

###### 3.1.7.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_HandsFree_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_HandsFree_UC_001_SQ_006<br>
**Description:** The volume-key option is OFF and S10 is in the foreground with sentence 2 after 5 syllables. The seller presses Volume Down. The pane returns false, the key is not consumed, the system lowers the media volume by 1 step and the teleprompter does not move. Trigger: MediaKey

| Step | LiveScreen | TeleprompterPane |
| --- | --- | --- |
| Input State | S10 in the foreground, the key dispatch active | Option volumeKeysEnabled = false in the state read at attach |
| 1. Press Volume Down | 1. Receive the key event in the key dispatch<br>2. Ask the pane about the key<br>3. Leave the key to the system<br>*Interface: TeleprompterPane.onVolumeKey* | 1. Decide whether the key is consumed<br>2. Leave the key without a gesture<br>3. Report that the key is not consumed<br>*Interface: TeleprompterPane.onVolumeKey* |
| → Output State | Key passed to the system, media volume lowered by 1 step | Key not consumed, sentence 2 stays in the reading zone, 0 sentences scrolled |

###### 3.1.7.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_HandsFree_UC_001_SQ_006

#### Sequence: LD_HandsFree_UC_001_SQ_006 — Leave the volume keys to the system when the option is off   (Scenario: LD_HandsFree_UC_001_SC_ALTERNATE_005)
Participants: P1=User · P2=LiveScreen · P3=TeleprompterPane
Input States: LiveScreen = S10 in the foreground, the key dispatch active; TeleprompterPane = Option volumeKeysEnabled = false in the state read at attach
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveTeleprompter_INIT_SQ_001] | Steps 1 to 3 only; Pane attached with the volume-key option OFF, teleprompter started |
| 2 | User | LiveScreen | press the Volume Down key of the phone while S10 is in the foreground | — | async |  | Trigger: MediaKey, thread=Main, the key reaches the key dispatch of the foreground screen (A-F07-116) |
| 2.1 | LiveScreen | TeleprompterPane | TeleprompterPane.onVolumeKey(state, key, onEvent) | TeleprompterUiState, VolumeKey, TeleprompterEventHandler → Boolean | sync |  | thread=Main, the screen keeps the focus on the S10 root and forwards the key from its key preview to the pane; VolumeKey carries button, action and repeatCount, a step is made only for DOWN with repeatCount 0 and the Boolean result tells the screen whether the key is consumed, for DOWN and UP alike (A-F07-102, A-F07-203, A-F07-204) |
| 2.1.1 | TeleprompterPane | TeleprompterPane | read volumeKeysEnabled in the state: it is false, so send no gesture and return false (internal) | — | self | alt [volumeKeysEnabled is false] | A-F07-116, SRS Q19: the option is OFF by default |
| 2.1.1.1 | TeleprompterPane | TeleprompterPane | return false to the screen: the key is not consumed and the teleprompter does not move (internal) | — | self |  | Output: 0 sentences scrolled, reading position unchanged |
| 2.1.1.2 | — | — | — | — | — | end |  |
| 2.2 | LiveScreen | LiveScreen | pass the unconsumed key on to the default handling of the system, which lowers the media volume by 1 step (internal) | — | self |  | thread=Main; Output: LiveScreen = Key passed to the system, media volume lowered by 1 step |

#### 3.1.7.3 Edge Scenario

*None defined.*

#### 3.1.7.4 Exception Scenario

*None defined.*


## 3.2 Software Modes

The session phases (SRS 2.3, owner F10) are not changed by the teleprompter directly: TeleprompterEngine publishes a scroll mode in `TeleprompterPosition.mode` and LiveEngine commits the phase through SessionRepository (A-F07-112). The teleprompter never starts or stops the ASR: it reads `AsrEngine.state()`, and only LiveEngine and InterruptionHandler call `AsrEngine.start` and `AsrEngine.stop` (A-SP-55, A-F07-207). The table below lists the run states of the engine (`TeleprompterStatus.run`), which are the sub-states of the second state machine of the SRS plus the stop state. The voice rehearsal of S14 (F10) starts the same engine with `startRehearsal` and runs the same states from that call to `stop`, without a phase check and without an event (A-SP-30, A-F07-126).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Stopped | The teleprompter holds no script and no collector | Application start, `TeleprompterEngine.stop()`, the phase ENDED, or a failed `start` (the script is empty or cannot be read: the status UNAVAILABLE is published once and LiveEngine keeps the session LIVE, A-F07-206) | `TeleprompterEngine.start(sessionId)` is called by LiveEngine (FixedPace when `AsrEngine.state()` is FAILED, A-SP-46), or `TeleprompterEngine.startRehearsal(sessionId)` by RehearsalController | The flows keep their last value; gestures, keys and popup events are ignored; no ASR text is read |
| Following (scroll mode VOICE, phase LIVE) | The script scrolls by the voice | Start, return from SmartPaused by a token, resume from Held, return from Held by interruption when the phase is LIVE again, return from FixedPace when `AsrEngine.state()` is LISTENING after the user asked for the voice (A-F07-207), popup closed in LIVE | 3 seconds without a token lead to SmartPaused; hold toggle leads to Held (MANUAL); phase PAUSED_INTERRUPTED leads to Held (HELD); choice of the fixed pace leads to FixedPace; popup open leads to PopupHold; stop leads to Stopped | Each ASR text goes to ScriptAligner; a completed sentence scrolls the next sentence into the reading zone (500 ms p95); a token (3 or more consecutive syllables) restarts the 3-second window; the cursor only moves forward except by a manual step |
| SmartPaused (scroll mode VOICE, phase LIVE) | The seller talks off-script | The window of 3 seconds expires without a token | A token inside the window of the next 2 sentences leads to Following (and scrolls when the token lies in the next sentence); the other exits of Following | The ASR keeps running (the Guardian keeps listening); the position is kept; no visible indicator; a result with fewer than 3 consecutive syllables is not a token |
| Held by the user (scroll mode MANUAL, phase PAUSED_MANUAL) | The user paused the reading by hold or by the Play/Pause key | Hold toggle or Play/Pause key in Following or SmartPaused | Hold toggle or Play/Pause key leads to Following; the phase PAUSED_INTERRUPTED leads to Held by interruption and the pause of the user is not restored when LIVE returns (A-F07-212) | The ASR keeps running; texts received during the pause are dropped and not applied afterwards; steps by tap or key are still accepted |
| Held by interruption (scroll mode HELD, phase PAUSED_INTERRUPTED) | The call or the loss of the microphone stopped the ASR text | LiveEngine publishes PAUSED_INTERRUPTED from LIVE, or from PAUSED_MANUAL (an edge that SRS 5.2 does not list yet: Q-spec-F07-17) | LiveEngine publishes LIVE, which leads back to Following with a new 3-second window; the phase ENDED or stop leads to Stopped | The sentence is kept; no scroll; LiveEngine commits no phase for HELD |
| FixedPace (scroll mode TIMER_FALLBACK, phase FALLBACK) | The script scrolls at a fixed words-per-minute pace without ASR | The user chooses the fixed pace or accepts the proposal; `start` finds `AsrEngine.state()` FAILED after the user accepted the fixed pace on S09 (A-SP-46) | The user chooses the voice: the request stays pending and the fixed pace keeps running, `AsrEngine.state()` LISTENING leads to Following, and the state FAILED or the request timer of 2,4 seconds withdraws the request and keeps FixedPace (A-F07-207); hold toggle leads to FixedPacePaused; popup open leads to PopupHold | LiveEngine writes FALLBACK and then stops the ASR, and F10 does not restart it while the phase is FALLBACK (A-SP-29, A-SP-55); this engine never calls `AsrEngine.stop` or `AsrEngine.start`; after the last sentence the end signal marks the script finished and arms no timer (A-F07-210); each sentence stays (words x 60 / pace) seconds; the pace is 80 to 200 in steps of 10; steps by tap or key restart the time of the new sentence |
| FixedPacePaused (scroll mode TIMER_FALLBACK, phase FALLBACK) | The user paused the fixed pace | Hold toggle or Play/Pause key in FixedPace | Hold toggle or Play/Pause key leads to FixedPace | The remaining time of the sentence is kept; the phase stays FALLBACK; no step to PAUSED_MANUAL |
| PopupHold (scroll mode HELD) | A panic popup is displayed over the teleprompter | `holdForPopup(true)` in any running state | `holdForPopup(false)` restores the state that was held | Alignment results are dropped, the pace timer is paused, the sentence is kept; the session phase is not changed |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The state of the engine is owned by one consumer coroutine on the Default dispatcher that takes the inputs from a queue one at a time, so it needs no lock (A-F07-122). The teleprompter does not use the matcher dispatcher, so it cannot delay the Guardian hot path of NFR-PERF-001.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | TeleprompterPane, TeleprompterPresenter | Main dispatcher (`AppDispatchers.main`) | UI | Each pane state emission, each touch, each key of the foreground screen, the notice timer | `TeleprompterUiState`, the notice timer | StateFlow with TeleprompterPresenter as single writer; `TeleprompterEngine.onGesture` only queues and returns, so Main never waits for the engine |
| Default (engine loop) | TeleprompterEngine, SentencePlanner, SmartPauseMonitor, FixedPaceScroller, AsrErrorWindow | Dispatchers.Default (`AppDispatchers.default`) | Normal-High (500 ms and 200 ms budgets) | Each ASR text, each ASR error, each phase, each media key, each gesture, each popup event, each ASR state, each timer signal | Cursor, run state, pace, last token time, error count, previous run before a hold | Single consumer coroutine over a `Channel`: every input is processed in order; the timers of SmartPauseMonitor, FixedPaceScroller and the voice request send their signal into the same queue; the three output flows are StateFlow and SharedFlow (A-F07-122) |
| IO | ScriptRepository, CheckpointStore | Dispatchers.IO / Room executor | Background | Once at start | Script blocks, latest checkpoint | Main-safe suspend calls; the result is handed to the engine loop as an immutable value |
| Main (framework callback) | MediaKeyHandler, MediaSession | Main thread of the framework | UI | Each media button intent | The key flow | The callback decodes the key and emits into a `SharedFlow` with an extra buffer, then returns at once (A-F07-115) |
| Default (LiveEngine) | LiveEngine | Dispatchers.Default | Normal | Each position emission with a scroll mode change; each session transition | Session phase, the ASR start and stop it requests | LiveEngine collects `TeleprompterEngine.position`; the phase is committed through SessionRepository on its own dispatcher and then published through `LiveStateWriter.publish`; LiveEngine alone calls `AsrEngine.start` and `AsrEngine.stop` (A-SP-55) |
| Any (LiveStateHolder) | LiveStateHolder | StateFlow holder | Normal | Each `LiveStateWriter.publish` | Session state (phase) | One writer (LiveEngine) and many readers; a reader collects `LiveStateReader.state` on its own dispatcher and never blocks the writer (A-SP-48, A-F07-201) |

## 3.4 Resource Usage

The SRS gives performance requirements and no RAM or CPU budget (SRS 4.5): LD_NFR_PERFORMANCE_002 (scroll within 500 ms, p95, from the alignment result that completes a sentence to the last frame of the scroll, from at least 200 advances on each of the 5 reference devices) and the manual-action budget of 200 ms (AC-LIVE-012). The numbers below are estimates, recorded as A-F07-124 and not yet measured. Estimated split of the 500 ms: queue and decision up to 20 ms, flow hand-over to Main up to 10 ms, reduce and compose up to 20 ms, scroll animation up to 150 ms, first frame and last frame about 50 ms, leaving a margin of about 250 ms. Estimated split of the 200 ms of a manual action: gesture detection up to 20 ms, queue and step up to 30 ms, hand-over and render up to 150 ms.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | TeleprompterPane, TeleprompterPresenter | 3 | 2 | 10 | LD_NFR_PERFORMANCE_002: scroll to the last frame within 500 ms (p95); manual action within 200 ms (ASSUMPTION A-F07-124) | ASSUMPTION A-F07-124: one list of at most a few hundred sentences of at most 200 characters, one state object; the scroll animation is the peak |
| 2 | Default (engine loop) | TeleprompterEngine and the four helper components | 2 | 2 | 8 | LD_NFR_PERFORMANCE_002 (ASSUMPTION A-F07-124) | ASSUMPTION A-F07-124: the sentence list (about 100 KB for 500 sentences), the plan, a few counters; one alignment per ASR result, about 5 results per second while the seller speaks; reference device is a 2019 mid-range phone with 3 GB RAM |
| 3 | IO | ScriptRepository, CheckpointStore | 1 | 0 | 5 | No SRS limit (ASSUMPTION A-F07-124) | Two reads at start; idle otherwise |
| 4 | Main (framework callback) | MediaKeyHandler, MediaSession | 1 | 0 | 1 | AC-LIVE-012: key event to scroll within 200 ms (ASSUMPTION A-F07-124) | One MediaSession object; one intent per key press |
| 5 | Total | All components of the function | 7 | 4 | 10 | SRS 5.4.1: the held data are the sentences, one pointer, one pace and a few time values (ASSUMPTION A-F07-124) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together |
