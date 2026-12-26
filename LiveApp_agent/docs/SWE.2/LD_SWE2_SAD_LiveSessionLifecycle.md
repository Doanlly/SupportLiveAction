Software Architectural Design

LiveSessionLifecycle

**Project Code: LD**

| Version | 1.0.6 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces, data types and SWE.1 interface traceability<br>Section 3: Add scenario realization of 11 usecases (47 scenarios), initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: record the single start flow with one writer of READY to PRECHECK (A-SP-28), the single owner of the fixed-pace offer in LiveTeleprompter (A-SP-29) and the consent rules for the final text (A-SP-39)<br>Section 2: change `LiveEngine.beginPrecheck` to the shared-port signature with `overridden`; remove `InterruptionHandler.fixedPaceOffer` and `ChooseFixedPace`; add the interfaces `CheckpointStore.saveExecutionRate`, `LifecycleDao.updateExecutionRate`, `TeleprompterEngine.startRehearsal`, `TeleprompterEngine.sentences`, `ConsentStore.state`, `ConsentStore.decided` and `TranscriptRepository.record`; add ConsentStore and TranscriptRepository as RELATED components; add `LiveEngine.startLiveWithoutAsr`, the consumers LiveEngine of `TeleprompterEngine.sentences` and TeleprompterEngine of `AsrEngine.state`<br>Section 3: show the BLOCKED branch and the second call of the start in the four scenarios that start the pre-check; remove the fixed-pace offer from the scenarios; add the FALLBACK rule and the mode-to-phase mapping; store the execution rate after the report is created; use `startRehearsal` and `sentences` in the rehearsal; add the consent check and the final text handling; build `blockProgress` from the sentences and the last checkpoint and delete the checkpoint after the hand over (A-SP-44); show the offer of the fixed-pace scroll mode on S09 when no engine can start (A-SP-46) | Alignment with decisions A-SP-26..A-SP-46 (A-SP-27, A-SP-28, A-SP-29, A-SP-30, A-SP-39, A-SP-44, A-SP-46) | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | PROP-02 and review fixes<br>Section 1: record the owner of the start and end order (A-SP-54), of the ASR start and stop (A-SP-55), of the foreground service (A-SP-56) and of the recovery provider (A-SP-62)<br>Section 2: add `FgsController` and the shared components `LiveStateHolder`, `TechLogStore`, `ReturnTargetStore`, `SessionListViewModel`; read the phase through `LiveStateReader`; add `suspend GuardianEngine.disarm`, `GuardianEngine.mandatoryStatus`, `InterruptionHandler.requests`, the pane render functions and the unregister, TTS init and error rows; `SessionListViewModel` calls `recoverableSession` and `declineResume`; mark the Android rows `ANDROID` with their API level; remove `markInterrupted`, `markRecovered`, `setMode`, `tech_log` and the gate dialog effect<br>Section 3: rewrite the start, end, interruption, checkpoint, recovery and rehearsal sequences with the new order, the error branches, the step limits of every `ref`, the Output States, the initialization and exit steps and the Vietnamese strings (A-F10-200 to A-F10-235) | Apply PROP-02 (shared-port fixes) and the findings of the static and dynamic review of 17-Dec-2026 | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Sections 1 to 3: `DirectorClock.stop` is a suspend function that returns after the milestone results are written (2.4 No. 108 and the notes of the start cancel and the end sequences); `ReportViewModel` is listed as a caller of `CheckpointStore.saveExecutionRate` | Cross-SAD reconciliation (A-SP-10, A-SP-27) | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.5 | 24-Dec-2026 PROP-03<br>U2: the end control of S10 is held for 1 second with a progress indication (release before 1 s does nothing); add the realization of LD_LiveSessionEnd_UC_001_SC_ALTERNATE_003 (LD_LiveSessionEnd_UC_001_SQ_006)<br>U5: in landscape the end control sits in the left column<br>U4: GuardianEngine (F08) also consumes `AsrEngine.state` | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |
| 6 | 24-Dec-2026 | 1.0.6 | 24-Dec-2026 Q-beh-F10-24<br>Sections 1 to 3: the ASR restart loop of InterruptionHandler also runs in PAUSED_MANUAL and a recognizer that is not running is started on the return to LIVE (A-SP-72) | The SAD did not match the approved SRS of LiveTeleprompter and LiveGuardian, which keep the recognizer running during a manual pause | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 LivePrecheck – Evaluate Pre-Live Checklist](#312-liveprecheck--evaluate-pre-live-checklist)
    - [3.1.3 LivePrecheck – Start LIVE Session](#313-liveprecheck--start-live-session)
    - [3.1.4 LiveInterruption – Pause on Audio Interruption](#314-liveinterruption--pause-on-audio-interruption)
    - [3.1.5 LiveInterruption – Recover ASR After Interruption or ASR Error](#315-liveinterruption--recover-asr-after-interruption-or-asr-error)
    - [3.1.6 LiveInterruption – Restore Audio Settings When Leaving the Session](#316-liveinterruption--restore-audio-settings-when-leaving-the-session)
    - [3.1.7 LiveCheckpoint – Save Session Checkpoint](#317-livecheckpoint--save-session-checkpoint)
    - [3.1.8 LiveCheckpoint – Recover Session After a Crash](#318-livecheckpoint--recover-session-after-a-crash)
    - [3.1.9 LiveSessionEnd – End the LIVE Session](#319-livesessionend--end-the-live-session)
    - [3.1.10 LiveSessionEnd – Hand Over the Ended Session to the Report](#3110-livesessionend--hand-over-the-ended-session-to-the-report)
    - [3.1.11 Rehearsal – Run Rehearsal Without Scoring](#3111-rehearsal--run-rehearsal-without-scoring)
    - [3.1.12 Rehearsal – Listen to the Script with the Device Voice](#3112-rehearsal--listen-to-the-script-with-the-device-voice)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F10 LiveSessionLifecycle of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of LiveSessionLifecycle: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 11 usecases and 48 scenarios of its SRS. The function takes a session from the start tap on S08 through the pre-live checklist (S09) into the Live Mode (S10), keeps it alive through audio interruptions and process death, ends it, hands it over to the report, and runs the rehearsal on S14.

Design rules that govern the implementation:
- The start is a two-step flow with one entry and one writer: "Bắt đầu" on S08 sends `PreLiveUiEvent.StartRequested` to `PreLiveViewModel`, which calls `LiveEngine.beginPrecheck(sessionId, overridden)`; only this call moves READY to PRECHECK and opens S09. When the gate returns BLOCKED, `PreLiveViewModel` emits the effect that opens the confirmation dialog of PreCheck and, after the confirmation, `beginPrecheck` is called again with `overridden = true` (A-SP-28). "Bắt đầu Live" on S09 moves PRECHECK to LIVE and starts the foreground service through `FgsController` (A-F10-125, A-SP-56).
- The microphone foreground service starts only when the app is in the foreground after a user action (C-3); the check comes first in every start and resume (A-F10-129).
- No audio is stored in any form and the technical log holds neither audio nor transcript (BR-004); the function reads only operating-system signals and never the content of another app (C-4).
- LiveEngine is the only writer of the session phase: it calls `SessionRepository.updatePhase` and then `LiveStateWriter.publish`; `LiveStateHolder` (Core) implements `LiveStateReader` and `LiveActivityGate`, and no engine or repository injects `LiveEngine`: the engines read the phase from `LiveStateReader`, `InterruptionHandler` reports with the Flow `requests` and the injection graph has one direction, LiveEngine to the engines (A-SP-48, A-F10-200). PostLiveReport writes REPORTED (A-SP-03, A-SP-16).
- The start order is fixed (A-SP-54): foreground service with audio focus, `GuardianEngine.arm` (a failure cancels the start and the phase stays PRECHECK), `TeleprompterEngine.start`, `DirectorClock.start` (a failure there leaves the session LIVE with the pane "không khả dụng" and one technical log line), `AsrEngine.start` (a failure undoes the previous steps), then the phase LIVE is written and published and S10 opens last. The end order is: snapshot of the mandatory phrases, stop the recognizer, ENDED, stop the engines (`suspend DirectorClock.stop()` returns after the milestone results are written, A-F10-236), `suspend disarm()` (it never writes `missed`), `EndedHandover` with `mandatoryStatus`, `ReportRepository.createFor`, `saveExecutionRate`, delete the checkpoint (A-SP-49, A-F10-202, A-F10-203).
- Only this function calls `AsrEngine.start` and `AsrEngine.stop` (LiveEngine, InterruptionHandler, RehearsalController): when the scroll mode becomes TIMER_FALLBACK LiveEngine writes FALLBACK first and then stops the recognizer, the restart loop of the handler runs in LIVE and PAUSED_MANUAL and stops when the phase is FALLBACK or ENDED or while a resource is lost (PAUSED_INTERRUPTED); when the phase goes from PAUSED_MANUAL back to LIVE and the recognizer is not running, the handler starts it again (A-SP-55, A-SP-72, A-F10-204, A-F10-238).
- LiveTeleprompter (F07) owns the fixed-pace offer while the session is LIVE: it counts the ASR errors and shows the offer on its pane. This function keeps the ASR restart loop (every 2 seconds) and the technical log only. The one offer that this function makes is on S09 when no ASR engine can start (SRS LD_LivePrecheck_UC_002_SC_EXCEPTION_002): `PreLiveViewModel` shows it with the message because F07 does not run before LIVE; when the user accepts it `LiveEngine.startLiveWithoutAsr` moves the session to LIVE as usual (the phase written is LIVE, never FALLBACK) and `TeleprompterEngine.start` finds `AsrEngine.state` FAILED and begins in TIMER_FALLBACK (A-SP-46). While the phase is FALLBACK it neither restarts the recognizer nor reacts to the ASR state IDLE, and it maps `TeleprompterPosition.mode` to the phase: VOICE to LIVE, MANUAL to PAUSED_MANUAL, TIMER_FALLBACK to FALLBACK, HELD changes nothing; a mode that gives the phase already published is dropped as an echo (A-SP-29).
- The final text is handed to `TranscriptRepository.record` only while consent (b) is on and never on the 300 ms path; `PreLiveViewModel` reads `ConsentStore.decided()` before the first use of the microphone and opens the consent screen of the guest flow when no decision exists; `TelemetryQueue.record` is never called for a match whose `MatchHit.source` is PERSONAL (A-SP-39).
- The live path works offline and needs no network request; recognition is never done over the network (A-F10-126).
- The hot path from a partial result to an alert (300 ms at p95, NFR-PERF-001) belongs to LiveGuardian and LiveTeleprompter; this function does no I/O on Main and takes no part in that path.

## 1.2 Scope
The SAD covers FR-LIVE-001 (checklist), FR-LIVE-014 (interruption), FR-LIVE-015 (checkpoint and recovery), FR-LIVE-016 (foreground service and screen on), FR-LIVE-017 (rehearsal without scoring and the listen-through of PROP-01/C3), the session state table of SRS 5.2, C-3, C-4, NFR-PERF-003, NFR-REL-001, NFR-REL-002, NFR-OEM-001, NFR-BAT-001 and NFR-THERM-001, realized by the usecases LD_LivePrecheck_UC_001 and _UC_002, LD_LiveInterruption_UC_001 to _UC_003, LD_LiveCheckpoint_UC_001 and _UC_002, LD_LiveSessionEnd_UC_001 and _UC_002, and LD_Rehearsal_UC_001 and _UC_002. The target modules are `live-engine` and `asr`; the screens are S09 (route `prelive`), S10 (route `live`) and S14 (route `rehearsal`).

Components in scope (MAIN): PreLiveScreen, LiveScreen, RehearsalScreen, PreLiveViewModel, LiveViewModel, RehearsalViewModel, LiveEngine, InterruptionHandler, ChecklistEvaluator, MicTestService, CheckpointWriter, RehearsalController, LiveForegroundService, CheckpointStore, LifecycleDao, DeviceStatusMonitor, AudioFocusMonitor, AudioSettingsGuard, TtsReader, AsrEngine, SpeechRecognizerAdapter, SherpaOnnxAdapter, MicLevelProbe, LiveActivityGate and FgsController. The function owns the shared ports SP-01 (`AsrEngine` with its two adapters), SP-02 (`LiveEngine.state` as a facade and `LiveActivityGate.isLive`, implemented by `LiveStateHolder` of the core) and SP-31 (`LiveEngine.recoverableSession`).

Boundary with other functions and systems:
- SessionSetup (F02) owns the session records and the recovery offer on S03 (`SessionListViewModel` calls `LiveEngine.recoverableSession`, SP-31); "Bỏ phiên" is handled by the same ViewModel through `LiveEngine.declineResume`, and "Tiếp tục phiên" navigates to the route `prelive` with the session id, where `PreLiveViewModel` (this function) asks the microphone permission and calls `LiveEngine.resume` (A-SP-62, A-F10-212, A-F10-235).
- TimelinePlanner (F06) owns S08; its start control sends `PreLiveUiEvent.StartRequested` to `PreLiveViewModel`, shows the confirmation dialog of PreCheck while `PreLiveUiState.gateDialog` is set and sends `PreLiveUiEvent.GateDialogResult` after the dialog closes: CONFIRMED repeats `beginPrecheck` with `overridden = true`, CANCELLED clears `busy` (A-SP-28, A-SP-63).
- PreCheck (F04) owns the gate of FR-PRE-004 that `LiveEngine.beginPrecheck` calls (SP-12), the content of the confirmation dialog and the override log line; it no longer writes the session phase (A-SP-28).
- LiveTeleprompter (F07), LiveGuardian (F08) and LiveDirectorClock (F09) provide the engines and the panes of S10; `LiveViewModel` only composes their states (SP-08, SP-09, SP-10, A-SP-21). F07 also owns the fixed-pace offer during LIVE, the sentence list (`TeleprompterEngine.sentences`) and the rehearsal start (`TeleprompterEngine.startRehearsal`) used by `RehearsalController`, and LiveEngine reads the sentence list at the end of the session for the progress of each block (A-SP-29, A-SP-30, A-SP-44).
- AccountPrivacy (F01) provides `ConsentStore` and `TranscriptRepository`; this function reads the decision and the consent state and hands the final text over (A-SP-39).
- DictionarySync (F12) provides the dictionary version; BillingEntitlement (F13) provides the Free limit; PostLiveReport (F11) receives the ended session through `ReportRepository.createFor` (SP-16) and writes REPORTED; the execution rate of the returned `ReportSummary` is stored by LiveEngine through `CheckpointStore.saveExecutionRate` (A-SP-27).
- Platform APIs used: SpeechRecognizer, AudioRecord, AudioManager, the foreground service, runtime permission, battery and power, process lifecycle, Window, system settings and TextToSpeech. No Edge Function, no Supabase call, no Google Play call and no AI provider is used.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Live Mode | Screen S10 and the session phases LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK in which the director tools run |
| 2 | Session phase | One of DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE (SRS 5.2) |
| 3 | Checklist | The five items of S09: "Quyền micro", "Test micro 5 giây", "Pin ≥30% hoặc đang sạc", "Gợi ý bật Không làm phiền", "Từ điển đã đồng bộ" (FR-LIVE-001) |
| 4 | Override | The user starts LIVE with a failed overridable item after a confirmation; "Quyền micro" is never overridable |
| 5 | FGS | Foreground service; here the service of type microphone that keeps the session alive (FR-LIVE-016) |
| 6 | ASR | Automatic speech recognition; here the `AsrEngine` port with the adapters SpeechRecognizerAdapter and SherpaOnnxAdapter |
| 7 | On-device recognizer | The `SpeechRecognizer` that works without a network; the offline model engine (Sherpa) is the other engine |
| 8 | Interruption | A call, a loss of audio focus, a microphone taken by another app or a headset change that stops the recognition (FR-LIVE-014) |
| 9 | Checkpoint | The record written every 5 seconds: sentence position, elapsed time and three violation counters; no audio and no transcript (FR-LIVE-015, BR-004) |
| 10 | Live run | The start and end data of one LIVE session kept in table `live_runs` (the table that realizes `live_sessions` of SRS 7.1, A-SP-27): start time, dictionary version, end time, actual seconds and the execution rate |
| 11 | RECOVERABLE | The phase after a process death during a live session when a checkpoint exists; S03 offers "Tiếp tục phiên" |
| 12 | Free limit | The 30-minute limit per session of the Free plan (BR-003); the Pro plan has none |
| 13 | Handover | The `EndedHandover` that LiveEngine gives to `ReportRepository.createFor` when the session ends |
| 14 | Rehearsal | S14: voice rehearsal without scoring (UC_001) and listen-through of the script with the device voice (UC_002, P3) |
| 15 | Fixed pace | The scroll mode without recognition (FALLBACK); LiveTeleprompter (F07) proposes it after three ASR errors in 60 seconds and shows the offer on its pane (A-SP-29) |
| 16 | dBFS | Decibels relative to full scale; the microphone test passes at a peak of -40 dBFS or higher |
| 17 | UiState / UiEvent / UiEffect | State exposed by the ViewModel as StateFlow / user action sent by `onEvent` / one-shot effect delivered through `Channel(BUFFERED).receiveAsFlow()` |
| 18 | Pane | A Composable with its Presenter on S10, owned by F07, F08 or F09 and composed by `LiveViewModel` (A-SP-21) |
| 19 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 20 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 21 | Main-safe | A suspend function that can be called from the Main dispatcher because it moves blocking work to another dispatcher itself |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-LIVE-001, 014 to 017, BR-003, BR-004, BR-005, C-3, C-4, NFR-PERF-003, NFR-REL-001, NFR-REL-002, NFR-OEM-001, NFR-BAT-001, NFR-THERM-001, SRS 5.2) |
| 2 | LD_SWE1_LiveSessionLifecycle_SRS.md | 0.3 | SWE.1 requirements of this function: 11 usecases, 48 scenarios, with the PROP-03 package applied |
| 3 | LiveSessionLifecycle_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q34 |
| 4 | shared_ports.md | - | Shared interfaces SP-01..SP-18 with frozen signatures and shared data types |
| 5 | component_registry.md and registry_additions/LiveSessionLifecycle.md | - | Registry of component IDs, layers, packages and modules, and the 13 IDs added by this function |
| 6 | LiveSessionLifecycle_QA_Log.md | - | SWE.2 assumptions (A-F10-nnn) and open questions of this SAD |
| 7 | Android Developers: foreground services (type microphone) | - | Start rules, `startForeground`, notification and permissions |
| 8 | Android Developers: manage audio focus, AudioRecord, SpeechRecognizer | - | Audio focus, device and recording callbacks, on-device recognition |
| 9 | Android Developers: TextToSpeech | - | Voices, utterance listener, queue mode |
| 10 | Android Developers: Room persistence library and Kotlin coroutines | - | DAO, transactions, dispatchers, main-safe suspend functions |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types and UI messages (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F10-nnn` in `docs/SWE.2/QA/LiveSessionLifecycle_QA_Log.md`, an Android API that was not verified is marked there as "chưa kiểm chứng", and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: the initialization and, for each of the 48 scenarios of the 11 usecases, a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4). Section 3.1 is ordered as the SRS: LivePrecheck (3.1.2, 3.1.3), LiveInterruption (3.1.4 to 3.1.6), LiveCheckpoint (3.1.7, 3.1.8), LiveSessionEnd (3.1.9, 3.1.10) and Rehearsal (3.1.11, 3.1.12).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-LiveSessionLifecycle-01 — Live session lifecycle on screens S09, S10 and S14

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-PRELIVE | PreLiveScreen | UI | Compose Screen | Hiển thị checklist S09, hộp xác nhận override, hướng dẫn tối ưu pin và nút "Bắt đầu Live" | CMP-UI-PRELIVEVM, CMP-UI-NAV, PLT-PERM, PLT-SETTINGS |
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Hiển thị Live Mode S10 (banner "Mất micro", nút "Kết thúc" giữ 1 giây) và giữ sáng màn hình; chứa các pane của F07, F08, F09 | CMP-UI-LIVEVM, CMP-UI-NAV, PLT-WINDOW, CMP-UI-TPR, CMP-UI-ALERT, CMP-UI-CLOCK, CMP-UI-PANIC |
| CMP-UI-REHEARSE | RehearsalScreen | UI | Compose Screen | Hiển thị Rehearsal S14: kịch bản, nút bắt đầu, "Nghe thử" và "Dừng", câu đang đọc, ước lượng thời lượng | CMP-UI-REHEARSEVM, PLT-PERM, PLT-SETTINGS |
| CMP-UI-PRELIVEVM | PreLiveViewModel | Presentation | Hilt ViewModel | Giữ UiState của S09 và nhận việc "Bắt đầu" ở S08 (gọi LiveEngine.beginPrecheck, phát effect mở hộp xác nhận của PreCheck và gọi lại khi đã xác nhận), ghép checklist từ thiết bị, test micro và từ điển, đọc ConsentStore.decided trước lần dùng micro đầu tiên, hiện đề nghị cuộn đều ở S09 khi không engine ASR nào chạy được và gọi LiveEngine.startLiveWithoutAsr khi người dùng chấp nhận, đổi UiEvent thành lệnh cho LiveEngine; nhận cả việc khôi phục phiên khi S09 mở cho phiên RECOVERABLE từ S03 (đọc SessionRepository.get, xin quyền micro rồi gọi LiveEngine.resume) và kết quả hộp xác nhận cổng (GateDialogResult), giữ hộp xác nhận trong UiState (A-SP-62, A-SP-63) | CMP-LIVE-ENGINE, CMP-LIVE-LSL-CHECK, CMP-LIVE-LSL-MICTEST, CMP-LIVE-LSL-DEVICE, CMP-DICT, CMP-CORE-CONSENT, CMP-CORE-DISP, CMP-CORE-RTS |
| CMP-UI-LIVEVM | LiveViewModel | Presentation | Hilt ViewModel | Ghép LiveUiState của S10 từ pane phiên và các Presenter của F07, F08, F09; chuyển thao tác "Kết thúc" và kết quả kết thúc thành effect | CMP-UI-TPRPRES, CMP-UI-ALERTPRES, CMP-UI-CLOCKPRES, CMP-UI-PANICPRES, CMP-LIVE-ENGINE, CMP-LIVE-INT, CMP-LIVE-LSL-DEVICE, CMP-ASR, CMP-CORE-DISP |
| CMP-UI-REHEARSEVM | RehearsalViewModel | Presentation | Hilt ViewModel | Giữ UiState của S14, theo dõi quyền micro và giọng đọc, đổi UiEvent thành lệnh cho RehearsalController | CMP-LIVE-LSL-DEVICE, CMP-LIVE-REH, CMP-CORE-SCRIPT, CMP-LIVE-TPR, CMP-CORE-DISP |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Kotlin state machine (pure, no Android dependency) | Bảng trạng thái phiên: vào PRECHECK (chỉ beginPrecheck ghi READY sang PRECHECK), vào LIVE (FGS, ASR, giữ sáng), ánh xạ chế độ cuộn của F07 sang pha, chuyển văn bản final sang TranscriptRepository khi đã đồng ý (b), kết thúc (dựng blockProgress từ sentences() và checkpoint, lưu execution_rate, rồi xóa checkpoint), vào LIVE không có ASR khi người dùng chấp nhận cuộn đều ở S09, khôi phục sau crash; ghi pha rồi phát qua LiveStateWriter (A-SP-48), khởi động theo thứ tự FGS, arm Guardian, Teleprompter, DirectorClock, ASR rồi mới ghi LIVE (A-SP-54), là nơi duy nhất gọi AsrEngine.start/stop cùng InterruptionHandler và RehearsalController (A-SP-55) | CMP-LIVE-INT, CMP-LIVE-LSL-FOCUS, CMP-LIVE-LSL-DEVICE, CMP-ASR, CMP-LIVE-LSL-AUDSET, CMP-LIVE-LSL-CKPTW, CMP-LIVE-CKPT, CMP-CORE-SESS, CMP-LIVE-PRE, CMP-LIVE-GUARD, CMP-CORE-VIOL, CMP-LIVE-TPR, CMP-LIVE-CLOCK, CMP-BILL-ENT, CMP-CORE-RPT, CMP-DICT, CMP-CORE-CONSENT, CMP-CORE-ACC-TRANSCRIPT, CMP-CORE-TIME, CMP-CORE-DISP, CMP-LIVE-LSL-FGSCTL, CMP-CORE-LSH, CMP-CORE-ACC-TECHLOG |
| CMP-LIVE-INT | InterruptionHandler | Domain | Kotlin component (pure, no Android dependency) | Theo dõi các tài nguyên âm thanh bị mất, đưa phiên vào PAUSED_INTERRUPTED, khởi động lại ASR ≤2 giây và thử lại mỗi 2 giây khi lỗi kèm log kỹ thuật (TechLogStore); gửi yêu cầu Pause/Resume cho LiveEngine bằng Flow, không inject LiveEngine (A-SP-48); lượt nói ngừng không tính là lỗi; không khởi động lại khi pha là FALLBACK; không đề xuất cuộn đều (F07 giữ đề xuất) | CMP-LIVE-LSL-FOCUS, CMP-ASR, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-LSH, CMP-CORE-ACC-TECHLOG |
| CMP-LIVE-LSL-CHECK | ChecklistEvaluator | Domain | Kotlin use case (pure, no Android dependency) | Tính trạng thái 5 mục checklist S09, mục nào override được, và hướng dẫn tối ưu pin theo hãng máy | — |
| CMP-LIVE-LSL-MICTEST | MicTestService | Domain | Kotlin use case (pure, no Android dependency) | Chạy test micro 5 giây, tính mức đỉnh dBFS và kết luận đạt/không đạt | CMP-ASR-LSL-PROBE, CMP-CORE-DISP |
| CMP-LIVE-LSL-CKPTW | CheckpointWriter | Domain | Kotlin component (pure, no Android dependency) | Ghi checkpoint mỗi 5 giây khi phiên đang chạy, thử lại ở chu kỳ sau khi lỗi, giữ dữ liệu kết thúc trong RAM và thử lưu lại mỗi 5 giây; không ghi pha phiên (chỉ LiveEngine ghi pha, thử lại ENDED) | CMP-LIVE-CKPT, CMP-CORE-VIOL, CMP-LIVE-TPR, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-LSH, CMP-CORE-ACC-TECHLOG |
| CMP-LIVE-REH | RehearsalController | Domain | Kotlin component (pure, no Android dependency) | Điều khiển diễn tập bằng giọng nói (ASR, qua TeleprompterEngine.startRehearsal) và nghe thử (TTS, câu lấy từ TeleprompterEngine.sentences), không bao giờ chạy cùng lúc, không đổi phiên, không FGS, không ghi sự kiện | CMP-LIVE-LSL-FOCUS, CMP-ASR, CMP-LIVE-LSL-AUDSET, CMP-LIVE-LSL-TTS, CMP-LIVE-TPR, CMP-CORE-DISP |
| CMP-LIVE-FGS | LiveForegroundService | Data | Android Service (foreground service type microphone) | Dịch vụ foreground loại micro chỉ khởi chạy khi app ở tiền cảnh sau thao tác người dùng (C-3); hiện thông báo đang chạy; báo kết quả startForeground cho FgsController | PLT-FGS, CMP-LIVE-LSL-FGSCTL |
| CMP-LIVE-CKPT | CheckpointStore | Data | Repository (Room) | Lưu checkpoint mới nhất, thời điểm bắt đầu/kết thúc phiên, execution_rate của phiên, bản sao âm lượng gốc vào Room (log kỹ thuật do TechLogStore của F01 giữ) | CMP-LIVE-LSL-DAO, CMP-CORE-DISP |
| CMP-LIVE-LSL-DAO | LifecycleDao | Data | Room DAO | Truy cập Room cho các bảng checkpoints, live_runs và audio_backup | — |
| CMP-LIVE-LSL-DEVICE | DeviceStatusMonitor | Data | Adapter (PLT-PERM, PLT-BATT, PLT-PROCLIFE); implements the Domain port DeviceStatusSource | Đọc quyền micro, pin, sạc, miễn tối ưu pin, tiền cảnh, hãng máy và trạng thái nhiệt; phát lại khi thay đổi | CMP-CORE-DISP, PLT-PERM, PLT-BATT, PLT-PROCLIFE |
| CMP-LIVE-LSL-FOCUS | AudioFocusMonitor | Data | Adapter (PLT-AUDIOMGR); implements the Domain port InterruptionSource | Giữ audio focus và đổi sự kiện của hệ điều hành (focus, cuộc gọi, tai nghe, micro bị chiếm) thành tín hiệu mất/trả tài nguyên | PLT-AUDIOMGR |
| CMP-LIVE-LSL-AUDSET | AudioSettingsGuard | Data | Adapter (PLT-AUDIOMGR) | Tắt tiếng luồng media cho recognizer của hệ thống, ghi âm lượng gốc vào Room trước khi đổi và khôi phục khi rời phiên hoặc sau crash | CMP-LIVE-CKPT, CMP-CORE-DISP, PLT-AUDIOMGR |
| CMP-LIVE-LSL-TTS | TtsReader | Data | Adapter (PLT-TTS) | Đọc từng câu kịch bản bằng giọng tiếng Việt chạy không cần mạng, báo câu bắt đầu/kết thúc đọc, ước lượng thời lượng | PLT-TTS |
| CMP-ASR | AsrEngine | Data | Kotlin interface + engine selector (adapters SpeechRecognizerAdapter, SherpaOnnxAdapter) | Chọn engine ASR lúc chạy (on-device của hệ thống hoặc mô hình offline), start/stop, phát partial/final/lỗi/trạng thái; không dùng mạng | CMP-ASR-LSL-SR, CMP-ASR-LSL-SHERPA, CMP-CORE-DISP |
| CMP-ASR-LSL-SR | SpeechRecognizerAdapter | Data | Adapter (PLT-SPEECH) | Bọc SpeechRecognizer on-device của Android; callback chạy trên Main | PLT-SPEECH |
| CMP-ASR-LSL-SHERPA | SherpaOnnxAdapter | Data | Adapter (offline model engine; PLT-AUDIOREC) | Bọc engine mô hình offline: tải mô hình ≤5 giây, đọc micro trực tiếp bằng AudioRecord, không dùng mạng | PLT-AUDIOREC |
| CMP-ASR-LSL-PROBE | MicLevelProbe | Data | Adapter (PLT-AUDIOREC) | Đọc micro bằng AudioRecord để đo mức tín hiệu dBFS cho test 5 giây, bỏ âm thanh ngay sau khi đo | CMP-CORE-DISP, PLT-AUDIOREC |
| CMP-CORE-ACT | LiveActivityGate | Core | Kotlin interface (isLive flow) implemented by LiveStateHolder | Cho các module thấp (sync, billing, dict-store) biết phiên đang LIVE mà không phụ thuộc ngược; do LiveStateHolder triển khai (A-SP-48) | — |
| CMP-UI-TIMELINE | TimelineScreen | UI | Compose screen / host | Màn S08 (F06): nút "Bắt đầu" gửi thao tác cho PreLiveViewModel, hiện hộp xác nhận của PreCheck khi nhận effect và gửi lại kết quả xác nhận | CMP-UI-PRELIVEVM, CMP-UI-NAV |
| CMP-UI-NAV | AppNavHost | UI | Compose screen / host | Thực hiện UiEffect.Navigate của các màn | — |
| CMP-UI-SES-LISTVM | SessionListViewModel | Presentation | Presentation component | ViewModel của S03 (F02): hỏi phiên có thể khôi phục (LiveEngine.recoverableSession), hiện "Tiếp tục phiên" và "Bỏ phiên" (gọi LiveEngine.declineResume); "Tiếp tục phiên" điều hướng sang route prelive kèm sessionId (A-SP-62) | CMP-LIVE-ENGINE |
| CMP-UI-TPRPRES | TeleprompterPresenter | Presentation | Presentation component | Presenter của pane teleprompter (F07) | — |
| CMP-UI-ALERTPRES | GuardianPresenter | Presentation | Presentation component | Presenter của pane cảnh báo (F08) | — |
| CMP-UI-CLOCKPRES | ClockPresenter | Presentation | Presentation component | Presenter của pane đồng hồ (F09) | — |
| CMP-UI-PANICPRES | PanicPresenter | Presentation | Presentation component | Presenter của pane panic (F09) | — |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin component | Quyết định cổng FR-PRE-004 khi LiveEngine.beginPrecheck hỏi sau khi bấm "Bắt đầu" ở S08 (F04) | — |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Kotlin component | Được arm khi vào LIVE, disarm khi ENDED (F08) | CMP-ASR, CMP-CORE-LSH |
| CMP-LIVE-TPR | TeleprompterEngine | Domain | Kotlin component | Được start/stop theo phiên hoặc startRehearsal cho diễn tập; phát danh sách câu; vị trí câu vào checkpoint; chế độ cuộn ánh xạ sang PAUSED_MANUAL, FALLBACK; giữ đề xuất cuộn đều (F07); start ở cuộn đều khi AsrEngine.state là FAILED | CMP-ASR, CMP-LIVE-CKPT, CMP-CORE-LSH |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin component | Được start/stop theo phiên, vẫn chạy khi tạm dừng (F09); đọc thời gian đã trôi từ CheckpointStore.latest khi tiếp tục phiên | CMP-CORE-LSH, CMP-LIVE-CKPT |
| CMP-CORE-SESS | SessionRepository | Data | Repository / adapter | Cung cấp bản ghi phiên và ghi mọi đổi pha, kiểm tra theo bảng pha của SRS | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository / adapter | Cung cấp hạn mức phiên của gói: Free 30 phút, Pro không giới hạn (F13); đọc isLive để không đổi gói giữa phiên | CMP-CORE-LSH |
| CMP-CORE-RPT | ReportRepository | Data | Repository / adapter | Tạo báo cáo khi phiên ENDED và chuyển ENDED sang REPORTED (F11) | CMP-CORE-SESS |
| CMP-DICT | DictionaryStore | Data | Repository / adapter | Cung cấp phiên bản từ điển đang hiệu lực (F12) | — |
| CMP-CORE-CONSENT | ConsentStore | Data | Store (Room, owner-scoped) | Lưu quyết định đồng ý (a)(b)(c) và chế độ riêng tư theo chủ bản ghi; phát ConsentState và cho biết đã có quyết định chưa (F01) | — |
| CMP-CORE-ACC-TRANSCRIPT | TranscriptRepository | Data | Repository (Room; device only) | Lưu văn bản final trên thiết bị chỉ khi chế độ riêng tư TẮT và (b) đã đồng ý (F01) | CMP-CORE-CONSENT |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository / adapter | Cung cấp các khối kịch bản để hiển thị trên S14 (F02); câu của diễn tập lấy từ TeleprompterEngine | — |
| CMP-CORE-VIOL | ViolationRepository | Data | Repository / adapter | Cung cấp sự kiện vi phạm đã lưu để đếm theo mức (F08) | — |
| CMP-SYNC-ENGINE | SyncEngine | Data | Repository / adapter | Đọc isLive và tạm ngừng đồng bộ khi phiên đang LIVE (F01) | CMP-CORE-LSH |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cung cấp giờ thực và giờ đơn điệu | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin interface | Cung cấp các dispatcher main, io, default | — |
| PLT-SPEECH | SpeechRecognizer | Platform | Android framework API | API nhận dạng giọng nói của Android | CMP-ASR-LSL-SR |
| PLT-AUDIOREC | AudioRecord | Platform | Android framework API | API đọc micro của Android | — |
| PLT-AUDIOMGR | AudioManager | Platform | Android framework API | Dịch vụ âm thanh Android: audio focus, tai nghe, âm lượng (app không đổi chế độ âm thanh) | CMP-LIVE-LSL-FOCUS |
| PLT-FGS | ForegroundServiceApi | Platform | Android framework API | API Service và thông báo của Android cho foreground service | — |
| PLT-PERM | RuntimePermissionApi | Platform | Android framework API | API quyền runtime của Android | — |
| PLT-BATT | BatteryPowerApi | Platform | Android framework API | API pin, sạc, tối ưu pin và nhiệt của Android | CMP-LIVE-LSL-DEVICE |
| PLT-TTS | TextToSpeech | Platform | Android framework API | Dịch vụ đọc văn bản của Android | CMP-LIVE-LSL-TTS |
| PLT-WINDOW | WindowApi | Platform | Android framework API | Cờ cửa sổ giữ sáng màn hình | — |
| PLT-PROCLIFE | ProcessLifecycle | Platform | Library API | Vòng đời tiến trình (AndroidX): app đang ở tiền cảnh hay không | CMP-LIVE-LSL-DEVICE |
| PLT-SETTINGS | SystemSettingsApi | Platform | Android framework API | Màn cài đặt hệ thống mở bằng intent | — |
| CMP-LIVE-LSL-FGSCTL | FgsController | Data | Kotlin component (Android Context) | Khởi động và dừng LiveForegroundService, chờ kết quả startForeground tối đa 2 giây và trả Result cho LiveEngine (A-SP-56) | PLT-FGS, CMP-CORE-DISP |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton (A-SP-48) | Giữ pha phiên: LiveEngine là nơi ghi duy nhất, các engine đọc qua LiveStateReader; triển khai LiveActivityGate | — |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) của F01 | Ghi log kỹ thuật 30 ngày (append(source, message)), thay cho bảng log riêng của F10 (A-SP-32) | — |
| CMP-CORE-RTS | ReturnTargetStore | Core | Holder của NavTarget | Nhớ màn hình quay lại sau khi đăng nhập (A-SP-60) | — |
| CMP-UI-SES-LIST | SessionListScreen | UI | Compose Screen (F02) | Màn S03 (F02): khi chọn "Tiếp tục phiên" điều hướng sang route prelive kèm sessionId; việc xin quyền micro và LiveEngine.resume do PreLiveViewModel làm (A-SP-62) | CMP-UI-NAV |
| CMP-UI-TPR | TeleprompterPane | UI | Composable (F07) | Pane teleprompter của S10 và điểm móc phím âm lượng | — |
| CMP-UI-ALERT | AlertOverlay | UI | Composable (F08) | Pane cảnh báo Guardian của S10 | — |
| CMP-UI-CLOCK | ClockBar | UI | Composable (F09) | Pane đồng hồ của S10 | — |
| CMP-UI-PANIC | PanicPanel | UI | Composable (F09) | Pane panic của S10 | — |

#### Component Relationships: CM-LiveSessionLifecycle-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent | sync | UI → Presentation |
| R-02 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent | sync | UI → Presentation |
| R-03 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState | event | Presentation → UI |
| R-04 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects | event | Presentation → UI |
| R-05 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects | event | Presentation → UI |
| R-06 | LiveScreen | LiveViewModel | LiveViewModel.onEvent | sync | UI → Presentation |
| R-07 | LiveViewModel | LiveScreen | LiveViewModel.uiState | event | Presentation → UI |
| R-08 | LiveViewModel | LiveScreen | LiveViewModel.effects | event | Presentation → UI |
| R-09 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent | sync | UI → Presentation |
| R-10 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState | event | Presentation → UI |
| R-11 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.effects | event | Presentation → UI |
| R-12 | TeleprompterPresenter | LiveViewModel | TeleprompterPresenter.state | event | Presentation → Presentation |
| R-13 | GuardianPresenter | LiveViewModel | GuardianPresenter.state | event | Presentation → Presentation |
| R-14 | ClockPresenter | LiveViewModel | ClockPresenter.state | event | Presentation → Presentation |
| R-15 | PanicPresenter | LiveViewModel | PanicPresenter.state | event | Presentation → Presentation |
| R-16 | PreLiveScreen | AppNavHost | AppNavHost.navigate | sync | UI → UI |
| R-17 | LiveScreen | AppNavHost | AppNavHost.navigate | sync | UI → UI |
| R-18 | TimelineScreen | AppNavHost | AppNavHost.navigate | sync | UI → UI |
| R-19 | LiveEngine | LiveViewModel | LiveEngine.state | event | Domain → Presentation |
| R-20 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck | sync | Presentation → Domain |
| R-21 | PreLiveViewModel | LiveEngine | LiveEngine.startLive | sync | Presentation → Domain |
| R-22 | LiveViewModel | LiveEngine | LiveEngine.endLive | sync | Presentation → Domain |
| R-23 | LiveEngine | LiveViewModel | LiveEngine.endEvents | event | Domain → Presentation |
| R-24 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession | sync | Presentation → Domain |
| R-25 | LiveEngine | InterruptionHandler | InterruptionHandler.watch | sync | Domain → Domain |
| R-26 | LiveEngine | InterruptionHandler | InterruptionHandler.unwatch | sync | Domain → Domain |
| R-27 | LiveEngine | AudioFocusMonitor | AudioFocusMonitor.requestFocus | sync | Domain → Data |
| R-28 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.requestFocus | sync | Domain → Data |
| R-29 | LiveEngine | AudioFocusMonitor | AudioFocusMonitor.abandonFocus | sync | Domain → Data |
| R-30 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.abandonFocus | sync | Domain → Data |
| R-31 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals | event | Data → Domain |
| R-32 | AudioFocusMonitor | RehearsalController | AudioFocusMonitor.signals | event | Data → Domain |
| R-33 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate | sync | Presentation → Domain |
| R-34 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.guidanceFor | sync | Presentation → Domain |
| R-35 | MicTestService | PreLiveViewModel | MicTestService.run | event | Domain → Presentation |
| R-36 | MicLevelProbe | MicTestService | MicLevelProbe.levels | event | Data → Domain |
| R-37 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot | sync | Presentation → Data |
| R-38 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot | sync | Domain → Data |
| R-39 | RehearsalViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot | sync | Presentation → Data |
| R-40 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes | event | Data → Presentation |
| R-41 | DeviceStatusMonitor | RehearsalViewModel | DeviceStatusMonitor.changes | event | Data → Presentation |
| R-42 | DeviceStatusMonitor | LiveViewModel | DeviceStatusMonitor.thermal | event | Data → Presentation |
| R-43 | LiveEngine | AsrEngine | AsrEngine.start | sync | Domain → Data |
| R-44 | RehearsalController | AsrEngine | AsrEngine.start | sync | Domain → Data |
| R-45 | InterruptionHandler | AsrEngine | AsrEngine.start | sync | Domain → Data |
| R-46 | LiveEngine | AsrEngine | AsrEngine.stop | sync | Domain → Data |
| R-47 | RehearsalController | AsrEngine | AsrEngine.stop | sync | Domain → Data |
| R-48 | InterruptionHandler | AsrEngine | AsrEngine.stop | sync | Domain → Data |
| R-49 | AsrEngine | GuardianEngine | AsrEngine.partials | event | Data → Domain |
| R-50 | AsrEngine | TeleprompterEngine | AsrEngine.partials | event | Data → Domain |
| R-51 | AsrEngine | TeleprompterEngine | AsrEngine.finals | event | Data → Domain |
| R-52 | AsrEngine | GuardianEngine | AsrEngine.finals | event | Data → Domain |
| R-53 | AsrEngine | InterruptionHandler | AsrEngine.errors | event | Data → Domain |
| R-54 | AsrEngine | TeleprompterEngine | AsrEngine.errors | event | Data → Domain |
| R-55 | AsrEngine | LiveEngine | AsrEngine.state | event | Data → Domain |
| R-56 | AsrEngine | LiveViewModel | AsrEngine.state | event | Data → Presentation |
| R-57 | LiveEngine | AsrEngine | AsrEngine.prepare | sync | Domain → Data |
| R-58 | RehearsalController | AsrEngine | AsrEngine.prepare | sync | Domain → Data |
| R-59 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.isAvailable | sync | Data → Data |
| R-60 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.start | sync | Data → Data |
| R-61 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.stop | sync | Data → Data |
| R-62 | SpeechRecognizerAdapter | AsrEngine | SpeechRecognizerAdapter.events | event | Data → Data |
| R-63 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.isAvailable | sync | Data → Data |
| R-64 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.loadModel | sync | Data → Data |
| R-65 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.start | sync | Data → Data |
| R-66 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.stop | sync | Data → Data |
| R-67 | SherpaOnnxAdapter | AsrEngine | SherpaOnnxAdapter.events | event | Data → Data |
| R-68 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.muteForRecognizer | sync | Domain → Data |
| R-69 | RehearsalController | AudioSettingsGuard | AudioSettingsGuard.muteForRecognizer | sync | Domain → Data |
| R-70 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore | sync | Domain → Data |
| R-71 | RehearsalController | AudioSettingsGuard | AudioSettingsGuard.restore | sync | Domain → Data |
| R-72 | LiveEngine | CheckpointWriter | CheckpointWriter.start | sync | Domain → Domain |
| R-73 | LiveEngine | CheckpointWriter | CheckpointWriter.stop | sync | Domain → Domain |
| R-74 | LiveEngine | CheckpointWriter | CheckpointWriter.saveEnd | sync | Domain → Domain |
| R-75 | CheckpointWriter | CheckpointStore | CheckpointStore.saveCheckpoint | sync | Domain → Data |
| R-76 | LiveEngine | CheckpointStore | CheckpointStore.latest | sync | Domain → Data |
| R-77 | TeleprompterEngine | CheckpointStore | CheckpointStore.latest | sync | Domain → Data |
| R-78 | LiveEngine | CheckpointStore | CheckpointStore.deleteCheckpoint | sync | Domain → Data |
| R-79 | LiveEngine | CheckpointStore | CheckpointStore.markStarted | sync | Domain → Data |
| R-80 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded | sync | Domain → Data |
| R-81 | LiveEngine | CheckpointStore | CheckpointStore.openRuns | sync | Domain → Data |
| R-82 | AudioSettingsGuard | CheckpointStore | CheckpointStore.saveAudioBackup | sync | Data → Data |
| R-83 | AudioSettingsGuard | CheckpointStore | CheckpointStore.audioBackup | sync | Data → Data |
| R-84 | AudioSettingsGuard | CheckpointStore | CheckpointStore.clearAudioBackup | sync | Data → Data |
| R-85 | CheckpointStore | LifecycleDao | LifecycleDao.upsertCheckpoint | sync | Data → Data |
| R-86 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint | sync | Data → Data |
| R-87 | CheckpointStore | LifecycleDao | LifecycleDao.deleteCheckpoint | sync | Data → Data |
| R-88 | CheckpointStore | LifecycleDao | LifecycleDao.upsertRun | sync | Data → Data |
| R-89 | CheckpointStore | LifecycleDao | LifecycleDao.endRun | sync | Data → Data |
| R-90 | CheckpointStore | LifecycleDao | LifecycleDao.openRuns | sync | Data → Data |
| R-91 | CheckpointStore | LifecycleDao | LifecycleDao.upsertAudioBackup | sync | Data → Data |
| R-92 | CheckpointStore | LifecycleDao | LifecycleDao.audioBackup | sync | Data → Data |
| R-93 | CheckpointStore | LifecycleDao | LifecycleDao.deleteAudioBackup | sync | Data → Data |
| R-94 | RehearsalViewModel | RehearsalController | RehearsalController.startVoice | sync | Presentation → Domain |
| R-95 | RehearsalViewModel | RehearsalController | RehearsalController.stopVoice | sync | Presentation → Domain |
| R-96 | RehearsalViewModel | RehearsalController | RehearsalController.startListening | sync | Presentation → Domain |
| R-97 | RehearsalViewModel | RehearsalController | RehearsalController.stopListening | sync | Presentation → Domain |
| R-98 | RehearsalViewModel | RehearsalController | RehearsalController.release | sync | Presentation → Domain |
| R-99 | RehearsalController | RehearsalViewModel | RehearsalController.listenAvailable | event | Domain → Presentation |
| R-100 | RehearsalController | RehearsalViewModel | RehearsalController.progress | event | Domain → Presentation |
| R-101 | RehearsalController | TtsReader | TtsReader.prepare | sync | Domain → Data |
| R-102 | RehearsalController | TtsReader | TtsReader.speak | sync | Domain → Data |
| R-103 | RehearsalController | TtsReader | TtsReader.stop | sync | Domain → Data |
| R-104 | TtsReader | RehearsalController | TtsReader.events | event | Data → Domain |
| R-105 | RehearsalController | TtsReader | TtsReader.release | sync | Domain → Data |
| R-106 | RehearsalController | TtsReader | TtsReader.estimateMs | sync | Domain → Data |
| R-107 | LiveEngine | SessionRepository | SessionRepository.get | sync | Domain → Data |
| R-108 | LiveEngine | SessionRepository | SessionRepository.updatePhase | sync | Domain → Data |
| R-109 | ReportRepository | SessionRepository | SessionRepository.updatePhase | sync | Data → Data |
| R-110 | TeleprompterEngine | RehearsalController | TeleprompterEngine.sentences | event | Domain → Domain |
| R-111 | RehearsalViewModel | ScriptRepository | ScriptRepository.blocks | sync | Presentation → Data |
| R-112 | LiveEngine | PreCheckService | PreCheckService.gate | sync | Domain → Domain |
| R-113 | LiveEngine | GuardianEngine | GuardianEngine.arm | sync | Domain → Domain |
| R-114 | LiveEngine | GuardianEngine | GuardianEngine.disarm | sync | Domain → Domain |
| R-115 | CheckpointWriter | ViolationRepository | ViolationRepository.eventsFor | sync | Domain → Data |
| R-116 | LiveEngine | ViolationRepository | ViolationRepository.eventsFor | sync | Domain → Data |
| R-117 | LiveEngine | TeleprompterEngine | TeleprompterEngine.start | sync | Domain → Domain |
| R-118 | RehearsalController | TeleprompterEngine | TeleprompterEngine.startRehearsal | sync | Domain → Domain |
| R-119 | LiveEngine | TeleprompterEngine | TeleprompterEngine.stop | sync | Domain → Domain |
| R-120 | RehearsalController | TeleprompterEngine | TeleprompterEngine.stop | sync | Domain → Domain |
| R-121 | TeleprompterEngine | LiveEngine | TeleprompterEngine.position | event | Domain → Domain |
| R-122 | TeleprompterEngine | CheckpointWriter | TeleprompterEngine.position | event | Domain → Domain |
| R-123 | TeleprompterEngine | RehearsalViewModel | TeleprompterEngine.position | event | Domain → Presentation |
| R-124 | LiveEngine | DirectorClock | DirectorClock.start | sync | Domain → Domain |
| R-125 | LiveEngine | DirectorClock | DirectorClock.stop | sync | Domain → Domain |
| R-126 | LiveEngine | EntitlementRepository | EntitlementRepository.liveLimitMinutes | sync | Domain → Data |
| R-127 | LiveEngine | ReportRepository | ReportRepository.createFor | sync | Domain → Data |
| R-128 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion | event | Data → Presentation |
| R-129 | DictionaryStore | LiveEngine | DictionaryStore.activeVersion | event | Data → Domain |
| R-130 | LiveEngine | TimeSource | TimeSource.nowMs | sync | Domain → Core |
| R-131 | CheckpointWriter | TimeSource | TimeSource.nowMs | sync | Domain → Core |
| R-132 | LiveEngine | TimeSource | TimeSource.elapsedNanos | sync | Domain → Core |
| R-133 | CheckpointWriter | TimeSource | TimeSource.elapsedNanos | sync | Domain → Core |
| R-134 | InterruptionHandler | TimeSource | TimeSource.elapsedNanos | sync | Domain → Core |
| R-135 | PreLiveViewModel | AppDispatchers | AppDispatchers.main | sync | Presentation → Core |
| R-136 | LiveViewModel | AppDispatchers | AppDispatchers.main | sync | Presentation → Core |
| R-137 | RehearsalViewModel | AppDispatchers | AppDispatchers.main | sync | Presentation → Core |
| R-138 | CheckpointStore | AppDispatchers | AppDispatchers.io | sync | Data → Core |
| R-139 | DeviceStatusMonitor | AppDispatchers | AppDispatchers.io | sync | Data → Core |
| R-140 | AudioSettingsGuard | AppDispatchers | AppDispatchers.io | sync | Data → Core |
| R-141 | MicLevelProbe | AppDispatchers | AppDispatchers.io | sync | Data → Core |
| R-142 | LiveEngine | AppDispatchers | AppDispatchers.default | sync | Domain → Core |
| R-143 | InterruptionHandler | AppDispatchers | AppDispatchers.default | sync | Domain → Core |
| R-144 | CheckpointWriter | AppDispatchers | AppDispatchers.default | sync | Domain → Core |
| R-145 | RehearsalController | AppDispatchers | AppDispatchers.default | sync | Domain → Core |
| R-146 | AsrEngine | AppDispatchers | AppDispatchers.default | sync | Data → Core |
| R-147 | MicTestService | AppDispatchers | AppDispatchers.default | sync | Domain → Core |
| R-148 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.isOnDeviceRecognitionAvailable | sync | Data → Platform |
| R-149 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.createOnDeviceSpeechRecognizer | sync | Data → Platform |
| R-150 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.setRecognitionListener | sync | Data → Platform |
| R-151 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.startListening | sync | Data → Platform |
| R-152 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.stopListening | sync | Data → Platform |
| R-153 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.destroy | sync | Data → Platform |
| R-154 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onPartialResults | async | Platform → Data |
| R-155 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onResults | async | Platform → Data |
| R-156 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onError | async | Platform → Data |
| R-157 | MicLevelProbe | AudioRecord | AudioRecord.startRecording | sync | Data → Platform |
| R-158 | SherpaOnnxAdapter | AudioRecord | AudioRecord.startRecording | sync | Data → Platform |
| R-159 | MicLevelProbe | AudioRecord | AudioRecord.read | sync | Data → Platform |
| R-160 | SherpaOnnxAdapter | AudioRecord | AudioRecord.read | sync | Data → Platform |
| R-161 | MicLevelProbe | AudioRecord | AudioRecord.release | sync | Data → Platform |
| R-162 | SherpaOnnxAdapter | AudioRecord | AudioRecord.release | sync | Data → Platform |
| R-163 | AudioFocusMonitor | AudioManager | AudioManager.requestAudioFocus | sync | Data → Platform |
| R-164 | AudioFocusMonitor | AudioManager | AudioManager.abandonAudioFocusRequest | sync | Data → Platform |
| R-165 | AudioManager | AudioFocusMonitor | OnAudioFocusChangeListener.onAudioFocusChange | async | Platform → Data |
| R-166 | AudioFocusMonitor | AudioManager | AudioManager.registerAudioDeviceCallback | sync | Data → Platform |
| R-167 | AudioManager | AudioFocusMonitor | AudioDeviceCallback.onAudioDevicesAdded | async | Platform → Data |
| R-168 | AudioManager | AudioFocusMonitor | AudioDeviceCallback.onAudioDevicesRemoved | async | Platform → Data |
| R-169 | AudioFocusMonitor | AudioManager | AudioManager.registerAudioRecordingCallback | sync | Data → Platform |
| R-170 | AudioManager | AudioFocusMonitor | AudioRecordingCallback.onRecordingConfigChanged | async | Platform → Data |
| R-171 | AudioSettingsGuard | AudioManager | AudioManager.getStreamVolume | sync | Data → Platform |
| R-172 | AudioSettingsGuard | AudioManager | AudioManager.setStreamVolume | sync | Data → Platform |
| R-173 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission | sync | Data → Platform |
| R-174 | PreLiveScreen | RuntimePermissionApi | ActivityResultLauncher.launch | sync | UI → Platform |
| R-175 | RehearsalScreen | RuntimePermissionApi | ActivityResultLauncher.launch | sync | UI → Platform |
| R-176 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.getIntProperty | sync | Data → Platform |
| R-177 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.isCharging | sync | Data → Platform |
| R-178 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations | sync | Data → Platform |
| R-179 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.getCurrentThermalStatus | sync | Data → Platform |
| R-180 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.addThermalStatusListener | sync | Data → Platform |
| R-181 | DeviceStatusMonitor | BatteryPowerApi | Context.registerReceiver | sync | Data → Platform |
| R-182 | BatteryPowerApi | DeviceStatusMonitor | BroadcastReceiver.onReceive | async | Platform → Data |
| R-183 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState | sync | Data → Platform |
| R-184 | ProcessLifecycle | DeviceStatusMonitor | DefaultLifecycleObserver.onStart | async | Platform → Data |
| R-185 | LiveForegroundService | ForegroundServiceApi | Service.stopForeground | sync | Data → Platform |
| R-186 | LiveForegroundService | ForegroundServiceApi | NotificationManager.createNotificationChannel | sync | Data → Platform |
| R-187 | LiveScreen | WindowApi | Window.addFlags | sync | UI → Platform |
| R-188 | LiveScreen | WindowApi | Window.clearFlags | sync | UI → Platform |
| R-189 | PreLiveScreen | SystemSettingsApi | Context.startActivity | sync | UI → Platform |
| R-190 | RehearsalScreen | SystemSettingsApi | Context.startActivity | sync | UI → Platform |
| R-191 | TtsReader | TextToSpeech | TextToSpeech.getVoices | sync | Data → Platform |
| R-192 | TtsReader | TextToSpeech | Voice.getLocale | sync | Data → Platform |
| R-193 | TtsReader | TextToSpeech | Voice.isNetworkConnectionRequired | sync | Data → Platform |
| R-194 | TtsReader | TextToSpeech | TextToSpeech.setVoice | sync | Data → Platform |
| R-195 | TtsReader | TextToSpeech | TextToSpeech.setOnUtteranceProgressListener | sync | Data → Platform |
| R-196 | TtsReader | TextToSpeech | TextToSpeech.speak | sync | Data → Platform |
| R-197 | TtsReader | TextToSpeech | TextToSpeech.stop | sync | Data → Platform |
| R-198 | TtsReader | TextToSpeech | TextToSpeech.shutdown | sync | Data → Platform |
| R-199 | TextToSpeech | TtsReader | UtteranceProgressListener.onStart | async | Platform → Data |
| R-200 | TextToSpeech | TtsReader | UtteranceProgressListener.onDone | async | Platform → Data |
| R-201 | LiveEngine | CheckpointStore | CheckpointStore.saveExecutionRate | sync | Domain → Data |
| R-202 | CheckpointStore | LifecycleDao | LifecycleDao.updateExecutionRate | sync | Data → Data |
| R-203 | AsrEngine | LiveEngine | AsrEngine.finals | event | Data → Domain |
| R-204 | LiveEngine | TranscriptRepository | TranscriptRepository.record | async | Domain → Data |
| R-205 | ConsentStore | LiveEngine | ConsentStore.state | event | Data → Domain |
| R-206 | ConsentStore | PreLiveViewModel | ConsentStore.decided | event | Data → Presentation |
| R-207 | TeleprompterEngine | LiveEngine | TeleprompterEngine.sentences | event | Domain → Domain |
| R-208 | AsrEngine | TeleprompterEngine | AsrEngine.state | event | Data → Domain |
| R-209 | PreLiveViewModel | LiveEngine | LiveEngine.startLiveWithoutAsr | sync | Presentation → Domain |
| R-210 | LiveStateHolder | GuardianEngine | LiveStateReader.state | event | Core → Domain |
| R-211 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state | event | Core → Domain |
| R-212 | LiveStateHolder | DirectorClock | LiveStateReader.state | event | Core → Domain |
| R-213 | LiveStateHolder | CheckpointWriter | LiveStateReader.state | event | Core → Domain |
| R-214 | LiveStateHolder | InterruptionHandler | LiveStateReader.state | event | Core → Domain |
| R-215 | LiveEngine | LiveStateHolder | LiveStateWriter.publish | sync | Domain → Core (A-SP-48) |
| R-216 | LiveStateHolder | SyncEngine | LiveActivityGate.isLive | event | Core → Data |
| R-217 | LiveStateHolder | EntitlementRepository | LiveActivityGate.isLive | event | Core → Data |
| R-218 | InterruptionHandler | LiveEngine | InterruptionHandler.requests | event | Domain → Domain |
| R-219 | LiveEngine | FgsController | FgsController.start | sync | Domain → Data |
| R-220 | LiveEngine | FgsController | FgsController.stop | sync | Domain → Data |
| R-221 | LiveForegroundService | FgsController | FgsController.onStarted | sync | Data → Data |
| R-222 | LiveForegroundService | FgsController | FgsController.onFailed | sync | Data → Data |
| R-223 | FgsController | ForegroundServiceApi | ContextCompat.startForegroundService | sync | Data → Platform |
| R-224 | FgsController | ForegroundServiceApi | Context.stopService | sync | Data → Platform |
| R-225 | LiveForegroundService | ForegroundServiceApi | ServiceCompat.startForeground | sync | Data → Platform |
| R-226 | LiveEngine | TechLogStore | TechLogStore.append | sync | Domain → Data |
| R-227 | InterruptionHandler | TechLogStore | TechLogStore.append | sync | Domain → Data |
| R-228 | CheckpointWriter | TechLogStore | TechLogStore.append | sync | Domain → Data |
| R-229 | PreLiveViewModel | LiveEngine | LiveEngine.resume | sync | Presentation → Domain |
| R-230 | SessionListViewModel | LiveEngine | LiveEngine.declineResume | sync | Presentation → Domain |
| R-231 | SessionListScreen | AppNavHost | AppNavHost.navigate | sync | UI → UI |
| R-232 | PreLiveViewModel | ReturnTargetStore | ReturnTargetStore.remember | sync | Presentation → Core |
| R-233 | AudioFocusMonitor | AudioManager | AudioManager.unregisterAudioDeviceCallback | sync | Data → Platform |
| R-234 | AudioFocusMonitor | AudioManager | AudioManager.unregisterAudioRecordingCallback | sync | Data → Platform |
| R-235 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.removeThermalStatusListener | sync | Data → Platform |
| R-236 | DeviceStatusMonitor | BatteryPowerApi | Context.unregisterReceiver | sync | Data → Platform |
| R-237 | MicLevelProbe | AudioRecord | AudioRecord.stop | sync | Data → Platform |
| R-238 | SherpaOnnxAdapter | AudioRecord | AudioRecord.stop | sync | Data → Platform |
| R-239 | TtsReader | TextToSpeech | TextToSpeech.create | sync | Data → Platform |
| R-240 | TextToSpeech | TtsReader | OnInitListener.onInit | event | Platform → Data |
| R-241 | TextToSpeech | TtsReader | UtteranceProgressListener.onError | event | Platform → Data |
| R-242 | DirectorClock | CheckpointStore | CheckpointStore.latest | sync | Domain → Data |
| R-243 | LiveScreen | TeleprompterPane | TeleprompterPane.render | sync | UI → UI |
| R-244 | LiveScreen | TeleprompterPane | TeleprompterPane.onVolumeKey | sync | UI → UI |
| R-245 | LiveScreen | AlertOverlay | AlertOverlay.render | sync | UI → UI |
| R-246 | LiveScreen | ClockBar | ClockBar.render | sync | UI → UI |
| R-247 | LiveScreen | PanicPanel | PanicPanel.render | sync | UI → UI |
| R-248 | LiveEngine | GuardianEngine | GuardianEngine.mandatoryStatus | sync | Domain → Domain |
| R-249 | PreLiveViewModel | SessionRepository | SessionRepository.get | sync | Presentation → Data |
| R-250 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState | event | Presentation → UI |
| R-251 | AsrEngine | InterruptionHandler | AsrEngine.state | event | Data → Domain |
| R-252 | AsrEngine | GuardianEngine | AsrEngine.state | event | Data → Domain |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 PreLiveScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PRELIVE |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.prelive |

**Description:** The Pre-live checklist screen S09 (route `prelive`). It renders the checklist items, the microphone test, the override confirmation and the guidance from the UiState, and starts the permission request and the system settings screens that the ViewModel asks for.

**Responsibilities:**
- Renders checklist, test result and confirmation from UiState
- Sends every user action to the ViewModel as UiEvent
- Launches permission requests and system settings from UiEffect

**Required Permissions:** N/A

---

#### 2.2.1.2 LiveScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-LIVE |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.live |

**Description:** The Live Mode screen S10 (route `live`) and host of the panes of F07, F08 and F09. It renders the session pane (banner, end control, limit notice) from `LiveUiState` and keeps the screen awake while the session runs. The end control "Kết thúc" is a hold control (PROP-03/U2): while it is pressed the screen shows the progress of the hold, and only when the hold reaches 1 second it sends `LiveUiEvent.EndSession`; a release, or the finger leaving the control, before 1 second cancels the hold, removes the progress within 200 ms and sends nothing. The hold is local UI state, so no ViewModel call and no dialog exist for it (A-F10-237). In landscape the end control and the clock pane of F09 sit in the left column (PROP-03/U5).

**Responsibilities:**
- Renders the session pane and hosts the other panes
- Sets and clears the keep-screen-on window flag
- Draws the progress of the hold on "Kết thúc" and sends the end action to the ViewModel as UiEvent only after a hold of 1 second
- Places the end control and the clock pane in the left column in landscape

**Required Permissions:** N/A

---

#### 2.2.1.3 RehearsalScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-REHEARSE |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.rehearsal |

**Description:** The Rehearsal screen S14 (route `rehearsal`) on a Pure Black background. It renders the script with the marked sentence, the start control of the voice rehearsal and the controls "Nghe thử" and "Dừng" from the UiState.

**Responsibilities:**
- Renders script, marked sentence and estimated duration
- Shows or hides "Nghe thử" from UiState
- Sends every user action to the ViewModel as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.4 PreLiveViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PRELIVEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.prelive |

**Description:** Holds the UiState of S09 and handles the start action of S08. It combines the device status, the microphone test result and the dictionary version into the checklist, decides when the override confirmation is needed and sends the start commands to LiveEngine: `beginPrecheck` from S08 (called again with `overridden = true` after the confirmation of the dialog of PreCheck), `startLive` from S09 and `startLiveWithoutAsr` when the user accepts the offer of the fixed-pace scroll mode that it shows with the no-engine message (A-SP-46). It reads the consent decision before the first use of the microphone. It is scoped to the session flow graph so that one instance serves S08 and S09.

**Responsibilities:**
- Builds the checklist state from device, test and dictionary
- Turns start taps into LiveEngine commands, with a second `beginPrecheck` call after the dialog of PreCheck is confirmed
- Reads `ConsentStore.decided()` before the first use of the microphone and opens `login?step=consent` when no decision exists
- Shows the offer of the fixed-pace scroll mode on S09 when no ASR engine can start and starts the session without a recognizer when it is accepted (A-SP-46)
- Keeps the gate dialog in the UiState and handles `GateDialogResult` (CANCELLED clears `busy`, A-SP-63)
- Handles the resume of a RECOVERABLE session: when S09 opens (`ScreenShown`) it reads the record with `SessionRepository.get`, and when the phase is RECOVERABLE it asks the microphone permission and calls `LiveEngine.resume` (A-SP-62, A-F10-235); "Bỏ phiên" is not handled here: `SessionListViewModel` calls `LiveEngine.declineResume`
- Asks the notification permission on API 33+ right after the microphone permission; a refusal never blocks the start (A-F10-207)
- Remembers S09 in `ReturnTargetStore` before it opens the consent screen of the guest flow (A-SP-60)
- Emits navigation, permission, settings, snackbar and start-failure effects

**Required Permissions:** N/A

---

#### 2.2.1.5 LiveViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-LIVEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.live |

**Description:** Holds the `LiveUiState` of S10. It builds the session pane itself from the session phase and the ASR state and combines it with the states of the four pane Presenters of F07, F08 and F09, which are RELATED components (A-SP-21). It also routes the end action and the end event to the screen.

**Responsibilities:**
- Composes LiveUiState from the session pane and the pane states
- Maps session phase and thermal level to the session pane (the fixed-pace offer belongs to the teleprompter pane of F07, A-SP-29)
- Routes the end action and the end event to navigation

**Required Permissions:** N/A

---

#### 2.2.1.6 RehearsalViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-REHEARSEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.rehearsal |

**Description:** Holds the UiState of S14. It tracks the microphone permission and the availability of the device voice, hides or shows the listen control and turns the start, stop and listen actions into commands for RehearsalController.

**Responsibilities:**
- Builds script, controls and marked sentence for S14
- Tracks permission and voice availability for the controls
- Turns user actions into rehearsal commands

**Required Permissions:** N/A

---

#### 2.2.1.7 LiveEngine

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-ENGINE |
| Layer | Domain |
| Type | Kotlin state machine (pure, no Android dependency) |
| Package | app.livedirector.live |

**Description:** The session state machine of the Live Mode and owner of the shared ports SP-01 and SP-02 with the Data adapters of the asr module. It moves the session through PRECHECK, LIVE, PAUSED_*, FALLBACK, ENDED and RECOVERABLE, orchestrates the engines of F07, F08 and F09 and writes the phase: it calls `SessionRepository.updatePhase` and then `LiveStateWriter.publish` of `LiveStateHolder`, which implements `LiveStateReader` and `LiveActivityGate` (A-SP-48). It starts the session in the order foreground service and audio focus, `GuardianEngine.arm`, `TeleprompterEngine.start`, `DirectorClock.start`, `AsrEngine.start`, then writes LIVE and only then opens S10 (A-SP-54); it ends it by taking the snapshot of the mandatory phrases, stopping the recognizer, writing ENDED, stopping the engines, `disarm()`, building `EndedHandover` and calling `ReportRepository.createFor`. It is the owner of the calls `AsrEngine.start` and `AsrEngine.stop`, with `InterruptionHandler` and `RehearsalController` (A-SP-55). `beginPrecheck` is the only writer of READY to PRECHECK (A-SP-28). It maps the scroll mode of F07 to the phase, hands each final text to `TranscriptRepository.record` while consent (b) is on and builds the progress of each block of the handover from the sentence list of F07 and the last checkpoint, stores the execution rate of the report after `ReportRepository.createFor` returns and deletes the checkpoint after the hand over; it never calls `TelemetryQueue.record` for a match with `MatchHit.source = PERSONAL` (A-SP-27, A-SP-29, A-SP-39, A-SP-44, A-SP-46). `startLiveWithoutAsr` starts the session without a recognizer after the user accepted the offer on S09.

**Responsibilities:**
- Applies the session phase table, writes the phase and publishes it through `LiveStateWriter`
- Commits the pause and the resume requested by `InterruptionHandler.requests` and maps the scroll mode of F07 (FALLBACK first, then the recognizer stops)
- Starts the session in the order of A-SP-54, with compensation when the Guardian or the recognizer fails to start, and stops the microphone service, the recognizer and the engines
- Ends the session on request or at the Free limit, hands it over with the progress of each block, stores the execution rate of the report and then deletes the checkpoint
- Starts the session without a recognizer after the offer of the fixed-pace scroll mode is accepted on S09
- Maps the scroll mode of F07 to the phase and hands the final text to the transcript store when consent (b) is on

**Required Permissions:** N/A

---

#### 2.2.1.8 InterruptionHandler

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-INT |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.interrupt |

**Description:** Keeps the set of lost audio resources from the signals of the operating system, asks LiveEngine to pause and to resume the session through the Flow `InterruptionHandler.requests` (it never injects or calls LiveEngine, A-SP-48), restarts the recognizer after a recovered interruption, after a recoverable ASR error or after a recognition that ended, in LIVE and in PAUSED_MANUAL (the Guardian keeps listening during a manual pause, A-SP-72), and retries every 2 seconds when the start fails, writing one technical log line per failed start with `TechLogStore.append`. A recognition that ended because the speaker was silent is not an error, and an error produced by its own restart is ignored. It makes no offer of the fixed-pace mode: LiveTeleprompter counts the ASR errors and shows the offer (A-SP-29).

**Responsibilities:**
- Tracks lost resources and resumes only when all returned
- Restarts the recognizer within 2 seconds and retries on failure
- Keeps the recognizer running in LIVE and PAUSED_MANUAL; starts it again when the phase goes from PAUSED_MANUAL to LIVE, `AsrEngine.state` is IDLE or FAILED and no start is pending (A-SP-72)
- Does not restart the recognizer and ignores the state IDLE while the session phase is FALLBACK or ENDED, or while a resource is lost; the loop stops when one of these begins (A-SP-29, A-SP-55, A-SP-72)

**Required Permissions:** N/A

---

#### 2.2.1.9 ChecklistEvaluator

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-CHECK |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.live.checklist |

**Description:** Evaluates the five items of the pre-live checklist from a device snapshot, the microphone test result and the dictionary version, marks which failed items can be overridden and provides the battery-optimization guidance for Xiaomi, Samsung, Oppo and Vivo.

**Responsibilities:**
- Evaluates the five checklist items
- Marks failed items that can be overridden
- Provides the manufacturer guidance text keys

**Required Permissions:** N/A

---

#### 2.2.1.10 MicTestService

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-MICTEST |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.live.checklist |

**Description:** Runs the 5-second microphone test. It collects the level samples of the probe, keeps the peak level, concludes pass at -40 dBFS or higher and drops all samples at the end, so that no audio is kept (BR-004).

**Responsibilities:**
- Runs the 5-second test and streams the level
- Keeps the peak level and concludes pass or fail
- Keeps no audio after the test

**Required Permissions:** N/A

---

#### 2.2.1.11 CheckpointWriter

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-CKPTW |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.checkpoint |

**Description:** Writes the checkpoint of the running session every 5 seconds, also in the paused states. A failed write is logged and retried in the next cycle without touching the session. It also retries to save the end data every 5 seconds when the first save failed.

**Responsibilities:**
- Writes one checkpoint every 5 seconds
- Logs a failed write and retries in the next cycle
- Retries the save of the end data every 5 seconds

**Required Permissions:** N/A

---

#### 2.2.1.12 RehearsalController

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-REH |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.rehearsal |

**Description:** Runs the rehearsal of a READY session without scoring: the voice rehearsal with the recognizer and the teleprompter, and the listen mode that reads the script sentence by sentence. The two modes never run together. It starts the voice rehearsal with `TeleprompterEngine.startRehearsal` and takes the sentences of the reading from `TeleprompterEngine.sentences()`; it has no sentence splitter of its own (A-SP-30). It never changes the session phase and never stores an event.

**Responsibilities:**
- Runs the voice rehearsal and the listen mode exclusively
- Switches mode by releasing the microphone and the audio settings first
- Stops the reading when the audio focus is lost

**Required Permissions:** N/A

---

#### 2.2.1.13 LiveForegroundService

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-FGS |
| Layer | Data |
| Type | Android Service (foreground service type microphone) |
| Package | app.livedirector.live.service |

**Description:** The Android foreground service of type microphone that keeps the Live Mode alive. It is started only by LiveEngine after a user action while the app is visible (C-3) and shows the ongoing notification. It holds no session logic.

**Responsibilities:**
- Starts as foreground service with the microphone type
- Shows the ongoing notification while the session runs
- Stops itself when the session ends

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android (runtime) | Capture the microphone for the 5-second test, the recognizer and the offline model engine |
| android.permission.FOREGROUND_SERVICE | Android (normal) | Run the session as a foreground service |
| android.permission.FOREGROUND_SERVICE_MICROPHONE | Android (normal, API 34+) | Declare the foreground service type microphone |
| android.permission.POST_NOTIFICATIONS | Android (runtime, API 33+) | Show the ongoing notification of the foreground service |

Runtime permissions RECORD_AUDIO and POST_NOTIFICATIONS are requested on S09 before the start; on denial of RECORD_AUDIO the session stays in PRECHECK (C-3).

---

#### 2.2.1.14 CheckpointStore

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-CKPT |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.live.checkpoint |

**Description:** The single access point to the local lifecycle data: the latest checkpoint, the start and end data and the execution rate of a live run, and the original audio volume. The technical log is kept by `TechLogStore` of F01 (A-SP-32). It never stores audio or transcript (BR-004).

**Responsibilities:**
- Keeps only the latest checkpoint of a session
- Stores start, end, execution rate and original audio values of a run

**Required Permissions:** N/A

---

#### 2.2.1.15 LifecycleDao

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.live.checkpoint |

**Description:** Room access to the tables `checkpoints`, `live_runs` and `audio_backup`. `live_runs` is a user table with owner, update time, deletion time and dirty flag (A-SP-20) that does not sync (`sync=false`, A-SP-57); the other tables are local device data. System writes on `live_runs` go through the `UserTableDao` convention of F01.

**Responsibilities:**
- Upserts and deletes the checkpoint row of a session
- Reads and writes the start and end of a run
- Reads and writes the audio backup

**Required Permissions:** N/A

---

#### 2.2.1.16 DeviceStatusMonitor

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-DEVICE |
| Layer | Data |
| Type | Adapter (PLT-PERM, PLT-BATT, PLT-PROCLIFE); implements the Domain port DeviceStatusSource |
| Package | app.livedirector.live.device |

**Description:** Reads the microphone permission, battery level, charging state, battery-optimization exemption, foreground state and manufacturer as one snapshot and publishes a new snapshot when one of them changes. It also publishes the thermal level.

**Responsibilities:**
- Reads the device snapshot on demand
- Publishes a snapshot when permission, battery or foreground changes
- Publishes the thermal level

**Required Permissions:** N/A

---

#### 2.2.1.17 AudioFocusMonitor

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-FOCUS |
| Layer | Data |
| Type | Adapter (PLT-AUDIOMGR); implements the Domain port InterruptionSource |
| Package | app.livedirector.live.interrupt |

**Description:** Requests and abandons the audio focus and turns the callbacks of the operating system (audio focus, headset route, microphone taken by another app) into signals that a resource was lost or returned. It reads nothing from other apps (C-4).

**Responsibilities:**
- Requests and abandons the audio focus
- Emits a signal when a resource is lost or returned
- Reads only operating-system signals, never other apps

**Required Permissions:** N/A

---

#### 2.2.1.18 AudioSettingsGuard

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-AUDSET |
| Layer | Data |
| Type | Adapter (PLT-AUDIOMGR) |
| Package | app.livedirector.live.audio |

**Description:** Mutes the media stream for the platform recognizer after it recorded the original volume in the local database, and restores it when the session is left, also after the process was killed. The app never changes the audio mode, so it declares no MODIFY_AUDIO_SETTINGS (A-F10-215).

**Responsibilities:**
- Records the original volume before any change
- Mutes the media stream for the platform recognizer
- Restores the volume and deletes the recorded value

**Required Permissions:** N/A

---

#### 2.2.1.19 TtsReader

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-TTS |
| Layer | Data |
| Type | Adapter (PLT-TTS) |
| Package | app.livedirector.live.rehearsal |

**Description:** Reads the script sentence by sentence with an installed Vietnamese voice that runs without a network. It reports when each sentence starts and ends and estimates the total duration. It keeps no audio.

**Responsibilities:**
- Finds a Vietnamese voice that needs no network
- Reads each sentence as one utterance and reports progress
- Estimates the reading duration
- Needs the intent filter `android.intent.action.TTS_SERVICE` in the manifest `<queries>` on API 30+ to see the installed engines (A-F10-213)

**Required Permissions:** N/A

---

#### 2.2.1.20 AsrEngine

| Item | Value |
| --- | --- |
| Component ID | CMP-ASR |
| Layer | Data |
| Type | Kotlin interface + engine selector (adapters SpeechRecognizerAdapter, SherpaOnnxAdapter) |
| Package | app.livedirector.asr |

**Description:** The speech recognition port of the project (SP-01). It chooses the engine at run time, never a network recognizer, starts and stops it and merges the events of the adapters into the partial, final, error and state flows; the state is FAILED when no engine can start, which F07 reads at its start (A-SP-46).

**Responsibilities:**
- Selects an engine that works offline at run time
- Starts and stops the selected engine
- Publishes partial, final, error and state flows

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android (runtime) | Capture the microphone for the 5-second test, the recognizer and the offline model engine |

Runtime permission RECORD_AUDIO must be granted before start; the caller checks it.

---

#### 2.2.1.21 SpeechRecognizerAdapter

| Item | Value |
| --- | --- |
| Component ID | CMP-ASR-LSL-SR |
| Layer | Data |
| Type | Adapter (PLT-SPEECH) |
| Package | app.livedirector.asr |

**Description:** Wraps the on-device `SpeechRecognizer` of Android. It checks at run time whether the on-device recognizer is available and converts the listener callbacks, which run on the Main thread, into events.

**Responsibilities:**
- Checks on-device availability at run time
- Starts and stops the platform recognizer
- Converts listener callbacks into engine events

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android (runtime) | Capture the microphone for the 5-second test, the recognizer and the offline model engine |

Uses the microphone through the platform recognizer; RECORD_AUDIO granted by the caller.

---

#### 2.2.1.22 SherpaOnnxAdapter

| Item | Value |
| --- | --- |
| Component ID | CMP-ASR-LSL-SHERPA |
| Layer | Data |
| Type | Adapter (offline model engine; PLT-AUDIOREC) |
| Package | app.livedirector.asr |

**Description:** Wraps the offline model engine. It checks that the model files exist in the internal storage, loads the model and reads the microphone directly, so that no recognizer beep occurs and no volume is changed. The audio stays in RAM.

**Responsibilities:**
- Checks the model files and loads the model
- Reads the microphone and decodes in RAM
- Converts decoder output into engine events

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android (runtime) | Capture the microphone for the 5-second test, the recognizer and the offline model engine |

Reads the microphone itself; RECORD_AUDIO granted by the caller.

---

#### 2.2.1.23 MicLevelProbe

| Item | Value |
| --- | --- |
| Component ID | CMP-ASR-LSL-PROBE |
| Layer | Data |
| Type | Adapter (PLT-AUDIOREC) |
| Package | app.livedirector.asr |

**Description:** Opens the microphone for the given time, converts each buffer into a level in dBFS and drops the buffer at once. It never writes audio to disk or network (BR-004).

**Responsibilities:**
- Opens the microphone for a given duration
- Emits one level sample per buffer
- Releases the microphone and drops every buffer

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android (runtime) | Capture the microphone for the 5-second test, the recognizer and the offline model engine |

Runtime permission RECORD_AUDIO granted by the caller before the test.

---

#### 2.2.1.24 LiveActivityGate

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACT |
| Layer | Core |
| Type | Kotlin interface (isLive flow) implemented by LiveStateHolder |
| Package | app.livedirector.core.gate |

**Description:** The core-owned interface through which low modules learn that a live session is running (A-SP-02). It is true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK. LiveStateHolder (Core) implements it since A-SP-48; LiveEngine only writes the phase through `LiveStateWriter`.

**Responsibilities:**
- Exposes whether a live session is running
- Keeps core free of a dependency on live-engine
- Is implemented by LiveStateHolder

**Required Permissions:** N/A

---

#### 2.2.1.25 FgsController

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-LSL-FGSCTL |
| Layer | Data |
| Type | Kotlin component (Android Context) |
| Package | app.livedirector.live.service |

**Description:** Starts and stops `LiveForegroundService` for LiveEngine and returns the real result of the start. `start` calls `ContextCompat.startForegroundService` and waits at most 2 seconds for a `CompletableDeferred<Result<Unit>>` that `LiveForegroundService` completes through `onStarted` (after `ServiceCompat.startForeground` with the type microphone) or `onFailed(cause)`; a timeout or a refusal returns `Result.failure`, which LiveEngine turns into `LiveStartError.ServiceRefused(cause)` (A-SP-56). `stop` calls `Context.stopService`.

**Responsibilities:**
- Starts the service only for a start requested by LiveEngine after a user action while the app is visible (C-3)
- Returns the real outcome of `startForeground` within 2 seconds
- Stops the service within 2 seconds of the end request

**Required Permissions:** N/A (the permissions are declared for LiveForegroundService; the manifest declares FOREGROUND_SERVICE_MICROPHONE)

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in LiveSessionLifecycle function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | TimelineScreen | CMP-UI-TIMELINE | UI | Screen S08 (F06); its start control sends StartRequested to PreLiveViewModel, it shows the confirmation dialog of PreCheck when PreLiveViewModel asks for it and shows the dialog from `PreLiveUiState.gateDialog` and sends `GateDialogResult` (CONFIRMED or CANCELLED) after the dialog closes (A-SP-28, A-SP-63) | LD_LivePrecheck_UC_001: tap "Bắt đầu", dialog on a BLOCKED gate |
| 2 | AppNavHost | CMP-UI-NAV | UI | Performs the `UiEffect.Navigate` of the three screens of this function | LD_LivePrecheck_UC_001: open S09<br>LD_LivePrecheck_UC_002: open S10<br>LD_LiveSessionEnd_UC_001: open S11 |
| 3 | SessionListViewModel | CMP-UI-SES-LISTVM | Presentation | ViewModel of S03 (F02); it asks LiveEngine for the recoverable session when S03 opens, shows the offer "Tiếp tục phiên" and "Bỏ phiên" and calls `LiveEngine.declineResume` for the second (A-SP-62) | LD_LiveCheckpoint_UC_002: offer, resume and decline |
| 4 | TeleprompterPresenter | CMP-UI-TPRPRES | Presentation | Pane Presenter of F07; LiveViewModel collects its state into `LiveUiState` | LD_LivePrecheck_UC_002: state of the teleprompter pane |
| 5 | GuardianPresenter | CMP-UI-ALERTPRES | Presentation | Pane Presenter of F08; LiveViewModel collects its state into `LiveUiState` | LD_LivePrecheck_UC_002: state of the alert pane |
| 6 | ClockPresenter | CMP-UI-CLOCKPRES | Presentation | Pane Presenter of F09; LiveViewModel collects its state into `LiveUiState` | LD_LivePrecheck_UC_002: state of the clock pane |
| 7 | PanicPresenter | CMP-UI-PANICPRES | Presentation | Pane Presenter of F09; LiveViewModel collects its state into `LiveUiState` | LD_LivePrecheck_UC_002: state of the panic pane |
| 8 | PreCheckService | CMP-LIVE-PRE | Domain | Decides the gate of FR-PRE-004 when LiveEngine.beginPrecheck asks after the tap on "Bắt đầu" on S08; the content of the confirmation dialog and its log line belong to F04 | LD_LivePrecheck_UC_001: gate before PRECHECK |
| 9 | GuardianEngine | CMP-LIVE-GUARD | Domain | Armed when the session enters LIVE (after the foreground service, before the teleprompter) and disarmed with `suspend disarm()` after ENDED; it reads the phase through `LiveStateReader` (A-SP-48, A-SP-49, A-SP-54) | LD_LivePrecheck_UC_002: arm at LIVE<br>LD_LiveCheckpoint_UC_002: restore the said events at resume<br>LD_LiveSessionEnd_UC_001: disarm at ENDED |
| 10 | TeleprompterEngine | CMP-LIVE-TPR | Domain | Started with the session and stopped at its end; its position goes into the checkpoint and its scroll mode is mapped to PAUSED_MANUAL and FALLBACK; it counts the ASR errors and owns the fixed-pace offer (A-SP-29); it drives the voice rehearsal through startRehearsal and gives the sentences of the script (A-SP-30); it reads the phase through `LiveStateReader` and its scroll mode is mapped to the phase by LiveEngine | LD_LivePrecheck_UC_002: start at LIVE<br>LD_LiveInterruption_UC_002: count the errors, show the offer<br>LD_LiveCheckpoint_UC_001: sentence position<br>LD_LiveCheckpoint_UC_002: restore the position<br>LD_Rehearsal_UC_001: scroll by the voice<br>LD_Rehearsal_UC_002: sentences to read |
| 11 | DirectorClock | CMP-LIVE-CLOCK | Domain | Started once by LiveEngine after the teleprompter and stopped at the end (F09 does not start it again); it reads the phase through `LiveStateReader` and the elapsed time of a resumed session from `CheckpointStore.latest`; it keeps counting while the session is paused | LD_LivePrecheck_UC_002: start at LIVE<br>LD_LiveInterruption_UC_001: keeps running<br>LD_LiveSessionEnd_UC_001: stop at ENDED |
| 12 | SessionRepository | CMP-CORE-SESS | Data | Gives the session record and writes every phase change; it checks each change against the phase table of the SRS | LD_LivePrecheck_UC_001: set PRECHECK<br>LD_LivePrecheck_UC_002: set LIVE<br>LD_LiveInterruption_UC_001: set PAUSED_INTERRUPTED<br>LD_LiveInterruption_UC_002: set LIVE again<br>LD_LiveCheckpoint_UC_002: set RECOVERABLE, READY, ENDED<br>LD_LiveSessionEnd_UC_001: set ENDED<br>LD_LiveSessionEnd_UC_002: publish REPORTED |
| 13 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the session limit of the plan: 30 minutes for Free, none for Pro; it also reads `LiveActivityGate.isLive` | LD_LiveSessionEnd_UC_001: Free limit or no limit |
| 14 | ReportRepository | CMP-CORE-RPT | Data | Creates the report of an ended session and moves ENDED to REPORTED (F11, SP-16) | LD_LiveSessionEnd_UC_001: create the report at ENDED<br>LD_LiveSessionEnd_UC_002: hand over the ended session |
| 15 | DictionaryStore | CMP-DICT | Data | Gives the active dictionary version shown on the checklist and stored for the session | LD_LivePrecheck_UC_001: show the version<br>LD_LivePrecheck_UC_002: store the version |
| 16 | ScriptRepository | CMP-CORE-SCRIPT | Data | Gives the script blocks that S14 shows; the sentences of the rehearsal come from TeleprompterEngine (A-SP-30) | LD_Rehearsal_UC_001: show the script |
| 17 | ViolationRepository | CMP-CORE-VIOL | Data | Gives the stored violation events of the session; only keyword, time and severity (BR-004) | LD_LiveCheckpoint_UC_001: violation counters<br>LD_LiveSessionEnd_UC_001: violation count of the handover |
| 18 | SyncEngine | CMP-SYNC-ENGINE | Data | Collects `LiveActivityGate.isLive` (LiveStateHolder) and does nothing while a live session runs | LD_LivePrecheck_UC_002: becomes inactive at LIVE<br>LD_LiveSessionEnd_UC_001: becomes active after ENDED |
| 19 | TimeSource | CMP-CORE-TIME | Core | Gives the wall time and the monotonic time for the stored times and the elapsed time | LD_LivePrecheck_UC_002: start time<br>LD_LiveCheckpoint_UC_001: checkpoint time<br>LD_LiveCheckpoint_UC_002: elapsed time on resume |
| 20 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main, IO and Default dispatchers | LD_LivePrecheck_UC_002: choose the dispatcher of the start<br>LD_LiveCheckpoint_UC_001: choose the dispatcher of the writer |
| 21 | SpeechRecognizer | PLT-SPEECH | Platform | Android speech recognition API used by SpeechRecognizerAdapter; callbacks arrive on the Main thread | LD_LivePrecheck_UC_002: start the platform recognizer<br>LD_LiveInterruption_UC_002: restart it |
| 22 | AudioRecord | PLT-AUDIOREC | Platform | Android microphone reader used by MicLevelProbe and SherpaOnnxAdapter; buffers stay in RAM | LD_LivePrecheck_UC_001: 5-second test<br>LD_LivePrecheck_UC_002: offline engine |
| 23 | AudioManager | PLT-AUDIOMGR | Platform | Android audio service: audio focus, headset route, microphone use, stream volume | LD_LivePrecheck_UC_002: mute the media stream<br>LD_LiveInterruption_UC_001: focus and route signals<br>LD_LiveInterruption_UC_003: restore volume<br>LD_Rehearsal_UC_002: audio focus of the reading |
| 24 | ForegroundServiceApi | PLT-FGS | Platform | Android service and notification APIs for the foreground service of type microphone | LD_LivePrecheck_UC_002: start the service<br>LD_LiveSessionEnd_UC_001: stop the service |
| 25 | RuntimePermissionApi | PLT-PERM | Platform | Android runtime permission check and request for the microphone | LD_LivePrecheck_UC_001: permission item<br>LD_LiveCheckpoint_UC_002: resume needs the permission<br>LD_Rehearsal_UC_001: rehearsal needs the permission |
| 26 | BatteryPowerApi | PLT-BATT | Platform | Android battery level, charging state, battery-optimization state and thermal status | LD_LivePrecheck_UC_001: battery items<br>LD_LivePrecheck_UC_001: battery optimization |
| 27 | TextToSpeech | PLT-TTS | Platform | Android text-to-speech service and its installed voices | LD_Rehearsal_UC_002: read the script<br>LD_Rehearsal_UC_002: hide the control without a voice |
| 28 | WindowApi | PLT-WINDOW | Platform | Android window flags; the screen is kept awake with `FLAG_KEEP_SCREEN_ON` | LD_LivePrecheck_UC_002: keep the screen awake<br>LD_LiveSessionEnd_UC_001: release the flag |
| 29 | ProcessLifecycle | PLT-PROCLIFE | Platform | AndroidX process lifecycle that tells whether the app is in the foreground | LD_LivePrecheck_UC_002: foreground check |
| 30 | SystemSettingsApi | PLT-SETTINGS | Platform | Android system settings screens opened through an intent (app details, battery optimization) | LD_LivePrecheck_UC_001: open the settings screens |
| 31 | ConsentStore | CMP-CORE-CONSENT | Data | Consent state and the stored decision of the current owner (F01); PreLiveViewModel reads whether a decision exists before the first use of the microphone and LiveEngine reads consent (b) before it stores a final text (A-SP-39) | LD_LivePrecheck_UC_001: decision before the microphone test<br>LD_LivePrecheck_UC_002: decision before the start; consent (b) for the final text |
| 32 | TranscriptRepository | CMP-CORE-ACC-TRANSCRIPT | Data | Stores a final text on the device only when the privacy mode is OFF and consent (b) is granted (F01); LiveEngine calls it off the 300 ms path (A-SP-39) | LD_LivePrecheck_UC_002: store the final text of the live session |
| 33 | LiveStateHolder | CMP-CORE-LSH | Core | Holds the session phase; LiveEngine writes it through `LiveStateWriter.publish`, the engines read it through `LiveStateReader.state`, and it implements `LiveActivityGate.isLive` (A-SP-48) | All usecases: the phase is published at every change |
| 34 | TechLogStore | CMP-CORE-ACC-TECHLOG | Data | Technical log of F01 kept 30 days; LiveEngine, InterruptionHandler and CheckpointWriter call `append(source, message)` (A-SP-32); no audio and no transcript | LD_LiveCheckpoint_UC_001: write failure<br>LD_LiveInterruption_UC_002: failed restart<br>LD_LivePrecheck_UC_002: override, start failure |
| 35 | ReturnTargetStore | CMP-CORE-RTS | Core | Keeps the `NavTarget` to come back to after sign-in; PreLiveViewModel remembers S09 before the consent screen opens (A-SP-60) | LD_LivePrecheck_UC_002: no consent decision stored |
| 36 | SessionListScreen | CMP-UI-SES-LIST | UI | Screen S03 (F02): it shows the offer "Tiếp tục phiên" of SessionListViewModel; a tap navigates to the route `prelive` with the session id and PreLiveViewModel runs the resume (A-SP-62, A-F10-235) | LD_LiveCheckpoint_UC_002: resume or decline after a crash |
| 37 | TeleprompterPane | CMP-UI-TPR | UI | Composable pane of F07 drawn by LiveScreen; its `onVolumeKey` is called from the key dispatch of S10 (IF-MEDIA-KEYS) | LD_LivePrecheck_UC_002: S10 opens with the panes |
| 38 | AlertOverlay | CMP-UI-ALERT | UI | Composable pane of F08 (border, banner, reminder card) drawn by LiveScreen | LD_LivePrecheck_UC_002: S10 opens with the panes |
| 39 | ClockBar | CMP-UI-CLOCK | UI | Composable pane of F09 (clock) drawn by LiveScreen | LD_LivePrecheck_UC_002: S10 opens with the panes |
| 40 | PanicPanel | CMP-UI-PANIC | UI | Composable pane of F09 (panic buttons and popup) drawn by LiveScreen | LD_LivePrecheck_UC_002: S10 opens with the panes |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | PreLiveScreen | PreLiveViewModel | Presentation Dependency | Receive one user action of S09 or the start action of S08 | UI to Presentation |
| 2 | TimelineScreen | PreLiveViewModel | Presentation Dependency | Receive one user action of S09 or the start action of S08 (StartRequested, GateDialogResult) | UI to Presentation |
| 3 | PreLiveViewModel | PreLiveScreen | Flow Subscription | Expose the checklist state of S09 (and 1 more call) | Presentation to UI |
| 4 | PreLiveViewModel | TimelineScreen | Flow Subscription | Stream one-shot effects: navigation, the confirmation dialog of PreCheck, permission request, system settings, snackbar (and the state with the gate dialog, A-SP-63) | Presentation to UI |
| 5 | LiveScreen | LiveViewModel | Presentation Dependency | Receive one user action of S10 | UI to Presentation |
| 6 | LiveViewModel | LiveScreen | Flow Subscription | Expose the composed state of S10 (and 1 more call) | Presentation to UI |
| 7 | RehearsalScreen | RehearsalViewModel | Presentation Dependency | Receive one user action of S14 | UI to Presentation |
| 8 | RehearsalViewModel | RehearsalScreen | Flow Subscription | Expose the state of S14 (and 1 more call) | Presentation to UI |
| 9 | TeleprompterPresenter | LiveViewModel | Flow Subscription | Expose the state of the teleprompter pane | Presentation to Presentation |
| 10 | GuardianPresenter | LiveViewModel | Flow Subscription | Expose the state of the alert pane | Presentation to Presentation |
| 11 | ClockPresenter | LiveViewModel | Flow Subscription | Expose the state of the clock pane | Presentation to Presentation |
| 12 | PanicPresenter | LiveViewModel | Flow Subscription | Expose the state of the panic pane | Presentation to Presentation |
| 13 | PreLiveScreen | AppNavHost | UseCase Dependency | Perform the Navigate effect of a screen of this function | UI to UI |
| 14 | LiveScreen | AppNavHost | UseCase Dependency | Perform the Navigate effect of a screen of this function | UI to UI |
| 15 | TimelineScreen | AppNavHost | UseCase Dependency | Perform the Navigate effect of a screen of this function | UI to UI |
| 16 | LiveEngine | GuardianEngine | Flow Subscription | Publish the session phase to the engines and to S10 | Domain to Domain |
| 17 | LiveEngine | TeleprompterEngine | Flow Subscription | Publish the session phase to the engines and to S10 | Domain to Domain |
| 18 | LiveEngine | DirectorClock | Flow Subscription | Publish the session phase to the engines and to S10 | Domain to Domain |
| 19 | LiveEngine | LiveViewModel | Flow Subscription | Publish the session phase to S10 through the facade `LiveEngine.state` (and 1 more call) | Domain to Presentation |
| 20 | LiveEngine | CheckpointWriter | Flow Subscription | Publish the session phase to the engines and to S10 | Domain to Domain |
| 21 | PreLiveViewModel | LiveEngine | UseCase Dependency | Ask the pre-check gate, start the session and resume or decline a recoverable session (and 4 more calls) | Presentation to Domain |
| 22 | LiveViewModel | LiveEngine | UseCase Dependency | End the session on user request or at the Free limit and hand it over to the report | Presentation to Domain |
| 23 | SessionListViewModel | LiveEngine | UseCase Dependency | Ask for the recoverable session after the audio restoration (return the offer "Tiếp tục phiên") and decline the offer when the user chooses "Bỏ phiên" (and 1 more call) | Presentation to Domain |
| 24 | InterruptionHandler | LiveEngine | Flow Subscription | Ask LiveEngine to pause or to resume the session (InterruptionRequest); the handler never calls LiveEngine (A-SP-48) | Domain to Domain |
| 25 | LiveEngine | InterruptionHandler | UseCase Dependency | Start tracking the audio signals and the ASR errors of a LIVE session (and 1 more call) | Domain to Domain |
| 26 | LiveEngine | InterruptionHandler | Flow Subscription | Publish the session phase to the engines and to S10 | Domain to Domain |
| 27 | LiveEngine | AudioFocusMonitor | Repository Dependency | Take the audio focus for the session or for the reading (and 1 more call) | Domain to Data |
| 28 | RehearsalController | AudioFocusMonitor | Repository Dependency | Take the audio focus for the session or for the reading (and 1 more call) | Domain to Data |
| 29 | AudioFocusMonitor | InterruptionHandler | Flow Subscription | Stream the loss and the return of a resource from the operating-system signals only | Data to Domain |
| 30 | AudioFocusMonitor | RehearsalController | Flow Subscription | Stream the loss and the return of a resource from the operating-system signals only | Data to Domain |
| 31 | PreLiveViewModel | ChecklistEvaluator | UseCase Dependency | Evaluate the five checklist items and mark which failed items can be overridden (and 1 more call) | Presentation to Domain |
| 32 | MicTestService | PreLiveViewModel | Flow Subscription | Run the 5-second microphone test and stream level, peak and result | Domain to Presentation |
| 33 | MicLevelProbe | MicTestService | Flow Subscription | Open the microphone for the duration and stream the level in dBFS; audio is dropped at once | Data to Domain |
| 34 | PreLiveViewModel | DeviceStatusMonitor | Repository Dependency | Read permission, battery, charging, optimization exemption, foreground and manufacturer | Presentation to Data |
| 35 | LiveEngine | DeviceStatusMonitor | Repository Dependency | Read permission, battery, charging, optimization exemption, foreground and manufacturer | Domain to Data |
| 36 | RehearsalViewModel | DeviceStatusMonitor | Repository Dependency | Read permission, battery, charging, optimization exemption, foreground and manufacturer | Presentation to Data |
| 37 | DeviceStatusMonitor | PreLiveViewModel | Flow Subscription | Stream a new snapshot when permission, battery, charging or foreground changes | Data to Presentation |
| 38 | DeviceStatusMonitor | RehearsalViewModel | Flow Subscription | Stream a new snapshot when permission, battery, charging or foreground changes | Data to Presentation |
| 39 | DeviceStatusMonitor | LiveViewModel | Flow Subscription | Stream the thermal level of the device | Data to Presentation |
| 40 | LiveEngine | AsrEngine | Repository Dependency | Start the selected engine (and 2 more calls) | Domain to Data |
| 41 | RehearsalController | AsrEngine | Repository Dependency | Start the selected engine (and 2 more calls) | Domain to Data |
| 42 | InterruptionHandler | AsrEngine | Repository Dependency | Start the selected engine (and 1 more call) | Domain to Data |
| 43 | AsrEngine | GuardianEngine | Flow Subscription | Stream the partial results (and 1 more call) | Data to Domain |
| 44 | AsrEngine | TeleprompterEngine | Flow Subscription | Stream the partial results (and 3 more calls) | Data to Domain |
| 45 | AsrEngine | InterruptionHandler | Flow Subscription | Stream the engine errors (and the state: IDLE after a silence is not an error, A-F10-223) | Data to Domain |
| 46 | AsrEngine | LiveEngine | Flow Subscription | Publish the state of the engine | Data to Domain |
| 47 | AsrEngine | LiveViewModel | Flow Subscription | Publish the state of the engine | Data to Presentation |
| 48 | AsrEngine | SpeechRecognizerAdapter | Repository Dependency | Tell whether the on-device recognizer is available now (and 2 more calls) | Data to Data |
| 49 | SpeechRecognizerAdapter | AsrEngine | Flow Subscription | Stream partial, final and error events of the platform recognizer | Data to Data |
| 50 | AsrEngine | SherpaOnnxAdapter | Repository Dependency | Tell whether the model files exist and can be read (and 3 more calls) | Data to Data |
| 51 | SherpaOnnxAdapter | AsrEngine | Flow Subscription | Stream partial, final and error events of the offline engine | Data to Data |
| 52 | LiveEngine | AudioSettingsGuard | Repository Dependency | Record the original volume and mode, then mute the media stream (and 1 more call) | Domain to Data |
| 53 | RehearsalController | AudioSettingsGuard | Repository Dependency | Record the original volume and mode, then mute the media stream (and 1 more call) | Domain to Data |
| 54 | LiveEngine | CheckpointWriter | UseCase Dependency | Start writing a checkpoint every 5 seconds (and 2 more calls) | Domain to Domain |
| 55 | CheckpointWriter | CheckpointStore | Repository Dependency | Replace the one checkpoint of the session (and 2 more calls) | Domain to Data |
| 56 | LiveEngine | CheckpointStore | Repository Dependency | Read the latest checkpoint of the session (and 6 more calls) | Domain to Data |
| 57 | TeleprompterEngine | CheckpointStore | Repository Dependency | Read the latest checkpoint of the session | Domain to Data |
| 58 | AudioSettingsGuard | CheckpointStore | Repository Dependency | Store the original volume (and 2 more calls) | Data to Data |
| 59 | CheckpointStore | LifecycleDao | Persistence Dependency | Insert or replace the checkpoint row of a session (and 11 more calls) | Data to Data |
| 60 | RehearsalViewModel | RehearsalController | UseCase Dependency | Start the voice rehearsal: stop any reading, start the recognizer and the teleprompter (and 4 more calls) | Presentation to Domain |
| 61 | RehearsalController | RehearsalViewModel | Flow Subscription | Tell whether a usable Vietnamese voice exists (and 1 more call) | Domain to Presentation |
| 62 | RehearsalController | TtsReader | Repository Dependency | Open the text-to-speech service and find a Vietnamese voice that needs no network (and 4 more calls) | Domain to Data |
| 63 | TtsReader | RehearsalController | Flow Subscription | Stream the start and the end of every sentence | Data to Domain |
| 64 | LiveEngine | SessionRepository | Repository Dependency | Read the session record, its owner and its phase (and 1 more call) | Domain to Data |
| 65 | ReportRepository | SessionRepository | Repository Dependency | Write a phase change; the repository rejects an illegal change | Data to Data |
| 66 | TeleprompterEngine | RehearsalController | Flow Subscription | Publish the sentences of the script once after the start; the single source of the sentence split (A-SP-30) | Domain to Domain |
| 67 | RehearsalViewModel | ScriptRepository | Repository Dependency | Read the script blocks that become the sentences of the rehearsal | Presentation to Data |
| 68 | LiveEngine | PreCheckService | UseCase Dependency | Decide the FR-PRE-004 gate when the user starts | Domain to Domain |
| 69 | LiveEngine | GuardianEngine | UseCase Dependency | Arm the Guardian for the session; it restores the said mandatory events (and 2 more calls: disarm after the stops and the final status read before ENDED) | Domain to Domain |
| 70 | CheckpointWriter | ViolationRepository | Repository Dependency | Read the violation events to count the three severities | Domain to Data |
| 71 | LiveEngine | ViolationRepository | Repository Dependency | Read the violation events to count the three severities | Domain to Data |
| 72 | LiveEngine | TeleprompterEngine | UseCase Dependency | Start the teleprompter for the session (and 1 more call) | Domain to Domain |
| 73 | RehearsalController | TeleprompterEngine | UseCase Dependency | Start the teleprompter for the rehearsal without a phase check (and 1 more call) | Domain to Domain |
| 74 | TeleprompterEngine | LiveEngine | Flow Subscription | Read the sentence position and the scroll mode (and 1 more call) | Domain to Domain |
| 75 | TeleprompterEngine | CheckpointWriter | Flow Subscription | Read the sentence position and the scroll mode | Domain to Domain |
| 76 | TeleprompterEngine | RehearsalViewModel | Flow Subscription | Read the sentence position and the scroll mode | Domain to Presentation |
| 77 | LiveEngine | DirectorClock | UseCase Dependency | Start the director clock for the session (and 1 more call) | Domain to Domain |
| 78 | LiveEngine | EntitlementRepository | Repository Dependency | Read the session limit of the plan: 30 minutes for Free, none for Pro | Domain to Data |
| 79 | LiveEngine | ReportRepository | Repository Dependency | Create the report of the ended session; it moves ENDED to REPORTED | Domain to Data |
| 80 | DictionaryStore | PreLiveViewModel | Flow Subscription | Read the dictionary version shown on the checklist and stored for the run | Data to Presentation |
| 81 | DictionaryStore | LiveEngine | Flow Subscription | Read the dictionary version shown on the checklist and stored for the run | Data to Domain |
| 82 | LiveEngine | TimeSource | UseCase Dependency | Read the wall time for the stored times (and 1 more call) | Domain to Core |
| 83 | CheckpointWriter | TimeSource | UseCase Dependency | Read the wall time for the stored times (and 1 more call) | Domain to Core |
| 84 | InterruptionHandler | TimeSource | UseCase Dependency | Read the monotonic time for the elapsed time and the failure window | Domain to Core |
| 85 | PreLiveViewModel | AppDispatchers | UseCase Dependency | Dispatcher for the ViewModel work | Presentation to Core |
| 86 | LiveViewModel | AppDispatchers | UseCase Dependency | Dispatcher for the ViewModel work | Presentation to Core |
| 87 | RehearsalViewModel | AppDispatchers | UseCase Dependency | Dispatcher for the ViewModel work | Presentation to Core |
| 88 | CheckpointStore | AppDispatchers | UseCase Dependency | Dispatcher for Room and blocking platform reads | Data to Core |
| 89 | DeviceStatusMonitor | AppDispatchers | UseCase Dependency | Dispatcher for Room and blocking platform reads | Data to Core |
| 90 | AudioSettingsGuard | AppDispatchers | UseCase Dependency | Dispatcher for Room and blocking platform reads | Data to Core |
| 91 | MicLevelProbe | AppDispatchers | UseCase Dependency | Dispatcher for Room and blocking platform reads | Data to Core |
| 92 | LiveEngine | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Domain to Core |
| 93 | InterruptionHandler | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Domain to Core |
| 94 | CheckpointWriter | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Domain to Core |
| 95 | RehearsalController | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Domain to Core |
| 96 | AsrEngine | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Data to Core |
| 97 | MicTestService | AppDispatchers | UseCase Dependency | Dispatcher for the engine work | Domain to Core |
| 98 | SpeechRecognizerAdapter | SpeechRecognizer | Platform API Dependency | Tell whether the on-device recognizer is available (API 33) (and 5 more calls) | Data to Platform |
| 99 | SpeechRecognizer | SpeechRecognizerAdapter | Callback Dependency | Receive a partial result; thread=Main (and 2 more calls) | Platform to Data |
| 100 | MicLevelProbe | AudioRecord | Platform API Dependency | Start capturing the microphone (and 2 more calls) | Data to Platform |
| 101 | SherpaOnnxAdapter | AudioRecord | Platform API Dependency | Start capturing the microphone (and 2 more calls) | Data to Platform |
| 102 | AudioFocusMonitor | AudioManager | Platform API Dependency | Request the audio focus (and 3 more calls) | Data to Platform |
| 103 | AudioManager | AudioFocusMonitor | Callback Dependency | Receive a change of the audio focus, for example a call (and 3 more calls) | Platform to Data |
| 104 | AudioSettingsGuard | AudioManager | Platform API Dependency | Read the volume of a stream (and 3 more calls) | Data to Platform |
| 105 | DeviceStatusMonitor | RuntimePermissionApi | Platform API Dependency | Read the state of the runtime permission | Data to Platform |
| 106 | PreLiveScreen | RuntimePermissionApi | Platform API Dependency | Show the system permission request | UI to Platform |
| 107 | RehearsalScreen | RuntimePermissionApi | Platform API Dependency | Show the system permission request | UI to Platform |
| 108 | DeviceStatusMonitor | BatteryPowerApi | Platform API Dependency | Read the battery level in percent (and 5 more calls) | Data to Platform |
| 109 | BatteryPowerApi | DeviceStatusMonitor | Callback Dependency | Receive the battery-changed broadcast | Platform to Data |
| 110 | DeviceStatusMonitor | ProcessLifecycle | Platform API Dependency | Read whether the process is at least STARTED | Data to Platform |
| 111 | ProcessLifecycle | DeviceStatusMonitor | Callback Dependency | Receive the return of the app to the foreground | Platform to Data |
| 112 | LiveForegroundService | ForegroundServiceApi | Platform API Dependency | Start the foreground service from the visible app (and 4 more calls) | Data to Platform |
| 113 | LiveScreen | WindowApi | Platform API Dependency | Keep the screen awake with FLAG_KEEP_SCREEN_ON (and 1 more call) | UI to Platform |
| 114 | PreLiveScreen | SystemSettingsApi | Platform API Dependency | Open the app details or battery-optimization settings screen | UI to Platform |
| 115 | RehearsalScreen | SystemSettingsApi | Platform API Dependency | Open the app details or battery-optimization settings screen | UI to Platform |
| 116 | TtsReader | TextToSpeech | Platform API Dependency | List the installed voices (and 7 more calls) | Data to Platform |
| 117 | TextToSpeech | TtsReader | Callback Dependency | Receive the start of an utterance (and 1 more call) | Platform to Data |
| 118 | LiveEngine | TranscriptRepository | Repository Dependency | Store one final text on the device when consent (b) is on; off the 300 ms path | Domain to Data |
| 119 | ConsentStore | LiveEngine | Flow Subscription | Publish the consent state of the current owner | Data to Domain |
| 120 | ConsentStore | PreLiveViewModel | Flow Subscription | Tell whether the current owner has stored a consent decision | Data to Presentation |
| 121 | LiveStateHolder | GuardianEngine | Flow Subscription | Publish the session phase to the engine (read side, A-SP-48) | Core to Domain |
| 122 | LiveStateHolder | TeleprompterEngine | Flow Subscription | Publish the session phase to the engine (read side, A-SP-48) | Core to Domain |
| 123 | LiveStateHolder | DirectorClock | Flow Subscription | Publish the session phase to the engine (read side, A-SP-48) | Core to Domain |
| 124 | LiveStateHolder | CheckpointWriter | Flow Subscription | Publish the session phase to the writer | Core to Domain |
| 125 | LiveStateHolder | InterruptionHandler | Flow Subscription | Publish the session phase to the handler (it restarts in LIVE and PAUSED_MANUAL, not in FALLBACK or ENDED, and on PAUSED_MANUAL to LIVE starts a recognizer that is not running, A-SP-72) | Core to Domain |
| 126 | LiveEngine | LiveStateHolder | UseCase Dependency | Publish the new phase after it was written; LiveEngine is the only writer (A-SP-48) | Domain to Core |
| 127 | LiveStateHolder | SyncEngine | Flow Subscription | Tell the low modules that a live session is running | Core to Data |
| 128 | LiveStateHolder | EntitlementRepository | Flow Subscription | Tell the plan owner that a live session is running | Core to Data |
| 129 | LiveEngine | FgsController | UseCase Dependency | Start and stop the foreground service of type microphone and wait for the result | Domain to Data |
| 130 | LiveForegroundService | FgsController | Callback Dependency | Report that `startForeground` succeeded or was refused | Data to Data |
| 131 | FgsController | ForegroundServiceApi | Platform API Dependency | Start and stop the service from the visible app | Data to Platform |
| 132 | LiveEngine | TechLogStore | Repository Dependency | Write the technical log lines of the session | Domain to Data |
| 133 | InterruptionHandler | TechLogStore | Repository Dependency | Write one technical log line per failed recognizer start | Domain to Data |
| 134 | CheckpointWriter | TechLogStore | Repository Dependency | Write one technical log line per failed checkpoint or end save | Domain to Data |
| 135 | SessionListScreen | AppNavHost | UseCase Dependency | Open S09 with the id of the recoverable session after the tap on "Tiếp tục phiên" | UI to UI |
| 136 | PreLiveViewModel | ReturnTargetStore | UseCase Dependency | Remember S09 before the consent screen of the guest flow opens (A-SP-60) | Presentation to Core |
| 137 | DirectorClock | CheckpointStore | Repository Dependency | Read the elapsed time of the latest checkpoint to continue the clock after a resume (Q-des-F10-03) | Domain to Data |
| 138 | LiveScreen | TeleprompterPane | UseCase Dependency | Draw the teleprompter pane and pass the volume keys to it | UI to UI |
| 139 | LiveScreen | AlertOverlay | UseCase Dependency | Draw the Guardian pane | UI to UI |
| 140 | LiveScreen | ClockBar | UseCase Dependency | Draw the clock pane | UI to UI |
| 141 | LiveScreen | PanicPanel | UseCase Dependency | Draw the panic pane | UI to UI |
| 142 | PreLiveViewModel | SessionRepository | UseCase Dependency | Read the record of the session when S09 opens to detect the RECOVERABLE phase of a resume | Presentation to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.prelive | `PreLiveViewModel.onEvent(event: PreLiveUiEvent): Unit` | PreLiveViewModel | PreLiveScreen, TimelineScreen | Receive one user action of S09, the start action of S08 (StartRequested), the result of the gate dialog (GateDialogResult, A-SP-63) or the opening of S09 for a RECOVERABLE session (ScreenShown, A-SP-62, A-F10-235) | DESIGNED A-F10-101 |
| 2 | app.livedirector.ui.prelive | `PreLiveViewModel.uiState(): StateFlow<PreLiveUiState>` | PreLiveViewModel | PreLiveScreen, TimelineScreen | Expose the checklist state of S09 | DESIGNED A-F10-101 |
| 3 | app.livedirector.ui.prelive | `PreLiveViewModel.effects(): Flow<PreLiveUiEffect>` | PreLiveViewModel | PreLiveScreen, TimelineScreen | Stream one-shot effects: navigation, permission request, system settings, snackbar and the start failure (StartFailed); the gate dialog is shown from the UiState (A-SP-63) | DESIGNED A-F10-101 |
| 4 | app.livedirector.ui.live | `LiveViewModel.onEvent(event: LiveUiEvent): Unit` | LiveViewModel | LiveScreen | Receive one user action of S10 | DESIGNED A-F10-102 |
| 5 | app.livedirector.ui.live | `LiveViewModel.uiState(): StateFlow<LiveUiState>` | LiveViewModel | LiveScreen | Expose the composed state of S10 | DESIGNED A-F10-102 |
| 6 | app.livedirector.ui.live | `LiveViewModel.effects(): Flow<LiveUiEffect>` | LiveViewModel | LiveScreen | Stream one-shot effects of S10: navigation and the Free-limit notice | DESIGNED A-F10-102 |
| 7 | app.livedirector.ui.rehearsal | `RehearsalViewModel.onEvent(event: RehearsalUiEvent): Unit` | RehearsalViewModel | RehearsalScreen | Receive one user action of S14 | DESIGNED A-F10-103 |
| 8 | app.livedirector.ui.rehearsal | `RehearsalViewModel.uiState(): StateFlow<RehearsalUiState>` | RehearsalViewModel | RehearsalScreen | Expose the state of S14 | DESIGNED A-F10-103 |
| 9 | app.livedirector.ui.rehearsal | `RehearsalViewModel.effects(): Flow<RehearsalUiEffect>` | RehearsalViewModel | RehearsalScreen | Stream one-shot effects of S14: permission request and system settings | DESIGNED A-F10-103 |
| 10 | app.livedirector.ui.live.teleprompter | `TeleprompterPresenter.state(): StateFlow<TeleprompterUiState>` | TeleprompterPresenter | LiveViewModel | Expose the state of the teleprompter pane | DESIGNED A-SP-21 |
| 11 | app.livedirector.ui.live.alert | `GuardianPresenter.state(): StateFlow<AlertUiState>` | GuardianPresenter | LiveViewModel | Expose the state of the alert pane | DESIGNED A-SP-21 |
| 12 | app.livedirector.ui.live.clock | `ClockPresenter.state(): StateFlow<ClockUiState>` | ClockPresenter | LiveViewModel | Expose the state of the clock pane | DESIGNED A-SP-21 |
| 13 | app.livedirector.ui.live.panic | `PanicPresenter.state(): StateFlow<PanicUiState>` | PanicPresenter | LiveViewModel | Expose the state of the panic pane | DESIGNED A-SP-21 |
| 14 | app.livedirector.ui.nav | `AppNavHost.navigate(route: String, sessionId: String?): Unit` | AppNavHost | PreLiveScreen, LiveScreen, TimelineScreen, SessionListScreen | Perform the Navigate effect of a screen of this function | DESIGNED A-F10-104 |
| 15 | app.livedirector.live | `LiveEngine.state(): StateFlow<LiveSessionState>` | LiveEngine | LiveViewModel | Facade of the session phase for the UI module; it delegates to LiveStateHolder. The engines read `LiveStateReader.state`, never this facade (A-SP-48) | DESIGNED A-SP-02 |
| 16 | app.livedirector.core.gate | `LiveActivityGate.isLive(): StateFlow<Boolean>` | LiveStateHolder | SyncEngine, EntitlementRepository | Tell the low modules that a live session is running; implemented by LiveStateHolder, no longer by LiveEngine (A-SP-48) | DESIGNED A-SP-02 |
| 17 | app.livedirector.live | `suspend LiveEngine.beginPrecheck(sessionId: String, overridden: Boolean = false): Result<GateDecision>` | LiveEngine | PreLiveViewModel | Ask the pre-check gate and move READY to PRECHECK when it allows the start (the only writer of READY to PRECHECK); a BLOCKED gate writes nothing and returns the decision; a second call with `overridden = true` follows the confirmation of the dialog; when the phase is already PRECHECK (repeated tap) the call returns the kept decision, ALLOWED or OVERRIDDEN, without a gate call and without a second write | DESIGNED A-SP-28 |
| 18 | app.livedirector.live | `suspend LiveEngine.startLive(sessionId: String, overridden: List<ChecklistItemId>): Result<AsrEngineKind>` | LiveEngine | PreLiveViewModel | Move PRECHECK to LIVE: foreground check, engine, microphone service, recognizer, engines of F07 to F09 | DESIGNED A-F10-105 |
| 19 | app.livedirector.live | `suspend LiveEngine.endLive(sessionId: String, reason: EndReason): Result<EndedHandover>` | LiveEngine | LiveViewModel | End the session on user request or at the Free limit and hand it over to the report | DESIGNED A-F10-105 |
| 20 | app.livedirector.live | `LiveEngine.endEvents(): SharedFlow<LiveEnded>` | LiveEngine | LiveViewModel | Publish the end of a session with its reason so that S10 shows the notice and opens S11 | DESIGNED A-F10-105 |
| 21 | app.livedirector.live | `suspend LiveEngine.recoverableSession(): RecoverableOffer?` | LiveEngine | SessionListViewModel | Offer "Tiếp tục phiên" on S03: SessionListViewModel (F02) calls it when S03 opens; the offer is returned after the audio restoration (A-SP-62) | DESIGNED A-SP-62 |
| 22 | app.livedirector.live | `suspend LiveEngine.resume(sessionId: String): Result<AsrEngineKind>` | LiveEngine | PreLiveViewModel | Resume the RECOVERABLE session; called by PreLiveViewModel when S09 is opened for a RECOVERABLE session (route prelive from S03) and the microphone permission is granted (A-SP-62, A-F10-235) | DESIGNED A-F10-106 |
| 23 | app.livedirector.live | `suspend LiveEngine.declineResume(sessionId: String): Result<Unit>` | LiveEngine | SessionListViewModel | Decline the offer: the session is abandoned and the audio backup is deleted; called by SessionListViewModel (F02) when the user chooses "Bỏ phiên" (A-SP-62, A-F10-212) | DESIGNED A-F10-106 |
| 24 | app.livedirector.live.interrupt | `InterruptionHandler.requests(): Flow<InterruptionRequest>` | InterruptionHandler | LiveEngine | Stream the requests Pause(lost) and Resume of the handler; LiveEngine commits the phase. The handler never calls LiveEngine (A-SP-48) | DESIGNED A-F10-200 |
| 25 | app.livedirector.core.gate | `LiveStateReader.state(): StateFlow<LiveSessionState>` | LiveStateHolder | GuardianEngine, TeleprompterEngine, DirectorClock, CheckpointWriter, InterruptionHandler | Current value and changes of the session phase for the engines and the helpers of this function; the only writer is LiveEngine (A-SP-48) | DESIGNED A-SP-48 |
| 26 | app.livedirector.live.interrupt | `InterruptionHandler.watch(sessionId: String): Unit` | InterruptionHandler | LiveEngine | Start tracking the audio signals and the ASR errors of a LIVE session | DESIGNED A-F10-108 |
| 27 | app.livedirector.live.interrupt | `InterruptionHandler.unwatch(): Unit` | InterruptionHandler | LiveEngine | Stop tracking when the session leaves the running phases | DESIGNED A-F10-108 |
| 28 | app.livedirector.live.checkpoint | `suspend CheckpointStore.saveExecutionRate(sessionId: String, rate: Double?): Result<Unit>` | CheckpointStore | LiveEngine, ReportViewModel (module `ui`) | Store the execution rate of the report in the run row of the session after `ReportRepository.createFor` returns; null when the report has no rate | DESIGNED A-F10-170 |
| 29 | app.livedirector.live.interrupt | `AudioFocusMonitor.requestFocus(purpose: FocusPurpose): Boolean` | AudioFocusMonitor | LiveEngine, RehearsalController | Take the audio focus for the session or for the reading | DESIGNED A-F10-109 |
| 30 | app.livedirector.live.interrupt | `AudioFocusMonitor.abandonFocus(): Unit` | AudioFocusMonitor | LiveEngine, RehearsalController | Give the audio focus back | DESIGNED A-F10-109 |
| 31 | app.livedirector.live.interrupt | `AudioFocusMonitor.signals(): Flow<InterruptionSignal>` | AudioFocusMonitor | InterruptionHandler, RehearsalController | Stream the loss and the return of a resource from the operating-system signals only | DESIGNED A-F10-109 |
| 32 | app.livedirector.live.checklist | `ChecklistEvaluator.evaluate(snapshot: DeviceSnapshot, micTest: MicTestResult?, dictVersion: Int): ChecklistResult` | ChecklistEvaluator | PreLiveViewModel | Evaluate the five checklist items and mark which failed items can be overridden | DESIGNED A-F10-110 |
| 33 | app.livedirector.live.checklist | `ChecklistEvaluator.guidanceFor(manufacturer: String): OemGuidance` | ChecklistEvaluator | PreLiveViewModel | Give the battery-optimization guidance for Xiaomi, Samsung, Oppo or Vivo | DESIGNED A-F10-110 |
| 34 | app.livedirector.live.checklist | `MicTestService.run(): Flow<MicTestProgress>` | MicTestService | PreLiveViewModel | Run the 5-second microphone test and stream level, peak and result | DESIGNED A-F10-111 |
| 35 | app.livedirector.asr | `MicLevelProbe.levels(durationMs: Long): Flow<LevelSample>` | MicLevelProbe | MicTestService | Open the microphone for the duration and stream the level in dBFS; audio is dropped at once | DESIGNED A-F10-111 |
| 36 | app.livedirector.live.device | `DeviceStatusMonitor.snapshot(): DeviceSnapshot` | DeviceStatusMonitor | PreLiveViewModel, LiveEngine, RehearsalViewModel | Read permission, battery, charging, optimization exemption, foreground and manufacturer | DESIGNED A-F10-112 |
| 37 | app.livedirector.live.device | `DeviceStatusMonitor.changes(): Flow<DeviceSnapshot>` | DeviceStatusMonitor | PreLiveViewModel, RehearsalViewModel | Stream a new snapshot when permission, battery, charging or foreground changes | DESIGNED A-F10-112 |
| 38 | app.livedirector.live.device | `DeviceStatusMonitor.thermal(): Flow<ThermalLevel>` | DeviceStatusMonitor | LiveViewModel | Stream the thermal level of the device | DESIGNED A-F10-112 |
| 39 | app.livedirector.asr | `suspend AsrEngine.start(config: AsrConfig): Result<Unit>` | AsrEngine | LiveEngine, RehearsalController, InterruptionHandler | Start the selected engine | DESIGNED A-SP-01 |
| 40 | app.livedirector.asr | `AsrEngine.stop(): Unit` | AsrEngine | LiveEngine, RehearsalController, InterruptionHandler | Stop the engine and release the microphone | DESIGNED A-SP-01 |
| 41 | app.livedirector.asr | `AsrEngine.partials(): Flow<AsrPartial>` | AsrEngine | GuardianEngine, TeleprompterEngine | Stream the partial results | DESIGNED A-SP-01 |
| 42 | app.livedirector.asr | `AsrEngine.finals(): Flow<AsrFinal>` | AsrEngine | TeleprompterEngine, GuardianEngine, LiveEngine | Stream the final results (LiveEngine hands each one to the transcript store when consent (b) is on) | DESIGNED A-SP-01 |
| 43 | app.livedirector.asr | `AsrEngine.errors(): Flow<AsrError>` | AsrEngine | InterruptionHandler, TeleprompterEngine | Stream the engine errors | DESIGNED A-SP-01 |
| 44 | app.livedirector.asr | `AsrEngine.state(): StateFlow<AsrState>` | AsrEngine | LiveEngine, LiveViewModel, TeleprompterEngine, InterruptionHandler, GuardianEngine | Publish the state of the engine (GuardianEngine draws the warnings-off line from it, PROP-03/U4); FAILED when no engine can start (TeleprompterEngine reads it at start, A-SP-46); IDLE after a silence: InterruptionHandler classifies it as the end of the recognizer, not as an error (A-F10-223) | DESIGNED A-SP-01 |
| 45 | app.livedirector.asr | `suspend AsrEngine.prepare(config: AsrConfig): Result<AsrEngineKind>` | AsrEngine | LiveEngine, RehearsalController | Check on-device availability at run time and select an offline engine; the model is loaded by AsrEngine.start | DESIGNED A-F10-113 |
| 46 | app.livedirector.asr | `SpeechRecognizerAdapter.isAvailable(): Boolean` | SpeechRecognizerAdapter | AsrEngine | Tell whether the on-device recognizer is available now | DESIGNED A-F10-113 |
| 47 | app.livedirector.asr | `suspend SpeechRecognizerAdapter.start(config: AsrConfig): Result<Unit>` | SpeechRecognizerAdapter | AsrEngine | Start the platform recognizer | DESIGNED A-F10-113 |
| 48 | app.livedirector.asr | `SpeechRecognizerAdapter.stop(): Unit` | SpeechRecognizerAdapter | AsrEngine | Stop and release the platform recognizer | DESIGNED A-F10-113 |
| 49 | app.livedirector.asr | `SpeechRecognizerAdapter.events(): Flow<AsrEvent>` | SpeechRecognizerAdapter | AsrEngine | Stream partial, final and error events of the platform recognizer | DESIGNED A-F10-113 |
| 50 | app.livedirector.asr | `SherpaOnnxAdapter.isAvailable(): Boolean` | SherpaOnnxAdapter | AsrEngine | Tell whether the model files exist and can be read | DESIGNED A-F10-113 |
| 51 | app.livedirector.asr | `suspend SherpaOnnxAdapter.loadModel(): Result<Unit>` | SherpaOnnxAdapter | AsrEngine | Load the model from the internal storage | DESIGNED A-F10-113 |
| 52 | app.livedirector.asr | `suspend SherpaOnnxAdapter.start(config: AsrConfig): Result<Unit>` | SherpaOnnxAdapter | AsrEngine | Start reading the microphone and decoding | DESIGNED A-F10-113 |
| 53 | app.livedirector.asr | `SherpaOnnxAdapter.stop(): Unit` | SherpaOnnxAdapter | AsrEngine | Stop decoding and release the microphone | DESIGNED A-F10-113 |
| 54 | app.livedirector.asr | `SherpaOnnxAdapter.events(): Flow<AsrEvent>` | SherpaOnnxAdapter | AsrEngine | Stream partial, final and error events of the offline engine | DESIGNED A-F10-113 |
| 55 | app.livedirector.live.service | `suspend FgsController.start(sessionId: String): Result<Unit>` | FgsController | LiveEngine | Start the foreground service and wait at most 2 seconds for the result of `startForeground`; the failure carries the cause (LiveStartError.ServiceRefused) | DESIGNED A-F10-206 |
| 56 | app.livedirector.live.service | `FgsController.stop(): Unit` | FgsController | LiveEngine | Stop the foreground service; the notification is removed within 2 seconds | DESIGNED A-F10-206 |
| 57 | app.livedirector.live.audio | `suspend AudioSettingsGuard.muteForRecognizer(sessionId: String): Result<Unit>` | AudioSettingsGuard | LiveEngine, RehearsalController | Record the original volume and mode, then mute the media stream | DESIGNED A-F10-115 |
| 58 | app.livedirector.live.audio | `suspend AudioSettingsGuard.restore(keepRecord: Boolean): Result<Boolean>` | AudioSettingsGuard | LiveEngine, RehearsalController | Restore the recorded volume and mode; delete the record unless keepRecord is true; true when something was restored | DESIGNED A-F10-115 |
| 59 | app.livedirector.live.checkpoint | `CheckpointWriter.start(sessionId: String, sessionStartElapsedMs: Long): Unit` | CheckpointWriter | LiveEngine | Start writing a checkpoint every 5 seconds | DESIGNED A-F10-116 |
| 60 | app.livedirector.live.checkpoint | `CheckpointWriter.stop(): Unit` | CheckpointWriter | LiveEngine | Stop writing checkpoints | DESIGNED A-F10-116 |
| 61 | app.livedirector.live.checkpoint | `suspend CheckpointWriter.saveEnd(sessionId: String, endedAtMs: Long, actualSeconds: Int): Result<Unit>` | CheckpointWriter | LiveEngine | Save the end data; keep it in memory and retry every 5 seconds when the save fails | DESIGNED A-F10-116 |
| 62 | app.livedirector.live.checkpoint | `suspend CheckpointStore.saveCheckpoint(checkpoint: Checkpoint): Result<Unit>` | CheckpointStore | CheckpointWriter | Replace the one checkpoint of the session | DESIGNED A-F10-117 |
| 63 | app.livedirector.live.checkpoint | `suspend CheckpointStore.latest(sessionId: String): Checkpoint?` | CheckpointStore | LiveEngine, TeleprompterEngine, DirectorClock | Latest checkpoint: the position for F07, the elapsed time for F09 (Q-des-F10-03) and the progress of the blocks for the handover (A-SP-30, A-SP-44) | DESIGNED A-SP-30 |
| 64 | app.livedirector.live.checkpoint | `suspend CheckpointStore.deleteCheckpoint(sessionId: String): Result<Unit>` | CheckpointStore | LiveEngine | Delete the checkpoint of the session | DESIGNED A-F10-117 |
| 65 | app.livedirector.live.checkpoint | `suspend CheckpointStore.markStarted(run: LiveRun): Result<Unit>` | CheckpointStore | LiveEngine | Store the start time, dictionary version and engine of a live run | DESIGNED A-F10-117 |
| 66 | app.livedirector.live.checkpoint | `suspend CheckpointStore.markEnded(sessionId: String, endedAtMs: Long, actualSeconds: Int): Result<Unit>` | CheckpointStore | CheckpointWriter | Store the end time and the actual duration of the run | DESIGNED A-F10-117 |
| 67 | app.livedirector.live.checkpoint | `suspend CheckpointStore.openRuns(): List<LiveRun>` | CheckpointStore | LiveEngine | Read the runs that have no end time, to find crashed sessions | DESIGNED A-F10-117 |
| 68 | app.livedirector.live.checkpoint | `suspend CheckpointStore.saveAudioBackup(backup: AudioBackup): Result<Unit>` | CheckpointStore | AudioSettingsGuard | Store the original media volume (the audio mode is never changed, A-F10-215) | DESIGNED A-F10-117 |
| 69 | app.livedirector.live.checkpoint | `suspend CheckpointStore.audioBackup(): AudioBackup?` | CheckpointStore | AudioSettingsGuard | Read the stored original media volume | DESIGNED A-F10-117 |
| 70 | app.livedirector.live.checkpoint | `suspend CheckpointStore.clearAudioBackup(): Result<Unit>` | CheckpointStore | AudioSettingsGuard | Delete the stored original values after the restoration | DESIGNED A-F10-117 |
| 71 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | LiveEngine, InterruptionHandler, CheckpointWriter | Write one technical log line (no audio, no transcript); the log of this function uses the store of F01, kept 30 days (A-SP-32) | DESIGNED A-SP-32 |
| 72 | app.livedirector.core.gate | `LiveStateWriter.publish(state: LiveSessionState): Unit` | LiveStateHolder | LiveEngine | Publish the session phase after it was written by `SessionRepository.updatePhase`; LiveEngine is the only writer (A-SP-48) | DESIGNED A-SP-48 |
| 73 | app.livedirector.live.checkpoint | `suspend LifecycleDao.upsertCheckpoint(entity: CheckpointEntity): Unit` | LifecycleDao | CheckpointStore | Insert or replace the checkpoint row of a session | DESIGNED A-F10-118 |
| 74 | app.livedirector.live.checkpoint | `suspend LifecycleDao.checkpoint(sessionId: String): CheckpointEntity?` | LifecycleDao | CheckpointStore | Read the checkpoint row of a session | DESIGNED A-F10-118 |
| 75 | app.livedirector.live.checkpoint | `suspend LifecycleDao.deleteCheckpoint(sessionId: String): Int` | LifecycleDao | CheckpointStore | Delete the checkpoint row; returns the number of rows deleted | DESIGNED A-F10-118 |
| 76 | app.livedirector.live.checkpoint | `suspend LifecycleDao.upsertRun(entity: LiveRunEntity): Unit` | LifecycleDao | CheckpointStore | Insert or update the live run row | DESIGNED A-F10-118 |
| 77 | app.livedirector.live.checkpoint | `suspend LifecycleDao.endRun(sessionId: String, endedAtMs: Long, actualSeconds: Int, nowMs: Long): Int` | LifecycleDao | CheckpointStore | Set the end time and the actual duration of a run | DESIGNED A-F10-118 |
| 78 | app.livedirector.live.checkpoint | `suspend LifecycleDao.openRuns(): List<LiveRunEntity>` | LifecycleDao | CheckpointStore | Read the runs without an end time | DESIGNED A-F10-118 |
| 79 | app.livedirector.live.checkpoint | `suspend LifecycleDao.upsertAudioBackup(entity: AudioBackupEntity): Unit` | LifecycleDao | CheckpointStore | Insert or replace the audio backup row | DESIGNED A-F10-118 |
| 80 | app.livedirector.live.checkpoint | `suspend LifecycleDao.audioBackup(): AudioBackupEntity?` | LifecycleDao | CheckpointStore | Read the audio backup row | DESIGNED A-F10-118 |
| 81 | app.livedirector.live.checkpoint | `suspend LifecycleDao.deleteAudioBackup(): Int` | LifecycleDao | CheckpointStore | Delete the audio backup row | DESIGNED A-F10-118 |
| 82 | app.livedirector.live.service | `FgsController.onStarted(): Unit` | FgsController | LiveForegroundService | The service reports that `startForeground` succeeded | DESIGNED A-F10-206 |
| 83 | app.livedirector.live.service | `FgsController.onFailed(cause: Throwable): Unit` | FgsController | LiveForegroundService | The service reports that `startForeground` was refused, with the cause | DESIGNED A-F10-206 |
| 84 | app.livedirector.live.rehearsal | `suspend RehearsalController.startVoice(sessionId: String): Result<AsrEngineKind>` | RehearsalController | RehearsalViewModel | Start the voice rehearsal: stop any reading, start the recognizer and the teleprompter | DESIGNED A-F10-119 |
| 85 | app.livedirector.live.rehearsal | `suspend RehearsalController.stopVoice(): Result<Unit>` | RehearsalController | RehearsalViewModel | Stop the voice rehearsal and release the microphone | DESIGNED A-F10-119 |
| 86 | app.livedirector.live.rehearsal | `suspend RehearsalController.startListening(sessionId: String): Result<ListenPlan>` | RehearsalController | RehearsalViewModel | Start the reading of the script with the device voice | DESIGNED A-F10-119 |
| 87 | app.livedirector.live.rehearsal | `RehearsalController.stopListening(): Unit` | RehearsalController | RehearsalViewModel | Stop the reading and abandon the audio focus | DESIGNED A-F10-119 |
| 88 | app.livedirector.live.rehearsal | `RehearsalController.release(): Unit` | RehearsalController | RehearsalViewModel | Stop everything of the rehearsal and release the text-to-speech service when S14 is left | DESIGNED A-F10-119 |
| 89 | app.livedirector.live.rehearsal | `RehearsalController.listenAvailable(): StateFlow<Boolean>` | RehearsalController | RehearsalViewModel | Tell whether a usable Vietnamese voice exists | DESIGNED A-F10-119 |
| 90 | app.livedirector.live.rehearsal | `RehearsalController.progress(): StateFlow<ListenProgress>` | RehearsalController | RehearsalViewModel | Publish the sentence being read and the estimated duration | DESIGNED A-F10-119 |
| 91 | app.livedirector.live.rehearsal | `suspend TtsReader.prepare(): Boolean` | TtsReader | RehearsalController | Open the text-to-speech service and find a Vietnamese voice that needs no network | DESIGNED A-F10-120 |
| 92 | app.livedirector.live.rehearsal | `TtsReader.speak(sentences: List<String>): Unit` | TtsReader | RehearsalController | Queue one utterance per sentence | DESIGNED A-F10-120 |
| 93 | app.livedirector.live.rehearsal | `TtsReader.stop(): Unit` | TtsReader | RehearsalController | Stop the reading and clear the queue | DESIGNED A-F10-120 |
| 94 | app.livedirector.live.rehearsal | `TtsReader.events(): Flow<TtsEvent>` | TtsReader | RehearsalController | Stream the start and the end of every sentence | DESIGNED A-F10-120 |
| 95 | app.livedirector.live.rehearsal | `TtsReader.release(): Unit` | TtsReader | RehearsalController | Release the text-to-speech service | DESIGNED A-F10-120 |
| 96 | app.livedirector.live.rehearsal | `TtsReader.estimateMs(sentences: List<String>): Long` | TtsReader | RehearsalController | Estimate the duration of the whole reading | DESIGNED A-F10-120 |
| 97 | app.livedirector.core.session | `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | LiveEngine, PreLiveViewModel | Read the session record, its owner and its phase (PreLiveViewModel: detect the RECOVERABLE phase when S09 opens, A-F10-235) | DESIGNED A-SP-03 |
| 98 | app.livedirector.core.session | `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` | SessionRepository | LiveEngine, ReportRepository | Write the session phase; only LiveEngine writes the live phases and retries ENDED, ReportRepository writes REPORTED | DESIGNED A-SP-03 |
| 99 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | RehearsalViewModel | Read the script blocks that S14 shows | DESIGNED A-SP-03 |
| 100 | app.livedirector.live.precheck | `suspend PreCheckService.gate(sessionId: String): GateDecision` | PreCheckService | LiveEngine | Decide the FR-PRE-004 gate when the user starts | DESIGNED A-SP-12 |
| 101 | app.livedirector.live.guardian | `suspend GuardianEngine.arm(sessionId: String): Result<Unit>` | GuardianEngine | LiveEngine | Arm the Guardian for the session; it restores the said mandatory events | DESIGNED A-SP-08 |
| 102 | app.livedirector.live.guardian | `suspend GuardianEngine.disarm(): Unit` | GuardianEngine | LiveEngine | Wait for the pending violation writes and release the rule index; it never writes `missed` (A-SP-49) | DESIGNED A-SP-49 |
| 103 | app.livedirector.core.violation | `suspend ViolationRepository.eventsFor(sessionId: String): List<ViolationEvent>` | ViolationRepository | CheckpointWriter, LiveEngine | Read the violation events to count the three severities | DESIGNED A-SP-08 |
| 104 | app.livedirector.live.teleprompter | `suspend TeleprompterEngine.start(sessionId: String): Result<Unit>` | TeleprompterEngine | LiveEngine | Start the teleprompter for the session | DESIGNED A-SP-09 |
| 105 | app.livedirector.live.teleprompter | `TeleprompterEngine.stop(): Unit` | TeleprompterEngine | LiveEngine, RehearsalController | Stop the teleprompter | DESIGNED A-SP-09 |
| 106 | app.livedirector.live.teleprompter | `TeleprompterEngine.position(): StateFlow<TeleprompterPosition>` | TeleprompterEngine | LiveEngine, CheckpointWriter, RehearsalViewModel | Read the sentence position and the scroll mode | DESIGNED A-SP-09 |
| 107 | app.livedirector.live.clock | `suspend DirectorClock.start(sessionId: String): Result<Unit>` | DirectorClock | LiveEngine | Start the director clock for the session | DESIGNED A-SP-10 |
| 108 | app.livedirector.live.clock | `suspend DirectorClock.stop(): Unit` | DirectorClock | LiveEngine | Stop the director clock at ENDED; it returns after the pending milestone result writes (at most 500 ms) | DESIGNED A-SP-10 |
| 109 | app.livedirector.billing.entitlement | `EntitlementRepository.liveLimitMinutes(): Int?` | EntitlementRepository | LiveEngine | Read the session limit of the plan: 30 minutes for Free, none for Pro | DESIGNED A-SP-13 |
| 110 | app.livedirector.core.report | `suspend ReportRepository.createFor(handover: EndedHandover): Result<ReportSummary>` | ReportRepository | LiveEngine | Create the report of the ended session; it moves ENDED to REPORTED | DESIGNED A-SP-16 |
| 111 | app.livedirector.dict | `DictionaryStore.activeVersion(): StateFlow<Int>` | DictionaryStore | PreLiveViewModel, LiveEngine | Read the dictionary version shown on the checklist and stored for the run | DESIGNED A-SP-07 |
| 112 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | LiveEngine, CheckpointWriter | Read the wall time for the stored times | DESIGNED A-SP-18 |
| 113 | app.livedirector.core.time | `TimeSource.elapsedNanos(): Long` | TimeSource | LiveEngine, CheckpointWriter, InterruptionHandler | Read the monotonic time for the elapsed time and the failure window | DESIGNED A-SP-18 |
| 114 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | PreLiveViewModel, LiveViewModel, RehearsalViewModel | Dispatcher for the ViewModel work | DESIGNED A-SP-18 |
| 115 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | CheckpointStore, DeviceStatusMonitor, AudioSettingsGuard, MicLevelProbe | Dispatcher for Room and blocking platform reads | DESIGNED A-SP-18 |
| 116 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | LiveEngine, InterruptionHandler, CheckpointWriter, RehearsalController, AsrEngine, MicTestService | Dispatcher for the engine work | DESIGNED A-SP-18 |
| 117 | android.speech | `SpeechRecognizer.isOnDeviceRecognitionAvailable(context: Context): Boolean` | SpeechRecognizer | SpeechRecognizerAdapter | Tell whether the on-device recognizer is available (API 33) (API 33+; not verified on a device, A-F10-216) | ANDROID |
| 118 | android.speech | `SpeechRecognizer.createOnDeviceSpeechRecognizer(context: Context): SpeechRecognizer` | SpeechRecognizer | SpeechRecognizerAdapter | Create the on-device recognizer (API 31) (API 33+; not verified on a device, A-F10-216) | ANDROID |
| 119 | android.speech | `SpeechRecognizer.setRecognitionListener(listener: RecognitionListener): Unit` | SpeechRecognizer | SpeechRecognizerAdapter | Register the listener for the results | ANDROID |
| 120 | android.speech | `SpeechRecognizer.startListening(recognizerIntent: Intent): Unit` | SpeechRecognizer | SpeechRecognizerAdapter | Start speech recognition | ANDROID |
| 121 | android.speech | `SpeechRecognizer.stopListening(): Unit` | SpeechRecognizer | SpeechRecognizerAdapter | Stop listening | ANDROID |
| 122 | android.speech | `SpeechRecognizer.destroy(): Unit` | SpeechRecognizer | SpeechRecognizerAdapter | Release the recognizer | ANDROID |
| 123 | android.speech | `RecognitionListener.onPartialResults(partialResults: Bundle): Unit` | SpeechRecognizerAdapter | SpeechRecognizer | Receive a partial result; thread=Main | ANDROID |
| 124 | android.speech | `RecognitionListener.onResults(results: Bundle): Unit` | SpeechRecognizerAdapter | SpeechRecognizer | Receive the final result; thread=Main | ANDROID |
| 125 | android.speech | `RecognitionListener.onError(error: Int): Unit` | SpeechRecognizerAdapter | SpeechRecognizer | Receive a recognizer error; thread=Main | ANDROID |
| 126 | android.media | `AudioRecord.startRecording(): Unit` | AudioRecord | MicLevelProbe, SherpaOnnxAdapter | Start capturing the microphone | ANDROID |
| 127 | android.media | `AudioRecord.read(audioData: ShortArray, offsetInShorts: Int, sizeInShorts: Int): Int` | AudioRecord | MicLevelProbe, SherpaOnnxAdapter | Read one buffer of samples into RAM | ANDROID |
| 128 | android.media | `AudioRecord.release(): Unit` | AudioRecord | MicLevelProbe, SherpaOnnxAdapter | Release the microphone | ANDROID |
| 129 | android.media | `AudioManager.requestAudioFocus(focusRequest: AudioFocusRequest): Int` | AudioManager | AudioFocusMonitor | Request the audio focus | ANDROID |
| 130 | android.media | `AudioManager.abandonAudioFocusRequest(focusRequest: AudioFocusRequest): Int` | AudioManager | AudioFocusMonitor | Give the audio focus back | ANDROID |
| 131 | android.media | `OnAudioFocusChangeListener.onAudioFocusChange(focusChange: Int): Unit` | AudioFocusMonitor | AudioManager | Receive a change of the audio focus, for example a call | ANDROID |
| 132 | android.media | `AudioManager.registerAudioDeviceCallback(callback: AudioDeviceCallback, handler: Handler?): Unit` | AudioManager | AudioFocusMonitor | Register for headset plug and unplug events | ANDROID |
| 133 | android.media | `AudioDeviceCallback.onAudioDevicesAdded(addedDevices: Array<AudioDeviceInfo>): Unit` | AudioFocusMonitor | AudioManager | Receive a plugged-in audio device | ANDROID |
| 134 | android.media | `AudioDeviceCallback.onAudioDevicesRemoved(removedDevices: Array<AudioDeviceInfo>): Unit` | AudioFocusMonitor | AudioManager | Receive an unplugged audio device | ANDROID |
| 135 | android.media | `AudioManager.registerAudioRecordingCallback(callback: AudioRecordingCallback, handler: Handler?): Unit` | AudioManager | AudioFocusMonitor | Register for changes of the active recording configurations (API 24+; not verified on a device, A-F10-216) | ANDROID |
| 136 | android.media | `AudioRecordingCallback.onRecordingConfigChanged(configs: List<AudioRecordingConfiguration>): Unit` | AudioFocusMonitor | AudioManager | Receive the change that shows the microphone taken or released by another app (API 24+; not verified on a device, A-F10-216) | ANDROID |
| 137 | android.media | `AudioManager.getStreamVolume(streamType: Int): Int` | AudioManager | AudioSettingsGuard | Read the volume of a stream | ANDROID |
| 138 | android.media | `AudioManager.setStreamVolume(streamType: Int, index: Int, flags: Int): Unit` | AudioManager | AudioSettingsGuard | Set the volume of a stream | ANDROID |
| 139 | android.media | `AudioManager.unregisterAudioDeviceCallback(callback: AudioDeviceCallback): Unit` | AudioManager | AudioFocusMonitor | Remove the route callback when the focus is abandoned (API 23+) | ANDROID |
| 140 | android.media | `AudioManager.unregisterAudioRecordingCallback(callback: AudioRecordingCallback): Unit` | AudioManager | AudioFocusMonitor | Remove the recording callback when the focus is abandoned (API 24+) | ANDROID |
| 141 | androidx.core.content | `ContextCompat.checkSelfPermission(context: Context, permission: String): Int` | RuntimePermissionApi | DeviceStatusMonitor | Read the state of the runtime permission | ANDROID |
| 142 | androidx.activity.result | `ActivityResultLauncher.launch(input: String): Unit` | RuntimePermissionApi | PreLiveScreen, RehearsalScreen | Show the system permission request | ANDROID |
| 143 | android.os | `BatteryManager.getIntProperty(id: Int): Int` | BatteryPowerApi | DeviceStatusMonitor | Read the battery level in percent | ANDROID |
| 144 | android.os | `BatteryManager.isCharging(): Boolean` | BatteryPowerApi | DeviceStatusMonitor | Read whether the device is charging | ANDROID |
| 145 | android.os | `PowerManager.isIgnoringBatteryOptimizations(packageName: String): Boolean` | BatteryPowerApi | DeviceStatusMonitor | Read whether the app is exempt from battery optimization | ANDROID |
| 146 | android.os | `PowerManager.getCurrentThermalStatus(): Int` | BatteryPowerApi | DeviceStatusMonitor | Read the current thermal status (API 29) (API 29+; not verified on a device, A-F10-216) | ANDROID |
| 147 | android.os | `PowerManager.addThermalStatusListener(listener: OnThermalStatusChangedListener): Unit` | BatteryPowerApi | DeviceStatusMonitor | Register for thermal status changes (API 29) (API 29+; not verified on a device, A-F10-216) | ANDROID |
| 148 | android.content | `Context.registerReceiver(receiver: BroadcastReceiver, filter: IntentFilter): Intent?` | BatteryPowerApi | DeviceStatusMonitor | Register for the sticky battery-changed broadcast | ANDROID |
| 149 | android.content | `BroadcastReceiver.onReceive(context: Context, intent: Intent): Unit` | DeviceStatusMonitor | BatteryPowerApi | Receive the battery-changed broadcast | ANDROID |
| 150 | androidx.lifecycle | `Lifecycle.getCurrentState(): State` | ProcessLifecycle | DeviceStatusMonitor | Read whether the process is at least STARTED | ANDROID |
| 151 | androidx.lifecycle | `DefaultLifecycleObserver.onStart(owner: LifecycleOwner): Unit` | DeviceStatusMonitor | ProcessLifecycle | Receive the return of the app to the foreground | ANDROID |
| 152 | androidx.core.content | `ContextCompat.startForegroundService(context: Context, intent: Intent): Unit` | ForegroundServiceApi | FgsController | Start the foreground service from the visible app | ANDROID |
| 153 | android.app | `ServiceCompat.startForeground(service: Service, id: Int, notification: Notification, foregroundServiceType: Int): Unit` | ForegroundServiceApi | LiveForegroundService | Enter the foreground with the type FOREGROUND_SERVICE_TYPE_MICROPHONE (androidx.core ServiceCompat, works from API 28; the type needs the permission FOREGROUND_SERVICE_MICROPHONE on API 34+) | ANDROID |
| 154 | android.app | `Service.stopForeground(flags: Int): Unit` | ForegroundServiceApi | LiveForegroundService | Leave the foreground state and remove the notification | ANDROID |
| 155 | android.app | `Context.stopService(intent: Intent): Boolean` | ForegroundServiceApi | FgsController | Stop the service from FgsController; the service removes its notification in `stopForeground` | ANDROID |
| 156 | android.app | `NotificationManager.createNotificationChannel(channel: NotificationChannel): Unit` | ForegroundServiceApi | LiveForegroundService | Create the channel of the ongoing notification | ANDROID |
| 157 | android.view | `Window.addFlags(flags: Int): Unit` | WindowApi | LiveScreen | Keep the screen awake with FLAG_KEEP_SCREEN_ON | ANDROID |
| 158 | android.view | `Window.clearFlags(flags: Int): Unit` | WindowApi | LiveScreen | Release the keep-screen-on flag | ANDROID |
| 159 | android.content | `Context.startActivity(intent: Intent): Unit` | SystemSettingsApi | PreLiveScreen, RehearsalScreen | Open the app details or battery-optimization settings screen | ANDROID |
| 160 | android.speech.tts | `TextToSpeech.getVoices(): Set<Voice>` | TextToSpeech | TtsReader | List the installed voices (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 161 | android.speech.tts | `Voice.getLocale(): Locale` | TextToSpeech | TtsReader | Read the language of a voice (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 162 | android.speech.tts | `Voice.isNetworkConnectionRequired(): Boolean` | TextToSpeech | TtsReader | Tell whether a voice needs the network (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 163 | android.speech.tts | `TextToSpeech.setVoice(voice: Voice): Int` | TextToSpeech | TtsReader | Select the voice (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 164 | android.speech.tts | `TextToSpeech.setOnUtteranceProgressListener(listener: UtteranceProgressListener): Int` | TextToSpeech | TtsReader | Register the listener of the utterance progress (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 165 | android.speech.tts | `TextToSpeech.speak(text: CharSequence, queueMode: Int, params: Bundle?, utteranceId: String): Int` | TextToSpeech | TtsReader | Queue one utterance (API 21+; not verified on a device, A-F10-216) | ANDROID |
| 166 | android.speech.tts | `TextToSpeech.stop(): Int` | TextToSpeech | TtsReader | Stop speaking and clear the queue (API 1+; not verified on a device, A-F10-216) | ANDROID |
| 167 | android.speech.tts | `TextToSpeech.shutdown(): Unit` | TextToSpeech | TtsReader | Release the service | ANDROID |
| 168 | android.speech.tts | `UtteranceProgressListener.onStart(utteranceId: String): Unit` | TtsReader | TextToSpeech | Receive the start of an utterance (API 15+; not verified on a device, A-F10-216) | ANDROID |
| 169 | android.speech.tts | `UtteranceProgressListener.onDone(utteranceId: String): Unit` | TtsReader | TextToSpeech | Receive the end of an utterance (API 15+; not verified on a device, A-F10-216) | ANDROID |
| 170 | app.livedirector.live.teleprompter | `suspend TeleprompterEngine.startRehearsal(sessionId: String): Result<Unit>` | TeleprompterEngine | RehearsalController | Start the teleprompter for the rehearsal of S14 without a phase check and without writing an event | DESIGNED A-SP-30 |
| 171 | app.livedirector.live.teleprompter | `TeleprompterEngine.sentences(): StateFlow<List<SentenceUnit>>` | TeleprompterEngine | RehearsalController, LiveEngine | Publish the sentences of the script once after the start; the single source of the sentence split; LiveEngine reads the current value at the end of the session for the progress of each block (A-SP-30, A-SP-44) | DESIGNED A-SP-30 |
| 172 | app.livedirector.live.checkpoint | `suspend LifecycleDao.updateExecutionRate(sessionId: String, rate: Double?): Int` | LifecycleDao | CheckpointStore | Write the execution rate in the run row; returns the number of rows changed | DESIGNED A-F10-170 |
| 173 | app.livedirector.core.consent | `ConsentStore.state(): StateFlow<ConsentState>` | ConsentStore | LiveEngine | Observe the consent state and the privacy mode of the current owner | DESIGNED A-SP-39 |
| 174 | app.livedirector.core.consent | `ConsentStore.decided(): StateFlow<Boolean>` | ConsentStore | PreLiveViewModel | Tell whether the current owner has a stored consent decision | DESIGNED A-SP-39 |
| 175 | app.livedirector.core.transcript | `suspend TranscriptRepository.record(sessionId: String, text: String, atMs: Long): Boolean` | TranscriptRepository | LiveEngine | Store a final text only when privacy mode is OFF and consent (b) is granted; true when stored | DESIGNED A-SP-39 |
| 176 | app.livedirector.live | `suspend LiveEngine.startLiveWithoutAsr(sessionId: String, overridden: List<ChecklistItemId>): Result<Unit>` | LiveEngine | PreLiveViewModel | Move PRECHECK to LIVE after the user accepted the offer of the fixed-pace scroll mode on S09 when no ASR engine can start: the same start as `startLive` without `AsrEngine.prepare`, `AsrEngine.start` and `InterruptionHandler.watch`; `AsrEngine.state` stays FAILED so that F07 begins in TIMER_FALLBACK; the phase written is LIVE | DESIGNED A-F10-173 |
| 177 | app.livedirector.ui.live.teleprompter | `TeleprompterPane.render(state: TeleprompterUiState, onEvent: TeleprompterEventHandler): Unit` | TeleprompterPane | LiveScreen | Draw the teleprompter pane of S10 (Composable of F07, invoked by LiveScreen) | DESIGNED A-F10-208 |
| 178 | app.livedirector.ui.live.teleprompter | `TeleprompterPane.onVolumeKey(state: TeleprompterUiState, key: VolumeKey, onEvent: TeleprompterEventHandler): Boolean` | TeleprompterPane | LiveScreen | Foreground key hook: LiveScreen passes each volume key of S10 to the pane, which tells whether it consumes the key (F07, IF-MEDIA-KEYS) | DESIGNED A-F10-208 |
| 179 | app.livedirector.ui.live.alert | `AlertOverlay.render(state: AlertUiState): Unit` | AlertOverlay | LiveScreen | Draw the border, banner and reminder card of the Guardian pane of S10 (F08) | DESIGNED A-F10-208 |
| 180 | app.livedirector.ui.live.clock | `ClockBar.render(state: ClockUiState, onEvent: ClockEventHandler): Unit` | ClockBar | LiveScreen | Draw the clock pane of S10 (F09) | DESIGNED A-F10-208 |
| 181 | app.livedirector.ui.live.panic | `PanicPanel.render(state: PanicUiState, orientation: ScreenOrientation, onEvent: PanicEventHandler): Unit` | PanicPanel | LiveScreen | Draw the panic pane of S10 at the edge given by the orientation (F09) | DESIGNED A-F10-208 |
| 182 | app.livedirector.core.auth | `ReturnTargetStore.remember(target: NavTarget): Unit` | ReturnTargetStore | PreLiveViewModel | Remember S09 as the screen to come back to before the consent screen of the guest flow opens (A-SP-60) | DESIGNED A-SP-60 |
| 183 | android.speech.tts | `TextToSpeech.create(context: Context, listener: OnInitListener): TextToSpeech` | TextToSpeech | TtsReader | Constructor `TextToSpeech(context, listener)` written as a factory call: the engine is usable only after `onInit` (API 4+) | ANDROID |
| 184 | app.livedirector.live.rehearsal | `OnInitListener.onInit(status: Int): Unit` | TtsReader | TextToSpeech | Callback with the result of the engine start; SUCCESS lets the voice search run, otherwise the listen control stays hidden | ANDROID |
| 185 | app.livedirector.live.rehearsal | `UtteranceProgressListener.onError(utteranceId: String, errorCode: Int): Unit` | TtsReader | TextToSpeech | Callback when an utterance fails; TtsReader publishes TtsEvent.Error (API 21+) | ANDROID |
| 186 | android.os | `PowerManager.removeThermalStatusListener(listener: OnThermalStatusChangedListener): Unit` | BatteryPowerApi | DeviceStatusMonitor | Remove the thermal listener when the last collector leaves S10 (API 29+) | ANDROID |
| 187 | android.content | `Context.unregisterReceiver(receiver: BroadcastReceiver): Unit` | BatteryPowerApi | DeviceStatusMonitor | Remove the battery receiver when the last collector leaves | ANDROID |
| 188 | android.media | `AudioRecord.stop(): Unit` | AudioRecord | MicLevelProbe, SherpaOnnxAdapter | Stop the capture before `release` | ANDROID |
| 189 | app.livedirector.live.guardian | `GuardianEngine.mandatoryStatus(): StateFlow<List<MandatoryStatus>>` | GuardianEngine | LiveEngine | Read the final status of the mandatory phrases before ENDED is published, to fill `EndedHandover.mandatoryStatus` (A-SP-49) | DESIGNED A-SP-49 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| PreLiveUiEvent | sealed: StartRequested(sessionId: String), ScreenShown(sessionId: String), RequestMicPermission, PermissionResult(permission: String, granted: Boolean), StartMicTest, OpenBatteryGuidance, OpenBatterySettings, OpenAppSettings, StartLive, ConfirmOverride, CancelOverride, GateDialogResult(sessionId: String, result: GateDialogResult), ChooseFixedPace | PreLiveViewModel.onEvent |
| PreLiveUiState | items: List<ChecklistItemUi>, dictVersion: Int, micTest: MicTestUi, batteryOptimization: BatteryOptimizationUi, startEnabled: Boolean, overrideDialog: OverrideDialogUi?, gateDialog: GateDialogUi?, permissionGuidance: Boolean, noEngineMessage: Boolean, fixedPaceOffered: Boolean, chargerSuggestion: Boolean, busy: Boolean | PreLiveViewModel.uiState |
| ChecklistItemUi | id: ChecklistItemId, labelKey: String, status: ItemStatus, detail: String? | Field of PreLiveUiState |
| MicTestUi | running: Boolean, levelDbfs: Int?, status: ItemStatus, lowSignalMessage: Boolean | Field of PreLiveUiState |
| BatteryOptimizationUi | exempt: Boolean, guidance: OemGuidance? | Field of PreLiveUiState |
| OverrideDialogUi | items: List<ChecklistItemId> | Field of PreLiveUiState |
| GateDialogUi | sessionId: String (the gate dialog of PreCheck is shown while this field is set; A-SP-63) | Field of PreLiveUiState |
| PreLiveUiEffect | sealed: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String), RequestPermission(permission: String), OpenSystemSettings(kind: SettingsKind), StartFailed(error: LiveStartError) | PreLiveViewModel.effects |
| GateDialogHandoff (contract, no class) | While `PreLiveUiState.gateDialog` is set, the host of S08 (TimelineScreen of F06) shows `PreCheckPanel.renderGateDialog(sessionId, callback)` of F04 (SP-27, A-SP-43), where `callback` is a `GateDialogCallback`; every outcome sends `PreLiveUiEvent.GateDialogResult(sessionId, result)` (A-SP-63): `CONFIRMED` makes the ViewModel call `LiveEngine.beginPrecheck(sessionId, true)`; `CANCELLED` clears `gateDialog` and `busy` and calls nothing, the session stays READY (A-SP-28) | PreLiveViewModel.uiState, PreLiveViewModel.onEvent |
| RecoveryHandoff (contract, no class) | On S03 `SessionListViewModel` (F02) calls `LiveEngine.recoverableSession()` (SP-31) and shows "Tiếp tục phiên" and "Bỏ phiên"; "Bỏ phiên" makes the same ViewModel call `LiveEngine.declineResume(sessionId)`; "Tiếp tục phiên" makes `SessionListScreen` call `AppNavHost.navigate("prelive", sessionId)`; S09 sends `ScreenShown(sessionId)`, `PreLiveViewModel` reads the record (`SessionRepository.get`), sees the phase RECOVERABLE, emits `RequestPermission(RECORD_AUDIO)`, the screen launches the request and sends `PermissionResult`, then the ViewModel calls `LiveEngine.resume(sessionId)` and emits `Navigate("live", sessionId)`, which `PreLiveScreen` performs through `AppNavHost.navigate` (A-SP-62, A-F10-235) | PreLiveViewModel.onEvent, PreLiveViewModel.effects |
| SettingsKind | enum APP_DETAILS, BATTERY_OPTIMIZATION | Field of OemGuidance, PreLiveUiEffect, RehearsalUiEffect |
| LiveUiEvent | sealed: ScreenShown(sessionId: String), EndSession, SnackbarAction(actionKey: String) | LiveViewModel.onEvent |
| LiveUiState | session: SessionPaneState, teleprompter: TeleprompterUiState, alert: AlertUiState, clock: ClockUiState, panic: PanicUiState (shared type of SP; the four pane states are owned by F07, F08 and F09) | LiveViewModel.uiState |
| SessionPaneState | phase: SessionPhase, micLostBanner: Boolean, keepScreenOn: Boolean, endEnabled: Boolean, asrState: AsrState, thermalHint: ThermalHint? | Field of LiveUiState |
| ThermalHint | enum REDUCE_EFFECTS, SUGGEST_COOLING | Field of SessionPaneState |
| ThermalLevel | enum NORMAL, LIGHT, MODERATE, SEVERE | DeviceStatusMonitor.thermal |
| LiveUiEffect | sealed: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String, actionKey: String?) | LiveViewModel.effects |
| RehearsalUiEvent | sealed: ScreenShown(sessionId: String), RequestMicPermission, PermissionResult(granted: Boolean), StartVoice, StopVoice, StartListen, StopListen, OpenAppSettings | RehearsalViewModel.onEvent |
| RehearsalUiState | sentences: List<String>, startEnabled: Boolean, voiceRunning: Boolean, listenVisible: Boolean, listening: Boolean, markedSentence: Int?, estimatedMs: Long?, permissionGuidance: Boolean | RehearsalViewModel.uiState |
| RehearsalUiEffect | sealed: RequestPermission(permission: String), OpenSystemSettings(kind: SettingsKind) | RehearsalViewModel.effects |
| ChecklistItemId | enum MIC_PERMISSION, MIC_TEST, BATTERY, DO_NOT_DISTURB, DICTIONARY | LiveEngine.startLive |
| ItemStatus | enum PASSED, FAILED, NOT_TESTED, INFO | Field of ChecklistItemState, ChecklistItemUi, MicTestUi |
| ChecklistItemState | id: ChecklistItemId, status: ItemStatus, detail: String? | Field of ChecklistResult |
| ChecklistResult | items: List<ChecklistItemState>, overridable: List<ChecklistItemId>, startEnabled: Boolean, batteryOptimizationExempt: Boolean | ChecklistEvaluator.evaluate |
| OemGuidance | manufacturer: String, messageKey: String, settingsKind: SettingsKind | ChecklistEvaluator.guidanceFor |
| DeviceSnapshot | micGranted: Boolean, batteryPercent: Int, charging: Boolean, optimizationExempt: Boolean, foreground: Boolean, manufacturer: String | ChecklistEvaluator.evaluate, DeviceStatusMonitor.snapshot, DeviceStatusMonitor.changes |
| MicTestResult | passed: Boolean, peakDbfs: Int | ChecklistEvaluator.evaluate |
| MicTestProgress | elapsedMs: Long, levelDbfs: Int, peakDbfs: Int, result: MicTestResult? (set on the last emission) | MicTestService.run |
| LevelSample | dbfs: Int, atNanos: Long | MicLevelProbe.levels |
| AsrEngineKind | enum SPEECH_RECOGNIZER, SHERPA_ONNX | LiveEngine.startLive, LiveEngine.resume, AsrEngine.prepare, RehearsalController.startVoice |
| AsrEvent | sealed: Partial(value: AsrPartial), Final(value: AsrFinal), Failure(error: AsrError) | SpeechRecognizerAdapter.events, SherpaOnnxAdapter.events |
| EndReason | enum USER, FREE_LIMIT | LiveEngine.endLive |
| LiveEnded | sessionId: String, reason: EndReason, handover: EndedHandover | LiveEngine.endEvents |
| RecoverableOffer | sessionId: String, title: String, elapsedSec: Int | LiveEngine.recoverableSession |
| LiveStartError | sealed: NotForeground, MicPermissionMissing, NoAsrEngine, ServiceRefused(cause: String), GuardianUnavailable(cause: String), AsrStartFailed(cause: String), StorageFailed(cause: String) | Result.failure of LiveEngine.startLive, LiveEngine.resume, RehearsalController.startVoice |
| InterruptionRequest | sealed: Pause(lost: Set<LostResource>), Resume (the handler asks, LiveEngine commits the phase) | InterruptionHandler.requests |
| InterruptionSignal | resource: LostResource, lost: Boolean, atNanos: Long | AudioFocusMonitor.signals |
| LostResource | enum FOCUS, MIC_TAKEN, ROUTE | Field of InterruptionSignal |
| FocusPurpose | enum LIVE, READING | AudioFocusMonitor.requestFocus |
| LiveRun | sessionId: String, ownerId: String, startedAtMs: Long, dictVersion: Int, engine: AsrEngineKind, endedAtMs: Long?, actualSeconds: Int? | CheckpointStore.markStarted, CheckpointStore.openRuns |
| Checkpoint | sessionId: String, phase: SessionPhase, sentenceIndex: Int, elapsedSec: Int, severity1: Int, severity2: Int, severity3: Int, writtenAtMs: Long (no audio and no transcript, BR-004) | CheckpointStore.saveCheckpoint, CheckpointStore.latest |
| AudioBackup | sessionId: String, mediaVolume: Int, savedAtMs: Long (the audio mode is not stored: the app never changes it) | CheckpointStore.saveAudioBackup, CheckpointStore.audioBackup |
| CheckpointEntity | sessionId: String (primary key), phase: String, sentenceIndex: Int, elapsedSec: Int, severity1: Int, severity2: Int, severity3: Int, writtenAtMs: Long | LifecycleDao.upsertCheckpoint, LifecycleDao.checkpoint |
| LiveRunEntity | sessionId: String (primary key), ownerId: String, startedAtMs: Long, dictVersion: Int, engine: String, endedAtMs: Long?, actualSeconds: Int?, executionRate: Double?, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (A-SP-20 columns) | LifecycleDao.upsertRun, LifecycleDao.openRuns, LifecycleDao.updateExecutionRate |
| AudioBackupEntity | id: Int (always 1), sessionId: String, mediaVolume: Int, savedAtMs: Long | LifecycleDao.upsertAudioBackup, LifecycleDao.audioBackup |
| ListenPlan | sentences: List<String> (the text of each SentenceUnit of TeleprompterEngine.sentences), sentenceCount: Int, estimatedMs: Long | RehearsalController.startListening |
| ListenProgress | running: Boolean, sentenceIndex: Int?, estimatedMs: Long | RehearsalController.progress |
| TtsEvent | sealed: SentenceStarted(index: Int), SentenceDone(index: Int), Error(index: Int, errorCode: Int), Finished | TtsReader.events |
| Shared types used | SessionPhase, LiveSessionState, AsrConfig, AsrPartial, AsrFinal, AsrError, AsrState, LiveSessionRecord, EndedHandover, ReportSummary, GateDecision, ViolationEvent, TeleprompterPosition, SentenceUnit, ConsentState, GuardianAlert, TimelineItem, Entitlement: defined in `shared_ports.md` section 2 (owners F01, F02, F04, F05, F07, F08, F09, F10, F11, F13) | The interfaces taken from SP-01 to SP-18 in section 2.4 |

UI messages (keys are the `messageKey` values; texts quoted verbatim from the SRS; the strings themselves belong to the UI resources, NFR-MAINT-001 of the SRS):

| Key | Text | Shown when |
| --- | --- | --- |
| start | Bắt đầu | Start control of S08 that moves READY to PRECHECK |
| start_live | Bắt đầu Live | Start control of S09 that moves PRECHECK to LIVE; disabled while the microphone permission is missing |
| item_mic_permission | Quyền micro | Checklist item 1 of S09 |
| item_mic_test | Test micro 5 giây | Checklist item 2 of S09 |
| item_battery | Pin ≥30% hoặc đang sạc | Checklist item 3 of S09 |
| item_dnd | Gợi ý bật Không làm phiền | Checklist item 4 of S09; a suggestion only, never changes the setting |
| item_dictionary | Từ điển đã đồng bộ | Checklist item 5 of S09; shows the stored dictionary version |
| banner_mic_lost | Mất micro | Banner on S10 while the phase is PAUSED_INTERRUPTED |
| offer_resume | Tiếp tục phiên | Offer on S03 for a RECOVERABLE session |
| end | Kết thúc | End control of S10, held for 1 second with a progress indication (PROP-03/U2) |
| listen | Nghe thử | Listen control of S14; hidden when no usable Vietnamese voice exists |
| stop_listen | Dừng | Control of S14 that replaces "Nghe thử" while the script is read |
| mic_signal_low | Tín hiệu micro quá thấp. Hãy nói gần micro hơn rồi thử lại. (string chưa có trong SRS, A-F10-232) | The 5-second test failed: no sufficient microphone signal was detected |
| charger_suggestion | Pin dưới 30%. Hãy cắm sạc trước khi bắt đầu. (string chưa có trong SRS, A-F10-232) | The battery item failed: suggestion to connect a charger |
| permission_guidance | Cần quyền micro để bắt đầu. Mở Cài đặt của ứng dụng để cấp quyền. (string chưa có trong SRS, A-F10-232) | Guidance to grant the microphone permission in the app settings of the system |
| override_confirm | Một số mục chưa đạt. Vẫn bắt đầu Live? (string chưa có trong SRS, A-F10-232) | Override confirmation over S09 that lists every item not passed, with the options to confirm and to cancel |
| no_engine | Máy này chưa nhận dạng được giọng nói. (string chưa có trong SRS, A-F10-232) | Speech recognition cannot start on this device; the session stays PRECHECK |
| fixed_pace_offer | Tiếp tục với chế độ cuộn đều, không dùng giọng nói? (string chưa có trong SRS, A-F10-232) | Offer on S09, shown with `no_engine`, to continue with the fixed-pace scroll mode; accepting it starts the session without a recognizer (A-SP-46) |
| free_limit_reached | Phiên đã đạt giới hạn 30 phút của gói Free. (string chưa có trong SRS, A-F10-232) | The Free limit of 30 minutes per session was reached |
| oem_guidance_* | Tắt tối ưu pin và hạn chế tự khởi chạy cho ứng dụng này; bước thao tác theo hãng máy (Xiaomi, Samsung, Oppo, Vivo). (string chưa có trong SRS, A-F10-232) | Guidance per manufacturer (Xiaomi, Samsung, Oppo, Vivo) to turn off battery optimization and automatic start restriction |
| fgs_notification | Trợ lý Đạo diễn đang chạy trong phiên Live. (string chưa có trong SRS, A-F10-232) | Ongoing notification of the foreground service while the session runs |
| thermal_hint | Máy đang nóng: giảm hiệu ứng, cắm sạc hoặc tháo ốp lưng. (string chưa có trong SRS, A-F10-232) | NFR-THERM-001: reduce effects and suggest a charger or removing the case when the thermal status is SEVERE |
| upgrade | Nâng cấp | Action of the snackbar `free_limit_reached` (A-SP-53): opens the plan screen S13, only after the session ended (string chưa có trong SRS, A-F10-229) |
| start_failed | Không thể bắt đầu Live. Hãy thử lại. (string chưa có trong SRS, A-F10-232) | The start was cancelled because the Guardian, the service or the recognizer could not start; the session stays PRECHECK (A-F10-203) |
| pane_unavailable | không khả dụng | Text of the teleprompter or clock pane when its engine failed to start while the session is LIVE (A-SP-54; string chưa có trong SRS, A-F10-232) |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-ASR-CONTROL | 39, 40, 44 to 54 | Start, stop, engine choice and restart go through AsrEngine; the choice checks the on-device recognizer at run time; errors come through `AsrEngine.errors` (IF-ASR-TEXT rows) |
| IF-ASR-TEXT | 41 to 43, 117 to 125, 173, 175 | Partial and final text with time stamp and the loss of the text stream; consumed by F07 and F08; this function only restarts the engine on an error and hands each final text to the device-only transcript of F01 when consent (b) is on (A-SP-39) |
| IF-MIC-AUDIO | 34, 35, 126 to 128, 188 | Level of the microphone for the 5-second test and the offline engine; buffers stay in RAM and are dropped (BR-004) |
| IF-AUDIO-FOCUS | 26 to 31, 57, 58, 129 to 140 | Audio focus, headset route, microphone taken by another app, volume; only operating-system signals are used (C-4) |
| IF-OS-PERMISSION | 36, 37, 141, 142, 174 | The microphone permission is read in the device snapshot and requested through the system dialog; the consent decision is read before the first use of the microphone (A-SP-39) |
| IF-OS-FGS | 55, 56, 82, 83, 150 to 158 | Foreground service of type microphone started and stopped only through `FgsController` (the result comes back through `onStarted` or `onFailed` within 2 s, A-F10-206), its notification, the foreground state for C-3 and the keep-screen-on flag |
| IF-BATTERY-STATE | 32, 33, 36 to 38, 143 to 149, 159, 186, 187 | Battery level, charging, battery-optimization exemption, thermal level and the settings screens |
| IF-DICT-RULES | 111 | The dictionary version shown on the checklist and stored with the run; the dictionary is not synced during LIVE (A-SP-02) |
| IF-LOCALDB | 28, 59 to 81, 97 to 99, 103, 172 | Checkpoint, run start, end and execution rate and the original volume in Room (`live_runs` is not synced, A-F10-233); the technical log goes through `TechLogStore` of F01 (row 71, A-F10-211); the session phase through SessionRepository (A-SP-03, A-SP-27) |
| IF-SESSION-STATE | 4 to 6, 10 to 13, 15 to 27, 72, 101, 102, 104 to 108, 170, 171, 176, 189 | `LiveEngine` writes the phase and publishes it with `LiveStateWriter.publish` (row 72); `LiveStateHolder` serves it as `LiveStateReader.state` to the engines of F07, F08 and F09, to CheckpointWriter and to InterruptionHandler, and `LiveEngine.state` stays as the facade of LiveViewModel (A-SP-48, A-F10-200); `isLive` serves the low modules; the rehearsal starts the teleprompter without a phase check (A-SP-30) |
| IF-PRECHECK-RESULT | 17, 100 | The gate decision of FR-PRE-004 is read by `LiveEngine.beginPrecheck` when the user taps "Bắt đầu" on S08; a BLOCKED decision opens the dialog of PreCheck and the call is repeated with `overridden = true` (A-SP-28) |
| IF-REPORT-HANDOVER | 109, 110 | The ended session goes to the report with actual seconds, violation count and end time; the Free limit comes from the plan |
| IF-TTS | 84 to 96, 160 to 169, 183 to 185 | The device text-to-speech reads the script; only voices that need no network are used |


# 3 Dynamic Architecture
## 3.1 Scenario Realization

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_LiveSessionLifecycle_INIT_SQ_001<br>
**Description:** The app starts LiveEngine and its gate; each of the screens S09, S10 and S14 subscribes to its state and releases it when it is left. Trigger: System

| Step | PreLiveScreen | LiveScreen | RehearsalScreen | PreLiveViewModel | LiveViewModel | RehearsalViewModel | TeleprompterPresenter | GuardianPresenter | ClockPresenter | PanicPresenter | LiveEngine | RehearsalController | TeleprompterEngine | DeviceStatusMonitor | TtsReader | AsrEngine | DictionaryStore | ScriptRepository | SyncEngine | LiveStateHolder | EntitlementRepository | AudioFocusMonitor | AppDispatchers | BatteryPowerApi | TextToSpeech |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | Not created | Not created | Not created | — | — | — | — | Not created | — | — | — | — | — | — | — | — | No collector | — | — | — | — | — |
| 1. app start: Hilt creates the LiveEngine singleton | — | — | — | — | — | — | — | — | — | — | app start: Hilt creates the LiveEngine singleton<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Call LiveActivityGate.isLive | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call LiveActivityGate.isLive<br>*Interface: LiveActivityGate.isLive* | Receive LiveActivityGate.isLive<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — |
| 3. Call LiveActivityGate.isLive | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive LiveActivityGate.isLive<br>*Interface: LiveActivityGate.isLive* | Call LiveActivityGate.isLive<br>*Interface: LiveActivityGate.isLive* | — | — | — | — |
| 4. Call LiveStateWriter.publish | — | — | — | — | — | — | — | — | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — |
| 5. navigate to route prelive(sessionId) | navigate to route prelive(sessionId)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | — | — | Receive PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — |
| ↳ | — | — | — | Call DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — | — | — | — | — | Receive DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Receive AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call Context.registerReceiver<br>*Interface: Context.registerReceiver* | — | — | — | — | — | — | — | — | — | Receive Context.registerReceiver<br>*Interface: Context.registerReceiver* | — |
| ↳ | — | — | — | Call DictionaryStore.activeVersion<br>*Interface: DictionaryStore.activeVersion* | — | — | — | — | — | — | — | — | — | — | — | — | Receive DictionaryStore.activeVersion<br>*Interface: DictionaryStore.activeVersion* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Publish the first PreLiveUiState: five items, test not run (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. navigate to route live(sessionId) | — | navigate to route live(sessionId)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | Receive LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — |
| ↳ | — | — | — | — | Call LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | Receive LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call TeleprompterPresenter.state<br>*Interface: TeleprompterPresenter.state* | — | Receive TeleprompterPresenter.state<br>*Interface: TeleprompterPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call GuardianPresenter.state<br>*Interface: GuardianPresenter.state* | — | — | Receive GuardianPresenter.state<br>*Interface: GuardianPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call ClockPresenter.state<br>*Interface: ClockPresenter.state* | — | — | — | Receive ClockPresenter.state<br>*Interface: ClockPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call PanicPresenter.state<br>*Interface: PanicPresenter.state* | — | — | — | — | Receive PanicPresenter.state<br>*Interface: PanicPresenter.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call DeviceStatusMonitor.thermal<br>*Interface: DeviceStatusMonitor.thermal* | — | — | — | — | — | — | — | — | Receive DeviceStatusMonitor.thermal<br>*Interface: DeviceStatusMonitor.thermal* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call PowerManager.getCurrentThermalStatus<br>*Interface: PowerManager.getCurrentThermalStatus* | — | — | — | — | — | — | — | — | — | Receive PowerManager.getCurrentThermalStatus<br>*Interface: PowerManager.getCurrentThermalStatus* | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call PowerManager.addThermalStatusListener<br>*Interface: PowerManager.addThermalStatusListener* | — | — | — | — | — | — | — | — | — | Receive PowerManager.addThermalStatusListener<br>*Interface: PowerManager.addThermalStatusListener* | — |
| ↳ | — | — | — | — | Call LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — | — | — | — | Receive LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Publish the first LiveUiState: session pane idle, panes as received (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. navigate to route rehearsal(sessionId) | — | — | navigate to route rehearsal(sessionId)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.main<br>*Interface: AppDispatchers.main* | — | — |
| ↳ | — | — | — | — | — | Call RehearsalController.listenAvailable<br>*Interface: RehearsalController.listenAvailable* | — | — | — | — | — | Receive RehearsalController.listenAvailable<br>*Interface: RehearsalController.listenAvailable* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call TtsReader.prepare<br>*Interface: TtsReader.prepare* | — | — | Receive TtsReader.prepare<br>*Interface: TtsReader.prepare* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call TextToSpeech.create<br>*Interface: TextToSpeech.create* | — | — | — | — | — | — | — | — | — | Receive TextToSpeech.create<br>*Interface: TextToSpeech.create* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive OnInitListener.onInit<br>*Interface: OnInitListener.onInit* | — | — | — | — | — | — | — | — | — | Publish OnInitListener.onInit<br>*Interface: OnInitListener.onInit* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call TextToSpeech.getVoices<br>*Interface: TextToSpeech.getVoices* | — | — | — | — | — | — | — | — | — | Receive TextToSpeech.getVoices<br>*Interface: TextToSpeech.getVoices* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call Voice.getLocale<br>*Interface: Voice.getLocale* | — | — | — | — | — | — | — | — | — | Receive Voice.getLocale<br>*Interface: Voice.getLocale* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call Voice.isNetworkConnectionRequired<br>*Interface: Voice.isNetworkConnectionRequired* | — | — | — | — | — | — | — | — | — | Receive Voice.isNetworkConnectionRequired<br>*Interface: Voice.isNetworkConnectionRequired* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call TextToSpeech.setVoice<br>*Interface: TextToSpeech.setVoice* | — | — | — | — | — | — | — | — | — | Receive TextToSpeech.setVoice<br>*Interface: TextToSpeech.setVoice* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | — | — | — | — | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call TtsReader.events<br>*Interface: TtsReader.events* | — | — | Receive TtsReader.events<br>*Interface: TtsReader.events* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — | — | Receive RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — | — | — | Receive DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call ScriptRepository.blocks<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | — | — | — | — | — | Receive ScriptRepository.blocks<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — | — | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Publish the first RehearsalUiState (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call RehearsalViewModel.effects<br>*Interface: RehearsalViewModel.effects* | — | — | Receive RehearsalViewModel.effects<br>*Interface: RehearsalViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 8. leave S09 (back or start) | leave S09 (back or start)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Cancel the collectors of snapshot and dictionary version | — | — | — | Cancel the collectors of snapshot and dictionary version (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 10. leave S10 (end of the session or back) | — | leave S10 (end of the session or back)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 11. Cancel the collectors of the state, the panes and the end  | — | — | — | — | Cancel the collectors of the state, the panes and the end events (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 12. Call PowerManager.removeThermalStatusListener | — | — | — | — | — | — | — | — | — | — | — | — | — | Call PowerManager.removeThermalStatusListener<br>*Interface: PowerManager.removeThermalStatusListener* | — | — | — | — | — | — | — | — | — | Receive PowerManager.removeThermalStatusListener<br>*Interface: PowerManager.removeThermalStatusListener* | — |
| 13. leave S14 (back) | — | — | leave S14 (back)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 14. Cancel the collectors of the rehearsal state | — | — | — | — | — | Cancel the collectors of the rehearsal state (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 15. Call Context.unregisterReceiver | — | — | — | — | — | — | — | — | — | — | — | — | — | Call Context.unregisterReceiver<br>*Interface: Context.unregisterReceiver* | — | — | — | — | — | — | — | — | — | Receive Context.unregisterReceiver<br>*Interface: Context.unregisterReceiver* | — |
| 16. Call RehearsalController.release | — | — | — | — | — | Call RehearsalController.release<br>*Interface: RehearsalController.release* | — | — | — | — | — | Receive RehearsalController.release<br>*Interface: RehearsalController.release* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call TtsReader.release<br>*Interface: TtsReader.release* | — | — | Receive TtsReader.release<br>*Interface: TtsReader.release* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call TextToSpeech.shutdown<br>*Interface: TextToSpeech.shutdown* | — | — | — | — | — | — | — | — | — | Receive TextToSpeech.shutdown<br>*Interface: TextToSpeech.shutdown* |
| → Output State | — | — | — | Cleared | Cleared | Cleared | — | — | — | — | Idle | — | — | — | — | — | — | — | — | isLive false | — | — | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionLifecycle_INIT_SQ_001

#### Sequence: LD_LiveSessionLifecycle_INIT_SQ_001 — Start the app, open S09, S10 and S14 and subscribe   (Scenario: INIT)
Participants: P1=User · P2=System · P3=PreLiveScreen · P4=LiveScreen · P5=RehearsalScreen · P6=PreLiveViewModel · P7=LiveViewModel · P8=RehearsalViewModel · P9=TeleprompterPresenter · P10=GuardianPresenter · P11=ClockPresenter · P12=PanicPresenter · P13=LiveEngine · P14=RehearsalController · P15=TeleprompterEngine · P16=DeviceStatusMonitor · P17=TtsReader · P18=AsrEngine · P19=DictionaryStore · P20=ScriptRepository · P21=SyncEngine · P22=LiveStateHolder · P23=EntitlementRepository · P24=AudioFocusMonitor · P25=AppDispatchers · P26=BatteryPowerApi · P27=TextToSpeech
Input States: LiveEngine = Not created; LiveStateHolder = No collector; PreLiveViewModel = Not created; LiveViewModel = Not created; RehearsalViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | app start: Hilt creates the LiveEngine singleton | — | create |  | Trigger: System |
| 2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); implemented by LiveStateHolder, not by LiveEngine (A-SP-48); Output: LiveStateHolder = Collector of SyncEngine active |
| 3 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); the plan state is not changed while isLive = true (A-SP-48) |
| 4 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | publish isLive = false and the phase READY; the only writer of the state (A-SP-48); Output: LiveEngine = Idle; Output: LiveStateHolder = isLive false |
| 5 | System | PreLiveScreen | navigate to route prelive(sessionId) | — | async |  | Trigger: System; thread=Main |
| 5.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.uiState() | — → StateFlow<PreLiveUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 5.1.1 | PreLiveViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 5.1.2 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.changes() | — → Flow<DeviceSnapshot> | sync |  | collector registered (architectural subscription) |
| 5.1.2.1 | DeviceStatusMonitor | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for blocking reads |
| 5.1.2.2 | DeviceStatusMonitor | BatteryPowerApi | Context.registerReceiver(receiver, filter) | BroadcastReceiver, IntentFilter → Intent? | sync |  | level and charging changes reach the snapshot flow |
| 5.1.3 | PreLiveViewModel | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | collector registered (architectural subscription) |
| 5.1.4 | PreLiveViewModel | PreLiveViewModel | Publish the first PreLiveUiState: five items, test not run (internal) | — | self |  | Output: PreLiveViewModel = Ready |
| 5.2 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.effects() | — → Flow<PreLiveUiEffect> | sync |  | collector registered (architectural subscription) |
| 6 | System | LiveScreen | navigate to route live(sessionId) | — | async |  | Trigger: System; thread=Main |
| 6.1 | LiveScreen | LiveViewModel | LiveViewModel.uiState() | — → StateFlow<LiveUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 6.1.1 | LiveViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 6.1.2 | LiveViewModel | LiveEngine | LiveEngine.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered (architectural subscription) |
| 6.1.3 | LiveViewModel | TeleprompterPresenter | TeleprompterPresenter.state() | — → StateFlow<TeleprompterUiState> | sync |  | collector registered (architectural subscription) |
| 6.1.4 | LiveViewModel | GuardianPresenter | GuardianPresenter.state() | — → StateFlow<AlertUiState> | sync |  | collector registered (architectural subscription) |
| 6.1.5 | LiveViewModel | ClockPresenter | ClockPresenter.state() | — → StateFlow<ClockUiState> | sync |  | collector registered (architectural subscription) |
| 6.1.6 | LiveViewModel | PanicPresenter | PanicPresenter.state() | — → StateFlow<PanicUiState> | sync |  | collector registered (architectural subscription) |
| 6.1.7 | LiveViewModel | AsrEngine | AsrEngine.state() | — → StateFlow<AsrState> | sync |  | collector registered (architectural subscription) |
| 6.1.8 | LiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.thermal() | — → Flow<ThermalLevel> | sync |  | collector registered (architectural subscription) |
| 6.1.8.1 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.getCurrentThermalStatus() | — → Int | sync |  | API not verified (A-F10-123); NFR-THERM-001 has no scenario, the status only selects a hint |
| 6.1.8.2 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.addThermalStatusListener(listener) | OnThermalStatusChangedListener → Unit | sync |  | API not verified (A-F10-123); SEVERE gives the hint to reduce effects |
| 6.1.9 | LiveViewModel | LiveEngine | LiveEngine.endEvents() | — → SharedFlow<LiveEnded> | sync |  | collector registered (architectural subscription) |
| 6.1.10 | LiveViewModel | LiveViewModel | Publish the first LiveUiState: session pane idle, panes as received (internal) | — | self |  | Output: LiveViewModel = Ready |
| 6.2 | LiveScreen | LiveViewModel | LiveViewModel.effects() | — → Flow<LiveUiEffect> | sync |  | collector registered (architectural subscription) |
| 7 | System | RehearsalScreen | navigate to route rehearsal(sessionId) | — | async |  | Trigger: System; thread=Main |
| 7.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.uiState() | — → StateFlow<RehearsalUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 7.1.1 | RehearsalViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 7.1.2 | RehearsalViewModel | RehearsalController | RehearsalController.listenAvailable() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription) |
| 7.1.2.1 | RehearsalController | TtsReader | TtsReader.prepare() | — → Boolean | sync |  | suspend; the flag is published when the check ends; thread=Main |
| 7.1.2.1.1 | TtsReader | TextToSpeech | TextToSpeech.create(context, listener) | Context, OnInitListener → TextToSpeech | sync |  | the engine is usable only after onInit (API 4+, A-F10-213); thread=Main |
| 7.1.2.1.1.1 | TextToSpeech | TtsReader | OnInitListener.onInit(status) | Int → Unit | async |  | status SUCCESS; on any other status the flag stays false and the listen control stays hidden; thread=Main |
| 7.1.2.1.1.1.1 | TtsReader | TextToSpeech | TextToSpeech.getVoices() | — → Set<Voice> | sync |  | API not verified on a device (A-F10-216) |
| 7.1.2.1.1.1.2 | TtsReader | TextToSpeech | Voice.getLocale() | — → Locale | sync |  | keep the Vietnamese voices |
| 7.1.2.1.1.1.3 | TtsReader | TextToSpeech | Voice.isNetworkConnectionRequired() | — → Boolean | sync |  | keep only voices that run on the device, so the script text never leaves it |
| 7.1.2.1.1.1.4 | TtsReader | TextToSpeech | TextToSpeech.setVoice(voice) | Voice → Int | sync |  | the choice is kept for the reading |
| 7.1.2.2 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.signals() | — → Flow<InterruptionSignal> | sync |  | collector registered (architectural subscription); only the loss of the focus during a reading is used (A-F10-225) |
| 7.1.2.3 | RehearsalController | TtsReader | TtsReader.events() | — → Flow<TtsEvent> | sync |  | collector registered (architectural subscription); the events of sentences and the errors reach the controller (A-F10-225) |
| 7.1.3 | RehearsalViewModel | RehearsalController | RehearsalController.progress() | — → StateFlow<ListenProgress> | sync |  | collector registered (architectural subscription) |
| 7.1.4 | RehearsalViewModel | DeviceStatusMonitor | DeviceStatusMonitor.changes() | — → Flow<DeviceSnapshot> | sync |  | collector registered (architectural subscription) |
| 7.1.5 | RehearsalViewModel | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | suspend; the script of the READY session shown on S14, display only: the sentences of the rehearsal come from TeleprompterEngine.sentences (A-SP-30); thread=Main to Dispatchers.IO |
| 7.1.6 | RehearsalViewModel | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | collector registered (architectural subscription) |
| 7.1.7 | RehearsalViewModel | RehearsalViewModel | Publish the first RehearsalUiState (internal) | — | self |  | Output: RehearsalViewModel = Ready |
| 7.2 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.effects() | — → Flow<RehearsalUiEffect> | sync |  | collector registered (architectural subscription) |
| 8 | User | PreLiveScreen | leave S09 (back or start) | — | async |  | Trigger: Touch; exit sequence |
| 9 | PreLiveViewModel | PreLiveViewModel | Cancel the collectors of snapshot and dictionary version (internal) | — | self |  | collectors cancelled; Output: PreLiveViewModel = Cleared |
| 10 | User | LiveScreen | leave S10 (end of the session or back) | — | async |  | Trigger: Touch; exit sequence; thread=Main |
| 11 | LiveViewModel | LiveViewModel | Cancel the collectors of the state, the panes and the end events (internal) | — | self |  | collectors cancelled; Output: LiveViewModel = Cleared |
| 12 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.removeThermalStatusListener(listener) | OnThermalStatusChangedListener → Unit | sync |  | the last thermal collector left S10 (API 29+) |
| 13 | User | RehearsalScreen | leave S14 (back) | — | async |  | Trigger: Touch; exit sequence; thread=Main |
| 14 | RehearsalViewModel | RehearsalViewModel | Cancel the collectors of the rehearsal state (internal) | — | self |  | collectors cancelled; Output: RehearsalViewModel = Cleared |
| 15 | DeviceStatusMonitor | BatteryPowerApi | Context.unregisterReceiver(receiver) | BroadcastReceiver → Unit | sync |  | the last collector of the snapshot flow left, so the battery receiver is removed |
| 16 | RehearsalViewModel | RehearsalController | RehearsalController.release() | — → Unit | sync |  | the reading stops and the focus is given back if they ran |
| 16.1 | RehearsalController | TtsReader | TtsReader.release() | — → Unit | sync |  | thread=Main |
| 16.1.1 | TtsReader | TextToSpeech | TextToSpeech.shutdown() | — → Unit | sync |  | no reading remains |

---

### 3.1.2 LivePrecheck – Evaluate Pre-Live Checklist

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LivePrecheck_UC_001<br>
**Description:** The SW shall evaluate and display the pre-live checklist on S09 (microphone permission, 5-second microphone test, battery, Do Not Disturb suggestion, dictionary version and battery-optimization guidance) before the session enters LIVE.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Show Checklist and Evaluate Items on Entering PRECHECK

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_001<br>
**Description:** The user taps "Bắt đầu" on S08; the session becomes PRECHECK and S09 shows the five items with the dictionary version 12. Trigger: Touch

| Step | PreLiveScreen | TimelineScreen | AppNavHost | PreLiveViewModel | LiveEngine | ChecklistEvaluator | PreCheckService | DeviceStatusMonitor | SessionRepository | DictionaryStore | RuntimePermissionApi | BatteryPowerApi | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Screen S08 shown | — | Created in the session flow graph | READY | — | — | Mic permission granted, battery 55 percent, charging no | Phase READY | Active dictionary version 12 | — | — | — |
| 1. Tap "Bắt đầu" on S08 | — | Capture the tap on "Bắt đầu" and send the StartRequested event<br>*Interface: PreLiveViewModel.onEvent* | — | 1. Receive one user action of S09 or the start action of S08<br>2. Keep the session id and set busy (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine to open the pre-check (first call, overridden = false)<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record; when the phase is already PRECHECK (repeated tap) return the kept decision and write no phase<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate<br>*Interface: PreCheckService.gate* | — | Return ALLOWED: the override of FR-PRE-004 is logged before this call<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 2. BLOCKED gate: confirm in the dialog and ask again | — | 1. Receive the state with the gate dialog<br>2. Show the confirmation dialog of PreCheck and wait for the choice (internal)<br>*Interface: PreLiveViewModel.uiState* | — | Set gateDialog in the UiState when the decision is BLOCKED<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogResult with the result CONFIRMED or CANCELLED when the dialog closes<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result: CONFIRMED opens the pre-check again with the override, CANCELLED clears the dialog and busy<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine again with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate again<br>*Interface: PreCheckService.gate* | — | Return OVERRIDDEN: the override line of FR-PRE-004 was written before the confirmation<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Read the device state | — | — | — | — | — | — | — | Read the state of the microphone permission<br>*Interface: ContextCompat.checkSelfPermission* | — | — | Return the permission state: granted<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | — | — | — | — | — | — | Read the battery level<br>*Interface: BatteryManager.getIntProperty* | — | — | — | Return the battery level 55 percent<br>*Interface: BatteryManager.getIntProperty* | — |
| ↳ | — | — | — | — | — | — | — | Read the charging state<br>*Interface: BatteryManager.isCharging* | — | — | — | Return charging: no<br>*Interface: BatteryManager.isCharging* | — |
| ↳ | — | — | — | — | — | — | — | Read the battery-optimization exemption<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — | — | — | Return exempt: no<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — |
| ↳ | — | — | — | — | — | — | — | 1. Receive the battery-changed broadcast<br>2. Read whether the app is in the foreground<br>*Incoming Interface: BroadcastReceiver.onReceive*<br>*Outgoing Interface: Lifecycle.getCurrentState* | — | — | — | Deliver the sticky battery-changed broadcast at the registration<br>*Interface: BroadcastReceiver.onReceive* | Return the lifecycle state RESUMED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | Stream a new snapshot when permission, battery, charging or foreground changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | Publish the snapshot of the device<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — |
| 4. Evaluate and show the checklist | — | — | — | 1. Read the dictionary version shown on the checklist and stored for the run<br>2. Evaluate the five items from the snapshot, the test result and the version<br>*Incoming Interface: DictionaryStore.activeVersion*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | — | Return the five item states and the failed items that can be overridden<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | Publish the stored dictionary version<br>*Interface: DictionaryStore.activeVersion* | — | — | — |
| ↳ | — | — | — | Build PreLiveUiState: five items, two passed, test not yet tested, version 12, Do Not Disturb suggestion only (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | — | — | Render the checklist: five items, two passed, test not yet tested, version 12, Do Not Disturb suggestion only<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| → Output State | five items, two passed, test not yet tested, version 12, Do Not Disturb suggestion only | — | — | Checklist built | PRECHECK | — | — | — | Phase PRECHECK | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_001

#### Sequence: LD_LivePrecheck_UC_001_SQ_001 — Show the checklist after the tap on "Bắt đầu"   (Scenario: LD_LivePrecheck_UC_001_SC_MAIN_001)
Participants: P1=User · P2=PreLiveScreen · P3=TimelineScreen · P4=AppNavHost · P5=PreLiveViewModel · P6=LiveEngine · P7=ChecklistEvaluator · P8=PreCheckService · P9=DeviceStatusMonitor · P10=SessionRepository · P11=DictionaryStore · P12=RuntimePermissionApi · P13=BatteryPowerApi · P14=ProcessLifecycle
Input States: TimelineScreen = Screen S08 shown; PreLiveViewModel = Created in the session flow graph; LiveEngine = READY; SessionRepository = Phase READY; DeviceStatusMonitor = Mic permission granted, battery 55 percent, charging no; DictionaryStore = Active dictionary version 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Keep the session id and set busy (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | main-safe; first call with overridden = false (A-SP-28) |
| 1.1.2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase must be READY |
| 1.1.2.2 | LiveEngine | LiveEngine | Check the phase of the record (internal) | — | self | alt [the phase is already PRECHECK] | repeated tap on "Bắt đầu" while the session is already PRECHECK: the rows that follow run only when the phase is READY |
| 1.1.2.2.1 | LiveEngine | LiveEngine | Return the decision kept from the first call, ALLOWED or OVERRIDDEN, and write no phase (internal) | — | self |  | no gate call and no second write of READY to PRECHECK (A-SP-28) |
| 1.1.2.2.2 | — | — | — | — | — | end |  |
| 1.1.2.3 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | gate placed at "Bắt đầu" of S08 (A-SP-12); returns ALLOWED, BLOCKED or OVERRIDDEN |
| 1.1.2.4 | LiveEngine | LiveEngine | Check the gate decision (internal) | — | self | alt [ALLOWED or OVERRIDDEN] |  |
| 1.1.2.4.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; written before it is published; the only write of READY to PRECHECK (A-SP-28); Output: SessionRepository = Phase PRECHECK |
| 1.1.2.4.2 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  | Output: LiveEngine = PRECHECK |
| 1.1.2.4.3 | — | — | — | — | — | else [BLOCKED] | phase stays READY; this call writes no phase |
| 1.1.2.4.4 | LiveEngine | LiveEngine | Keep READY and return the decision BLOCKED (internal) | — | self |  |  |
| 1.1.2.4.5 | — | — | — | — | — | end |  |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Check the returned decision (internal) | — | self | alt [the decision is ALLOWED or OVERRIDDEN] |  |
| 1.1.3.1 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); Channel(BUFFERED); thread=Main |
| 1.1.3.1.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.2 | — | — | — | — | — | else [the decision is BLOCKED] | S09 does not open; the confirmation dialog of PreCheck decides (PreCheck SAD, UC_004) |
| 1.1.3.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | PreLiveUiState.gateDialog = GateDialogUi(sessionId): the dialog is shown from the state, not from a one-shot effect (A-SP-63); thread=Main |
| 1.1.3.3.1 | TimelineScreen | TimelineScreen | Show the confirmation dialog of PreCheck and wait for the choice (internal) | — | self |  | F04 draws the dialog with PreCheckPanel.renderGateDialog(sessionId, callback); "Tiếp tục" gives CONFIRMED, "Quay lại" gives CANCELLED and nothing is called again (PreCheck SAD, UC_004 SQ_001 and SQ_002) |
| 1.1.3.3.2 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, result) when the dialog closes, result CONFIRMED or CANCELLED (A-SP-63); thread=Main |
| 1.1.3.3.2.1 | PreLiveViewModel | PreLiveViewModel | Check the result of the dialog (internal) | — | self | alt [result CONFIRMED] | the dialog state is cleared in both branches |
| 1.1.3.3.2.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | second call with overridden = true (A-SP-28); main-safe |
| 1.1.3.3.2.1.1.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase is still READY |
| 1.1.3.3.2.1.1.2 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | returns OVERRIDDEN: PreCheck wrote the override line before the confirmation |
| 1.1.3.3.2.1.1.3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; the only write of READY to PRECHECK (A-SP-28) |
| 1.1.3.3.2.1.1.4 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  |  |
| 1.1.3.3.2.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); thread=Main |
| 1.1.3.3.2.1.2.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.3.2.1.3 | — | — | — | — | — | else [result CANCELLED] | nothing is called again |
| 1.1.3.3.2.1.4 | PreLiveViewModel | PreLiveViewModel | Clear gateDialog and busy; the session stays READY (internal) | — | self |  | A-SP-63: the start control is enabled again; Output: PreLiveViewModel = Dialog closed, busy cleared, session READY |
| 1.1.3.3.2.1.5 | — | — | — | — | — | end |  |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 2 | — | — | — | — | — | ref [LD_LiveSessionLifecycle_INIT_SQ_001] | Steps 1 to 5 only; S09 opens and the collectors of PreLiveViewModel register |
| 3 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted; S09 collector registered; the first snapshot is read on collection; thread=Dispatchers.IO |
| 4 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.getIntProperty(id) | Int → Int | sync |  | BATTERY_PROPERTY_CAPACITY = 55 |
| 5 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.isCharging() | — → Boolean | sync |  | charging = no |
| 6 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = no |
| 6.1 | BatteryPowerApi | DeviceStatusMonitor | BroadcastReceiver.onReceive(context, intent) | Context, Intent → Unit | async |  | level 55 and charging no; later changes arrive the same way |
| 6.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 6.1.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | thread=Dispatchers.IO to Main; micGranted, batteryPercent, charging, exempt, foreground, manufacturer |
| 7 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion() | — → Int | async |  | value emitted on collection: 12 |
| 7.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = null (not yet tested) |
| 7.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: five items, two passed, test not yet tested, version 12, Do Not Disturb suggestion only (internal) | — | self |  |  |
| 7.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; the StateFlow re-emits to the collector registered in INIT; Output: PreLiveViewModel = Checklist built; Output: PreLiveScreen = five items, two passed, test not yet tested, version 12, Do Not Disturb suggestion only |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Pass the 5-Second Microphone Test

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_002<br>
**Description:** The user starts the 5-second test on S09 and speaks at normal volume; the peak is -18 dBFS and the item passes. Trigger: Touch

| Step | PreLiveScreen | AppNavHost | PreLiveViewModel | ChecklistEvaluator | MicTestService | MicLevelProbe | ConsentStore | AppDispatchers | AudioRecord |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Item "Test micro 5 giây" not yet tested | — | Checklist shown, mic permission granted, session PRECHECK | — | Idle | Microphone not open | Consent decision stored | — | — |
| 1. Start the test | Capture the tap on the test control and send the StartMicTest event<br>*Interface: PreLiveViewModel.onEvent* | — | 1. Receive one user action of S09 or the start action of S08<br>2. Set the test running and keep the other items (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | — | Read whether the owner has decided on the consent before the first use of the microphone<br>*Interface: ConsentStore.decided* | — | — | — | Return the current value: a decision is stored<br>*Interface: ConsentStore.decided* | — | — |
| ↳ | Receive the effect and ask the navigation host to open the consent step<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | When no decision exists, emit the effect Navigate to login?step=consent and stop here (alternative branch)<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — |
| ↳ | — | — | Start the 5-second test and collect its progress<br>*Interface: MicTestService.run* | — | 1. Run the 5-second microphone test and stream level, peak and result<br>2. Request the Default dispatcher for the test<br>*Incoming Interface: MicTestService.run*<br>*Outgoing Interface: AppDispatchers.default* | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — |
| ↳ | — | — | — | — | Open the microphone for 5,000 ms<br>*Interface: MicLevelProbe.levels* | 1. Open the microphone for the duration and stream the level in dBFS; audio is dropped at once<br>2. Request the IO dispatcher for the blocking reads<br>*Incoming Interface: MicLevelProbe.levels*<br>*Outgoing Interface: AppDispatchers.io* | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | — | Start capturing the microphone<br>*Interface: AudioRecord.startRecording* | — | — | Start capturing the microphone<br>*Interface: AudioRecord.startRecording* |
| ↳ | — | — | — | — | — | 1. Read each buffer and compute its level in dBFS (internal)<br>2. Read one buffer of samples<br>*Interface: AudioRecord.read* | — | — | Read one buffer of samples into RAM<br>*Interface: AudioRecord.read* |
| ↳ | — | — | Run the 5-second microphone test and stream level, peak and result<br>*Interface: MicTestService.run* | — | 1. Open the microphone for the duration and stream the level in dBFS; audio is dropped at once<br>2. Publish the level and the peak so far<br>*Incoming Interface: MicLevelProbe.levels*<br>*Outgoing Interface: MicTestService.run* | Publish the level of the buffer<br>*Interface: MicLevelProbe.levels* | — | — | — |
| ↳ | — | — | — | — | — | Release the microphone at the end of the test<br>*Interface: AudioRecord.release* | — | — | Release the microphone<br>*Interface: AudioRecord.release* |
| ↳ | — | — | — | — | Compare the peak -18 dBFS with the threshold -40 dBFS: pass (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | Run the 5-second microphone test and stream level, peak and result<br>*Interface: MicTestService.run* | — | Publish the last progress with the result<br>*Interface: MicTestService.run* | — | — | — | — |
| 2. Show the result | — | — | Re-evaluate the items with the test result<br>*Interface: ChecklistEvaluator.evaluate* | Return the item "Test micro 5 giây" as passed<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | — | — |
| ↳ | — | — | Build PreLiveUiState: item passed and measured level shown (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | — | Render the item as passed with the measured level<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Test item passed, peak level -18 dBFS shown | — | Test result kept in state only, session PRECHECK | — | Samples dropped | Microphone released | Decision read, nothing changed | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_002

#### Sequence: LD_LivePrecheck_UC_001_SQ_002 — Pass the 5-second microphone test   (Scenario: LD_LivePrecheck_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=PreLiveScreen · P3=AppNavHost · P4=PreLiveViewModel · P5=ChecklistEvaluator · P6=MicTestService · P7=MicLevelProbe · P8=ConsentStore · P9=AppDispatchers · P10=AudioRecord
Input States: PreLiveScreen = Item "Test micro 5 giây" not yet tested; PreLiveViewModel = Checklist shown, mic permission granted, session PRECHECK; MicTestService = Idle; MicLevelProbe = Microphone not open; ConsentStore = Consent decision stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Test micro 5 giây" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartMicTest; thread=Main |
| 1.1.1 | PreLiveViewModel | ConsentStore | ConsentStore.decided() | — → StateFlow<Boolean> | sync |  | current value of the state flow: a decision is stored; read before the first use of the microphone (A-SP-39) |
| 1.1.2 | PreLiveViewModel | PreLiveViewModel | Check the consent decision (internal) | — | self | alt [no consent decision is stored] | when no decision exists, the rows that follow do not run and the session stays PRECHECK |
| 1.1.2.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("login?step=consent", sessionId); thread=Main |
| 1.1.2.1.1 | PreLiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route login with step=consent |
| 1.1.2.2 | — | — | — | — | — | end |  |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Set the test running and keep the other items (internal) | — | self |  |  |
| 1.1.4 | PreLiveViewModel | MicTestService | MicTestService.run() | — → Flow<MicTestProgress> | sync |  | collector registered (architectural subscription); cold flow, one run per collection |
| 1.1.4.1 | MicTestService | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the peak is computed off the main thread |
| 1.1.4.2 | MicTestService | MicLevelProbe | MicLevelProbe.levels(durationMs) | Long → Flow<LevelSample> | sync |  | durationMs = 5000; tolerance 0.5 s; thread=Dispatchers.IO |
| 1.1.4.2.1 | MicLevelProbe | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | AudioRecord.read blocks |
| 1.1.4.2.2 | MicLevelProbe | AudioRecord | AudioRecord.startRecording() | — → Unit | sync |  | audio stays in RAM only (BR-004) |
| 1.1.4.2.3 | MicLevelProbe | MicLevelProbe | Read each buffer and compute its level in dBFS (internal) | — | self | loop [every buffer until 5 s elapsed] |  |
| 1.1.4.2.3.1 | MicLevelProbe | AudioRecord | AudioRecord.read(audioData, offsetInShorts, sizeInShorts) | ShortArray, Int, Int → Int | sync |  | buffer is dropped after the level is computed |
| 1.1.4.2.3.2 | MicLevelProbe | MicTestService | MicLevelProbe.levels(durationMs) | Long → LevelSample | async |  | thread=Dispatchers.IO; about 50 samples of 100 ms; peak -18 dBFS |
| 1.1.4.2.3.2.1 | MicTestService | PreLiveViewModel | MicTestService.run() | — → MicTestProgress | async |  | MicTestProgress; peak so far kept in memory |
| 1.1.4.2.3.3 | — | — | — | — | — | end |  |
| 1.1.4.2.4 | MicLevelProbe | AudioRecord | AudioRecord.release() | — → Unit | sync |  | 0 bytes of audio stored; 0 bytes sent; Output: MicLevelProbe = Microphone released |
| 1.1.4.3 | MicTestService | MicTestService | Compare the peak -18 dBFS with the threshold -40 dBFS: pass (internal) | — | self |  | all samples dropped |
| 1.1.4.4 | MicTestService | PreLiveViewModel | MicTestService.run() | — → MicTestProgress | async |  | MicTestProgress with MicTestResult(passed=true, peakDbfs=-18); Output: MicTestService = Samples dropped |
| 1.1.4.4.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = passed, peak -18 dBFS |
| 1.1.4.4.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: item passed and measured level shown (internal) | — | self |  |  |
| 1.1.4.4.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; 0 bytes of audio stored; Output: PreLiveScreen = Test item passed, peak level -18 dBFS shown; Output: PreLiveViewModel = Test result kept in state only, session PRECHECK |

##### 3.1.2.2.2 Pass the Battery Item While Charging Below 30%

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_003<br>
**Description:** The user taps "Bắt đầu" on S08 with 20 percent and a charger connected; the battery item passes. Trigger: Touch

| Step | PreLiveScreen | TimelineScreen | AppNavHost | PreLiveViewModel | LiveEngine | ChecklistEvaluator | PreCheckService | DeviceStatusMonitor | SessionRepository | DictionaryStore | RuntimePermissionApi | BatteryPowerApi | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Screen S08 shown | — | Created in the session flow graph | READY | — | — | Mic permission granted, battery 20 percent, charging yes | Phase READY | Active dictionary version 12 | — | — | — |
| 1. Tap "Bắt đầu" on S08 | — | Capture the tap on "Bắt đầu" and send the StartRequested event<br>*Interface: PreLiveViewModel.onEvent* | — | 1. Receive one user action of S09 or the start action of S08<br>2. Keep the session id and set busy (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine to open the pre-check (first call, overridden = false)<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record; when the phase is already PRECHECK (repeated tap) return the kept decision and write no phase<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate<br>*Interface: PreCheckService.gate* | — | Return ALLOWED: the override of FR-PRE-004 is logged before this call<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 2. BLOCKED gate: confirm in the dialog and ask again | — | 1. Receive the state with the gate dialog<br>2. Show the confirmation dialog of PreCheck and wait for the choice (internal)<br>*Interface: PreLiveViewModel.uiState* | — | Set gateDialog in the UiState when the decision is BLOCKED<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogResult with the result CONFIRMED or CANCELLED when the dialog closes<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result: CONFIRMED opens the pre-check again with the override, CANCELLED clears the dialog and busy<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine again with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate again<br>*Interface: PreCheckService.gate* | — | Return OVERRIDDEN: the override line of FR-PRE-004 was written before the confirmation<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Read the device state | — | — | — | — | — | — | — | Read the state of the microphone permission<br>*Interface: ContextCompat.checkSelfPermission* | — | — | Return the permission state: granted<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | — | — | — | — | — | — | Read the battery level<br>*Interface: BatteryManager.getIntProperty* | — | — | — | Return the battery level 20 percent<br>*Interface: BatteryManager.getIntProperty* | — |
| ↳ | — | — | — | — | — | — | — | Read the charging state<br>*Interface: BatteryManager.isCharging* | — | — | — | Return charging: yes<br>*Interface: BatteryManager.isCharging* | — |
| ↳ | — | — | — | — | — | — | — | Read the battery-optimization exemption<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — | — | — | Return exempt: no<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — |
| ↳ | — | — | — | — | — | — | — | 1. Receive the battery-changed broadcast<br>2. Read whether the app is in the foreground<br>*Incoming Interface: BroadcastReceiver.onReceive*<br>*Outgoing Interface: Lifecycle.getCurrentState* | — | — | — | Deliver the sticky battery-changed broadcast at the registration<br>*Interface: BroadcastReceiver.onReceive* | Return the lifecycle state RESUMED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | Stream a new snapshot when permission, battery, charging or foreground changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | Publish the snapshot of the device<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — |
| 4. Evaluate and show the checklist | — | — | — | 1. Read the dictionary version shown on the checklist and stored for the run<br>2. Evaluate the five items from the snapshot, the test result and the version<br>*Incoming Interface: DictionaryStore.activeVersion*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | — | Return the five item states and the failed items that can be overridden<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | Publish the stored dictionary version<br>*Interface: DictionaryStore.activeVersion* | — | — | — |
| ↳ | — | — | — | Build PreLiveUiState: battery item passed because the device is charging (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | — | — | Render the checklist: battery item passed because the device is charging<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| → Output State | battery item passed because the device is charging | — | — | Checklist built | PRECHECK | — | — | — | Phase PRECHECK | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_003

#### Sequence: LD_LivePrecheck_UC_001_SQ_003 — Pass the battery item while charging at 20 percent   (Scenario: LD_LivePrecheck_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=PreLiveScreen · P3=TimelineScreen · P4=AppNavHost · P5=PreLiveViewModel · P6=LiveEngine · P7=ChecklistEvaluator · P8=PreCheckService · P9=DeviceStatusMonitor · P10=SessionRepository · P11=DictionaryStore · P12=RuntimePermissionApi · P13=BatteryPowerApi · P14=ProcessLifecycle
Input States: TimelineScreen = Screen S08 shown; PreLiveViewModel = Created in the session flow graph; LiveEngine = READY; SessionRepository = Phase READY; DeviceStatusMonitor = Mic permission granted, battery 20 percent, charging yes; DictionaryStore = Active dictionary version 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Keep the session id and set busy (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | main-safe; first call with overridden = false (A-SP-28) |
| 1.1.2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase must be READY |
| 1.1.2.2 | LiveEngine | LiveEngine | Check the phase of the record (internal) | — | self | alt [the phase is already PRECHECK] | repeated tap on "Bắt đầu" while the session is already PRECHECK: the rows that follow run only when the phase is READY |
| 1.1.2.2.1 | LiveEngine | LiveEngine | Return the decision kept from the first call, ALLOWED or OVERRIDDEN, and write no phase (internal) | — | self |  | no gate call and no second write of READY to PRECHECK (A-SP-28) |
| 1.1.2.2.2 | — | — | — | — | — | end |  |
| 1.1.2.3 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | gate placed at "Bắt đầu" of S08 (A-SP-12); returns ALLOWED, BLOCKED or OVERRIDDEN |
| 1.1.2.4 | LiveEngine | LiveEngine | Check the gate decision (internal) | — | self | alt [ALLOWED or OVERRIDDEN] |  |
| 1.1.2.4.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; written before it is published; the only write of READY to PRECHECK (A-SP-28); Output: SessionRepository = Phase PRECHECK |
| 1.1.2.4.2 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  | Output: LiveEngine = PRECHECK |
| 1.1.2.4.3 | — | — | — | — | — | else [BLOCKED] | phase stays READY; this call writes no phase |
| 1.1.2.4.4 | LiveEngine | LiveEngine | Keep READY and return the decision BLOCKED (internal) | — | self |  |  |
| 1.1.2.4.5 | — | — | — | — | — | end |  |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Check the returned decision (internal) | — | self | alt [the decision is ALLOWED or OVERRIDDEN] |  |
| 1.1.3.1 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); Channel(BUFFERED); thread=Main |
| 1.1.3.1.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.2 | — | — | — | — | — | else [the decision is BLOCKED] | S09 does not open; the confirmation dialog of PreCheck decides (PreCheck SAD, UC_004) |
| 1.1.3.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | PreLiveUiState.gateDialog = GateDialogUi(sessionId): the dialog is shown from the state, not from a one-shot effect (A-SP-63); thread=Main |
| 1.1.3.3.1 | TimelineScreen | TimelineScreen | Show the confirmation dialog of PreCheck and wait for the choice (internal) | — | self |  | F04 draws the dialog with PreCheckPanel.renderGateDialog(sessionId, callback); "Tiếp tục" gives CONFIRMED, "Quay lại" gives CANCELLED and nothing is called again (PreCheck SAD, UC_004 SQ_001 and SQ_002) |
| 1.1.3.3.2 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, result) when the dialog closes, result CONFIRMED or CANCELLED (A-SP-63); thread=Main |
| 1.1.3.3.2.1 | PreLiveViewModel | PreLiveViewModel | Check the result of the dialog (internal) | — | self | alt [result CONFIRMED] | the dialog state is cleared in both branches |
| 1.1.3.3.2.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | second call with overridden = true (A-SP-28); main-safe |
| 1.1.3.3.2.1.1.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase is still READY |
| 1.1.3.3.2.1.1.2 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | returns OVERRIDDEN: PreCheck wrote the override line before the confirmation |
| 1.1.3.3.2.1.1.3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; the only write of READY to PRECHECK (A-SP-28) |
| 1.1.3.3.2.1.1.4 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  |  |
| 1.1.3.3.2.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); thread=Main |
| 1.1.3.3.2.1.2.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.3.2.1.3 | — | — | — | — | — | else [result CANCELLED] | nothing is called again |
| 1.1.3.3.2.1.4 | PreLiveViewModel | PreLiveViewModel | Clear gateDialog and busy; the session stays READY (internal) | — | self |  | A-SP-63: the start control is enabled again; Output: PreLiveViewModel = Dialog closed, busy cleared, session READY |
| 1.1.3.3.2.1.5 | — | — | — | — | — | end |  |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 2 | — | — | — | — | — | ref [LD_LiveSessionLifecycle_INIT_SQ_001] | Steps 1 to 5 only; S09 opens and the collectors of PreLiveViewModel register |
| 3 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted; S09 collector registered; the first snapshot is read on collection; thread=Dispatchers.IO |
| 4 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.getIntProperty(id) | Int → Int | sync |  | BATTERY_PROPERTY_CAPACITY = 20 |
| 5 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.isCharging() | — → Boolean | sync |  | charging = yes |
| 6 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = no |
| 6.1 | BatteryPowerApi | DeviceStatusMonitor | BroadcastReceiver.onReceive(context, intent) | Context, Intent → Unit | async |  | level 20 and charging yes; later changes arrive the same way |
| 6.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 6.1.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | thread=Dispatchers.IO to Main; micGranted, batteryPercent, charging, exempt, foreground, manufacturer |
| 7 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion() | — → Int | async |  | value emitted on collection: 12 |
| 7.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = null (not yet tested) |
| 7.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: battery item passed because the device is charging (internal) | — | self |  |  |
| 7.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; the StateFlow re-emits to the collector registered in INIT; Output: PreLiveViewModel = Checklist built; Output: PreLiveScreen = battery item passed because the device is charging |

##### 3.1.2.2.3 Show Battery-Optimization Guidance for the Device Manufacturer

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_004<br>
**Description:** The user taps the battery-optimization row; S09 shows the guidance for the manufacturer and the settings button; after the user returns, the row passes. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | ChecklistEvaluator | DeviceStatusMonitor | BatteryPowerApi | ProcessLifecycle | SystemSettingsApi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Battery-optimization row not passed | Checklist shown, session PRECHECK | — | App not exempt, manufacturer Xiaomi | — | — | — |
| 1. Tap the battery-optimization row | Capture the tap and send the OpenBatteryGuidance event<br>*Interface: PreLiveViewModel.onEvent* | 1. Receive one user action of S09 or the start action of S08<br>2. Read the exemption and the manufacturer<br>*Incoming Interface: PreLiveViewModel.onEvent*<br>*Outgoing Interface: DeviceStatusMonitor.snapshot* | — | 1. Return the snapshot with manufacturer Xiaomi and exempt = no<br>2. Read the battery-optimization exemption<br>*Incoming Interface: DeviceStatusMonitor.snapshot*<br>*Outgoing Interface: PowerManager.isIgnoringBatteryOptimizations* | Return exempt: no<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — | — |
| ↳ | — | Ask the guidance of the manufacturer<br>*Interface: ChecklistEvaluator.guidanceFor* | Return the guidance for Xiaomi with the battery settings as target<br>*Interface: ChecklistEvaluator.guidanceFor* | — | — | — | — |
| ↳ | — | Build PreLiveUiState: guidance of the manufacturer and the settings button (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | Render the guidance and offer to open the battery settings of the system<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — |
| 2. Open the system settings | Capture the tap and send the OpenBatterySettings event<br>*Interface: PreLiveViewModel.onEvent* | Receive one user action of S09 or the start action of S08<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | 1. Stream one-shot effects: navigation, permission request, system settings, snackbar<br>2. Open the battery-optimization settings screen<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: Context.startActivity* | Ask the screen to open the battery-optimization settings<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | Open the app details or battery-optimization settings screen<br>*Interface: Context.startActivity* |
| 3. Return to S09 and re-check | — | — | — | 1. Receive the return of the app to the foreground<br>2. Read the battery-optimization exemption again<br>*Incoming Interface: DefaultLifecycleObserver.onStart*<br>*Outgoing Interface: PowerManager.isIgnoringBatteryOptimizations* | Return exempt: yes<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | Report that the app is visible again after the user returns<br>*Interface: DefaultLifecycleObserver.onStart* | — |
| ↳ | — | 1. Stream a new snapshot when permission, battery, charging or foreground changes<br>2. Evaluate the items with the new snapshot<br>*Incoming Interface: DeviceStatusMonitor.changes*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | Return the battery-optimization state as passed<br>*Interface: ChecklistEvaluator.evaluate* | Publish the new snapshot<br>*Interface: DeviceStatusMonitor.changes* | — | — | — |
| ↳ | — | Build PreLiveUiState: battery-optimization row passed, guidance closed (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | Render the battery-optimization row as passed<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — |
| → Output State | Guidance shown, then the row passed | Row passed after the check, session PRECHECK | — | Exempt = yes after the user returns | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_004

#### Sequence: LD_LivePrecheck_UC_001_SQ_004 — Show the battery-optimization guidance for the device manufacturer   (Scenario: LD_LivePrecheck_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=ChecklistEvaluator · P5=DeviceStatusMonitor · P6=BatteryPowerApi · P7=ProcessLifecycle · P8=SystemSettingsApi
Input States: PreLiveScreen = Battery-optimization row not passed; PreLiveViewModel = Checklist shown, session PRECHECK; DeviceStatusMonitor = App not exempt, manufacturer Xiaomi
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap the battery-optimization row on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent OpenBatteryGuidance; thread=Main |
| 1.1.1 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; reads are quick |
| 1.1.1.1 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = no |
| 1.1.2 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.guidanceFor(manufacturer) | String → OemGuidance | sync |  | pure; one of Xiaomi, Samsung, Oppo, Vivo |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: guidance of the manufacturer and the settings button (internal) | — | self |  | the automatic-start setting of the maker cannot be read, so it is only guidance (A-F10) |
| 1.1.4 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main |
| 2 | User | PreLiveScreen | tap the button that opens the battery settings | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent OpenBatterySettings; thread=Main |
| 2.1.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect OpenSystemSettings(BATTERY_OPTIMIZATION); thread=Main |
| 2.1.1.1 | PreLiveScreen | SystemSettingsApi | Context.startActivity(intent) | Intent → Unit | sync |  | Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS; the app goes to the background; no service starts |
| 3 | ProcessLifecycle | DeviceStatusMonitor | DefaultLifecycleObserver.onStart(owner) | LifecycleOwner → Unit | async |  | root of the re-check; checked each time S09 is shown again; thread=Main |
| 3.1 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = yes; thread=Dispatchers.IO |
| 3.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | optimizationExempt = true; Output: DeviceStatusMonitor = Exempt = yes after the user returns |
| 3.2.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure |
| 3.2.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: battery-optimization row passed, guidance closed (internal) | — | self |  |  |
| 3.2.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; Output: PreLiveScreen = Guidance shown, then the row passed; Output: PreLiveViewModel = Row passed after the check, session PRECHECK |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Pass the Battery Item at Exactly 30%

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_005<br>
**Description:** The user taps "Bắt đầu" on S08 at 30 percent without a charger; the battery item passes at the boundary value. Trigger: Touch

| Step | PreLiveScreen | TimelineScreen | AppNavHost | PreLiveViewModel | LiveEngine | ChecklistEvaluator | PreCheckService | DeviceStatusMonitor | SessionRepository | DictionaryStore | RuntimePermissionApi | BatteryPowerApi | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Screen S08 shown | — | Created in the session flow graph | READY | — | — | Mic permission granted, battery 30 percent, charging no | Phase READY | Active dictionary version 12 | — | — | — |
| 1. Tap "Bắt đầu" on S08 | — | Capture the tap on "Bắt đầu" and send the StartRequested event<br>*Interface: PreLiveViewModel.onEvent* | — | 1. Receive one user action of S09 or the start action of S08<br>2. Keep the session id and set busy (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine to open the pre-check (first call, overridden = false)<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record; when the phase is already PRECHECK (repeated tap) return the kept decision and write no phase<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate<br>*Interface: PreCheckService.gate* | — | Return ALLOWED: the override of FR-PRE-004 is logged before this call<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 2. BLOCKED gate: confirm in the dialog and ask again | — | 1. Receive the state with the gate dialog<br>2. Show the confirmation dialog of PreCheck and wait for the choice (internal)<br>*Interface: PreLiveViewModel.uiState* | — | Set gateDialog in the UiState when the decision is BLOCKED<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogResult with the result CONFIRMED or CANCELLED when the dialog closes<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result: CONFIRMED opens the pre-check again with the override, CANCELLED clears the dialog and busy<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine again with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate again<br>*Interface: PreCheckService.gate* | — | Return OVERRIDDEN: the override line of FR-PRE-004 was written before the confirmation<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Read the device state | — | — | — | — | — | — | — | Read the state of the microphone permission<br>*Interface: ContextCompat.checkSelfPermission* | — | — | Return the permission state: granted<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | — | — | — | — | — | — | Read the battery level<br>*Interface: BatteryManager.getIntProperty* | — | — | — | Return the battery level 30 percent<br>*Interface: BatteryManager.getIntProperty* | — |
| ↳ | — | — | — | — | — | — | — | Read the charging state<br>*Interface: BatteryManager.isCharging* | — | — | — | Return charging: no<br>*Interface: BatteryManager.isCharging* | — |
| ↳ | — | — | — | — | — | — | — | Read the battery-optimization exemption<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — | — | — | Return exempt: no<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — |
| ↳ | — | — | — | — | — | — | — | 1. Receive the battery-changed broadcast<br>2. Read whether the app is in the foreground<br>*Incoming Interface: BroadcastReceiver.onReceive*<br>*Outgoing Interface: Lifecycle.getCurrentState* | — | — | — | Deliver the sticky battery-changed broadcast at the registration<br>*Interface: BroadcastReceiver.onReceive* | Return the lifecycle state RESUMED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | Stream a new snapshot when permission, battery, charging or foreground changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | Publish the snapshot of the device<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — |
| 4. Evaluate and show the checklist | — | — | — | 1. Read the dictionary version shown on the checklist and stored for the run<br>2. Evaluate the five items from the snapshot, the test result and the version<br>*Incoming Interface: DictionaryStore.activeVersion*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | — | Return the five item states and the failed items that can be overridden<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | Publish the stored dictionary version<br>*Interface: DictionaryStore.activeVersion* | — | — | — |
| ↳ | — | — | — | Build PreLiveUiState: battery item passed at the boundary 30 percent (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | — | — | Render the checklist: battery item passed at the boundary 30 percent<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| → Output State | battery item passed at the boundary 30 percent | — | — | Checklist built | PRECHECK | — | — | — | Phase PRECHECK | — | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_005

#### Sequence: LD_LivePrecheck_UC_001_SQ_005 — Pass the battery item at exactly 30 percent   (Scenario: LD_LivePrecheck_UC_001_SC_EDGE_001)
Participants: P1=User · P2=PreLiveScreen · P3=TimelineScreen · P4=AppNavHost · P5=PreLiveViewModel · P6=LiveEngine · P7=ChecklistEvaluator · P8=PreCheckService · P9=DeviceStatusMonitor · P10=SessionRepository · P11=DictionaryStore · P12=RuntimePermissionApi · P13=BatteryPowerApi · P14=ProcessLifecycle
Input States: TimelineScreen = Screen S08 shown; PreLiveViewModel = Created in the session flow graph; LiveEngine = READY; SessionRepository = Phase READY; DeviceStatusMonitor = Mic permission granted, battery 30 percent, charging no; DictionaryStore = Active dictionary version 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Keep the session id and set busy (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | main-safe; first call with overridden = false (A-SP-28) |
| 1.1.2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase must be READY |
| 1.1.2.2 | LiveEngine | LiveEngine | Check the phase of the record (internal) | — | self | alt [the phase is already PRECHECK] | repeated tap on "Bắt đầu" while the session is already PRECHECK: the rows that follow run only when the phase is READY |
| 1.1.2.2.1 | LiveEngine | LiveEngine | Return the decision kept from the first call, ALLOWED or OVERRIDDEN, and write no phase (internal) | — | self |  | no gate call and no second write of READY to PRECHECK (A-SP-28) |
| 1.1.2.2.2 | — | — | — | — | — | end |  |
| 1.1.2.3 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | gate placed at "Bắt đầu" of S08 (A-SP-12); returns ALLOWED, BLOCKED or OVERRIDDEN |
| 1.1.2.4 | LiveEngine | LiveEngine | Check the gate decision (internal) | — | self | alt [ALLOWED or OVERRIDDEN] |  |
| 1.1.2.4.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; written before it is published; the only write of READY to PRECHECK (A-SP-28); Output: SessionRepository = Phase PRECHECK |
| 1.1.2.4.2 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  | Output: LiveEngine = PRECHECK |
| 1.1.2.4.3 | — | — | — | — | — | else [BLOCKED] | phase stays READY; this call writes no phase |
| 1.1.2.4.4 | LiveEngine | LiveEngine | Keep READY and return the decision BLOCKED (internal) | — | self |  |  |
| 1.1.2.4.5 | — | — | — | — | — | end |  |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Check the returned decision (internal) | — | self | alt [the decision is ALLOWED or OVERRIDDEN] |  |
| 1.1.3.1 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); Channel(BUFFERED); thread=Main |
| 1.1.3.1.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.2 | — | — | — | — | — | else [the decision is BLOCKED] | S09 does not open; the confirmation dialog of PreCheck decides (PreCheck SAD, UC_004) |
| 1.1.3.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | PreLiveUiState.gateDialog = GateDialogUi(sessionId): the dialog is shown from the state, not from a one-shot effect (A-SP-63); thread=Main |
| 1.1.3.3.1 | TimelineScreen | TimelineScreen | Show the confirmation dialog of PreCheck and wait for the choice (internal) | — | self |  | F04 draws the dialog with PreCheckPanel.renderGateDialog(sessionId, callback); "Tiếp tục" gives CONFIRMED, "Quay lại" gives CANCELLED and nothing is called again (PreCheck SAD, UC_004 SQ_001 and SQ_002) |
| 1.1.3.3.2 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, result) when the dialog closes, result CONFIRMED or CANCELLED (A-SP-63); thread=Main |
| 1.1.3.3.2.1 | PreLiveViewModel | PreLiveViewModel | Check the result of the dialog (internal) | — | self | alt [result CONFIRMED] | the dialog state is cleared in both branches |
| 1.1.3.3.2.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | second call with overridden = true (A-SP-28); main-safe |
| 1.1.3.3.2.1.1.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase is still READY |
| 1.1.3.3.2.1.1.2 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | returns OVERRIDDEN: PreCheck wrote the override line before the confirmation |
| 1.1.3.3.2.1.1.3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; the only write of READY to PRECHECK (A-SP-28) |
| 1.1.3.3.2.1.1.4 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  |  |
| 1.1.3.3.2.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); thread=Main |
| 1.1.3.3.2.1.2.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.3.2.1.3 | — | — | — | — | — | else [result CANCELLED] | nothing is called again |
| 1.1.3.3.2.1.4 | PreLiveViewModel | PreLiveViewModel | Clear gateDialog and busy; the session stays READY (internal) | — | self |  | A-SP-63: the start control is enabled again; Output: PreLiveViewModel = Dialog closed, busy cleared, session READY |
| 1.1.3.3.2.1.5 | — | — | — | — | — | end |  |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 2 | — | — | — | — | — | ref [LD_LiveSessionLifecycle_INIT_SQ_001] | Steps 1 to 5 only; S09 opens and the collectors of PreLiveViewModel register |
| 3 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted; S09 collector registered; the first snapshot is read on collection; thread=Dispatchers.IO |
| 4 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.getIntProperty(id) | Int → Int | sync |  | BATTERY_PROPERTY_CAPACITY = 30 |
| 5 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.isCharging() | — → Boolean | sync |  | charging = no |
| 6 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = no |
| 6.1 | BatteryPowerApi | DeviceStatusMonitor | BroadcastReceiver.onReceive(context, intent) | Context, Intent → Unit | async |  | level 30 and charging no; later changes arrive the same way |
| 6.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 6.1.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | thread=Dispatchers.IO to Main; micGranted, batteryPercent, charging, exempt, foreground, manufacturer |
| 7 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion() | — → Int | async |  | value emitted on collection: 12 |
| 7.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = null (not yet tested) |
| 7.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: battery item passed at the boundary 30 percent (internal) | — | self |  |  |
| 7.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; the StateFlow re-emits to the collector registered in INIT; Output: PreLiveViewModel = Checklist built; Output: PreLiveScreen = battery item passed at the boundary 30 percent |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Disable Start When the Microphone Permission Is Denied

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_006<br>
**Description:** The user denies the permission request on S09; the item fails, "Bắt đầu Live" is disabled and the guidance to the app settings is shown; after the grant the control is enabled again. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | ChecklistEvaluator | DeviceStatusMonitor | RuntimePermissionApi | ProcessLifecycle | SystemSettingsApi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Start control enabled, permission not granted | Checklist shown, session PRECHECK | — | Mic permission not granted | — | — | — |
| 1. tap the item "Quyền micro" on S09 | tap the item "Quyền micro" on S09<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — |
| ↳ | Call ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* | — | — | — | Receive ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* | — | — |
| 2. Call PreLiveViewModel.onEvent | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — |
| ↳ | — | — | — | Call ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* | Receive ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | Call ChecklistEvaluator.evaluate<br>*Interface: ChecklistEvaluator.evaluate* | Receive ChecklistEvaluator.evaluate<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | — |
| ↳ | — | Build PreLiveUiState: item failed, start control disabled, settings guidance (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | Publish PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — |
| 3. tap the guidance to open the app settings | tap the guidance to open the app settings<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — |
| ↳ | Call Context.startActivity<br>*Interface: Context.startActivity* | — | — | — | — | — | Receive Context.startActivity<br>*Interface: Context.startActivity* |
| 4. Call DefaultLifecycleObserver.onStart | — | — | — | Receive DefaultLifecycleObserver.onStart<br>*Interface: DefaultLifecycleObserver.onStart* | — | Call DefaultLifecycleObserver.onStart<br>*Interface: DefaultLifecycleObserver.onStart* | — |
| ↳ | — | — | — | Call ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* | Receive ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | Receive DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | Publish DeviceStatusMonitor.changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — |
| ↳ | — | Call ChecklistEvaluator.evaluate<br>*Interface: ChecklistEvaluator.evaluate* | Receive ChecklistEvaluator.evaluate<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | — |
| ↳ | — | Build PreLiveUiState: item passed, start control enabled (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | Publish PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — |
| 5. Publish PreLiveViewModel.effects | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — |
| ↳ | Call ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* | — | — | — | Receive ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* | — | — |
| 6. Call PreLiveViewModel.onEvent | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Keep the start control enabled and write no item for the notification (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Start control disabled, then enabled after the grant | Start allowed without the notification permission | — | Permission granted after the user returns | — | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_006

#### Sequence: LD_LivePrecheck_UC_001_SQ_006 — Disable the start control when the microphone permission is denied   (Scenario: LD_LivePrecheck_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=ChecklistEvaluator · P5=DeviceStatusMonitor · P6=RuntimePermissionApi · P7=ProcessLifecycle · P8=SystemSettingsApi
Input States: PreLiveScreen = Start control enabled, permission not granted; PreLiveViewModel = Checklist shown, session PRECHECK; DeviceStatusMonitor = Mic permission not granted
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap the item "Quyền micro" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent RequestMicPermission; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect RequestPermission(RECORD_AUDIO); thread=Main |
| 1.1.1.1 | PreLiveScreen | RuntimePermissionApi | ActivityResultLauncher.launch(input) | String → Unit | sync |  | the user denies; the explanation of the reason is shown first (android-api-constraint section 4) |
| 2 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent PermissionResult(permission = RECORD_AUDIO, granted = false); thread=Main (A-F10-207) |
| 2.1 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe |
| 2.1.1 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = denied |
| 2.2 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; "Quyền micro" is never overridable |
| 2.3 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: item failed, start control disabled, settings guidance (internal) | — | self |  | no service and no recognizer is started |
| 2.4 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main |
| 3 | User | PreLiveScreen | tap the guidance to open the app settings | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent OpenAppSettings; thread=Main |
| 3.1.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect OpenSystemSettings(APP_DETAILS); thread=Main |
| 3.1.1.1 | PreLiveScreen | SystemSettingsApi | Context.startActivity(intent) | Intent → Unit | sync |  | Settings.ACTION_APPLICATION_DETAILS_SETTINGS; the user grants the microphone permission |
| 4 | ProcessLifecycle | DeviceStatusMonitor | DefaultLifecycleObserver.onStart(owner) | LifecycleOwner → Unit | async |  | 1 s budget starts; thread=Main |
| 4.1 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted |
| 4.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | micGranted = true; Output: DeviceStatusMonitor = Permission granted after the user returns |
| 4.2.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure |
| 4.2.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: item passed, start control enabled (internal) | — | self |  |  |
| 4.2.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; within 1 s of the return; Output: PreLiveScreen = Start control disabled, then enabled after the grant; Output: PreLiveViewModel = Guidance shown, then closed, session PRECHECK |
| 5 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | API 33+ only, after the microphone permission is granted: UiEffect RequestPermission(POST_NOTIFICATIONS); a refusal never blocks the start (A-F10-207); thread=Main |
| 5.1 | PreLiveScreen | RuntimePermissionApi | ActivityResultLauncher.launch(input) | String → Unit | sync |  | POST_NOTIFICATIONS; the user refuses |
| 6 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent PermissionResult(permission = POST_NOTIFICATIONS, granted = false); thread=Main |
| 6.1 | PreLiveViewModel | PreLiveViewModel | Keep the start control enabled and write no item for the notification (internal) | — | self |  | the service still runs, only its notification may be hidden by the system; Output: PreLiveViewModel = Start allowed without the notification permission |

##### 3.1.2.4.2 Fail the Microphone Test on Low Signal

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_007<br>
**Description:** The user starts the test but the microphone is muted or far; the peak stays at -70 dBFS, the item fails and the test can be run again. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | ChecklistEvaluator | MicTestService | MicLevelProbe | AppDispatchers | AudioRecord |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Item "Test micro 5 giây" not yet tested | Checklist shown, mic permission granted, session PRECHECK | — | Idle | Microphone not open | — | — |
| 1. Start the test | Capture the tap on the test control and send the StartMicTest event<br>*Interface: PreLiveViewModel.onEvent* | 1. Receive one user action of S09 or the start action of S08<br>2. Set the test running and keep the other items (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Start the 5-second test and collect its progress<br>*Interface: MicTestService.run* | — | 1. Run the 5-second microphone test and stream level, peak and result<br>2. Request the Default dispatcher for the test<br>*Incoming Interface: MicTestService.run*<br>*Outgoing Interface: AppDispatchers.default* | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — |
| ↳ | — | — | — | Open the microphone for 5,000 ms<br>*Interface: MicLevelProbe.levels* | 1. Open the microphone for the duration and stream the level in dBFS; audio is dropped at once<br>2. Request the IO dispatcher for the blocking reads<br>*Incoming Interface: MicLevelProbe.levels*<br>*Outgoing Interface: AppDispatchers.io* | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Start capturing the microphone<br>*Interface: AudioRecord.startRecording* | — | Start capturing the microphone<br>*Interface: AudioRecord.startRecording* |
| ↳ | — | — | — | — | 1. Read each buffer and compute its level in dBFS (internal)<br>2. Read one buffer of samples<br>*Interface: AudioRecord.read* | — | Read one buffer of samples into RAM<br>*Interface: AudioRecord.read* |
| ↳ | — | Run the 5-second microphone test and stream level, peak and result<br>*Interface: MicTestService.run* | — | 1. Open the microphone for the duration and stream the level in dBFS; audio is dropped at once<br>2. Publish the level and the peak so far<br>*Incoming Interface: MicLevelProbe.levels*<br>*Outgoing Interface: MicTestService.run* | Publish the level of the buffer<br>*Interface: MicLevelProbe.levels* | — | — |
| ↳ | — | — | — | — | Release the microphone at the end of the test<br>*Interface: AudioRecord.release* | — | Release the microphone<br>*Interface: AudioRecord.release* |
| ↳ | — | — | — | Compare the peak -70 dBFS with the threshold -40 dBFS: fail (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Run the 5-second microphone test and stream level, peak and result<br>*Interface: MicTestService.run* | — | Publish the last progress with the result<br>*Interface: MicTestService.run* | — | — | — |
| 2. Show the failure and allow a retest | — | Re-evaluate the items with the failed test<br>*Interface: ChecklistEvaluator.evaluate* | Return the item "Test micro 5 giây" as failed and overridable<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | — |
| ↳ | — | Build PreLiveUiState: item failed, low-signal message, test control enabled again (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | Render the failed item and the message that no sufficient microphone signal was detected<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — |
| → Output State | Test item not passed, message shown, test can be repeated | Failure kept in state only, session PRECHECK | — | Samples dropped | Microphone released | — | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_007

#### Sequence: LD_LivePrecheck_UC_001_SQ_007 — Fail the microphone test on low signal   (Scenario: LD_LivePrecheck_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=ChecklistEvaluator · P5=MicTestService · P6=MicLevelProbe · P7=AppDispatchers · P8=AudioRecord
Input States: PreLiveScreen = Item "Test micro 5 giây" not yet tested; PreLiveViewModel = Checklist shown, mic permission granted, session PRECHECK; MicTestService = Idle; MicLevelProbe = Microphone not open
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Test micro 5 giây" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartMicTest; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set the test running and keep the other items (internal) | — | self |  |  |
| 1.1.2 | PreLiveViewModel | MicTestService | MicTestService.run() | — → Flow<MicTestProgress> | sync |  | collector registered (architectural subscription); cold flow, one run per collection |
| 1.1.2.1 | MicTestService | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the peak is computed off the main thread |
| 1.1.2.2 | MicTestService | MicLevelProbe | MicLevelProbe.levels(durationMs) | Long → Flow<LevelSample> | sync |  | durationMs = 5000; tolerance 0.5 s; thread=Dispatchers.IO |
| 1.1.2.2.1 | MicLevelProbe | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | AudioRecord.read blocks |
| 1.1.2.2.2 | MicLevelProbe | AudioRecord | AudioRecord.startRecording() | — → Unit | sync |  | audio stays in RAM only (BR-004) |
| 1.1.2.2.3 | MicLevelProbe | MicLevelProbe | Read each buffer and compute its level in dBFS (internal) | — | self | loop [every buffer until 5 s elapsed] |  |
| 1.1.2.2.3.1 | MicLevelProbe | AudioRecord | AudioRecord.read(audioData, offsetInShorts, sizeInShorts) | ShortArray, Int, Int → Int | sync |  | buffer is dropped after the level is computed |
| 1.1.2.2.3.2 | MicLevelProbe | MicTestService | MicLevelProbe.levels(durationMs) | Long → LevelSample | async |  | thread=Dispatchers.IO; every sample below -40 dBFS; peak -70 dBFS |
| 1.1.2.2.3.2.1 | MicTestService | PreLiveViewModel | MicTestService.run() | — → MicTestProgress | async |  | MicTestProgress; peak so far kept in memory |
| 1.1.2.2.3.3 | — | — | — | — | — | end |  |
| 1.1.2.2.4 | MicLevelProbe | AudioRecord | AudioRecord.release() | — → Unit | sync |  | 0 bytes of audio stored; 0 bytes sent; Output: MicLevelProbe = Microphone released |
| 1.1.2.3 | MicTestService | MicTestService | Compare the peak -70 dBFS with the threshold -40 dBFS: fail (internal) | — | self |  | all samples dropped |
| 1.1.2.4 | MicTestService | PreLiveViewModel | MicTestService.run() | — → MicTestProgress | async |  | MicTestProgress with MicTestResult(passed=false, peakDbfs=-70); Output: MicTestService = Samples dropped |
| 1.1.2.4.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = failed, peak -70 dBFS; the item can be overridden |
| 1.1.2.4.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: item failed, low-signal message, test control enabled again (internal) | — | self |  | retest by one tap, no limit on the number of tests |
| 1.1.2.4.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; 0 bytes of audio stored; Output: PreLiveScreen = Test item not passed, message shown, test can be repeated; Output: PreLiveViewModel = Failure kept in state only, session PRECHECK |

##### 3.1.2.4.3 Fail the Battery Item Below 30% Without Charging

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_LivePrecheck_UC_001_SQ_008<br>
**Description:** The user taps "Bắt đầu" on S08 at 29 percent without a charger; the session becomes PRECHECK, the battery item fails and a charger is suggested. Trigger: Touch

| Step | PreLiveScreen | TimelineScreen | AppNavHost | PreLiveViewModel | LiveEngine | ChecklistEvaluator | PreCheckService | DeviceStatusMonitor | SessionRepository | DictionaryStore | RuntimePermissionApi | BatteryPowerApi | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Screen S08 shown | — | Created in the session flow graph | READY | — | — | Mic permission granted, battery 29 percent, charging no | Phase READY | Active dictionary version 12 | — | — | — |
| 1. Tap "Bắt đầu" on S08 | — | Capture the tap on "Bắt đầu" and send the StartRequested event<br>*Interface: PreLiveViewModel.onEvent* | — | 1. Receive one user action of S09 or the start action of S08<br>2. Keep the session id and set busy (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine to open the pre-check (first call, overridden = false)<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record; when the phase is already PRECHECK (repeated tap) return the kept decision and write no phase<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate<br>*Interface: PreCheckService.gate* | — | Return ALLOWED: the override of FR-PRE-004 is logged before this call<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 2. BLOCKED gate: confirm in the dialog and ask again | — | 1. Receive the state with the gate dialog<br>2. Show the confirmation dialog of PreCheck and wait for the choice (internal)<br>*Interface: PreLiveViewModel.uiState* | — | Set gateDialog in the UiState when the decision is BLOCKED<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Send the event GateDialogResult with the result CONFIRMED or CANCELLED when the dialog closes<br>*Interface: PreLiveViewModel.onEvent* | — | Receive the result: CONFIRMED opens the pre-check again with the override, CANCELLED clears the dialog and busy<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask LiveEngine again with overridden = true<br>*Interface: LiveEngine.beginPrecheck* | 1. Ask the pre-check gate and move READY to PRECHECK when it allows the start<br>2. Read the session record<br>*Incoming Interface: LiveEngine.beginPrecheck*<br>*Outgoing Interface: SessionRepository.get* | — | — | — | Return the session record with phase READY<br>*Interface: SessionRepository.get* | — | — | — | — |
| ↳ | — | — | — | — | Ask the FR-PRE-004 gate again<br>*Interface: PreCheckService.gate* | — | Return OVERRIDDEN: the override line of FR-PRE-004 was written before the confirmation<br>*Interface: PreCheckService.gate* | — | — | — | — | — | — |
| ↳ | — | — | — | — | 1. Check the gate decision (internal)<br>2. Write the phase PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change READY to PRECHECK<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | — | — | — | — | Publish the phase PRECHECK on the state flow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | 1. Deliver the Navigate effect to the screen that hosts the start control<br>2. Open S09 for the session<br>*Incoming Interface: PreLiveViewModel.effects*<br>*Outgoing Interface: AppNavHost.navigate* | Perform the Navigate effect of a screen of this function<br>*Interface: AppNavHost.navigate* | Receive the effect Navigate to prelive<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Read the device state | — | — | — | — | — | — | — | Read the state of the microphone permission<br>*Interface: ContextCompat.checkSelfPermission* | — | — | Return the permission state: granted<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | — | — | — | — | — | — | Read the battery level<br>*Interface: BatteryManager.getIntProperty* | — | — | — | Return the battery level 29 percent<br>*Interface: BatteryManager.getIntProperty* | — |
| ↳ | — | — | — | — | — | — | — | Read the charging state<br>*Interface: BatteryManager.isCharging* | — | — | — | Return charging: no<br>*Interface: BatteryManager.isCharging* | — |
| ↳ | — | — | — | — | — | — | — | Read the battery-optimization exemption<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — | — | — | Return exempt: no<br>*Interface: PowerManager.isIgnoringBatteryOptimizations* | — |
| ↳ | — | — | — | — | — | — | — | 1. Receive the battery-changed broadcast<br>2. Read whether the app is in the foreground<br>*Incoming Interface: BroadcastReceiver.onReceive*<br>*Outgoing Interface: Lifecycle.getCurrentState* | — | — | — | Deliver the sticky battery-changed broadcast at the registration<br>*Interface: BroadcastReceiver.onReceive* | Return the lifecycle state RESUMED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | Stream a new snapshot when permission, battery, charging or foreground changes<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | Publish the snapshot of the device<br>*Interface: DeviceStatusMonitor.changes* | — | — | — | — | — |
| 4. Evaluate and show the checklist | — | — | — | 1. Read the dictionary version shown on the checklist and stored for the run<br>2. Evaluate the five items from the snapshot, the test result and the version<br>*Incoming Interface: DictionaryStore.activeVersion*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | — | Return the five item states and the failed items that can be overridden<br>*Interface: ChecklistEvaluator.evaluate* | — | — | — | Publish the stored dictionary version<br>*Interface: DictionaryStore.activeVersion* | — | — | — |
| ↳ | — | — | — | Build PreLiveUiState: battery item not passed, charger suggestion shown, start control still enabled (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | — | — | Render the checklist: battery item not passed, charger suggestion shown, start control still enabled<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| → Output State | battery item not passed, charger suggestion shown, start control still enabled | — | — | Checklist built | PRECHECK | — | — | — | Phase PRECHECK | — | — | — | — |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_001_SQ_008

#### Sequence: LD_LivePrecheck_UC_001_SQ_008 — Fail the battery item at 29 percent without a charger   (Scenario: LD_LivePrecheck_UC_001_SC_EXCEPTION_003)
Participants: P1=User · P2=PreLiveScreen · P3=TimelineScreen · P4=AppNavHost · P5=PreLiveViewModel · P6=LiveEngine · P7=ChecklistEvaluator · P8=PreCheckService · P9=DeviceStatusMonitor · P10=SessionRepository · P11=DictionaryStore · P12=RuntimePermissionApi · P13=BatteryPowerApi · P14=ProcessLifecycle
Input States: TimelineScreen = Screen S08 shown; PreLiveViewModel = Created in the session flow graph; LiveEngine = READY; SessionRepository = Phase READY; DeviceStatusMonitor = Mic permission granted, battery 29 percent, charging no; DictionaryStore = Active dictionary version 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TimelineScreen | tap "Bắt đầu" on S08 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartRequested; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Keep the session id and set busy (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | main-safe; first call with overridden = false (A-SP-28) |
| 1.1.2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase must be READY |
| 1.1.2.2 | LiveEngine | LiveEngine | Check the phase of the record (internal) | — | self | alt [the phase is already PRECHECK] | repeated tap on "Bắt đầu" while the session is already PRECHECK: the rows that follow run only when the phase is READY |
| 1.1.2.2.1 | LiveEngine | LiveEngine | Return the decision kept from the first call, ALLOWED or OVERRIDDEN, and write no phase (internal) | — | self |  | no gate call and no second write of READY to PRECHECK (A-SP-28) |
| 1.1.2.2.2 | — | — | — | — | — | end |  |
| 1.1.2.3 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | gate placed at "Bắt đầu" of S08 (A-SP-12); returns ALLOWED, BLOCKED or OVERRIDDEN |
| 1.1.2.4 | LiveEngine | LiveEngine | Check the gate decision (internal) | — | self | alt [ALLOWED or OVERRIDDEN] |  |
| 1.1.2.4.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; written before it is published; the only write of READY to PRECHECK (A-SP-28); Output: SessionRepository = Phase PRECHECK |
| 1.1.2.4.2 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  | Output: LiveEngine = PRECHECK |
| 1.1.2.4.3 | — | — | — | — | — | else [BLOCKED] | phase stays READY; this call writes no phase |
| 1.1.2.4.4 | LiveEngine | LiveEngine | Keep READY and return the decision BLOCKED (internal) | — | self |  |  |
| 1.1.2.4.5 | — | — | — | — | — | end |  |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Check the returned decision (internal) | — | self | alt [the decision is ALLOWED or OVERRIDDEN] |  |
| 1.1.3.1 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); Channel(BUFFERED); thread=Main |
| 1.1.3.1.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.2 | — | — | — | — | — | else [the decision is BLOCKED] | S09 does not open; the confirmation dialog of PreCheck decides (PreCheck SAD, UC_004) |
| 1.1.3.3 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | PreLiveUiState.gateDialog = GateDialogUi(sessionId): the dialog is shown from the state, not from a one-shot effect (A-SP-63); thread=Main |
| 1.1.3.3.1 | TimelineScreen | TimelineScreen | Show the confirmation dialog of PreCheck and wait for the choice (internal) | — | self |  | F04 draws the dialog with PreCheckPanel.renderGateDialog(sessionId, callback); "Tiếp tục" gives CONFIRMED, "Quay lại" gives CANCELLED and nothing is called again (PreCheck SAD, UC_004 SQ_001 and SQ_002) |
| 1.1.3.3.2 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent GateDialogResult(sessionId, result) when the dialog closes, result CONFIRMED or CANCELLED (A-SP-63); thread=Main |
| 1.1.3.3.2.1 | PreLiveViewModel | PreLiveViewModel | Check the result of the dialog (internal) | — | self | alt [result CONFIRMED] | the dialog state is cleared in both branches |
| 1.1.3.3.2.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.beginPrecheck(sessionId, overridden) | String, Boolean → Result<GateDecision> | sync |  | second call with overridden = true (A-SP-28); main-safe |
| 1.1.3.3.2.1.1.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase is still READY |
| 1.1.3.3.2.1.1.2 | LiveEngine | PreCheckService | PreCheckService.gate(sessionId) | String → GateDecision | sync |  | returns OVERRIDDEN: PreCheck wrote the override line before the confirmation |
| 1.1.3.3.2.1.1.3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | READY to PRECHECK; the only write of READY to PRECHECK (A-SP-28) |
| 1.1.3.3.2.1.1.4 | LiveEngine | LiveEngine | Publish the phase PRECHECK on the state flow (internal) | — | self |  |  |
| 1.1.3.3.2.1.2 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("prelive", sessionId); thread=Main |
| 1.1.3.3.2.1.2.1 | TimelineScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive |
| 1.1.3.3.2.1.3 | — | — | — | — | — | else [result CANCELLED] | nothing is called again |
| 1.1.3.3.2.1.4 | PreLiveViewModel | PreLiveViewModel | Clear gateDialog and busy; the session stays READY (internal) | — | self |  | A-SP-63: the start control is enabled again; Output: PreLiveViewModel = Dialog closed, busy cleared, session READY |
| 1.1.3.3.2.1.5 | — | — | — | — | — | end |  |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 2 | — | — | — | — | — | ref [LD_LiveSessionLifecycle_INIT_SQ_001] | Steps 1 to 5 only; S09 opens and the collectors of PreLiveViewModel register |
| 3 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted; S09 collector registered; the first snapshot is read on collection; thread=Dispatchers.IO |
| 4 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.getIntProperty(id) | Int → Int | sync |  | BATTERY_PROPERTY_CAPACITY = 29 |
| 5 | DeviceStatusMonitor | BatteryPowerApi | BatteryManager.isCharging() | — → Boolean | sync |  | charging = no |
| 6 | DeviceStatusMonitor | BatteryPowerApi | PowerManager.isIgnoringBatteryOptimizations(packageName) | String → Boolean | sync |  | exempt = no |
| 6.1 | BatteryPowerApi | DeviceStatusMonitor | BroadcastReceiver.onReceive(context, intent) | Context, Intent → Unit | async |  | level 29 and charging no; later changes arrive the same way |
| 6.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 6.1.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | thread=Dispatchers.IO to Main; micGranted, batteryPercent, charging, exempt, foreground, manufacturer |
| 7 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion() | — → Int | async |  | value emitted on collection: 12 |
| 7.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; micTest = null (not yet tested) |
| 7.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: battery item not passed, charger suggestion shown, start control still enabled (internal) | — | self |  |  |
| 7.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; the StateFlow re-emits to the collector registered in INIT; Output: PreLiveViewModel = Checklist built; Output: PreLiveScreen = battery item not passed, charger suggestion shown, start control still enabled |

---

### 3.1.3 LivePrecheck – Start LIVE Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LivePrecheck_UC_002<br>
**Description:** The SW shall move the session from PRECHECK to LIVE when the checklist is OK or the user overrides, by starting the foreground microphone service only while the app is in the foreground, keeping the screen awake and starting an ASR engine that works offline.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Enter LIVE After the Checklist Passes

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_001<br>
**Description:** The user taps "Bắt đầu Live" on S09 with no failed item and the app in the foreground; the service, the recognizer and the engines start and S10 opens with the screen kept awake. Trigger: Touch

| Step | PreLiveScreen | LiveScreen | AppNavHost | TeleprompterPane | AlertOverlay | ClockBar | PanicPanel | PreLiveViewModel | LiveViewModel | LiveEngine | InterruptionHandler | CheckpointWriter | GuardianEngine | TeleprompterEngine | DirectorClock | FgsController | LiveForegroundService | CheckpointStore | LifecycleDao | DeviceStatusMonitor | AudioFocusMonitor | AsrEngine | SessionRepository | EntitlementRepository | DictionaryStore | ConsentStore | TranscriptRepository | TechLogStore | ReturnTargetStore | LiveStateHolder | TimeSource | AppDispatchers | ProcessLifecycle | AudioManager | ForegroundServiceApi | WindowApi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Not shown | — | — | — | — | — | Checklist shown, no item failed | Created, collectors registered | PRECHECK | Not watching | Stopped | Disarmed | Idle | Idle | Idle | Not started | No live run stored | — | Mic permission granted, app in the foreground | — | Stopped | Phase PRECHECK | — | Active dictionary version 12 | Consent decision stored, consent (b) on, privacy mode OFF | No final text stored | No line written | — | Phase PRECHECK published | — | — | — | — | — | — |
| 1. Tap "Bắt đầu Live" | Receive the tap<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Set busy and keep the list of overridden items, empty here (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Call ConsentStore.decided<br>*Interface: ConsentStore.decided* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive ConsentStore.decided<br>*Interface: ConsentStore.decided* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Check the consent decision (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Call ReturnTargetStore.remember<br>*Interface: ReturnTargetStore.remember* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive ReturnTargetStore.remember<br>*Interface: ReturnTargetStore.remember* | — | — | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | — | — | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | — | — | — | — | — | — | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Check the microphone permission of the snapshot (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Return the failure MicPermissionMissing and keep the phase PRECHECK (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Call AsrEngine.prepare | — | — | — | — | — | — | — | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Call DictionaryStore.activeVersion | — | — | — | — | — | — | — | — | — | Call DictionaryStore.activeVersion<br>*Interface: DictionaryStore.activeVersion* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive DictionaryStore.activeVersion<br>*Interface: DictionaryStore.activeVersion* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Call TimeSource.nowMs | — | — | — | — | — | — | — | — | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — |
| 5. Call TimeSource.elapsedNanos | — | — | — | — | — | — | — | — | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — |
| 6. Call CheckpointStore.markStarted | — | — | — | — | — | — | — | — | — | Call CheckpointStore.markStarted<br>*Interface: CheckpointStore.markStarted* | — | — | — | — | — | — | — | Receive CheckpointStore.markStarted<br>*Interface: CheckpointStore.markStarted* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call LifecycleDao.upsertRun<br>*Interface: LifecycleDao.upsertRun* | Receive LifecycleDao.upsertRun<br>*Interface: LifecycleDao.upsertRun* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Call FgsController.start | — | — | — | — | — | — | — | — | — | Call FgsController.start<br>*Interface: FgsController.start* | — | — | — | — | — | Receive FgsController.start<br>*Interface: FgsController.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call ContextCompat.startForegroundService<br>*Interface: ContextCompat.startForegroundService* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive ContextCompat.startForegroundService<br>*Interface: ContextCompat.startForegroundService* | — |
| 8. the system creates the service and calls onStartCommand | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | the system creates the service and calls onStartCommand<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call NotificationManager.createNotificationChannel<br>*Interface: NotificationManager.createNotificationChannel* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive NotificationManager.createNotificationChannel<br>*Interface: NotificationManager.createNotificationChannel* | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call ServiceCompat.startForeground<br>*Interface: ServiceCompat.startForeground* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive ServiceCompat.startForeground<br>*Interface: ServiceCompat.startForeground* | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Check the result of startForeground (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive FgsController.onStarted<br>*Interface: FgsController.onStarted* | Call FgsController.onStarted<br>*Interface: FgsController.onStarted* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive FgsController.onFailed<br>*Interface: FgsController.onFailed* | Call FgsController.onFailed<br>*Interface: FgsController.onFailed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Check the result of FgsController.start | — | — | — | — | — | — | — | — | — | Check the result of FgsController.start (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Continue at step 32 with ServiceRefused(cause): the undo of the started steps and the failure of the start (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 10. Call AudioFocusMonitor.requestFocus | — | — | — | — | — | — | — | — | — | Call AudioFocusMonitor.requestFocus<br>*Interface: AudioFocusMonitor.requestFocus* | — | — | — | — | — | — | — | — | — | — | Receive AudioFocusMonitor.requestFocus<br>*Interface: AudioFocusMonitor.requestFocus* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.requestAudioFocus<br>*Interface: AudioManager.requestAudioFocus* | — | — | — | — | — | — | — | — | — | — | — | — | Receive AudioManager.requestAudioFocus<br>*Interface: AudioManager.requestAudioFocus* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.registerAudioDeviceCallback<br>*Interface: AudioManager.registerAudioDeviceCallback* | — | — | — | — | — | — | — | — | — | — | — | — | Receive AudioManager.registerAudioDeviceCallback<br>*Interface: AudioManager.registerAudioDeviceCallback* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.registerAudioRecordingCallback<br>*Interface: AudioManager.registerAudioRecordingCallback* | — | — | — | — | — | — | — | — | — | — | — | — | Receive AudioManager.registerAudioRecordingCallback<br>*Interface: AudioManager.registerAudioRecordingCallback* | — | — |
| 11. Call GuardianEngine.arm | — | — | — | — | — | — | — | — | — | Call GuardianEngine.arm<br>*Interface: GuardianEngine.arm* | — | — | Receive GuardianEngine.arm<br>*Interface: GuardianEngine.arm* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 12. Check the result of arm | — | — | — | — | — | — | — | — | — | Check the result of arm (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Continue at step 32 with GuardianUnavailable(cause) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 13. Call TeleprompterEngine.start | — | — | — | — | — | — | — | — | — | Call TeleprompterEngine.start<br>*Interface: TeleprompterEngine.start* | — | — | — | Receive TeleprompterEngine.start<br>*Interface: TeleprompterEngine.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 14. Check the result of the teleprompter start | — | — | — | — | — | — | — | — | — | Check the result of the teleprompter start (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — |
| 15. Call DirectorClock.start | — | — | — | — | — | — | — | — | — | Call DirectorClock.start<br>*Interface: DirectorClock.start* | — | — | — | — | Receive DirectorClock.start<br>*Interface: DirectorClock.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 16. Check the result of the clock start | — | — | — | — | — | — | — | — | — | Check the result of the clock start (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — |
| 17. Call AsrEngine.start | — | — | — | — | — | — | — | — | — | Call AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 18. Check the result of the recognizer start | — | — | — | — | — | — | — | — | — | Check the result of the recognizer start (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Continue at step 32 with AsrStartFailed(cause) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 19. Call SessionRepository.updatePhase | — | — | — | — | — | — | — | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 20. Call LiveStateWriter.publish | — | — | — | — | — | — | — | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — |
| 21. Call TeleprompterEngine.position | — | — | — | — | — | — | — | — | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 22. Call CheckpointWriter.start | — | — | — | — | — | — | — | — | — | Call CheckpointWriter.start<br>*Interface: CheckpointWriter.start* | — | Receive CheckpointWriter.start<br>*Interface: CheckpointWriter.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 23. Call InterruptionHandler.watch | — | — | — | — | — | — | — | — | — | Call InterruptionHandler.watch<br>*Interface: InterruptionHandler.watch* | Receive InterruptionHandler.watch<br>*Interface: InterruptionHandler.watch* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | Call AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 24. Call EntitlementRepository.liveLimitMinutes | — | — | — | — | — | — | — | — | — | Call EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — | — | — | — | — | — | — | — | — | — | — | — |
| 25. Schedule one job that ends the session at 1,800 s of elaps | — | — | — | — | — | — | — | — | — | Schedule one job that ends the session at 1,800 s of elapsed time (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 26. Receive the success of startLive and emit the effect that  | — | — | — | — | — | — | — | Receive the success of startLive and emit the effect that opens S10 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 27. Publish LiveEngine.state | — | — | — | — | — | — | — | — | Receive LiveEngine.state<br>*Interface: LiveEngine.state* | Publish LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Build LiveUiState: session pane LIVE, end control enabled, screen awake (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Receive LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | Publish LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call Window.addFlags<br>*Interface: Window.addFlags* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive Window.addFlags<br>*Interface: Window.addFlags* |
| ↳ | — | Call TeleprompterPane.render<br>*Interface: TeleprompterPane.render* | — | Receive TeleprompterPane.render<br>*Interface: TeleprompterPane.render* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call AlertOverlay.render<br>*Interface: AlertOverlay.render* | — | — | Receive AlertOverlay.render<br>*Interface: AlertOverlay.render* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call ClockBar.render<br>*Interface: ClockBar.render* | — | — | — | Receive ClockBar.render<br>*Interface: ClockBar.render* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call PanicPanel.render<br>*Interface: PanicPanel.render* | — | — | — | — | Receive PanicPanel.render<br>*Interface: PanicPanel.render* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 28. Publish AsrEngine.partials | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — | — | — | — | — | Publish AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 29. Publish AsrEngine.partials | — | — | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — | — | — | — | — | — | Publish AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 30. Publish AsrEngine.finals | — | — | — | — | — | — | — | — | — | Receive AsrEngine.finals<br>*Interface: AsrEngine.finals* | — | — | — | — | — | — | — | — | — | — | — | Publish AsrEngine.finals<br>*Interface: AsrEngine.finals* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call ConsentStore.state<br>*Interface: ConsentStore.state* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive ConsentStore.state<br>*Interface: ConsentStore.state* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Check consent (b) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Publish TranscriptRepository.record<br>*Interface: TranscriptRepository.record* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TranscriptRepository.record<br>*Interface: TranscriptRepository.record* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Drop the final text (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 31. Receive the failure of startLive: clear busy and keep the  | — | — | — | — | — | — | — | Receive the failure of startLive: clear busy and keep the start control enabled (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 32. Undo the steps that already ran, in the reverse order | — | — | — | — | — | — | — | — | — | Undo the steps that already ran, in the reverse order (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call DirectorClock.stop<br>*Interface: DirectorClock.stop* | — | — | — | — | Receive DirectorClock.stop<br>*Interface: DirectorClock.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — | — | Receive TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call GuardianEngine.disarm<br>*Interface: GuardianEngine.disarm* | — | — | Receive GuardianEngine.disarm<br>*Interface: GuardianEngine.disarm* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — | — | — | — | — | — | — | — | Receive AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call FgsController.stop<br>*Interface: FgsController.stop* | — | — | — | — | — | Receive FgsController.stop<br>*Interface: FgsController.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Return Result.failure(LiveStartError) to the ViewModel and keep the phase PRECHECK (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S09 shown with the message start_failed | S10 shown, screen kept awake, four panes drawn | — | — | — | — | — | Start enabled, nothing started | LIVE composed | PRECHECK, nothing running | Watching | Writing every 5 s | Armed | Started | — | Idle, failure returned | Running with the ongoing notification | Live run stored with start time and dictionary version 12 | — | — | — | Running | Phase LIVE | — | — | — | Final text stored while consent (b) is on | — | — | LIVE published | — | — | — | — | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_001

#### Sequence: LD_LivePrecheck_UC_002_SQ_001 — Enter LIVE after the checklist passes   (Scenario: LD_LivePrecheck_UC_002_SC_MAIN_001)
Participants: P1=User · P2=System · P3=PreLiveScreen · P4=LiveScreen · P5=AppNavHost · P6=TeleprompterPane · P7=AlertOverlay · P8=ClockBar · P9=PanicPanel · P10=PreLiveViewModel · P11=LiveViewModel · P12=LiveEngine · P13=InterruptionHandler · P14=CheckpointWriter · P15=GuardianEngine · P16=TeleprompterEngine · P17=DirectorClock · P18=FgsController · P19=LiveForegroundService · P20=CheckpointStore · P21=LifecycleDao · P22=DeviceStatusMonitor · P23=AudioFocusMonitor · P24=AsrEngine · P25=SessionRepository · P26=EntitlementRepository · P27=DictionaryStore · P28=ConsentStore · P29=TranscriptRepository · P30=TechLogStore · P31=ReturnTargetStore · P32=LiveStateHolder · P33=TimeSource · P34=AppDispatchers · P35=ProcessLifecycle · P36=AudioManager · P37=ForegroundServiceApi · P38=WindowApi
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; AsrEngine = Stopped; SessionRepository = Phase PRECHECK; DeviceStatusMonitor = Mic permission granted, app in the foreground; DictionaryStore = Active dictionary version 12; CheckpointStore = No live run stored; FgsController = Idle; LiveForegroundService = Not started; TeleprompterEngine = Idle; DirectorClock = Idle; GuardianEngine = Disarmed; CheckpointWriter = Stopped; InterruptionHandler = Not watching; LiveStateHolder = Phase PRECHECK published; LiveViewModel = Created, collectors registered; LiveScreen = Not shown; ConsentStore = Consent decision stored, consent (b) on, privacy mode OFF; TranscriptRepository = No final text stored; TechLogStore = No line written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and keep the list of overridden items, empty here (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | ConsentStore | ConsentStore.decided() | — → StateFlow<Boolean> | sync |  | current value of the state flow: a decision is stored; read before the first use of the microphone (A-SP-39) |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Check the consent decision (internal) | — | self | alt [no consent decision is stored] | when no decision exists, the rows that follow do not run and the session stays PRECHECK |
| 1.1.3.1 | PreLiveViewModel | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("prelive", sessionId): the guest flow comes back to S09 after the consent (A-SP-60) |
| 1.1.3.2 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("login?step=consent", sessionId); thread=Main |
| 1.1.3.2.1 | PreLiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route login with step=consent |
| 1.1.3.3 | — | — | — | — | — | end |  |
| 1.1.4 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log; the steps 2 to 30 below run inside this call |
| 1.1.4.1 | LiveEngine | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the start continues on Dispatchers.Default |
| 1.1.4.2 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; always read, also the microphone permission and the foreground state (D15) |
| 1.1.4.2.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 1.1.4.3 | LiveEngine | LiveEngine | Check the microphone permission of the snapshot (internal) | — | self | alt [the microphone permission is missing] | the permission can be revoked after S09 was shown |
| 1.1.4.3.1 | LiveEngine | LiveEngine | Return the failure MicPermissionMissing and keep the phase PRECHECK (internal) | — | self |  | no service, no recognizer, no run record; S09 shows the permission guidance again |
| 1.1.4.3.2 | — | — | — | — | — | end |  |
| 2 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | AsrConfig(locale vi-VN, preferOffline = true); no network recognition; adapter details in the sequences of ALTERNATE_003 to ALTERNATE_005 |
| 3 | LiveEngine | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | current value of the state flow |
| 4 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | started_at |
| 5 | LiveEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | sessionStartElapsedMs derived from it |
| 6 | LiveEngine | CheckpointStore | CheckpointStore.markStarted(run) | LiveRun → Result<Unit> | sync |  | within 1 s after the tap; engine = offline model engine |
| 6.1 | CheckpointStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room runs on Dispatchers.IO |
| 6.2 | CheckpointStore | LifecycleDao | LifecycleDao.upsertRun(entity) | LiveRunEntity → Unit | sync |  | thread=Dispatchers.IO; columns owner_id, updated_at, deleted_at, dirty (A-SP-20); live_runs does not sync (A-SP-57); Output: CheckpointStore = Live run stored with start time and dictionary version 12 |
| 7 | LiveEngine | FgsController | FgsController.start(sessionId) | String → Result<Unit> | sync |  | first start step (A-SP-54): only after a user action while the app is visible (C-3); returns the result of step 8 within 2 s |
| 7.1 | FgsController | ForegroundServiceApi | ContextCompat.startForegroundService(context, intent) | Context, Intent → Unit | sync |  | allowed because the app is in the foreground; the result is a CompletableDeferred completed by step 8 (timeout 2 s) |
| 8 | System | LiveForegroundService | the system creates the service and calls onStartCommand | — | async |  | Trigger: System; thread=Main; the service must call startForeground within about 5 s |
| 8.1 | LiveForegroundService | ForegroundServiceApi | NotificationManager.createNotificationChannel(channel) | NotificationChannel → Unit | sync |  | wording from the key fgs_notification |
| 8.2 | LiveForegroundService | ForegroundServiceApi | ServiceCompat.startForeground(service, id, notification, foregroundServiceType) | Service, Int, Notification, Int → Unit | sync |  | foregroundServiceType = FOREGROUND_SERVICE_TYPE_MICROPHONE; the manifest declares FOREGROUND_SERVICE_MICROPHONE (A-SP-56) |
| 8.3 | LiveForegroundService | LiveForegroundService | Check the result of startForeground (internal) | — | self | alt [startForeground accepted] |  |
| 8.3.1 | LiveForegroundService | FgsController | FgsController.onStarted() | — → Unit | sync |  | the deferred completes with Result.success; Output: LiveForegroundService = Running with the ongoing notification |
| 8.3.2 | — | — | — | — | — | else [startForeground refused or the 2 s timeout ends] |  |
| 8.3.3 | LiveForegroundService | FgsController | FgsController.onFailed(cause) | Throwable → Unit | sync |  | the deferred completes with Result.failure(cause); Output: FgsController = Idle, failure returned |
| 8.3.4 | — | — | — | — | — | end |  |
| 9 | LiveEngine | LiveEngine | Check the result of FgsController.start (internal) | — | self | break [the service start failed] | LiveStartError ServiceRefused(cause); nothing else was started |
| 9.1 | LiveEngine | LiveEngine | Continue at step 32 with ServiceRefused(cause): the undo of the started steps and the failure of the start (internal) | — | self |  | the phase stays PRECHECK |
| 9.2 | — | — | — | — | — | end |  |
| 10 | LiveEngine | AudioFocusMonitor | AudioFocusMonitor.requestFocus(purpose) | FocusPurpose → Boolean | sync |  | FocusPurpose LIVE; a refusal is only logged, the session is still started |
| 10.1 | AudioFocusMonitor | AudioManager | AudioManager.requestAudioFocus(focusRequest) | AudioFocusRequest → Int | sync |  | AUDIOFOCUS_GAIN_TRANSIENT_EXCLUSIVE |
| 10.2 | AudioFocusMonitor | AudioManager | AudioManager.registerAudioDeviceCallback(callback, handler) | AudioDeviceCallback, Handler? → Unit | sync |  | route changes become the signal ROUTE |
| 10.3 | AudioFocusMonitor | AudioManager | AudioManager.registerAudioRecordingCallback(callback, handler) | AudioRecordingCallback, Handler? → Unit | sync |  | API 24+ (A-F10-122); shows the microphone taken by another app without reading that app |
| 11 | LiveEngine | GuardianEngine | GuardianEngine.arm(sessionId) | String → Result<Unit> | sync |  | second start step (A-SP-54): before the recognizer, so the first partial text is already checked; the Guardian restores the said mandatory events; Output: GuardianEngine = Armed |
| 12 | LiveEngine | LiveEngine | Check the result of arm (internal) | — | self | break [arm failed] | LiveStartError GuardianUnavailable(cause); the start is cancelled and the phase stays PRECHECK (A-SP-54) |
| 12.1 | LiveEngine | LiveEngine | Continue at step 32 with GuardianUnavailable(cause) (internal) | — | self |  | the service and the audio focus are undone |
| 12.2 | — | — | — | — | — | end |  |
| 13 | LiveEngine | TeleprompterEngine | TeleprompterEngine.start(sessionId) | String → Result<Unit> | sync |  | the position starts at the first sentence; a failure does not cancel the start |
| 14 | LiveEngine | LiveEngine | Check the result of the teleprompter start (internal) | — | self | alt [the teleprompter start failed] | the session stays LIVE (A-SP-54) |
| 14.1 | LiveEngine | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source live-engine, message "teleprompter start failed"; the pane of F07 is UNAVAILABLE and shows the key pane_unavailable (A-F10-204); no audio, no transcript |
| 14.2 | — | — | — | — | — | end |  |
| 15 | LiveEngine | DirectorClock | DirectorClock.start(sessionId) | String → Result<Unit> | sync |  | the only start of the clock: F09 does not start it again (A-SP-54); the clock keeps running while the session is paused; a failure does not cancel the start |
| 16 | LiveEngine | LiveEngine | Check the result of the clock start (internal) | — | self | alt [the clock start failed] | the session stays LIVE (A-SP-54) |
| 16.1 | LiveEngine | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source live-engine, message "clock start failed"; the pane of F09 shows the key pane_unavailable |
| 16.2 | — | — | — | — | — | end |  |
| 17 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | last start step: ASR running within 5 s of the tap; the audio stays in RAM (BR-004); adapter details in the sequences of ALTERNATE_003 to ALTERNATE_005 |
| 18 | LiveEngine | LiveEngine | Check the result of the recognizer start (internal) | — | self | break [the recognizer start failed] | LiveStartError AsrStartFailed(cause); the start is cancelled and the previous steps are undone |
| 18.1 | LiveEngine | LiveEngine | Continue at step 32 with AsrStartFailed(cause) (internal) | — | self |  | the Guardian, the teleprompter, the clock, the audio focus and the service are undone |
| 18.2 | — | — | — | — | — | end |  |
| 19 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | PRECHECK to LIVE; written before it is published; Output: SessionRepository = Phase LIVE |
| 20 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE; LiveStateHolder is the only holder, LiveEngine the only writer (A-SP-48); Output: LiveStateHolder = LIVE published; Output: LiveEngine = LIVE |
| 21 | LiveEngine | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | collector registered (architectural subscription); mapping VOICE to LIVE, MANUAL to PAUSED_MANUAL, TIMER_FALLBACK to FALLBACK (the phase FALLBACK is written before the recognizer stops, A-SP-55), HELD no change; applied only in LIVE, PAUSED_MANUAL and FALLBACK; a mode that gives the phase already published is dropped; TIMER_FALLBACK: LiveEngine writes FALLBACK with updatePhase and calls LiveStateWriter.publish, then AsrEngine.stop(); VOICE while FALLBACK: AsrEngine.start (at most 2 s), success writes LIVE, failure or timeout stops the recognizer and the phase stays FALLBACK; LiveStateWriter.publish follows EVERY phase write (A-F10-204) |
| 22 | LiveEngine | CheckpointWriter | CheckpointWriter.start(sessionId, sessionStartElapsedMs) | String, Long → Unit | sync |  | base = the monotonic base read at the run record |
| 22.1 | CheckpointWriter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | one job, no polling of other components; Output: CheckpointWriter = Writing every 5 s |
| 23 | LiveEngine | InterruptionHandler | InterruptionHandler.watch(sessionId) | String → Unit | sync |  | operating-system signals only (C-4) |
| 23.1 | InterruptionHandler | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | signals collected on Dispatchers.Default; Output: InterruptionHandler = Watching |
| 24 | LiveEngine | EntitlementRepository | EntitlementRepository.liveLimitMinutes() | — → Int? | sync |  | 30 minutes for the Free plan |
| 25 | LiveEngine | LiveEngine | Schedule one job that ends the session at 1,800 s of elapsed time (internal) | — | self |  | one-shot delay, no polling; the job is cancelled at the start of `endLive` and checks the phase when it fires (A-F10-222) |
| 26 | PreLiveViewModel | PreLiveViewModel | Receive the success of startLive and emit the effect that opens S10 (internal) | — | self |  | S10 opens last (A-SP-54): the phase LIVE is published and the clock runs before the screen opens; thread=Main |
| 26.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("live", sessionId); thread=Main; Output: PreLiveViewModel = Cleared after the navigation |
| 26.1.1 | PreLiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route live; Output: PreLiveScreen = S09 left, S10 opened |
| 27 | LiveEngine | LiveViewModel | LiveEngine.state() | — → LiveSessionState | async |  | collector registered in the INIT sequence; thread=Main |
| 27.1 | LiveViewModel | LiveViewModel | Build LiveUiState: session pane LIVE, end control enabled, screen awake (internal) | — | self |  |  |
| 27.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main |
| 27.2.1 | LiveScreen | WindowApi | Window.addFlags(flags) | Int → Unit | sync |  | cleared at ENDED; 0 automatic screen-off events |
| 27.2.2 | LiveScreen | TeleprompterPane | TeleprompterPane.render(state, onEvent) | TeleprompterUiState, TeleprompterEventHandler → Unit | sync |  | pane of F07; the volume keys go to `TeleprompterPane.onVolumeKey` (A-F10-208) |
| 27.2.3 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  | pane of F08 |
| 27.2.4 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | pane of F09 |
| 27.2.5 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | pane of F09; Output: LiveViewModel = LIVE composed; Output: LiveScreen = S10 shown, screen kept awake, four panes drawn |
| 28 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | first text within 5 s of the tap; consumed by F07; Output: TeleprompterEngine = Started |
| 29 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async |  | consumed by F08; the alert path of 300 ms is outside this function; Output: AsrEngine = Running; Output: GuardianEngine = Armed |
| 30 | AsrEngine | LiveEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=Dispatchers.Default; each final text of the LIVE session; the teleprompter and the Guardian receive it too; the 300 ms path is outside this step (A-SP-39) |
| 30.1 | LiveEngine | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | current value of the state flow (`.value`): transcriptStorage (b) and privacy mode |
| 30.2 | LiveEngine | LiveEngine | Check consent (b) (internal) | — | self | alt [consent (b) is on] |  |
| 30.2.1 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | atMs of the text |
| 30.2.2 | LiveEngine | TranscriptRepository | TranscriptRepository.record(sessionId, text, atMs) | String, String, Long → Boolean | async |  | thread=Dispatchers.IO; never on the 300 ms path; the repository also checks privacy mode OFF; the text stays on the device; Output: TranscriptRepository = Final text stored while consent (b) is on |
| 30.2.3 | — | — | — | — | — | else [consent (b) is off] | nothing is stored |
| 30.2.4 | LiveEngine | LiveEngine | Drop the final text (internal) | — | self |  | LiveEngine never calls TelemetryQueue.record for a match with MatchHit.source = PERSONAL (A-SP-39) |
| 30.2.5 | — | — | — | — | — | end |  |
| 31 | PreLiveViewModel | PreLiveViewModel | Receive the failure of startLive: clear busy and keep the start control enabled (internal) | — | self | alt [startLive returned a failure] | only reached through a break of step 9, 12 or 18 or the failure MicPermissionMissing; the effect carries the LiveStartError (A-F10-203) |
| 31.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect StartFailed(error); thread=Main; message key start_failed (MicPermissionMissing gives the permission guidance); Output: PreLiveViewModel = Start enabled, nothing started; Output: PreLiveScreen = S09 shown with the message start_failed |
| 31.2 | — | — | — | — | — | end |  |
| 32 | LiveEngine | LiveEngine | Undo the steps that already ran, in the reverse order (internal) | — | self | alt [a start step broke at step 9, 12 or 18] | each stop below runs only for a step that had completed; the phase stays PRECHECK and the run record stays for the log |
| 32.1 | LiveEngine | DirectorClock | DirectorClock.stop() | — → Unit | sync |  | only after step 15; `suspend`: it returns after the milestone results are written |
| 32.2 | LiveEngine | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | only after step 13 |
| 32.3 | LiveEngine | GuardianEngine | GuardianEngine.disarm() | — → Unit | sync |  | only after step 11; `suspend`: it waits for the pending violation writes |
| 32.4 | LiveEngine | AudioFocusMonitor | AudioFocusMonitor.abandonFocus() | — → Unit | sync |  | only after step 10 |
| 32.5 | LiveEngine | FgsController | FgsController.stop() | — → Unit | sync |  | only after step 7 succeeded |
| 32.6 | LiveEngine | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source live-engine, message "start cancelled" with the error name only; no audio, no transcript |
| 32.7 | LiveEngine | LiveEngine | Return Result.failure(LiveStartError) to the ViewModel and keep the phase PRECHECK (internal) | — | self |  | Output: LiveEngine = PRECHECK, nothing running |
| 32.8 | — | — | — | — | — | end |  |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Ask for Override Confirmation When the Checklist Has a Failed Item

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_002<br>
**Description:** The user taps "Bắt đầu Live" on S09 while the battery item failed at 29 percent; S09 lists the item in a confirmation and nothing starts. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | ChecklistEvaluator |
| --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, battery item failed and overridable, session PRECHECK | Pure, no state |
| 1. Tap "Bắt đầu Live" | Capture the tap on "Bắt đầu Live" and send the StartLive event<br>*Interface: PreLiveViewModel.onEvent* | Receive one user action of S09 or the start action of S08<br>*Interface: PreLiveViewModel.onEvent* | — |
| 2. Check the items and show the confirmation | — | Evaluate the items with the last snapshot<br>*Interface: ChecklistEvaluator.evaluate* | Return the battery item as failed and overridable<br>*Interface: ChecklistEvaluator.evaluate* |
| ↳ | — | Build PreLiveUiState: override dialog that lists "Pin ≥30% hoặc đang sạc" (internal)<br>*Interface: Not needed* | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | Render the override confirmation with the options to confirm and to cancel<br>*Interface: PreLiveViewModel.uiState* | — |
| → Output State | Override confirmation shown over S09 | Dialog state kept, session PRECHECK, no service and no recognizer started | Pure, no state |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_002

#### Sequence: LD_LivePrecheck_UC_002_SQ_002 — Ask for the override confirmation when an item failed   (Scenario: LD_LivePrecheck_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=ChecklistEvaluator
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, battery item failed and overridable, session PRECHECK; ChecklistEvaluator = Pure, no state
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure; battery 29 percent without a charger; Output: ChecklistEvaluator = Pure, no state |
| 1.1.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: override dialog that lists "Pin ≥30% hoặc đang sạc" (internal) | — | self |  | no call to LiveEngine; 0 foreground services; 0 recognizers |
| 1.1.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; wording outside the SRS (A-F10-130); Output: PreLiveScreen = Override confirmation shown over S09; Output: PreLiveViewModel = Dialog state kept, session PRECHECK, no service and no recognizer started |

##### 3.1.3.2.2 Enter LIVE After the Override Is Confirmed

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_003<br>
**Description:** The user confirms the override on S09; one technical log entry lists the overridden item and the session enters LIVE as in the main sequence. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | TechLogStore |
| --- | --- | --- | --- | --- |
| Input State | Override confirmation shown over S09 | Dialog lists the battery item | PRECHECK | No line written |
| 1. tap the confirm option of the override dialog on S09 | tap the confirm option of the override dialog on S09<br>*Interface: Not needed* | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — |
| ↳ | — | Set busy and take the items of the dialog as the overridden items (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — |
| ↳ | — | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | Receive TechLogStore.append<br>*Interface: TechLogStore.append* |
| → Output State | S09 left, S10 opened | — | LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened | One log line stored |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_003

#### Sequence: LD_LivePrecheck_UC_002_SQ_003 — Enter LIVE after the override is confirmed   (Scenario: LD_LivePrecheck_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=TechLogStore
Input States: PreLiveScreen = Override confirmation shown over S09; PreLiveViewModel = Dialog lists the battery item; LiveEngine = PRECHECK; TechLogStore = No line written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap the confirm option of the override dialog on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent ConfirmOverride; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and take the items of the dialog as the overridden items (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log |
| 1.1.2.1 | LiveEngine | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source live-engine, message "checklist override: BATTERY"; kept 30 days; best effort (A-SP-32); Output: TechLogStore = One log line stored |
| 2 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 2 to 30 only; engine selection, run record, service start, audio focus, arming, recognizer start, phase LIVE and S10 as in the main sequence, with overridden = BATTERY; Output: LiveEngine = LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened; Output: PreLiveScreen = S09 left, S10 opened |

##### 3.1.3.2.3 Start With the Offline Model Engine Within 5 Seconds

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_004<br>
**Description:** The user taps "Bắt đầu Live" with the offline model engine as the default; the model is loaded from the device storage and the engine reads the microphone directly. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | AsrEngine | SherpaOnnxAdapter | DeviceStatusMonitor | AppDispatchers | ProcessLifecycle | AudioRecord |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, no item failed | PRECHECK | Stopped, default engine is the offline model engine | Model files present, not loaded | Mic permission granted, app in the foreground | — | — | Idle |
| 1. tap "Bắt đầu Live" on S09 | tap "Bắt đầu Live" on S09<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Set busy and keep the list of overridden items, empty here (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | — | — | — | — | — |
| ↳ | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — |
| ↳ | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — |
| 2. Call AsrEngine.prepare | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | Receive SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | — | — | — | — |
| 4. Call AsrEngine.start | — | — | Call AsrEngine.start<br>*Interface: AsrEngine.start* | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | — |
| ↳ | — | — | — | Call AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — | Receive AppDispatchers.default<br>*Interface: AppDispatchers.default* | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.loadModel<br>*Interface: SherpaOnnxAdapter.loadModel* | Receive SherpaOnnxAdapter.loadModel<br>*Interface: SherpaOnnxAdapter.loadModel* | — | — | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.start<br>*Interface: SherpaOnnxAdapter.start* | Receive SherpaOnnxAdapter.start<br>*Interface: SherpaOnnxAdapter.start* | — | — | — | — |
| ↳ | — | — | — | — | Call AudioRecord.startRecording<br>*Interface: AudioRecord.startRecording* | — | — | — | Receive AudioRecord.startRecording<br>*Interface: AudioRecord.startRecording* |
| ↳ | — | — | — | — | Decode each buffer of the microphone (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | Call AudioRecord.read<br>*Interface: AudioRecord.read* | — | — | — | Receive AudioRecord.read<br>*Interface: AudioRecord.read* |
| ↳ | — | — | — | Receive SherpaOnnxAdapter.events<br>*Interface: SherpaOnnxAdapter.events* | Publish SherpaOnnxAdapter.events<br>*Interface: SherpaOnnxAdapter.events* | — | — | — | — |
| ↳ | — | — | Receive AsrEngine.state<br>*Interface: AsrEngine.state* | Publish AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — | — |
| → Output State | — | — | LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened | Running with the offline model engine | Model in RAM, decoding | — | — | — | Capturing for the engine |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_004

#### Sequence: LD_LivePrecheck_UC_002_SQ_004 — Start with the offline model engine within 5 seconds   (Scenario: LD_LivePrecheck_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=AsrEngine · P6=SherpaOnnxAdapter · P7=DeviceStatusMonitor · P8=AppDispatchers · P9=ProcessLifecycle · P10=AudioRecord
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; AsrEngine = Stopped, default engine is the offline model engine; SherpaOnnxAdapter = Model files present, not loaded; AudioRecord = Idle; DeviceStatusMonitor = Mic permission granted, app in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and keep the list of overridden items, empty here (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log |
| 1.1.2.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; foreground and microphone permission read at every start |
| 1.1.2.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | default engine = offline model engine; 0 network requests |
| 2.1 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.isAvailable() | — → Boolean | sync |  | files in the internal storage |
| 3 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 3 to 16 only; run record, service start, audio focus, arming of the Guardian, teleprompter and clock as in the main sequence; no volume or audio mode is changed |
| 4 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | root of the engine start; ASR running within 5 s of the tap |
| 4.1 | AsrEngine | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the model load does not block the main thread |
| 4.2 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.loadModel() | — → Result<Unit> | sync |  | thread=Dispatchers.Default; reads the internal storage; 0 network requests |
| 4.3 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.start(config) | AsrConfig → Result<Unit> | sync |  | no recognizer beep is produced |
| 4.3.1 | SherpaOnnxAdapter | AudioRecord | AudioRecord.startRecording() | — → Unit | sync |  | audio stays in RAM only (BR-004) |
| 4.3.2 | SherpaOnnxAdapter | SherpaOnnxAdapter | Decode each buffer of the microphone (internal) | — | self | loop [every buffer while the session runs] | audio stays in RAM; 0 bytes stored |
| 4.3.2.1 | SherpaOnnxAdapter | AudioRecord | AudioRecord.read(audioData, offsetInShorts, sizeInShorts) | ShortArray, Int, Int → Int | sync |  | buffer dropped after decoding; Output: AudioRecord = Capturing for the engine |
| 4.3.2.2 | SherpaOnnxAdapter | AsrEngine | SherpaOnnxAdapter.events() | — → AsrEvent | async |  | thread=Dispatchers.Default; Output: SherpaOnnxAdapter = Model in RAM, decoding |
| 4.3.2.3 | — | — | — | — | — | end |  |
| 4.4 | AsrEngine | LiveEngine | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default; ASR running within 5 s of the tap; Output: AsrEngine = Running with the offline model engine |
| 5 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 18 to 30 only; the check of the start, phase LIVE, the Free-limit job, S10 and the first texts as in the main sequence; Output: LiveEngine = LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened |

##### 3.1.3.2.4 Switch the ASR Engine When the On-Device Recognizer Is Unavailable

###### 3.1.3.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_ALTERNATE_004<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_005<br>
**Description:** The user taps "Bắt đầu Live" on an offline device where the platform recognizer is the default but the on-device recognizer is unavailable; the offline model engine is selected. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | AsrEngine | SpeechRecognizerAdapter | SherpaOnnxAdapter | DeviceStatusMonitor | SpeechRecognizer | AudioRecord | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, no item failed | PRECHECK | Stopped, default engine is the platform recognizer | Not started | Model files present, not loaded | Mic permission granted, app in the foreground | On-device recognizer unavailable | — | — |
| 1. tap "Bắt đầu Live" on S09 | tap "Bắt đầu Live" on S09<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Set busy and keep the list of overridden items, empty here (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | — | — | — | — | — | — |
| ↳ | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — |
| ↳ | — | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| 2. Call AsrEngine.prepare | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — |
| ↳ | — | — | — | Call SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | Receive SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | — | — | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — | — | Receive SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | — | Receive SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | — | — | — | — |
| ↳ | — | — | — | Select the offline model engine instead of the platform recognizer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Call AsrEngine.start | — | — | Call AsrEngine.start<br>*Interface: AsrEngine.start* | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.loadModel<br>*Interface: SherpaOnnxAdapter.loadModel* | — | Receive SherpaOnnxAdapter.loadModel<br>*Interface: SherpaOnnxAdapter.loadModel* | — | — | — | — |
| ↳ | — | — | — | Call SherpaOnnxAdapter.start<br>*Interface: SherpaOnnxAdapter.start* | — | Receive SherpaOnnxAdapter.start<br>*Interface: SherpaOnnxAdapter.start* | — | — | — | — |
| ↳ | — | — | — | — | — | Call AudioRecord.startRecording<br>*Interface: AudioRecord.startRecording* | — | — | Receive AudioRecord.startRecording<br>*Interface: AudioRecord.startRecording* | — |
| ↳ | — | — | — | — | — | Decode each buffer of the microphone (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | — | Call AudioRecord.read<br>*Interface: AudioRecord.read* | — | — | Receive AudioRecord.read<br>*Interface: AudioRecord.read* | — |
| ↳ | — | — | — | Receive SherpaOnnxAdapter.events<br>*Interface: SherpaOnnxAdapter.events* | — | Publish SherpaOnnxAdapter.events<br>*Interface: SherpaOnnxAdapter.events* | — | — | — | — |
| ↳ | — | — | Receive AsrEngine.state<br>*Interface: AsrEngine.state* | Publish AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — | — | — |
| → Output State | — | — | LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened | Running with the offline model engine | Not used | Model in RAM, decoding | — | — | — | — |

###### 3.1.3.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_005

#### Sequence: LD_LivePrecheck_UC_002_SQ_005 — Switch the ASR engine when the on-device recognizer is unavailable   (Scenario: LD_LivePrecheck_UC_002_SC_ALTERNATE_004)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=AsrEngine · P6=SpeechRecognizerAdapter · P7=SherpaOnnxAdapter · P8=DeviceStatusMonitor · P9=SpeechRecognizer · P10=AudioRecord · P11=ProcessLifecycle
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; AsrEngine = Stopped, default engine is the platform recognizer; SpeechRecognizerAdapter = Not started; SherpaOnnxAdapter = Model files present, not loaded; SpeechRecognizer = On-device recognizer unavailable; DeviceStatusMonitor = Mic permission granted, app in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and keep the list of overridden items, empty here (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log |
| 1.1.2.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; foreground and microphone permission read at every start |
| 1.1.2.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | default engine = platform recognizer; one availability check per start; 0 network requests |
| 2.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.isAvailable() | — → Boolean | sync |  | one check per start |
| 2.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.isOnDeviceRecognitionAvailable(context) | Context → Boolean | sync |  | API 33+ (A-F10-121); device offline; Output: SpeechRecognizerAdapter = Not used |
| 2.2 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.isAvailable() | — → Boolean | sync |  | alternative engine |
| 2.3 | AsrEngine | AsrEngine | Select the offline model engine instead of the platform recognizer (internal) | — | self |  | no network recognition is used |
| 3 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 3 to 16 only; run record, service start, audio focus, arming of the Guardian, teleprompter and clock as in the main sequence; no volume or audio mode is changed |
| 4 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | root of the engine start; ASR running within 5 s of the tap |
| 4.1 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.loadModel() | — → Result<Unit> | sync |  | thread=Dispatchers.Default; 0 network requests |
| 4.2 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.start(config) | AsrConfig → Result<Unit> | sync |  | the engine reads the microphone directly |
| 4.2.1 | SherpaOnnxAdapter | AudioRecord | AudioRecord.startRecording() | — → Unit | sync |  | audio stays in RAM only (BR-004) |
| 4.2.2 | SherpaOnnxAdapter | SherpaOnnxAdapter | Decode each buffer of the microphone (internal) | — | self | loop [every buffer while the session runs] | audio stays in RAM; 0 bytes stored |
| 4.2.2.1 | SherpaOnnxAdapter | AudioRecord | AudioRecord.read(audioData, offsetInShorts, sizeInShorts) | ShortArray, Int, Int → Int | sync |  | buffer dropped after decoding |
| 4.2.2.2 | SherpaOnnxAdapter | AsrEngine | SherpaOnnxAdapter.events() | — → AsrEvent | async |  | thread=Dispatchers.Default; Output: SherpaOnnxAdapter = Model in RAM, decoding |
| 4.2.2.3 | — | — | — | — | — | end |  |
| 4.3 | AsrEngine | LiveEngine | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default; ASR running within 5 s of the tap; Output: AsrEngine = Running with the offline model engine |
| 5 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 18 to 30 only; the check of the start, phase LIVE, the Free-limit job, S10 and the first texts as in the main sequence; Output: LiveEngine = LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened |

##### 3.1.3.2.5 Start With the Platform Recognizer and Mute the Media Stream

###### 3.1.3.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_ALTERNATE_005<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_006<br>
**Description:** The user taps "Bắt đầu Live" with the platform recognizer available on the device; the original volume 9 and the audio mode are stored, the media stream is muted and the recognizer starts. Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | AsrEngine | SpeechRecognizerAdapter | AudioSettingsGuard | CheckpointStore | LifecycleDao | DeviceStatusMonitor | AppDispatchers | SpeechRecognizer | AudioManager | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, no item failed | PRECHECK | Stopped, default engine is the platform recognizer | Not started | No backup stored | No audio backup stored | — | Mic permission granted, app in the foreground | — | — | Media volume 9 of 15 | — |
| 1. tap "Bắt đầu Live" on S09 | tap "Bắt đầu Live" on S09<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Set busy and keep the list of overridden items, empty here (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| 2. Call AsrEngine.prepare | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | Receive SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — | — | — | — | — | Receive SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — | — |
| 3. Call AudioSettingsGuard.muteForRecognizer | — | — | Call AudioSettingsGuard.muteForRecognizer<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | — | Receive AudioSettingsGuard.muteForRecognizer<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call AudioManager.getStreamVolume<br>*Interface: AudioManager.getStreamVolume* | — | — | — | — | — | Receive AudioManager.getStreamVolume<br>*Interface: AudioManager.getStreamVolume* | — |
| ↳ | — | — | — | — | — | Call AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — | — | Receive AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | — | — | Call CheckpointStore.saveAudioBackup<br>*Interface: CheckpointStore.saveAudioBackup* | Receive CheckpointStore.saveAudioBackup<br>*Interface: CheckpointStore.saveAudioBackup* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Call LifecycleDao.upsertAudioBackup<br>*Interface: LifecycleDao.upsertAudioBackup* | Receive LifecycleDao.upsertAudioBackup<br>*Interface: LifecycleDao.upsertAudioBackup* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* | — | — | — | — | — | Receive AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* | — |
| 5. Call AsrEngine.start | — | — | Call AsrEngine.start<br>*Interface: AsrEngine.start* | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call SpeechRecognizerAdapter.start<br>*Interface: SpeechRecognizerAdapter.start* | Receive SpeechRecognizerAdapter.start<br>*Interface: SpeechRecognizerAdapter.start* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.createOnDeviceSpeechRecognizer<br>*Interface: SpeechRecognizer.createOnDeviceSpeechRecognizer* | — | — | — | — | — | Receive SpeechRecognizer.createOnDeviceSpeechRecognizer<br>*Interface: SpeechRecognizer.createOnDeviceSpeechRecognizer* | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.setRecognitionListener<br>*Interface: SpeechRecognizer.setRecognitionListener* | — | — | — | — | — | Receive SpeechRecognizer.setRecognitionListener<br>*Interface: SpeechRecognizer.setRecognitionListener* | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.startListening<br>*Interface: SpeechRecognizer.startListening* | — | — | — | — | — | Receive SpeechRecognizer.startListening<br>*Interface: SpeechRecognizer.startListening* | — | — |
| 6. Publish RecognitionListener.onPartialResults | — | — | — | — | Receive RecognitionListener.onPartialResults<br>*Interface: RecognitionListener.onPartialResults* | — | — | — | — | — | Publish RecognitionListener.onPartialResults<br>*Interface: RecognitionListener.onPartialResults* | — | — |
| ↳ | — | — | — | Receive SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | Publish SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Receive AsrEngine.state<br>*Interface: AsrEngine.state* | Publish AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — | — | — | — | — | — |
| → Output State | — | — | LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened | Running with the platform recognizer | Listening | Original volume stored, media muted | Audio backup stored | — | — | — | — | Media volume 0 during the session | — |

###### 3.1.3.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_006

#### Sequence: LD_LivePrecheck_UC_002_SQ_006 — Start with the platform recognizer and mute the media stream   (Scenario: LD_LivePrecheck_UC_002_SC_ALTERNATE_005)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=AsrEngine · P6=SpeechRecognizerAdapter · P7=AudioSettingsGuard · P8=CheckpointStore · P9=LifecycleDao · P10=DeviceStatusMonitor · P11=AppDispatchers · P12=SpeechRecognizer · P13=AudioManager · P14=ProcessLifecycle
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; AsrEngine = Stopped, default engine is the platform recognizer; SpeechRecognizerAdapter = Not started; AudioSettingsGuard = No backup stored; CheckpointStore = No audio backup stored; AudioManager = Media volume 9 of 15; DeviceStatusMonitor = Mic permission granted, app in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and keep the list of overridden items, empty here (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log |
| 1.1.2.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; foreground and microphone permission read at every start |
| 1.1.2.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | default engine = platform recognizer; 0 network requests |
| 2.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.isAvailable() | — → Boolean | sync |  | one check per start |
| 2.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.isOnDeviceRecognitionAvailable(context) | Context → Boolean | sync |  | API 33+ (A-F10-121) |
| 3 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.muteForRecognizer(sessionId) | String → Result<Unit> | sync |  | only with the platform recognizer (A-SP-12 / BR of FR-LIVE-014); the volume is restored if the start is cancelled |
| 3.1 | AudioSettingsGuard | AudioManager | AudioManager.getStreamVolume(streamType) | Int → Int | sync |  | STREAM_MUSIC; the audio mode is never read or changed (A-F10-215) |
| 3.2 | AudioSettingsGuard | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room runs on Dispatchers.IO |
| 3.3 | AudioSettingsGuard | CheckpointStore | CheckpointStore.saveAudioBackup(backup) | AudioBackup → Result<Unit> | sync |  | 1 of 1 values stored before the first change |
| 3.3.1 | CheckpointStore | LifecycleDao | LifecycleDao.upsertAudioBackup(entity) | AudioBackupEntity → Unit | sync |  | thread=Dispatchers.IO; local only; Output: CheckpointStore = Audio backup stored |
| 3.4 | AudioSettingsGuard | AudioManager | AudioManager.setStreamVolume(streamType, index, flags) | Int, Int, Int → Unit | sync |  | no UI flag; the volume is 0 within 1 s after LIVE; alert sounds do not use this stream; Output: AudioSettingsGuard = Original volume stored, media muted; Output: AudioManager = Media volume 0 during the session |
| 4 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 3 to 16 only; run record, service start, audio focus, arming of the Guardian, teleprompter and clock as in the main sequence |
| 5 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | root of the engine start; ASR running within 5 s of the tap |
| 5.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.start(config) | AsrConfig → Result<Unit> | sync |  | on the main thread of the adapter |
| 5.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.createOnDeviceSpeechRecognizer(context) | Context → SpeechRecognizer | sync |  | API 33+ (A-F10-121) |
| 5.1.2 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.setRecognitionListener(listener) | RecognitionListener → Unit | sync |  | thread=Main |
| 5.1.3 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.startListening(recognizerIntent) | Intent → Unit | sync |  | the intent carries EXTRA_LANGUAGE_MODEL = LANGUAGE_MODEL_FREE_FORM, EXTRA_LANGUAGE = vi-VN, EXTRA_PARTIAL_RESULTS = true and EXTRA_PREFER_OFFLINE = true, so that `onPartialResults` is delivered (A-F10-214); the beep is muted with the media stream |
| 6 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onPartialResults(partialResults) | Bundle → Unit | async |  | thread=Main; on-device only; 0 network requests |
| 6.1 | SpeechRecognizerAdapter | AsrEngine | SpeechRecognizerAdapter.events() | — → AsrEvent | async |  | thread=Main to Dispatchers.Default; Output: SpeechRecognizerAdapter = Listening |
| 6.1.1 | AsrEngine | LiveEngine | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default; ASR running within 5 s of the tap; Output: AsrEngine = Running with the platform recognizer |
| 7 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 18 to 30 only; the check of the start, phase LIVE, the Free-limit job, S10 and the first texts as in the main sequence; Output: LiveEngine = LIVE, foreground service started, recognizer running, phase LIVE published, S10 opened |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

##### 3.1.3.4.1 Refuse to Start the Microphone Service From the Background

###### 3.1.3.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_007<br>
**Description:** The user taps "Bắt đầu Live" and leaves the app before the start is processed; LiveEngine refuses to start the service, the session stays PRECHECK and the control is enabled again on return. Trigger: Mixed

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | ChecklistEvaluator | DeviceStatusMonitor | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, no item failed | PRECHECK | — | Mic permission granted, app visible | Process in the foreground |
| 1. Tap "Bắt đầu Live" and leave the app | Capture the tap on "Bắt đầu Live" and send the StartLive event<br>*Interface: PreLiveViewModel.onEvent* | 1. Receive one user action of S09 or the start action of S08<br>2. Set busy and queue the start in the ViewModel scope (internal)<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — |
| 2. Refuse the start | — | Ask LiveEngine to move PRECHECK to LIVE<br>*Interface: LiveEngine.startLive* | 1. Run the start: the foreground check comes first<br>2. Read the foreground state before any service starts (C-3)<br>*Incoming Interface: LiveEngine.startLive*<br>*Outgoing Interface: DeviceStatusMonitor.snapshot* | — | 1. Return the snapshot: microphone granted, foreground = no<br>2. Read whether the app is in the foreground<br>*Incoming Interface: DeviceStatusMonitor.snapshot*<br>*Outgoing Interface: Lifecycle.getCurrentState* | Return the lifecycle state STOPPED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | Refuse the start: the app is not in the foreground, no service and no recognizer starts (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the failure NotForeground, clear busy and keep the start control enabled (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Return to S09 | — | — | — | — | Receive the return of the app to the foreground<br>*Interface: DefaultLifecycleObserver.onStart* | Report that the app is visible again<br>*Interface: DefaultLifecycleObserver.onStart* |
| ↳ | — | — | — | — | Read whether the app is in the foreground<br>*Interface: Lifecycle.getCurrentState* | Return the lifecycle state RESUMED<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | 1. Stream a new snapshot when permission, battery, charging or foreground changes<br>2. Evaluate the items with the new snapshot<br>*Incoming Interface: DeviceStatusMonitor.changes*<br>*Outgoing Interface: ChecklistEvaluator.evaluate* | — | Return no failed item and startEnabled = true<br>*Interface: ChecklistEvaluator.evaluate* | Publish the new snapshot<br>*Interface: DeviceStatusMonitor.changes* | — |
| ↳ | — | Build PreLiveUiState: start control enabled (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Expose the checklist state of S09<br>*Interface: PreLiveViewModel.uiState* | Render "Bắt đầu Live" as enabled<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — |
| → Output State | S09 shown, start control enabled | Start enabled, nothing started | PRECHECK, no service and no recognizer started | — | Foreground again | Process in the foreground again |

###### 3.1.3.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_007

#### Sequence: LD_LivePrecheck_UC_002_SQ_007 — Refuse to start the microphone service from the background   (Scenario: LD_LivePrecheck_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=ChecklistEvaluator · P6=DeviceStatusMonitor · P7=ProcessLifecycle
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; DeviceStatusMonitor = Mic permission granted, app visible; ProcessLifecycle = Process in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and queue the start in the ViewModel scope (internal) | — | self |  | main-safe |
| 2 | User | ProcessLifecycle | press Home and leave the app before the start is processed | — | async |  | Trigger: Touch; the process goes to the background; thread=Main |
| 3 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | the queued start runs while the app is not visible; the work moves to Dispatchers.Default |
| 3.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe |
| 3.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | STOPPED |
| 3.2 | LiveEngine | LiveEngine | Refuse the start: the app is not in the foreground, no service and no recognizer starts (internal) | — | self |  | LiveStartError NotForeground (C-3); the phase stays PRECHECK; Output: LiveEngine = PRECHECK, no service and no recognizer started |
| 4 | PreLiveViewModel | PreLiveViewModel | Receive the failure NotForeground, clear busy and keep the start control enabled (internal) | — | self |  | no message; the user is not in the app |
| 5 | ProcessLifecycle | DeviceStatusMonitor | DefaultLifecycleObserver.onStart(owner) | LifecycleOwner → Unit | async |  | 1 s budget starts; thread=Main |
| 5.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED; Output: ProcessLifecycle = Process in the foreground again |
| 5.2 | DeviceStatusMonitor | PreLiveViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | foreground = true; Output: DeviceStatusMonitor = Foreground again |
| 5.2.1 | PreLiveViewModel | ChecklistEvaluator | ChecklistEvaluator.evaluate(snapshot, micTest, dictVersion) | DeviceSnapshot, MicTestResult?, Int → ChecklistResult | sync |  | pure |
| 5.2.2 | PreLiveViewModel | PreLiveViewModel | Build PreLiveUiState: start control enabled (internal) | — | self |  |  |
| 5.2.3 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; within 1 s of the return; Output: PreLiveScreen = S09 shown, start control enabled; Output: PreLiveViewModel = Start enabled, nothing started |

##### 3.1.3.4.2 Stay in PRECHECK When No ASR Engine Can Start

###### 3.1.3.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_LivePrecheck_UC_002_SC_EXCEPTION_002<br>
**Sequence ID:** LD_LivePrecheck_UC_002_SQ_008<br>
**Description:** The user taps "Bắt đầu Live" on a device with no available engine; the session stays PRECHECK, a message is shown and the offer to continue with the fixed-pace scroll mode is displayed by PreLiveViewModel (A-SP-46). Trigger: Touch

| Step | PreLiveScreen | PreLiveViewModel | LiveEngine | DeviceStatusMonitor | AsrEngine | SpeechRecognizerAdapter | SherpaOnnxAdapter | SpeechRecognizer | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Screen S09 shown, start control enabled | Checklist shown, no item failed | PRECHECK | Mic permission granted, app in the foreground | Stopped, no engine available | On-device recognizer unavailable | Model files absent | On-device recognizer unavailable | — |
| 1. tap "Bắt đầu Live" on S09 | tap "Bắt đầu Live" on S09<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Set busy and keep the list of overridden items, empty here (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Call LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | Receive LiveEngine.startLive<br>*Interface: LiveEngine.startLive* | — | — | — | — | — | — |
| ↳ | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — |
| ↳ | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | Receive SpeechRecognizerAdapter.isAvailable<br>*Interface: SpeechRecognizerAdapter.isAvailable* | — | — | — |
| ↳ | — | — | — | — | — | Call SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — | Receive SpeechRecognizer.isOnDeviceRecognitionAvailable<br>*Interface: SpeechRecognizer.isOnDeviceRecognitionAvailable* | — |
| ↳ | — | — | — | — | Call SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | — | Receive SherpaOnnxAdapter.isAvailable<br>*Interface: SherpaOnnxAdapter.isAvailable* | — | — |
| ↳ | — | — | — | — | Publish the state FAILED and return the failure NoAsrEngine: no engine can start (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | Return the failure NoAsrEngine and keep the phase PRECHECK (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the failure, clear busy, set the no-engine message and the offer of the fixed-pace scroll mode (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Receive PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | Publish PreLiveViewModel.uiState<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — | — |
| 2. tap the offer to continue with the fixed-pace scroll mode | tap the offer to continue with the fixed-pace scroll mode<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Call LiveEngine.startLiveWithoutAsr<br>*Interface: LiveEngine.startLiveWithoutAsr* | Receive LiveEngine.startLiveWithoutAsr<br>*Interface: LiveEngine.startLiveWithoutAsr* | — | — | — | — | — | — |
| ↳ | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — |
| ↳ | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | Skip the recognizer start: no recognizer exists (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Message and the offer of the fixed-pace scroll mode shown | Message and offer state kept | LIVE without a recognizer | — | FAILED, 0 engines started | Not used | Not used | — | — |

###### 3.1.3.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LivePrecheck_UC_002_SQ_008

#### Sequence: LD_LivePrecheck_UC_002_SQ_008 — Stay in PRECHECK when no ASR engine can start   (Scenario: LD_LivePrecheck_UC_002_SC_EXCEPTION_002)
Participants: P1=User · P2=PreLiveScreen · P3=PreLiveViewModel · P4=LiveEngine · P5=DeviceStatusMonitor · P6=AsrEngine · P7=SpeechRecognizerAdapter · P8=SherpaOnnxAdapter · P9=SpeechRecognizer · P10=ProcessLifecycle
Input States: PreLiveScreen = Screen S09 shown, start control enabled; PreLiveViewModel = Checklist shown, no item failed; LiveEngine = PRECHECK; AsrEngine = Stopped, no engine available; SpeechRecognizerAdapter = On-device recognizer unavailable; SherpaOnnxAdapter = Model files absent; SpeechRecognizer = On-device recognizer unavailable; DeviceStatusMonitor = Mic permission granted, app in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PreLiveScreen | tap "Bắt đầu Live" on S09 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent StartLive; thread=Main |
| 1.1.1 | PreLiveViewModel | PreLiveViewModel | Set busy and keep the list of overridden items, empty here (internal) | — | self |  | main-safe |
| 1.1.2 | PreLiveViewModel | LiveEngine | LiveEngine.startLive(sessionId, overridden) | String, List<ChecklistItemId> → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default; the overridden items are kept for the log |
| 1.1.2.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe |
| 1.1.2.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 1.1.2.2 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | 0 network requests; no engine is started |
| 1.1.2.2.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.isAvailable() | — → Boolean | sync |  |  |
| 1.1.2.2.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.isOnDeviceRecognitionAvailable(context) | Context → Boolean | sync |  | API 33+ (A-F10-121); Output: SpeechRecognizerAdapter = Not used |
| 1.1.2.2.2 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.isAvailable() | — → Boolean | sync |  | Output: SherpaOnnxAdapter = Not used |
| 1.1.2.2.3 | AsrEngine | AsrEngine | Publish the state FAILED and return the failure NoAsrEngine: no engine can start (internal) | — | self |  | no network recognition is used; Output: AsrEngine = FAILED, 0 engines started |
| 1.1.2.3 | LiveEngine | LiveEngine | Return the failure NoAsrEngine and keep the phase PRECHECK (internal) | — | self |  | no run record, no service, no audio change; Output: LiveEngine = PRECHECK |
| 1.1.3 | PreLiveViewModel | PreLiveViewModel | Receive the failure, clear busy, set the no-engine message and the offer of the fixed-pace scroll mode (internal) | — | self |  | A-SP-46: PreLiveViewModel makes the offer on S09 because F07 does not run before LIVE |
| 1.1.4 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.uiState() | — → PreLiveUiState | async |  | thread=Main; keys no_engine and fixed_pace_offer (A-F10-232); Output: PreLiveScreen = Message and the offer of the fixed-pace scroll mode shown; Output: PreLiveViewModel = Message and offer state kept |
| 2 | User | PreLiveScreen | tap the offer to continue with the fixed-pace scroll mode | — | async | alt [the user accepts the offer] | Trigger: Touch; thread=Main; the session then starts without a recognizer (A-SP-46, A-F10-210) |
| 2.1 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent ChooseFixedPace; thread=Main |
| 2.1.1 | PreLiveViewModel | LiveEngine | LiveEngine.startLiveWithoutAsr(sessionId, overridden) | String, List<ChecklistItemId> → Result<Unit> | sync |  | main-safe; the work moves to Dispatchers.Default |
| 2.1.1.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; the foreground check comes first (C-3) |
| 2.1.1.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2.1.1.2 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 3 to 16 only; run record, service start, audio focus, arming of the Guardian, teleprompter and clock; TeleprompterEngine.start finds AsrEngine.state FAILED and begins in TIMER_FALLBACK |
| 2.1.1.3 | LiveEngine | LiveEngine | Skip the recognizer start: no recognizer exists (internal) | — | self |  | the phase written is LIVE, never FALLBACK (A-SP-46) |
| 2.1.1.4 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 19 to 27 only; phase LIVE, the Free-limit job and S10 as in the main sequence; Output: LiveEngine = LIVE without a recognizer |
| 2.2 | — | — | — | — | — | end |  |

---

### 3.1.4 LiveInterruption – Pause on Audio Interruption

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveInterruption_UC_001<br>
**Description:** The SW shall move the session from LIVE to PAUSED_INTERRUPTED and shall show the banner "Mất micro" when an incoming call, an audio focus loss, a headset change or a microphone taken by another app interrupts the microphone, while the director clock keeps running.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Pause When the Microphone Is Lost

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LiveInterruption_UC_001_SQ_001<br>
**Description:** An incoming call takes the audio focus while the session is LIVE; the session becomes PAUSED_INTERRUPTED, the banner "Mất micro" appears and the director clock keeps running. Trigger: System

| Step | LiveScreen | LiveViewModel | LiveEngine | InterruptionHandler | GuardianEngine | TeleprompterEngine | DirectorClock | AudioFocusMonitor | AsrEngine | SherpaOnnxAdapter | SessionRepository | AudioRecord | AudioManager | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, no banner | Collectors registered | LIVE | Watching, no resource lost | Armed | Following the voice | Running, elapsed 10 minutes 00 seconds | Focus held, tracking the signals | Running, delivering text | Offline engine decoding | Phase LIVE | — | Focus held by the app | — |
| 1. an incoming call starts and the system takes the audio foc | — | — | — | — | — | — | — | — | — | — | — | — | an incoming call starts and the system takes the audio focus<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | — | — | — | Receive OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | — | — | — | — | Call OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | — |
| ↳ | — | — | — | — | — | — | — | Convert the operating-system event into the signal FOCUS lost (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | Publish AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | — | — | — |
| ↳ | — | — | — | Add FOCUS to the set of lost resources (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — | Receive AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Call SherpaOnnxAdapter.stop<br>*Interface: SherpaOnnxAdapter.stop* | Receive SherpaOnnxAdapter.stop<br>*Interface: SherpaOnnxAdapter.stop* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call AudioRecord.release<br>*Interface: AudioRecord.release* | — | Receive AudioRecord.release<br>*Interface: AudioRecord.release* | — | — |
| ↳ | — | — | Receive InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | Publish InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — |
| ↳ | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* |
| ↳ | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | Receive LiveEngine.state<br>*Interface: LiveEngine.state* | Publish LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build LiveUiState: banner "Mất micro" shown (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | Publish LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S10 shown with the banner "Mất micro" | Banner "Mất micro" composed | PAUSED_INTERRUPTED | Watching, the resource lost | Paused | Position kept in memory | Running, elapsed keeps counting | Signal FOCUS lost published | Stopped, no text delivered | Decoding stopped | Phase PAUSED_INTERRUPTED | — | — | PAUSED_INTERRUPTED published |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_001_SQ_001

#### Sequence: LD_LiveInterruption_UC_001_SQ_001 — Pause when the microphone is lost   (Scenario: LD_LiveInterruption_UC_001_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=LiveViewModel · P4=LiveEngine · P5=InterruptionHandler · P6=GuardianEngine · P7=TeleprompterEngine · P8=DirectorClock · P9=AudioFocusMonitor · P10=AsrEngine · P11=SherpaOnnxAdapter · P12=SessionRepository · P13=AudioRecord · P14=AudioManager · P15=LiveStateHolder
Input States: LiveEngine = LIVE; InterruptionHandler = Watching, no resource lost; AsrEngine = Running, delivering text; DirectorClock = Running, elapsed 10 minutes 00 seconds; LiveViewModel = Collectors registered; LiveScreen = S10 shown, no banner; AudioFocusMonitor = Focus held, tracking the signals; AudioManager = Focus held by the app; SessionRepository = Phase LIVE; GuardianEngine = Armed; TeleprompterEngine = Following the voice; SherpaOnnxAdapter = Offline engine decoding
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AudioManager | an incoming call starts and the system takes the audio focus | — | async |  | Trigger: System; the microphone is taken by the phone call; thread=Main |
| 1.1 | AudioManager | AudioFocusMonitor | OnAudioFocusChangeListener.onAudioFocusChange(focusChange) | Int → Unit | async |  | AUDIOFOCUS_LOSS_TRANSIENT; thread=Main |
| 1.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal FOCUS lost (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 1.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(FOCUS, lost = true); thread=Main to Dispatchers.Default; Output: AudioFocusMonitor = Signal FOCUS lost published |
| 1.1.2.1 | InterruptionHandler | InterruptionHandler | Add FOCUS to the set of lost resources (internal) | — | self |  | lost resources before: none |
| 1.1.2.2 | InterruptionHandler | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | stops the delivery of text; the foreground service keeps running |
| 1.1.2.2.1 | AsrEngine | SherpaOnnxAdapter | SherpaOnnxAdapter.stop() | — → Unit | sync |  | the offline engine was running; Output: AsrEngine = Stopped, no text delivered |
| 1.1.2.2.1.1 | SherpaOnnxAdapter | AudioRecord | AudioRecord.release() | — → Unit | sync |  | 0 bytes of audio stored; Output: SherpaOnnxAdapter = Decoding stopped |
| 1.1.2.3 | InterruptionHandler | LiveEngine | InterruptionHandler.requests() | — → InterruptionRequest | async |  | Pause(lost = the set above) within 1 s of the detection; the same request is sent from PAUSED_MANUAL (edge PAUSED_MANUAL to PAUSED_INTERRUPTED, A-F10-205); the handler never calls LiveEngine (A-SP-48); thread=Dispatchers.Default; Output: InterruptionHandler = Watching, the resource lost |
| 1.1.2.3.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | LIVE to PAUSED_INTERRUPTED; allowed by the transition rows (Q-des-F10-01); Output: SessionRepository = Phase PAUSED_INTERRUPTED |
| 1.1.2.3.2 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase PAUSED_INTERRUPTED published after it was written; Output: LiveStateHolder = PAUSED_INTERRUPTED published; Output: LiveEngine = PAUSED_INTERRUPTED |
| 1.1.2.3.2.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the Guardian pauses while the phase is PAUSED_INTERRUPTED; Output: GuardianEngine = Paused |
| 1.1.2.3.2.2 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the position is kept in memory; Output: TeleprompterEngine = Position kept in memory |
| 1.1.2.3.2.3 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the clock keeps counting and is not reset; Output: DirectorClock = Running, elapsed keeps counting |
| 1.1.2.3.3 | LiveEngine | LiveViewModel | LiveEngine.state() | — → LiveSessionState | async |  | thread=Main |
| 1.1.2.3.3.1 | LiveViewModel | LiveViewModel | Build LiveUiState: banner "Mất micro" shown (internal) | — | self |  |  |
| 1.1.2.3.3.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main; Output: LiveViewModel = Banner "Mất micro" composed; Output: LiveScreen = S10 shown with the banner "Mất micro" |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Pause When the Headset Is Plugged In or Unplugged

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveInterruption_UC_001_SQ_002<br>
**Description:** The headset used as the audio input is unplugged while the session is LIVE; the session pauses with the banner "Mất micro" and the recognizer restarts on the built-in microphone. Trigger: System

| Step | LiveScreen | LiveViewModel | LiveEngine | InterruptionHandler | GuardianEngine | TeleprompterEngine | DirectorClock | AudioFocusMonitor | AsrEngine | SessionRepository | AudioManager | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, no banner | Collectors registered | LIVE | Watching, no resource lost | Armed | Following the voice | Running, elapsed 10 minutes 00 seconds | Focus held, tracking the signals | Running, delivering text | Phase LIVE | Audio input = headset | — |
| 1. the user unplugs the headset that is the audio input | — | — | — | — | — | — | — | — | — | — | the user unplugs the headset that is the audio input<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | — | — | — | Receive AudioDeviceCallback.onAudioDevicesRemoved<br>*Interface: AudioDeviceCallback.onAudioDevicesRemoved* | — | — | Call AudioDeviceCallback.onAudioDevicesRemoved<br>*Interface: AudioDeviceCallback.onAudioDevicesRemoved* | — |
| ↳ | — | — | — | — | — | — | — | Convert the operating-system event into the signal ROUTE lost (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | Publish AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | — |
| ↳ | — | — | — | Add ROUTE to the set of lost resources (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — | Receive AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — |
| ↳ | — | — | Receive InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | Publish InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — |
| ↳ | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* |
| ↳ | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* |
| ↳ | — | Receive LiveEngine.state<br>*Interface: LiveEngine.state* | Publish LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build LiveUiState: banner "Mất micro" shown (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | Publish LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| 2. the platform reports the new active audio input | — | — | — | — | — | — | — | — | — | — | the platform reports the new active audio input<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | — | — | — | Receive AudioDeviceCallback.onAudioDevicesAdded<br>*Interface: AudioDeviceCallback.onAudioDevicesAdded* | — | — | Call AudioDeviceCallback.onAudioDevicesAdded<br>*Interface: AudioDeviceCallback.onAudioDevicesAdded* | — |
| ↳ | — | — | — | — | — | — | — | Convert the operating-system event into the signal ROUTE returned (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | Publish AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | — |
| → Output State | S10 shown without the banner | Banner removed | PAUSED_INTERRUPTED | Watching, no resource lost after the return | Armed again | Following the voice | Running, elapsed keeps counting | Signals ROUTE lost then returned | Running on the built-in microphone | Phase PAUSED_INTERRUPTED | — | PAUSED_INTERRUPTED published |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_001_SQ_002

#### Sequence: LD_LiveInterruption_UC_001_SQ_002 — Pause when the headset is plugged in or unplugged   (Scenario: LD_LiveInterruption_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=LiveViewModel · P4=LiveEngine · P5=InterruptionHandler · P6=GuardianEngine · P7=TeleprompterEngine · P8=DirectorClock · P9=AudioFocusMonitor · P10=AsrEngine · P11=SessionRepository · P12=AudioManager · P13=LiveStateHolder
Input States: LiveEngine = LIVE; InterruptionHandler = Watching, no resource lost; AsrEngine = Running, delivering text; DirectorClock = Running, elapsed 10 minutes 00 seconds; LiveViewModel = Collectors registered; LiveScreen = S10 shown, no banner; AudioFocusMonitor = Focus held, tracking the signals; AudioManager = Audio input = headset; SessionRepository = Phase LIVE; GuardianEngine = Armed; TeleprompterEngine = Following the voice
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AudioManager | the user unplugs the headset that is the audio input | — | async |  | Trigger: System; audio input changes to the built-in microphone; the plug-in of a headset behaves the same with the roles reversed; thread=Main |
| 1.1 | AudioManager | AudioFocusMonitor | AudioDeviceCallback.onAudioDevicesRemoved(removedDevices) | Array<AudioDeviceInfo> → Unit | async |  | thread=Main |
| 1.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal ROUTE lost (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 1.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(ROUTE, lost = true); thread=Main to Dispatchers.Default |
| 1.1.2.1 | InterruptionHandler | InterruptionHandler | Add ROUTE to the set of lost resources (internal) | — | self |  | lost resources before: none |
| 1.1.2.2 | InterruptionHandler | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | stops the delivery of text; the foreground service keeps running; Output: AsrEngine = Running on the built-in microphone |
| 1.1.2.3 | InterruptionHandler | LiveEngine | InterruptionHandler.requests() | — → InterruptionRequest | async |  | Pause(lost = the set above) within 1 s of the detection; the same request is sent from PAUSED_MANUAL (edge PAUSED_MANUAL to PAUSED_INTERRUPTED, A-F10-205); the handler never calls LiveEngine (A-SP-48); thread=Dispatchers.Default; Output: InterruptionHandler = Watching, the resource lost |
| 1.1.2.3.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | LIVE to PAUSED_INTERRUPTED; allowed by the transition rows (Q-des-F10-01); Output: SessionRepository = Phase PAUSED_INTERRUPTED |
| 1.1.2.3.2 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase PAUSED_INTERRUPTED published after it was written; Output: LiveStateHolder = PAUSED_INTERRUPTED published; Output: LiveEngine = PAUSED_INTERRUPTED |
| 1.1.2.3.2.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the Guardian pauses while the phase is PAUSED_INTERRUPTED; Output: GuardianEngine = Armed again |
| 1.1.2.3.2.2 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the position is kept in memory; Output: TeleprompterEngine = Following the voice |
| 1.1.2.3.2.3 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the clock keeps counting and is not reset; Output: DirectorClock = Running, elapsed keeps counting |
| 1.1.2.3.3 | LiveEngine | LiveViewModel | LiveEngine.state() | — → LiveSessionState | async |  | thread=Main |
| 1.1.2.3.3.1 | LiveViewModel | LiveViewModel | Build LiveUiState: banner "Mất micro" shown (internal) | — | self |  |  |
| 1.1.2.3.3.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main; Output: LiveViewModel = Banner removed; Output: LiveScreen = S10 shown without the banner |
| 2 | System | AudioManager | the platform reports the new active audio input | — | async |  | Trigger: System; the built-in microphone is ready at once; thread=Main |
| 2.1 | AudioManager | AudioFocusMonitor | AudioDeviceCallback.onAudioDevicesAdded(addedDevices) | Array<AudioDeviceInfo> → Unit | async |  | thread=Main |
| 2.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal ROUTE returned (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 2.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(ROUTE, lost = false); thread=Main to Dispatchers.Default; Output: AudioFocusMonitor = Signals ROUTE lost then returned; Output: InterruptionHandler = Watching, no resource lost after the return |
| 3 | — | — | — | — | — | ref [LD_LiveInterruption_UC_002_SQ_001] | restart of the recognizer on the new input within 2 s and return to LIVE as in the main sequence of LD_LiveInterruption_UC_002 |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 LiveInterruption – Recover ASR After Interruption or ASR Error

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveInterruption_UC_002<br>
**Description:** The SW shall restart the ASR engine within 2 seconds when the lost microphone resource returns or after a recoverable ASR error, and shall return the session to LIVE, so that ASR is inactive for no more than 1% of a session.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Restart ASR Within 2 Seconds When the Resource Returns

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_LiveInterruption_UC_002_SQ_001<br>
**Description:** The call ends and the audio focus returns; the recognizer restarts within 2 seconds, the session returns to LIVE, the banner is removed and the director clock is not reset. Trigger: System

| Step | LiveScreen | LiveViewModel | LiveEngine | InterruptionHandler | GuardianEngine | TeleprompterEngine | DirectorClock | AudioFocusMonitor | AsrEngine | SessionRepository | LiveStateHolder | AudioManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown with the banner "Mất micro" | Banner composed | PAUSED_INTERRUPTED | Watching, FOCUS lost | Paused | Position kept in memory | Running, elapsed 10 minutes 30 seconds | Focus lost | Stopped | Phase PAUSED_INTERRUPTED | — | Call ended |
| 1. the call ends and the system gives the audio focus back | — | — | — | — | — | — | — | — | — | — | — | the call ends and the system gives the audio focus back<br>*Interface: Not needed* |
| ↳ | — | — | — | — | — | — | — | Receive OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | — | — | — | Publish OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* |
| ↳ | — | — | — | — | — | — | — | Convert the operating-system event into the signal FOCUS returned (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | Publish AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — | — |
| ↳ | — | — | — | Remove FOCUS from the set of lost resources, which is now empty (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 2. Call LiveStateReader.state | — | — | — | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| 3. Check the session phase | — | — | — | Check the session phase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Do not restart the recognizer and ignore the ASR state IDLE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 4. Call AsrEngine.start | — | — | — | Call AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — |
| ↳ | — | — | — | — | — | Receive AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | Publish AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — |
| 5. Publish InterruptionHandler.requests | — | — | Receive InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | Publish InterruptionHandler.requests<br>*Interface: InterruptionHandler.requests* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — |
| ↳ | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — |
| ↳ | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| ↳ | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| ↳ | — | — | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | Publish LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| ↳ | — | Receive LiveEngine.state<br>*Interface: LiveEngine.state* | Publish LiveEngine.state<br>*Interface: LiveEngine.state* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Build LiveUiState: banner "Mất micro" removed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | Publish LiveViewModel.uiState<br>*Interface: LiveViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | S10 shown without the banner | Banner removed | LIVE | Watching, no resource lost | Armed again | Following the voice | Running, not reset | Signal FOCUS returned published | Running, delivering text | Phase LIVE | LIVE published | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_002_SQ_001

#### Sequence: LD_LiveInterruption_UC_002_SQ_001 — Restart ASR within 2 seconds when the resource returns   (Scenario: LD_LiveInterruption_UC_002_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=LiveViewModel · P4=LiveEngine · P5=InterruptionHandler · P6=GuardianEngine · P7=TeleprompterEngine · P8=DirectorClock · P9=AudioFocusMonitor · P10=AsrEngine · P11=SessionRepository · P12=LiveStateHolder · P13=AudioManager
Input States: LiveEngine = PAUSED_INTERRUPTED; InterruptionHandler = Watching, FOCUS lost; AsrEngine = Stopped; DirectorClock = Running, elapsed 10 minutes 30 seconds; AudioFocusMonitor = Focus lost; AudioManager = Call ended; SessionRepository = Phase PAUSED_INTERRUPTED; LiveViewModel = Banner composed; LiveScreen = S10 shown with the banner "Mất micro"; GuardianEngine = Paused; TeleprompterEngine = Position kept in memory
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AudioManager | the call ends and the system gives the audio focus back | — | async |  | Trigger: System; the microphone is available to the app again; thread=Main |
| 1.1 | AudioManager | AudioFocusMonitor | OnAudioFocusChangeListener.onAudioFocusChange(focusChange) | Int → Unit | async |  | AUDIOFOCUS_GAIN; thread=Main |
| 1.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal FOCUS returned (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 1.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(FOCUS, lost = false); thread=Main to Dispatchers.Default; Output: AudioFocusMonitor = Signal FOCUS returned published |
| 1.1.2.1 | InterruptionHandler | InterruptionHandler | Remove FOCUS from the set of lost resources, which is now empty (internal) | — | self |  | restart only when no resource is lost |
| 2 | InterruptionHandler | LiveStateHolder | LiveStateReader.state() | — → LiveSessionState | sync |  | current value of the state flow: PAUSED_INTERRUPTED, so the restart goes on (A-SP-29, A-SP-48) |
| 3 | InterruptionHandler | InterruptionHandler | Check the session phase (internal) | — | self | break [the phase is FALLBACK or ENDED] | FALLBACK means that the teleprompter mode stopped the recognizer on purpose; ENDED ends the restart loop, a manual pause does not (A-SP-55, A-SP-72, A-F10-204) |
| 3.1 | InterruptionHandler | InterruptionHandler | Do not restart the recognizer and ignore the ASR state IDLE (internal) | — | self |  | A-SP-29; not the case here |
| 3.2 | — | — | — | — | — | end |  |
| 4 | InterruptionHandler | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | ASR running again within 2 s of the return; the engine is restarted through its adapter as in the start sequence; the handler ignores the AsrError produced by its own start (A-F10-223) |
| 4.1 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | text delivered again after the restart; 0 bytes of audio stored; Output: AsrEngine = Running, delivering text |
| 5 | InterruptionHandler | LiveEngine | InterruptionHandler.requests() | — → InterruptionRequest | async |  | Resume, only after the recognizer runs; the handler never calls LiveEngine (A-SP-48); thread=Dispatchers.Default; Output: InterruptionHandler = Watching, no resource lost |
| 5.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | PAUSED_INTERRUPTED to LIVE; Output: SessionRepository = Phase LIVE |
| 5.2 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE published after it was written; Output: LiveStateHolder = LIVE published; Output: LiveEngine = LIVE |
| 5.2.1 | LiveStateHolder | GuardianEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the Guardian works again; Output: GuardianEngine = Armed again |
| 5.2.2 | LiveStateHolder | TeleprompterEngine | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the position is kept in memory; Output: TeleprompterEngine = Following the voice |
| 5.2.3 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default; the clock keeps counting and is not reset; Output: DirectorClock = Running, not reset |
| 5.3 | LiveEngine | LiveViewModel | LiveEngine.state() | — → LiveSessionState | async |  | thread=Main |
| 5.3.1 | LiveViewModel | LiveViewModel | Build LiveUiState: banner "Mất micro" removed (internal) | — | self |  |  |
| 5.3.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main; Output: LiveViewModel = Banner removed; Output: LiveScreen = S10 shown without the banner |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Restart ASR After a Recoverable ASR Error

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveInterruption_UC_002_SQ_002<br>
**Description:** The platform recognizer ends after a pause of the speaker while the session is LIVE; the recognizer restarts within 2 seconds, the session stays LIVE and the error is counted by the teleprompter. Trigger: System

| Step | InterruptionHandler | GuardianEngine | TeleprompterEngine | AsrEngine | SpeechRecognizerAdapter | LiveStateHolder | TimeSource | SpeechRecognizer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Watching, session LIVE, no error yet | Armed | Following the voice | Running, delivering text | Listening | — | Monotonic clock | Recognizer active |
| 1. the platform recognizer ends the listening after a pause o | — | — | — | — | — | — | — | the platform recognizer ends the listening after a pause of the speaker<br>*Interface: Not needed* |
| ↳ | — | — | — | — | Receive RecognitionListener.onError<br>*Interface: RecognitionListener.onError* | — | — | Publish RecognitionListener.onError<br>*Interface: RecognitionListener.onError* |
| ↳ | — | — | — | — | Classify the code: silence is the end of a recognition, not an error (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | Receive SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | Publish SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | — | — | — |
| ↳ | Receive AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | Publish AsrEngine.state<br>*Interface: AsrEngine.state* | — | — | — | — |
| 2. Call TimeSource.elapsedNanos | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — |
| 3. Call LiveStateReader.state | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — |
| 4. Check the session phase | Check the session phase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Do not restart the recognizer and ignore the ASR state IDLE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 5. Call AsrEngine.stop | Call AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | Receive AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — |
| ↳ | — | — | — | Call SpeechRecognizerAdapter.stop<br>*Interface: SpeechRecognizerAdapter.stop* | Receive SpeechRecognizerAdapter.stop<br>*Interface: SpeechRecognizerAdapter.stop* | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.stopListening<br>*Interface: SpeechRecognizer.stopListening* | — | — | Receive SpeechRecognizer.stopListening<br>*Interface: SpeechRecognizer.stopListening* |
| ↳ | — | — | — | — | Call SpeechRecognizer.destroy<br>*Interface: SpeechRecognizer.destroy* | — | — | Receive SpeechRecognizer.destroy<br>*Interface: SpeechRecognizer.destroy* |
| 6. Call AsrEngine.start | Call AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — | — |
| ↳ | — | — | — | Call SpeechRecognizerAdapter.start<br>*Interface: SpeechRecognizerAdapter.start* | Receive SpeechRecognizerAdapter.start<br>*Interface: SpeechRecognizerAdapter.start* | — | — | — |
| ↳ | — | — | — | — | Call SpeechRecognizer.startListening<br>*Interface: SpeechRecognizer.startListening* | — | — | Receive SpeechRecognizer.startListening<br>*Interface: SpeechRecognizer.startListening* |
| 7. Publish AsrEngine.partials | — | — | Receive AsrEngine.partials<br>*Interface: AsrEngine.partials* | Publish AsrEngine.partials<br>*Interface: AsrEngine.partials* | — | — | — | — |
| 8. Publish RecognitionListener.onResults | — | — | — | — | Receive RecognitionListener.onResults<br>*Interface: RecognitionListener.onResults* | — | — | Publish RecognitionListener.onResults<br>*Interface: RecognitionListener.onResults* |
| ↳ | — | — | — | Receive SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | Publish SpeechRecognizerAdapter.events<br>*Interface: SpeechRecognizerAdapter.events* | — | — | — |
| ↳ | — | — | Receive AsrEngine.finals<br>*Interface: AsrEngine.finals* | Publish AsrEngine.finals<br>*Interface: AsrEngine.finals* | — | — | — | — |
| ↳ | — | Receive AsrEngine.finals<br>*Interface: AsrEngine.finals* | — | Publish AsrEngine.finals<br>*Interface: AsrEngine.finals* | — | — | — | — |
| → Output State | Watching, session LIVE with 0 state changes | — | Following the voice | Running again, delivering text | Listening again | — | — | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_002_SQ_002

#### Sequence: LD_LiveInterruption_UC_002_SQ_002 — Restart ASR after a recoverable ASR error   (Scenario: LD_LiveInterruption_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=InterruptionHandler · P3=GuardianEngine · P4=TeleprompterEngine · P5=AsrEngine · P6=SpeechRecognizerAdapter · P7=LiveStateHolder · P8=TimeSource · P9=SpeechRecognizer
Input States: InterruptionHandler = Watching, session LIVE, no error yet; AsrEngine = Running, delivering text; SpeechRecognizerAdapter = Listening; SpeechRecognizer = Recognizer active; TimeSource = Monotonic clock; TeleprompterEngine = Following the voice; GuardianEngine = Armed; LiveEngine = LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SpeechRecognizer | the platform recognizer ends the listening after a pause of the speaker | — | async |  | Trigger: System; thread=Main |
| 1.1 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onError(error) | Int → Unit | async |  | thread=Main; ERROR_NO_MATCH or ERROR_SPEECH_TIMEOUT: the speaker was silent |
| 1.1.1 | SpeechRecognizerAdapter | SpeechRecognizerAdapter | Classify the code: silence is the end of a recognition, not an error (internal) | — | self |  | the adapter publishes the end of the recognition and no AsrError, so F07 does not count it toward the three errors of 60 s (A-F10-223) |
| 1.1.2 | SpeechRecognizerAdapter | AsrEngine | SpeechRecognizerAdapter.events() | — → AsrEvent | async |  | AsrEvent Ended; thread=Main to Dispatchers.Default |
| 1.1.2.1 | AsrEngine | InterruptionHandler | AsrEngine.state() | — → AsrState | async |  | thread=Dispatchers.Default; AsrState IDLE while the phase is LIVE: the recognizer must be started again; a real error (any other code) arrives on `AsrEngine.errors` instead |
| 2 | InterruptionHandler | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | time of the end, to check the restart within 2 s |
| 3 | InterruptionHandler | LiveStateHolder | LiveStateReader.state() | — → LiveSessionState | sync |  | current value of the state flow: LIVE, so the restart goes on (A-SP-29, A-SP-48) |
| 4 | InterruptionHandler | InterruptionHandler | Check the session phase (internal) | — | self | break [the phase is FALLBACK or ENDED] | FALLBACK means that the teleprompter mode stopped the recognizer on purpose (A-SP-55); the same steps restart the recognizer in PAUSED_MANUAL (A-SP-72) |
| 4.1 | InterruptionHandler | InterruptionHandler | Do not restart the recognizer and ignore the ASR state IDLE (internal) | — | self |  | A-SP-29; not the case here |
| 4.2 | — | — | — | — | — | end |  |
| 5 | InterruptionHandler | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | releases the platform recognizer |
| 5.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.stop() | — → Unit | sync |  | thread=Main |
| 5.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.stopListening() | — → Unit | sync |  | the recognition already ended after the pause |
| 5.1.2 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.destroy() | — → Unit | sync |  | a new recognizer is created by the restart |
| 6 | InterruptionHandler | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | ASR running again within 2 s of the end; the adapter starts a new recognition; Output: InterruptionHandler = Watching, session LIVE with 0 state changes |
| 6.1 | AsrEngine | SpeechRecognizerAdapter | SpeechRecognizerAdapter.start(config) | AsrConfig → Result<Unit> | sync |  | on the main thread of the adapter |
| 6.1.1 | SpeechRecognizerAdapter | SpeechRecognizer | SpeechRecognizer.startListening(recognizerIntent) | Intent → Unit | sync |  | the intent carries EXTRA_LANGUAGE_MODEL = LANGUAGE_MODEL_FREE_FORM, EXTRA_LANGUAGE = vi-VN, EXTRA_PARTIAL_RESULTS = true and EXTRA_PREFER_OFFLINE = true (A-F10-214); media stream already muted |
| 7 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | text delivered again after the restart; 0 bytes of audio stored |
| 8 | SpeechRecognizer | SpeechRecognizerAdapter | RecognitionListener.onResults(results) | Bundle → Unit | async |  | thread=Main |
| 8.1 | SpeechRecognizerAdapter | AsrEngine | SpeechRecognizerAdapter.events() | — → AsrEvent | async |  | thread=Main to Dispatchers.Default; Output: SpeechRecognizerAdapter = Listening again |
| 8.1.1 | AsrEngine | TeleprompterEngine | AsrEngine.finals() | — → AsrFinal | async |  | consumed by F07; Output: TeleprompterEngine = Following the voice |
| 8.1.2 | AsrEngine | GuardianEngine | AsrEngine.finals() | — → AsrFinal | async |  | consumed by F08; Output: AsrEngine = Running again, delivering text |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Stay Paused Until the Last Lost Resource Returns

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_LiveInterruption_UC_002_SQ_003<br>
**Description:** Two interruptions are active; when the call ends the microphone is still held by another app, so the session stays paused, and only the return of the last resource restarts the recognizer. Trigger: System

| Step | InterruptionHandler | AudioFocusMonitor | AudioManager |
| --- | --- | --- | --- |
| Input State | Watching, session PAUSED_INTERRUPTED, FOCUS and MIC_TAKEN lost, recognizer stopped | Two resources lost | Call ended, microphone still held by another app |
| 1. The call ends, the microphone is still held | — | 1. Report the return of the focus<br>2. Convert the operating-system event into the signal FOCUS returned (internal)<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | Receive the return of the audio focus<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* |
| ↳ | 1. Stream the loss and the return of a resource from the operating-system signals only<br>2. Remove FOCUS, MIC_TAKEN remains lost: keep the pause and make 0 restart attempts (internal)<br>*Interface: AudioFocusMonitor.signals* | Publish the signal: FOCUS returned<br>*Interface: AudioFocusMonitor.signals* | — |
| 2. The other app releases the microphone | — | 1. Report that the microphone is free<br>2. Convert the operating-system event into the signal MIC_TAKEN returned (internal)<br>*Interface: AudioRecordingCallback.onRecordingConfigChanged* | Receive the change of the active recording configurations<br>*Interface: AudioRecordingCallback.onRecordingConfigChanged* |
| ↳ | 1. Stream the loss and the return of a resource from the operating-system signals only<br>2. Remove MIC_TAKEN: no resource is lost any more (internal)<br>*Interface: AudioFocusMonitor.signals* | Publish the signal: MIC_TAKEN returned<br>*Interface: AudioFocusMonitor.signals* | — |
| → Output State | Watching, no resource lost, restart within 2 s after the last return | Two signals returned | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_002_SQ_003

#### Sequence: LD_LiveInterruption_UC_002_SQ_003 — Stay paused until the last lost resource returns   (Scenario: LD_LiveInterruption_UC_002_SC_EDGE_001)
Participants: P1=System · P2=InterruptionHandler · P3=AudioFocusMonitor · P4=AudioManager
Input States: InterruptionHandler = Watching, session PAUSED_INTERRUPTED, FOCUS and MIC_TAKEN lost, recognizer stopped; AudioFocusMonitor = Two resources lost; AudioManager = Call ended, microphone still held by another app
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AudioManager | the call ends and the system gives the audio focus back | — | async |  | Trigger: System; the microphone is still held by another app; thread=Main |
| 1.1 | AudioManager | AudioFocusMonitor | OnAudioFocusChangeListener.onAudioFocusChange(focusChange) | Int → Unit | async |  | AUDIOFOCUS_GAIN; thread=Main |
| 1.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal FOCUS returned (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 1.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(FOCUS, lost = false); thread=Main to Dispatchers.Default |
| 1.1.2.1 | InterruptionHandler | InterruptionHandler | Remove FOCUS, MIC_TAKEN remains lost: keep the pause and make 0 restart attempts (internal) | — | self |  | lost resources = 1; the banner "Mất micro" stays |
| 2 | System | AudioManager | the other app releases the microphone | — | async |  | Trigger: System; the active recording configurations change; thread=Main |
| 2.1 | AudioManager | AudioFocusMonitor | AudioRecordingCallback.onRecordingConfigChanged(configs) | List<AudioRecordingConfiguration> → Unit | async |  | API not verified (A-F10-122); thread=Main |
| 2.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal MIC_TAKEN returned (internal) | — | self |  | only operating-system signals; no data of another app is read (C-4) |
| 2.1.2 | AudioFocusMonitor | InterruptionHandler | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(MIC_TAKEN, lost = false); thread=Main to Dispatchers.Default; Output: AudioFocusMonitor = Two signals returned |
| 2.1.2.1 | InterruptionHandler | InterruptionHandler | Remove MIC_TAKEN: no resource is lost any more (internal) | — | self |  | restart within 2 s after the last resource returns; Output: InterruptionHandler = Watching, no resource lost, restart within 2 s after the last return |
| 3 | — | — | — | — | — | ref [LD_LiveInterruption_UC_002_SQ_001] | Steps 4 to 5 only; restart of the recognizer and return to LIVE as in the main sequence, from the restart onward |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Keep Paused and Retry When the ASR Restart Fails

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveInterruption_UC_002_SQ_004<br>
**Description:** The microphone is available again but the engine fails to start; the session stays PAUSED_INTERRUPTED, one log entry is written per failed start, the start is retried every 2 seconds and the fixed-pace offer is shown by the teleprompter pane of F07 after 3 errors within 60 seconds (A-SP-29). Trigger: System

| Step | InterruptionHandler | TeleprompterEngine | AsrEngine | TechLogStore | LiveStateHolder | TimeSource |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Watching, session PAUSED_INTERRUPTED, no resource lost, 0 failed starts | Following the voice, 0 errors counted, no offer shown | Stopped | No start failure logged | PAUSED_INTERRUPTED, not FALLBACK | Monotonic clock |
| 1. the last lost resource returned and the restart of the rec | the last lost resource returned and the restart of the recognizer begins<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| ↳ | Call AsrEngine.start<br>*Interface: AsrEngine.start* | — | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — |
| ↳ | — | Receive AsrEngine.errors<br>*Interface: AsrEngine.errors* | Publish AsrEngine.errors<br>*Interface: AsrEngine.errors* | — | — | — |
| ↳ | — | Count the error: 1 error in the last 60 seconds, fewer than 3 (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — |
| ↳ | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* |
| ↳ | Wait 2 seconds and try to start the recognizer again (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | — |
| ↳ | Check the session phase (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Stop the loop and ignore the ASR state IDLE (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call AsrEngine.start<br>*Interface: AsrEngine.start* | — | Receive AsrEngine.start<br>*Interface: AsrEngine.start* | — | — | — |
| ↳ | — | Receive AsrEngine.errors<br>*Interface: AsrEngine.errors* | Publish AsrEngine.errors<br>*Interface: AsrEngine.errors* | — | — | — |
| ↳ | — | Count the errors: 3 errors in the last 60 seconds (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Show the fixed-pace offer on the teleprompter pane of S10 (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — |
| ↳ | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | Retrying every 2 s, session stays PAUSED_INTERRUPTED | 3 errors counted, offer shown on the pane of S10, no phase change | Stopped, retrying | One log line per failed start | PAUSED_INTERRUPTED, never LIVE while the recognizer is stopped | — |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_002_SQ_004

#### Sequence: LD_LiveInterruption_UC_002_SQ_004 — Keep paused and retry when the ASR restart fails   (Scenario: LD_LiveInterruption_UC_002_SC_EXCEPTION_001)
Participants: P1=System · P2=InterruptionHandler · P3=TeleprompterEngine · P4=AsrEngine · P5=TechLogStore · P6=LiveStateHolder · P7=TimeSource
Input States: InterruptionHandler = Watching, session PAUSED_INTERRUPTED, no resource lost, 0 failed starts; TeleprompterEngine = Following the voice, 0 errors counted, no offer shown; TechLogStore = No start failure logged; AsrEngine = Stopped; LiveStateHolder = PAUSED_INTERRUPTED, not FALLBACK; LiveEngine = PAUSED_INTERRUPTED; TimeSource = Monotonic clock
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | InterruptionHandler | the last lost resource returned and the restart of the recognizer begins | — | async |  | Trigger: System; the microphone is available but the engine start fails; thread=Dispatchers.Default |
| 1.1 | InterruptionHandler | LiveStateHolder | LiveStateReader.state() | — → LiveSessionState | sync |  | current value of the state flow: PAUSED_INTERRUPTED, not FALLBACK, so the restart goes on (A-SP-29, A-SP-48) |
| 1.2 | InterruptionHandler | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | fails: Result.failure; the phase stays PAUSED_INTERRUPTED |
| 1.2.1 | AsrEngine | TeleprompterEngine | AsrEngine.errors() | — → AsrError | async |  | the failed start is also published as an AsrError; thread=Dispatchers.Default; F07 counts it (A-SP-29); the handler ignores the errors produced by its own start so that they do not start a second loop (A-F10-223) |
| 1.2.1.1 | TeleprompterEngine | TeleprompterEngine | Count the error: 1 error in the last 60 seconds, fewer than 3 (internal) | — | self |  | no offer yet |
| 1.3 | InterruptionHandler | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source interruption-handler, message "asr start failed, attempt 1"; 1 line per failed start; no audio, no transcript |
| 1.4 | InterruptionHandler | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | stamps the attempt for the 2-second budget |
| 1.5 | InterruptionHandler | InterruptionHandler | Wait 2 seconds and try to start the recognizer again (internal) | — | self | loop [every 2 seconds while the start fails and the phase is PAUSED_INTERRUPTED] | one-shot delay between the attempts, no polling of the resources; the loop ends when a start succeeds (then Resume is requested as in LD_LiveInterruption_UC_002_SQ_001) or when the phase changes |
| 1.5.1 | InterruptionHandler | LiveStateHolder | LiveStateReader.state() | — → LiveSessionState | sync |  | each attempt reads the phase; Output: LiveStateHolder = PAUSED_INTERRUPTED, never LIVE while the recognizer is stopped |
| 1.5.2 | InterruptionHandler | InterruptionHandler | Check the session phase (internal) | — | self | break [the phase is FALLBACK or ENDED, or a resource is lost again] | the loop ends without a restart (A-SP-55, A-SP-72) |
| 1.5.2.1 | InterruptionHandler | InterruptionHandler | Stop the loop and ignore the ASR state IDLE (internal) | — | self |  | not the case here |
| 1.5.2.2 | — | — | — | — | — | end |  |
| 1.5.3 | InterruptionHandler | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | fails again: Result.failure; Output: AsrEngine = Stopped, retrying |
| 1.5.3.1 | AsrEngine | TeleprompterEngine | AsrEngine.errors() | — → AsrError | async |  | third error within 60 s; thread=Dispatchers.Default |
| 1.5.3.1.1 | TeleprompterEngine | TeleprompterEngine | Count the errors: 3 errors in the last 60 seconds (internal) | — | self | alt [3 errors within 60 seconds] |  |
| 1.5.3.1.1.1 | TeleprompterEngine | TeleprompterEngine | Show the fixed-pace offer on the teleprompter pane of S10 (internal) | — | self |  | F07 owns the offer (A-SP-29; LiveTeleprompter SAD, LD_ScrollFallback_UC_001): the offer stays until the user chooses; the session stays PAUSED_INTERRUPTED and F10 changes nothing because of it; Output: TeleprompterEngine = 3 errors counted, offer shown on the pane of S10, no phase change |
| 1.5.3.1.1.2 | — | — | — | — | — | end |  |
| 1.5.5 | InterruptionHandler | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source interruption-handler, message "asr start failed, attempt 2"; Output: TechLogStore = One log line per failed start |
| 1.5.6 | InterruptionHandler | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | stamps the attempt; Output: InterruptionHandler = Retrying every 2 s, session stays PAUSED_INTERRUPTED |
| 1.5.7 | — | — | — | — | — | end |  |

---

### 3.1.6 LiveInterruption – Restore Audio Settings When Leaving the Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveInterruption_UC_003<br>
**Description:** The SW shall restore every volume and audio mode that it changed during the session to the values recorded before the change when the session is left, including after the process was killed.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Restore Volume and Audio Mode When the Session Ends

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_LiveInterruption_UC_003_SQ_001<br>
**Description:** The session phase changes to ENDED after the platform recognizer muted the media stream; the original volume 9 and the audio mode are restored and the record is deleted. Trigger: System

| Step | LiveEngine | CheckpointStore | LifecycleDao | AudioSettingsGuard | AppDispatchers | AudioManager |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Phase ENDED committed by the end sequence | Audio backup stored | — | Backup stored, media muted | — | Media volume 0 |
| 1. the session phase changes to ENDED | the session phase changes to ENDED<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — | Receive AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — |
| ↳ | — | — | — | Call AppDispatchers.io<br>*Interface: AppDispatchers.io* | Receive AppDispatchers.io<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | Receive CheckpointStore.audioBackup<br>*Interface: CheckpointStore.audioBackup* | — | Call CheckpointStore.audioBackup<br>*Interface: CheckpointStore.audioBackup* | — | — |
| ↳ | — | Call LifecycleDao.audioBackup<br>*Interface: LifecycleDao.audioBackup* | Receive LifecycleDao.audioBackup<br>*Interface: LifecycleDao.audioBackup* | — | — | — |
| ↳ | — | — | — | Call AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* | — | Receive AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* |
| ↳ | — | Receive CheckpointStore.clearAudioBackup<br>*Interface: CheckpointStore.clearAudioBackup* | — | Call CheckpointStore.clearAudioBackup<br>*Interface: CheckpointStore.clearAudioBackup* | — | — |
| ↳ | — | Call LifecycleDao.deleteAudioBackup<br>*Interface: LifecycleDao.deleteAudioBackup* | Receive LifecycleDao.deleteAudioBackup<br>*Interface: LifecycleDao.deleteAudioBackup* | — | — | — |
| → Output State | — | No audio backup stored | — | Restored, record deleted | — | Media volume 9 of 15 |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_003_SQ_001

#### Sequence: LD_LiveInterruption_UC_003_SQ_001 — Restore volume when the session ends   (Scenario: LD_LiveInterruption_UC_003_SC_MAIN_001)
Participants: P1=System · P2=LiveEngine · P3=CheckpointStore · P4=LifecycleDao · P5=AudioSettingsGuard · P6=AppDispatchers · P7=AudioManager
Input States: LiveEngine = Phase ENDED committed by the end sequence; AudioSettingsGuard = Backup stored, media muted; CheckpointStore = Audio backup stored; AudioManager = Media volume 0
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session phase changes to ENDED | — | async |  | Trigger: System; the end itself is in LD_LiveSessionEnd_UC_001; thread=Dispatchers.Default |
| 1.1 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = false; within 1 s of ENDED |
| 1.1.1 | AudioSettingsGuard | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room runs on Dispatchers.IO |
| 1.1.2 | AudioSettingsGuard | CheckpointStore | CheckpointStore.audioBackup() | — → AudioBackup? | sync |  | thread=Dispatchers.IO |
| 1.1.2.1 | CheckpointStore | LifecycleDao | LifecycleDao.audioBackup() | — → AudioBackupEntity? | sync |  | thread=Dispatchers.IO |
| 1.1.3 | AudioSettingsGuard | AudioManager | AudioManager.setStreamVolume(streamType, index, flags) | Int, Int, Int → Unit | sync |  | STREAM_MUSIC; difference 0 steps; no UI flag; the audio mode is not restored because the app never changes it (A-F10-215); Output: AudioManager = Media volume 9 of 15 |
| 1.1.4 | AudioSettingsGuard | CheckpointStore | CheckpointStore.clearAudioBackup() | — → Result<Unit> | sync |  | 100 percent of the stored values deleted; Output: AudioSettingsGuard = Restored, record deleted |
| 1.1.4.1 | CheckpointStore | LifecycleDao | LifecycleDao.deleteAudioBackup() | — → Int | sync |  | thread=Dispatchers.IO; returns 1 row; Output: CheckpointStore = No audio backup stored |

#### 3.1.6.2 Alternate Scenario

*None defined.*

#### 3.1.6.3 Edge Scenario

*None defined.*

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Restore Audio Settings After the Process Was Killed

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveInterruption_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveInterruption_UC_003_SQ_002<br>
**Description:** The app opens after a crash that left the media stream muted; the original volume and mode are restored before the offer "Tiếp tục phiên" is shown, and the record is kept for the resume. Trigger: System

| Step | SessionListViewModel | LiveEngine | CheckpointStore | LifecycleDao | AudioSettingsGuard | AudioManager |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown, offer not displayed | Idle after the app start | Audio backup stored | — | Backup stored by the killed process | Media volume 0 left by the killed process |
| 1. the app starts after the crash and S03 asks for a recovera | the app starts after the crash and S03 asks for a recoverable session<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call LiveEngine.recoverableSession<br>*Interface: LiveEngine.recoverableSession* | Receive LiveEngine.recoverableSession<br>*Interface: LiveEngine.recoverableSession* | — | — | — | — |
| ↳ | — | Call AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — | Receive AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — |
| ↳ | — | — | Receive CheckpointStore.audioBackup<br>*Interface: CheckpointStore.audioBackup* | — | Call CheckpointStore.audioBackup<br>*Interface: CheckpointStore.audioBackup* | — |
| ↳ | — | — | Call LifecycleDao.audioBackup<br>*Interface: LifecycleDao.audioBackup* | Receive LifecycleDao.audioBackup<br>*Interface: LifecycleDao.audioBackup* | — | — |
| ↳ | — | — | — | — | Call AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* | Receive AudioManager.setStreamVolume<br>*Interface: AudioManager.setStreamVolume* |
| 3. Display the offer "Tiếp tục phiên" after the restoration c | Display the offer "Tiếp tục phiên" after the restoration completed (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Offer "Tiếp tục phiên" shown after the restoration | — | Audio backup kept until end or decline | — | Restored, record kept | Media volume 9 of 15 |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveInterruption_UC_003_SQ_002

#### Sequence: LD_LiveInterruption_UC_003_SQ_002 — Restore volume after the process was killed   (Scenario: LD_LiveInterruption_UC_003_SC_EXCEPTION_001)
Participants: P1=System · P2=SessionListViewModel · P3=LiveEngine · P4=CheckpointStore · P5=LifecycleDao · P6=AudioSettingsGuard · P7=AudioManager
Input States: SessionListViewModel = S03 shown, offer not displayed; LiveEngine = Idle after the app start; AudioSettingsGuard = Backup stored by the killed process; CheckpointStore = Audio backup stored; AudioManager = Media volume 0 left by the killed process
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionListViewModel | the app starts after the crash and S03 asks for a recoverable session | — | async |  | Trigger: System; thread=Main |
| 1.1 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession() | — → RecoverableOffer? | sync |  | main-safe; the offer is returned only after the audio is restored |
| 1.1.1 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = true; within 2 s of the app opening |
| 1.1.1.1 | AudioSettingsGuard | CheckpointStore | CheckpointStore.audioBackup() | — → AudioBackup? | sync |  | thread=Dispatchers.IO |
| 1.1.1.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.audioBackup() | — → AudioBackupEntity? | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = Audio backup kept until end or decline |
| 1.1.1.2 | AudioSettingsGuard | AudioManager | AudioManager.setStreamVolume(streamType, index, flags) | Int, Int, Int → Unit | sync |  | STREAM_MUSIC; difference 0 steps; Output: AudioSettingsGuard = Restored, record kept; Output: AudioManager = Media volume 9 of 15 |
| 2 | — | — | — | — | — | ref [LD_LiveCheckpoint_UC_002_SQ_001] | search for the crashed run, mark it RECOVERABLE and build the offer, after the restoration |
| 3 | SessionListViewModel | SessionListViewModel | Display the offer "Tiếp tục phiên" after the restoration completed (internal) | — | self |  | the muting is applied again only after the user chooses "Tiếp tục phiên"; Output: SessionListViewModel = Offer "Tiếp tục phiên" shown after the restoration |

---

### 3.1.7 LiveCheckpoint – Save Session Checkpoint

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveCheckpoint_UC_001<br>
**Description:** The SW shall write a checkpoint of the running session to the local database every 5 seconds, containing the sentence position, the elapsed time and the violation counters.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Write the Checkpoint Every 5 Seconds

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_001<br>
**Description:** Five seconds after the last checkpoint the writer stores sentence 12, 600 seconds and the counters 0/1/2 and replaces the previous checkpoint. Trigger: System

| Step | LiveStateHolder | CheckpointWriter | TeleprompterEngine | CheckpointStore | LifecycleDao | ViolationRepository | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Phase LIVE published | Writing every 5 s | At sentence 12 | One checkpoint of the previous cycle | — | Events stored as they occur | Monotonic clock |
| 1. five seconds have elapsed since the last checkpoint | — | five seconds have elapsed since the last checkpoint<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — |
| ↳ | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — |
| ↳ | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* |
| ↳ | — | Call ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — | Receive ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — |
| ↳ | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* |
| ↳ | — | Build the checkpoint: phase, sentence 12, 600 seconds and counters 0/1/2 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Call CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | Receive CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | Receive LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | — | — |
| → Output State | LIVE, no visible change | Waiting for the next period | Unchanged | One checkpoint stored, the previous one replaced | — | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_001

#### Sequence: LD_LiveCheckpoint_UC_001_SQ_001 — Write the checkpoint every 5 seconds   (Scenario: LD_LiveCheckpoint_UC_001_SC_MAIN_001)
Participants: P1=System · P2=LiveStateHolder · P3=CheckpointWriter · P4=TeleprompterEngine · P5=CheckpointStore · P6=LifecycleDao · P7=ViolationRepository · P8=TimeSource
Input States: CheckpointWriter = Writing every 5 s; LiveStateHolder = Phase LIVE published; TeleprompterEngine = At sentence 12; CheckpointStore = One checkpoint of the previous cycle; TimeSource = Monotonic clock; ViolationRepository = Events stored as they occur
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | CheckpointWriter | five seconds have elapsed since the last checkpoint | — | async |  | Trigger: System; tolerance 1 s; thread=Dispatchers.Default |
| 1.1 | CheckpointWriter | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered at the start of the writer; phase = LIVE; Output: LiveStateHolder = LIVE, no visible change |
| 1.2 | CheckpointWriter | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | sentenceIndex = 12; Output: TeleprompterEngine = Unchanged |
| 1.3 | CheckpointWriter | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | elapsed = now minus the base = 600 s; the clock keeps running while paused |
| 1.4 | CheckpointWriter | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | counters 0/1/2; no text of the speech is read |
| 1.5 | CheckpointWriter | TimeSource | TimeSource.nowMs() | — → Long | sync |  | writtenAtMs |
| 1.6 | CheckpointWriter | CheckpointWriter | Build the checkpoint: phase, sentence 12, 600 seconds and counters 0/1/2 (internal) | — | self |  | 0 bytes of audio and 0 characters of transcript (BR-004) |
| 1.7 | CheckpointWriter | CheckpointStore | CheckpointStore.saveCheckpoint(checkpoint) | Checkpoint → Result<Unit> | sync |  | one row per session; Output: CheckpointWriter = Waiting for the next period |
| 1.7.1 | CheckpointStore | LifecycleDao | LifecycleDao.upsertCheckpoint(entity) | CheckpointEntity → Unit | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = One checkpoint stored, the previous one replaced |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Keep Writing Checkpoints While the Session Is Paused

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_002<br>
**Description:** Five seconds after the last checkpoint, with the session in PAUSED_INTERRUPTED, the writer stores the phase, sentence 12, 615 seconds and the counters 0/1/2. Trigger: System

| Step | LiveStateHolder | CheckpointWriter | TeleprompterEngine | CheckpointStore | LifecycleDao | ViolationRepository | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Writing every 5 s | Position kept at sentence 12 | One checkpoint of the previous cycle | — | Events stored as they occur | Monotonic clock |
| 1. five seconds have elapsed since the last checkpoint | — | five seconds have elapsed since the last checkpoint<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — |
| ↳ | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — |
| ↳ | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* |
| ↳ | — | Call ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — | Receive ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — |
| ↳ | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* |
| ↳ | — | Build the checkpoint: phase, sentence 12, 615 seconds and counters 0/1/2 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Call CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | Receive CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | Receive LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | — | — |
| → Output State | PAUSED_INTERRUPTED, unchanged | Waiting for the next period | Unchanged | One checkpoint stored with the phase PAUSED_INTERRUPTED | — | — | — |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_002

#### Sequence: LD_LiveCheckpoint_UC_001_SQ_002 — Keep writing checkpoints while the session is paused   (Scenario: LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveStateHolder · P3=CheckpointWriter · P4=TeleprompterEngine · P5=CheckpointStore · P6=LifecycleDao · P7=ViolationRepository · P8=TimeSource
Input States: CheckpointWriter = Writing every 5 s; LiveEngine = PAUSED_INTERRUPTED; TeleprompterEngine = Position kept at sentence 12; CheckpointStore = One checkpoint of the previous cycle; TimeSource = Monotonic clock; ViolationRepository = Events stored as they occur
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | CheckpointWriter | five seconds have elapsed since the last checkpoint | — | async |  | Trigger: System; tolerance 1 s; thread=Dispatchers.Default |
| 1.1 | CheckpointWriter | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered at the start of the writer; phase = PAUSED_INTERRUPTED; Output: LiveStateHolder = PAUSED_INTERRUPTED, unchanged |
| 1.2 | CheckpointWriter | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | sentenceIndex = 12; Output: TeleprompterEngine = Unchanged |
| 1.3 | CheckpointWriter | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | elapsed = now minus the base = 615 s; the clock keeps running while paused |
| 1.4 | CheckpointWriter | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | counters 0/1/2; no text of the speech is read |
| 1.5 | CheckpointWriter | TimeSource | TimeSource.nowMs() | — → Long | sync |  | writtenAtMs |
| 1.6 | CheckpointWriter | CheckpointWriter | Build the checkpoint: phase, sentence 12, 615 seconds and counters 0/1/2 (internal) | — | self |  | 0 bytes of audio and 0 characters of transcript (BR-004) |
| 1.7 | CheckpointWriter | CheckpointStore | CheckpointStore.saveCheckpoint(checkpoint) | Checkpoint → Result<Unit> | sync |  | one row per session; Output: CheckpointWriter = Waiting for the next period |
| 1.7.1 | CheckpointStore | LifecycleDao | LifecycleDao.upsertCheckpoint(entity) | CheckpointEntity → Unit | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = One checkpoint stored with the phase PAUSED_INTERRUPTED |

#### 3.1.7.3 Edge Scenario

*None defined.*

#### 3.1.7.4 Exception Scenario

##### 3.1.7.4.1 Continue the Session When the Checkpoint Cannot Be Written

###### 3.1.7.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_003<br>
**Description:** The local database cannot be written at the 5-second tick; the session keeps running, one technical log entry is written and the write is tried again after 5 seconds. Trigger: System

| Step | LiveStateHolder | CheckpointWriter | TeleprompterEngine | CheckpointStore | LifecycleDao | TimeSource | ViolationRepository | TechLogStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Phase LIVE published | Writing every 5 s | At sentence 12 | Database not writable | — | Monotonic clock | Events stored as they occur | — |
| 1. five seconds have elapsed since the last checkpoint | — | five seconds have elapsed since the last checkpoint<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Receive LiveStateReader.state<br>*Interface: LiveStateReader.state* | Call LiveStateReader.state<br>*Interface: LiveStateReader.state* | — | — | — | — | — | — |
| ↳ | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — |
| ↳ | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — |
| ↳ | — | Call ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — | — | Receive ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — |
| ↳ | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | Build the checkpoint: phase, sentence 12, 600 seconds and counters 0/1/2 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Call CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | Receive CheckpointStore.saveCheckpoint<br>*Interface: CheckpointStore.saveCheckpoint* | — | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | Receive LifecycleDao.upsertCheckpoint<br>*Interface: LifecycleDao.upsertCheckpoint* | — | — | — |
| ↳ | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* |
| ↳ | — | Keep the session running and wait for the next 5-second period (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. the next 5-second period elapses | — | the next 5-second period elapses<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | LIVE, 0 state changes | Retrying every 5 s | Unchanged | — | — | — | — | — |

###### 3.1.7.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_001_SQ_003

#### Sequence: LD_LiveCheckpoint_UC_001_SQ_003 — Continue the session when the checkpoint cannot be written   (Scenario: LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=LiveStateHolder · P3=CheckpointWriter · P4=TeleprompterEngine · P5=CheckpointStore · P6=LifecycleDao · P7=TimeSource · P8=ViolationRepository · P9=TechLogStore
Input States: CheckpointWriter = Writing every 5 s; LiveStateHolder = Phase LIVE published; TeleprompterEngine = At sentence 12; CheckpointStore = Database not writable; TimeSource = Monotonic clock; ViolationRepository = Events stored as they occur
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | CheckpointWriter | five seconds have elapsed since the last checkpoint | — | async |  | Trigger: System; tolerance 1 s; thread=Dispatchers.Default |
| 1.1 | CheckpointWriter | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered at the start of the writer; phase = LIVE; Output: LiveStateHolder = LIVE, 0 state changes |
| 1.2 | CheckpointWriter | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | sentenceIndex = 12; Output: TeleprompterEngine = Unchanged |
| 1.3 | CheckpointWriter | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | elapsed = now minus the base = 600 s; the clock keeps running while paused |
| 1.4 | CheckpointWriter | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | counters 0/1/2; no text of the speech is read |
| 1.5 | CheckpointWriter | TimeSource | TimeSource.nowMs() | — → Long | sync |  | writtenAtMs |
| 1.6 | CheckpointWriter | CheckpointWriter | Build the checkpoint: phase, sentence 12, 600 seconds and counters 0/1/2 (internal) | — | self |  | 0 bytes of audio and 0 characters of transcript (BR-004) |
| 1.7 | CheckpointWriter | CheckpointStore | CheckpointStore.saveCheckpoint(checkpoint) | Checkpoint → Result<Unit> | sync |  | one row per session; the write fails |
| 1.7.1 | CheckpointStore | LifecycleDao | LifecycleDao.upsertCheckpoint(entity) | CheckpointEntity → Unit | sync |  | thread=Dispatchers.IO; the database is not writable, for example the storage is full |
| 1.8 | CheckpointWriter | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source checkpoint-writer, message "checkpoint write failed"; 1 line per failed write; kept 30 days; best effort (A-SP-32) |
| 1.9 | CheckpointWriter | CheckpointWriter | Keep the session running and wait for the next 5-second period (internal) | — | self |  | the phase stays LIVE (0 state changes); the recognizer, the Guardian and the teleprompter are not interrupted |
| 2 | System | CheckpointWriter | the next 5-second period elapses | — | async |  | Trigger: System; tolerance 1 s; thread=Dispatchers.Default; Output: CheckpointWriter = Retrying every 5 s |
| 3 | — | — | — | — | — | ref [LD_LiveCheckpoint_UC_001_SQ_001] | Step 1 only; the write cycle of the main sequence is run again |

---

### 3.1.8 LiveCheckpoint – Recover Session After a Crash

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveCheckpoint_UC_002<br>
**Description:** The SW shall set a crashed LIVE session to RECOVERABLE, shall offer "Tiếp tục phiên" when the app is opened again and shall restore the sentence position, the elapsed time and the violation counters from the last checkpoint when the user resumes.

#### 3.1.8.1 Main Scenario

##### 3.1.8.1.1 Offer "Tiếp tục phiên" After a Crash

###### 3.1.8.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_001<br>
**Description:** The user opens the app after the process ended during LIVE; the crashed run is found, the session becomes RECOVERABLE and S03 offers "Tiếp tục phiên" with the elapsed time 10:25. Trigger: System

| Step | SessionListViewModel | LiveEngine | CheckpointStore | LifecycleDao | AudioSettingsGuard | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown, offer not displayed | Idle after the app start | Run without end time and one checkpoint stored | — | — | Phase LIVE stored before the crash |
| 1. Open the app | Ask LiveEngine for a session that can be resumed<br>*Interface: LiveEngine.recoverableSession* | 1. Restore the audio, then look for a crashed session<br>2. Restore the recorded volume and mode and keep the record<br>*Incoming Interface: LiveEngine.recoverableSession*<br>*Outgoing Interface: AudioSettingsGuard.restore* | — | — | Restore the volume and the mode if a record exists<br>*Interface: AudioSettingsGuard.restore* | — |
| 2. Find the crashed run | — | Read the runs that have no end time<br>*Interface: CheckpointStore.openRuns* | 1. Return the run of the crashed session<br>2. Read the run rows without an end time<br>*Incoming Interface: CheckpointStore.openRuns*<br>*Outgoing Interface: LifecycleDao.openRuns* | Return the row<br>*Interface: LifecycleDao.openRuns* | — | — |
| ↳ | — | Read the session record and its phase<br>*Interface: SessionRepository.get* | — | — | — | Return the record with phase LIVE and the title<br>*Interface: SessionRepository.get* |
| ↳ | — | Read the latest checkpoint of the session<br>*Interface: CheckpointStore.latest* | 1. Return the checkpoint<br>2. Read the checkpoint row of the session<br>*Incoming Interface: CheckpointStore.latest*<br>*Outgoing Interface: LifecycleDao.checkpoint* | Return the row<br>*Interface: LifecycleDao.checkpoint* | — | — |
| 3. Mark RECOVERABLE and build the offer | — | Write the phase RECOVERABLE<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change LIVE to RECOVERABLE<br>*Interface: SessionRepository.updatePhase* |
| ↳ | — | Build the offer with the title and the elapsed time 10:25; no service and no recognizer start (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Display the offer "Tiếp tục phiên" with the title and the elapsed time 10:25 on S03 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | S03 shown with the offer "Tiếp tục phiên" and 10:25 | — | Checkpoint kept unchanged | — | — | Phase RECOVERABLE |

###### 3.1.8.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_001

#### Sequence: LD_LiveCheckpoint_UC_002_SQ_001 — Offer "Tiếp tục phiên" after a crash   (Scenario: LD_LiveCheckpoint_UC_002_SC_MAIN_001)
Participants: P1=System · P2=SessionListViewModel · P3=LiveEngine · P4=CheckpointStore · P5=LifecycleDao · P6=AudioSettingsGuard · P7=SessionRepository
Input States: SessionListViewModel = S03 shown, offer not displayed; LiveEngine = Idle after the app start; CheckpointStore = Run without end time and one checkpoint stored; SessionRepository = Phase LIVE stored before the crash
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionListViewModel | the app starts after the crash and S03 asks for a recoverable session | — | async |  | Trigger: System; thread=Main |
| 1.1 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession() | — → RecoverableOffer? | sync |  | main-safe; audio restoration comes first (LD_LiveInterruption_UC_003_SQ_002) |
| 1.1.1 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = true; nothing is stored when the session did not mute the media stream; steps in LD_LiveInterruption_UC_003_SQ_002 |
| 1.1.2 | LiveEngine | CheckpointStore | CheckpointStore.openRuns() | — → List<LiveRun> | sync |  | thread=Dispatchers.IO |
| 1.1.2.1 | CheckpointStore | LifecycleDao | LifecycleDao.openRuns() | — → List<LiveRunEntity> | sync |  | thread=Dispatchers.IO; 1 row |
| 1.1.3 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase LIVE stored before the crash |
| 1.1.4 | LiveEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | sentence 12, 625 s, counters 0/1/2 |
| 1.1.4.1 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint(sessionId) | String → CheckpointEntity? | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = Checkpoint kept unchanged |
| 1.1.5 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | LIVE to RECOVERABLE at the first start after the crash; allowed by the transition rows (Q-des-F10-01); Output: SessionRepository = Phase RECOVERABLE |
| 1.1.6 | LiveEngine | LiveEngine | Build the offer with the title and the elapsed time 10:25; no service and no recognizer start (internal) | — | self |  | Output: LiveEngine = Idle, offer returned |
| 1.2 | SessionListViewModel | SessionListViewModel | Display the offer "Tiếp tục phiên" with the title and the elapsed time 10:25 on S03 (internal) | — | self |  | the checkpoint is kept unchanged; Output: SessionListViewModel = S03 shown with the offer "Tiếp tục phiên" and 10:25 |

#### 3.1.8.2 Alternate Scenario

##### 3.1.8.2.1 Resume the Session From the Checkpoint

###### 3.1.8.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_002<br>
**Description:** The user taps "Tiếp tục phiên"; the position, the elapsed time 665 seconds and the counters are restored, the service and the recognizer start and S10 opens at sentence 12. Trigger: Touch

| Step | SessionListScreen | PreLiveScreen | AppNavHost | PreLiveViewModel | LiveEngine | InterruptionHandler | CheckpointWriter | TeleprompterEngine | CheckpointStore | LifecycleDao | DeviceStatusMonitor | AudioSettingsGuard | AsrEngine | SessionRepository | EntitlementRepository | ViolationRepository | LiveStateHolder | TimeSource | ProcessLifecycle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown with the offer "Tiếp tục phiên" of SessionListViewModel | — | — | Created | Idle | — | — | — | Checkpoint: sentence 12, 625 s, counters 0/1/2 | — | Mic permission granted, app in the foreground | — | — | Phase RECOVERABLE | — | — | — | 40 s since the checkpoint was written | — |
| 1. tap "Tiếp tục phiên" on S03 | tap "Tiếp tục phiên" on S03<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Call PreLiveViewModel.onEvent | — | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call SessionRepository.get<br>*Interface: SessionRepository.get* | — | — | — | — | — | — | — | — | — | Receive SessionRepository.get<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| ↳ | — | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | — | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | Call LiveEngine.resume<br>*Interface: LiveEngine.resume* | Receive LiveEngine.resume<br>*Interface: LiveEngine.resume* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | Call Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* | — | — | — | — | — | — | — | Receive Lifecycle.getCurrentState<br>*Interface: Lifecycle.getCurrentState* |
| ↳ | — | — | — | — | Call CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | — | — | Receive CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Call LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | Receive LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — |
| ↳ | — | — | — | — | Call ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — | — | — | — | — | — | — | — | Receive ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | — | — | — | — | Call AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — | — | Receive AsrEngine.prepare<br>*Interface: AsrEngine.prepare* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Check the engine kind (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call AudioSettingsGuard.muteForRecognizer<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | — | — | — | — | — | Receive AudioSettingsGuard.muteForRecognizer<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | — | — | — | — | — | — |
| 4. Call SessionRepository.updatePhase | — | — | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| 5. Call LiveStateWriter.publish | — | — | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — |
| 6. Call TeleprompterEngine.position | — | — | — | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — | — | — | — | — | — | — |
| 7. Call CheckpointWriter.start | — | — | — | — | Call CheckpointWriter.start<br>*Interface: CheckpointWriter.start* | — | Receive CheckpointWriter.start<br>*Interface: CheckpointWriter.start* | — | — | — | — | — | — | — | — | — | — | — | — |
| 8. Call InterruptionHandler.watch | — | — | — | — | Call InterruptionHandler.watch<br>*Interface: InterruptionHandler.watch* | Receive InterruptionHandler.watch<br>*Interface: InterruptionHandler.watch* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Call EntitlementRepository.liveLimitMinutes | — | — | — | — | Call EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — | — | — | — | — | — | — | — | — | Receive EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — | — | — | — |
| 10. Schedule one job that ends the session at 1,800 s of elaps | — | — | — | — | Schedule one job that ends the session at 1,800 s of elapsed time (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 11. Receive the success of resume and emit the effect that ope | — | — | — | Receive the success of resume and emit the effect that opens S10 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S03 left, S09 opened for the resume | S09 left, S10 opened | — | — | LIVE | Watching | Writing every 5 s | — | — | — | — | — | — | Phase LIVE | — | — | LIVE published | — | — |

###### 3.1.8.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_002

#### Sequence: LD_LiveCheckpoint_UC_002_SQ_002 — Resume the session from the checkpoint   (Scenario: LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=SessionListScreen · P3=PreLiveScreen · P4=AppNavHost · P5=PreLiveViewModel · P6=LiveEngine · P7=InterruptionHandler · P8=CheckpointWriter · P9=TeleprompterEngine · P10=CheckpointStore · P11=LifecycleDao · P12=DeviceStatusMonitor · P13=AudioSettingsGuard · P14=AsrEngine · P15=SessionRepository · P16=EntitlementRepository · P17=ViolationRepository · P18=LiveStateHolder · P19=TimeSource · P20=ProcessLifecycle
Input States: SessionListScreen = S03 shown with the offer "Tiếp tục phiên" of SessionListViewModel; PreLiveViewModel = Created; LiveEngine = Idle; SessionRepository = Phase RECOVERABLE; CheckpointStore = Checkpoint: sentence 12, 625 s, counters 0/1/2; DeviceStatusMonitor = Mic permission granted, app in the foreground; TimeSource = 40 s since the checkpoint was written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SessionListScreen | tap "Tiếp tục phiên" on S03 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | SessionListScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive with the id of the RECOVERABLE session; "Tiếp tục phiên" only navigates, the resume is run by PreLiveViewModel (A-SP-62, A-F10-212, A-F10-235); Output: SessionListScreen = S03 left, S09 opened for the resume |
| 2 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId) when S09 opens; thread=Main |
| 2.1 | PreLiveViewModel | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase RECOVERABLE, so the ViewModel goes on in resume mode and builds no checklist (A-F10-235) |
| 2.2 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; micGranted = true, so no permission request is needed (LD_LiveCheckpoint_UC_002_SQ_005 otherwise) |
| 2.2.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2.3 | PreLiveViewModel | LiveEngine | LiveEngine.resume(sessionId) | String → Result<AsrEngineKind> | sync |  | main-safe; the work moves to Dispatchers.Default |
| 2.3.1 | LiveEngine | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe; foreground and microphone permission read again at the start |
| 2.3.1.1 | DeviceStatusMonitor | ProcessLifecycle | Lifecycle.getCurrentState() | — → State | sync |  | RESUMED |
| 2.3.2 | LiveEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | sentence 12, 625 s, counters 0/1/2 |
| 2.3.2.1 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint(sessionId) | String → CheckpointEntity? | sync |  | thread=Dispatchers.IO |
| 2.3.3 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | elapsed = 625 + 40 = 665 s with a tolerance of 1 s |
| 2.3.4 | LiveEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | base = now minus 665 s |
| 2.3.5 | LiveEngine | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | counters 0/1/2 equal to the checkpoint; the events were stored when they occurred |
| 2.3.6 | LiveEngine | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | same selection as at the start; adapter details in LD_LivePrecheck_UC_002_SQ_004 to SQ_006 |
| 2.3.7 | LiveEngine | LiveEngine | Check the engine kind (internal) | — | self | alt [platform recognizer chosen] |  |
| 2.3.7.1 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.muteForRecognizer(sessionId) | String → Result<Unit> | sync |  | the record kept after the crash restoration is reused |
| 2.3.7.2 | — | — | — | — | — | end |  |
| 3 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 7 to 18 only; service start, audio focus, arming of the Guardian (it restores the said events), teleprompter, clock and recognizer start as in the main sequence, with no new run record; the teleprompter continues at sentence 12 and the clock at 665 s (Q-des-F10-03, Q-des-F10-04) |
| 4 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | RECOVERABLE to LIVE; written before it is published; Output: SessionRepository = Phase LIVE |
| 5 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE; Output: LiveStateHolder = LIVE published; Output: LiveEngine = LIVE |
| 6 | LiveEngine | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | collector registered (architectural subscription) |
| 7 | LiveEngine | CheckpointWriter | CheckpointWriter.start(sessionId, sessionStartElapsedMs) | String, Long → Unit | sync |  | base = the new monotonic base; Output: CheckpointWriter = Writing every 5 s |
| 8 | LiveEngine | InterruptionHandler | InterruptionHandler.watch(sessionId) | String → Unit | sync |  | operating-system signals only (C-4); Output: InterruptionHandler = Watching |
| 9 | LiveEngine | EntitlementRepository | EntitlementRepository.liveLimitMinutes() | — → Int? | sync |  | 30 minutes for the Free plan; the limit counts the restored time |
| 10 | LiveEngine | LiveEngine | Schedule one job that ends the session at 1,800 s of elapsed time (internal) | — | self |  | remaining 1,135 s; one-shot delay, no polling |
| 11 | PreLiveViewModel | PreLiveViewModel | Receive the success of resume and emit the effect that opens S10 (internal) | — | self |  | S10 opens last (A-SP-54) |
| 11.1 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect Navigate("live", sessionId); thread=Main |
| 11.1.1 | PreLiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route live; Output: PreLiveScreen = S09 left, S10 opened |
| 12 | — | — | — | — | — | ref [LD_LivePrecheck_UC_002_SQ_001] | Steps 27 to 30 only; the state of S10 is composed and the first texts arrive; Output: LiveScreen = S10 at sentence 12, screen kept awake |

##### 3.1.8.2.2 Decline to Resume and End the Session

###### 3.1.8.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_003<br>
**Description:** The user declines the offer; the session becomes ENDED with actual_seconds 625 from the last checkpoint, the checkpoint is deleted and no service or recognizer starts. Trigger: Touch

| Step | SessionListViewModel | LiveEngine | CheckpointWriter | CheckpointStore | LifecycleDao | AudioSettingsGuard | SessionRepository | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown with the offer "Tiếp tục phiên" | Idle | — | Checkpoint: 625 s, counters 0/1/2 | — | — | Phase RECOVERABLE | — |
| 1. tap the option that declines the offer on S03 | tap the option that declines the offer on S03<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Call LiveEngine.declineResume<br>*Interface: LiveEngine.declineResume* | Receive LiveEngine.declineResume<br>*Interface: LiveEngine.declineResume* | — | — | — | — | — | — |
| ↳ | — | Call CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | Receive CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | Receive LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | — | — | — |
| ↳ | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* |
| ↳ | — | Call CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | Receive CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | — | — | — | — | — |
| ↳ | — | — | Call CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | Receive CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | — | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | Receive LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | — | — | — |
| ↳ | — | Call CheckpointStore.deleteCheckpoint<br>*Interface: CheckpointStore.deleteCheckpoint* | — | Receive CheckpointStore.deleteCheckpoint<br>*Interface: CheckpointStore.deleteCheckpoint* | — | — | — | — |
| ↳ | — | — | — | Call LifecycleDao.deleteCheckpoint<br>*Interface: LifecycleDao.deleteCheckpoint* | Receive LifecycleDao.deleteCheckpoint<br>*Interface: LifecycleDao.deleteCheckpoint* | — | — | — |
| ↳ | — | Call AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — | — | Receive AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — |
| ↳ | — | — | — | Receive CheckpointStore.clearAudioBackup<br>*Interface: CheckpointStore.clearAudioBackup* | — | Call CheckpointStore.clearAudioBackup<br>*Interface: CheckpointStore.clearAudioBackup* | — | — |
| ↳ | — | — | — | Call LifecycleDao.deleteAudioBackup<br>*Interface: LifecycleDao.deleteAudioBackup* | Receive LifecycleDao.deleteAudioBackup<br>*Interface: LifecycleDao.deleteAudioBackup* | — | — | — |
| ↳ | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — |
| ↳ | Reload the list of S03 and close the offer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Offer closed, S03 shown | Idle, 0 services and 0 recognizers started | — | Checkpoint deleted, actual_seconds 625 stored | — | — | Phase ENDED | — |

###### 3.1.8.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_003

#### Sequence: LD_LiveCheckpoint_UC_002_SQ_003 — Decline to resume and end the session   (Scenario: LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=SessionListViewModel · P3=LiveEngine · P4=CheckpointWriter · P5=CheckpointStore · P6=LifecycleDao · P7=AudioSettingsGuard · P8=SessionRepository · P9=TimeSource
Input States: SessionListViewModel = S03 shown with the offer "Tiếp tục phiên"; LiveEngine = Idle; SessionRepository = Phase RECOVERABLE; CheckpointStore = Checkpoint: 625 s, counters 0/1/2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SessionListViewModel | tap the option that declines the offer on S03 | — | async |  | Trigger: Touch; the option "Bỏ phiên" belongs to S03 of F02 and its ViewModel calls F10 directly (A-SP-62, A-F10-212); label of the option is outside the SRS (A-F10-232); thread=Main |
| 1.1 | SessionListViewModel | LiveEngine | LiveEngine.declineResume(sessionId) | String → Result<Unit> | sync |  | main-safe |
| 1.1.1 | LiveEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | elapsed 625 s |
| 1.1.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint(sessionId) | String → CheckpointEntity? | sync |  | thread=Dispatchers.IO |
| 1.1.2 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | ended_at |
| 1.1.3 | LiveEngine | CheckpointWriter | CheckpointWriter.saveEnd(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | actual_seconds = elapsed of the last checkpoint |
| 1.1.3.1 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.3.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.endRun(sessionId, endedAtMs, actualSeconds, nowMs) | String, Long, Int, Long → Int | sync |  | thread=Dispatchers.IO; sets updated_at and dirty (A-SP-20) |
| 1.1.4 | LiveEngine | CheckpointStore | CheckpointStore.deleteCheckpoint(sessionId) | String → Result<Unit> | sync |  | 100 percent of the checkpoints deleted |
| 1.1.4.1 | CheckpointStore | LifecycleDao | LifecycleDao.deleteCheckpoint(sessionId) | String → Int | sync |  | thread=Dispatchers.IO; returns 1 row |
| 1.1.5 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = false; the values were restored at the app opening |
| 1.1.5.1 | AudioSettingsGuard | CheckpointStore | CheckpointStore.clearAudioBackup() | — → Result<Unit> | sync |  | nothing to restore again |
| 1.1.5.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.deleteAudioBackup() | — → Int | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = Checkpoint deleted, actual_seconds 625 stored |
| 1.1.6 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | RECOVERABLE to ENDED; Output: SessionRepository = Phase ENDED; Output: LiveEngine = Idle, 0 services and 0 recognizers started |
| 1.2 | SessionListViewModel | SessionListViewModel | Reload the list of S03 and close the offer (internal) | — | self |  | S03 finds no recoverable session; no report is created for a declined session (Q-beh-F10-20); Output: SessionListViewModel = Offer closed, S03 shown |

#### 3.1.8.3 Edge Scenario

##### 3.1.8.3.1 Crash Before the First Checkpoint

###### 3.1.8.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_004<br>
**Description:** The process ended less than 5 seconds after the start so no checkpoint exists; at the next app opening no offer is shown and the session becomes READY. Trigger: System

| Step | SessionListViewModel | LiveEngine | CheckpointWriter | CheckpointStore | LifecycleDao | SessionRepository | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown, offer not displayed | Idle after the app start | — | Run without end time, no checkpoint | — | Phase LIVE stored before the crash | — |
| 1. Open the app | Ask LiveEngine for a session that can be resumed<br>*Interface: LiveEngine.recoverableSession* | 1. Restore the audio, then look for a crashed session<br>2. Read the runs that have no end time<br>*Incoming Interface: LiveEngine.recoverableSession*<br>*Outgoing Interface: CheckpointStore.openRuns* | — | 1. Return the run of the crashed session<br>2. Read the run rows without an end time<br>*Incoming Interface: CheckpointStore.openRuns*<br>*Outgoing Interface: LifecycleDao.openRuns* | Return the row<br>*Interface: LifecycleDao.openRuns* | — | — |
| 2. Find no checkpoint | — | Read the latest checkpoint of the session<br>*Interface: CheckpointStore.latest* | — | 1. Return null: no checkpoint<br>2. Read the checkpoint row of the session<br>*Incoming Interface: CheckpointStore.latest*<br>*Outgoing Interface: LifecycleDao.checkpoint* | Return no row: no checkpoint<br>*Interface: LifecycleDao.checkpoint* | — | — |
| 3. Return the session to READY | — | Read the wall time to close the run<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the wall time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | Close the discarded run with 0 seconds so it is not found again<br>*Interface: CheckpointWriter.saveEnd* | 1. Save the end data and return success<br>2. Store the end time and the duration of the run<br>*Incoming Interface: CheckpointWriter.saveEnd*<br>*Outgoing Interface: CheckpointStore.markEnded* | 1. Store the end of the run<br>2. Set the end time and the duration of the run row<br>*Incoming Interface: CheckpointStore.markEnded*<br>*Outgoing Interface: LifecycleDao.endRun* | Update the row<br>*Interface: LifecycleDao.endRun* | — | — |
| ↳ | — | Write the phase READY<br>*Interface: SessionRepository.updatePhase* | — | — | — | Accept the change LIVE to READY<br>*Interface: SessionRepository.updatePhase* | — |
| ↳ | Show S03 without the offer (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | S03 shown, no offer | Idle | — | Checkpoints stored = 0, run closed | — | Phase READY | — |

###### 3.1.8.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_004

#### Sequence: LD_LiveCheckpoint_UC_002_SQ_004 — Crash before the first checkpoint   (Scenario: LD_LiveCheckpoint_UC_002_SC_EDGE_001)
Participants: P1=System · P2=SessionListViewModel · P3=LiveEngine · P4=CheckpointWriter · P5=CheckpointStore · P6=LifecycleDao · P7=SessionRepository · P8=TimeSource
Input States: SessionListViewModel = S03 shown, offer not displayed; LiveEngine = Idle after the app start; CheckpointStore = Run without end time, no checkpoint; SessionRepository = Phase LIVE stored before the crash
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionListViewModel | the app starts after the crash and S03 asks for a recoverable session | — | async |  | Trigger: System; thread=Main |
| 1.1 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession() | — → RecoverableOffer? | sync |  | main-safe |
| 1.1.1 | LiveEngine | CheckpointStore | CheckpointStore.openRuns() | — → List<LiveRun> | sync |  | thread=Dispatchers.IO |
| 1.1.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.openRuns() | — → List<LiveRunEntity> | sync |  | thread=Dispatchers.IO; 1 row |
| 1.1.2 | LiveEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | checkpoints stored = 0 |
| 1.1.2.1 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint(sessionId) | String → CheckpointEntity? | sync |  | thread=Dispatchers.IO |
| 1.1.3 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | ended_at of the discarded run |
| 1.1.4 | LiveEngine | CheckpointWriter | CheckpointWriter.saveEnd(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | actualSeconds = 0 |
| 1.1.4.1 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | thread=Dispatchers.IO |
| 1.1.4.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.endRun(sessionId, endedAtMs, actualSeconds, nowMs) | String, Long, Int, Long → Int | sync |  | thread=Dispatchers.IO; Output: CheckpointStore = Checkpoints stored = 0, run closed |
| 1.1.5 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | LIVE to READY when no checkpoint exists (Q-des-F10-01); Output: SessionRepository = Phase READY; Output: LiveEngine = Idle |
| 1.2 | SessionListViewModel | SessionListViewModel | Show S03 without the offer (internal) | — | self |  | 0 offers "Tiếp tục phiên"; Output: SessionListViewModel = S03 shown, no offer |

#### 3.1.8.4 Exception Scenario

##### 3.1.8.4.1 Block the Resume When the Microphone Permission Is Missing

###### 3.1.8.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_005<br>
**Description:** The user taps "Tiếp tục phiên" after the microphone permission was revoked; the session stays RECOVERABLE, the permission is requested and nothing starts. Trigger: Touch

| Step | SessionListScreen | AppNavHost | PreLiveScreen | PreLiveViewModel | SessionRepository | DeviceStatusMonitor | RuntimePermissionApi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 shown with the offer "Tiếp tục phiên" | — | — | Created | — | Mic permission not granted, app in the foreground | — |
| 1. tap "Tiếp tục phiên" on S03 | tap "Tiếp tục phiên" on S03<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — |
| 2. Call PreLiveViewModel.onEvent | — | — | Call PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | Receive PreLiveViewModel.onEvent<br>*Interface: PreLiveViewModel.onEvent* | — | — | — |
| ↳ | — | — | — | Call SessionRepository.get<br>*Interface: SessionRepository.get* | Receive SessionRepository.get<br>*Interface: SessionRepository.get* | — | — |
| ↳ | — | — | — | Call DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — | Receive DeviceStatusMonitor.snapshot<br>*Interface: DeviceStatusMonitor.snapshot* | — |
| ↳ | — | — | — | — | — | Call ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* | Receive ContextCompat.checkSelfPermission<br>*Interface: ContextCompat.checkSelfPermission* |
| ↳ | — | — | — | Keep the resume pending and do not call LiveEngine.resume while the permission is missing (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | Publish PreLiveViewModel.effects<br>*Interface: PreLiveViewModel.effects* | — | — | — |
| 3. Call ActivityResultLauncher.launch | — | — | Call ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* | — | — | — | Receive ActivityResultLauncher.launch<br>*Interface: ActivityResultLauncher.launch* |
| → Output State | S03 left, S09 opened for the resume | — | Permission request shown, offer still available | Resume pending, session RECOVERABLE | — | — | — |

###### 3.1.8.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveCheckpoint_UC_002_SQ_005

#### Sequence: LD_LiveCheckpoint_UC_002_SQ_005 — Block the resume when the microphone permission is missing   (Scenario: LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=SessionListScreen · P3=AppNavHost · P4=PreLiveScreen · P5=PreLiveViewModel · P6=SessionRepository · P7=DeviceStatusMonitor · P8=RuntimePermissionApi
Input States: SessionListScreen = S03 shown with the offer "Tiếp tục phiên"; PreLiveViewModel = Created; LiveEngine = Idle, session RECOVERABLE, checkpoint stored; DeviceStatusMonitor = Mic permission not granted, app in the foreground
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SessionListScreen | tap "Tiếp tục phiên" on S03 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | SessionListScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route prelive with the id of the RECOVERABLE session (A-F10-235); Output: SessionListScreen = S03 left, S09 opened for the resume |
| 2 | PreLiveScreen | PreLiveViewModel | PreLiveViewModel.onEvent(event) | PreLiveUiEvent → Unit | sync |  | UiEvent ScreenShown(sessionId) when S09 opens; thread=Main |
| 2.1 | PreLiveViewModel | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase RECOVERABLE: resume mode (A-F10-235) |
| 2.2 | PreLiveViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe |
| 2.2.1 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = denied |
| 2.3 | PreLiveViewModel | PreLiveViewModel | Keep the resume pending and do not call LiveEngine.resume while the permission is missing (internal) | — | self |  | LiveEngine.resume would answer MicPermissionMissing; no service, no recognizer, the checkpoint untouched; the phase stays RECOVERABLE; the offer stays available |
| 2.4 | PreLiveViewModel | PreLiveScreen | PreLiveViewModel.effects() | — → PreLiveUiEffect | async |  | UiEffect RequestPermission(RECORD_AUDIO); on API 33+ a second one asks POST_NOTIFICATIONS afterwards and a refusal never blocks the resume (A-F10-207); thread=Main |
| 3 | PreLiveScreen | RuntimePermissionApi | ActivityResultLauncher.launch(input) | String → Unit | sync |  | RECORD_AUDIO; the result returns as PermissionResult and the resume goes on as in LD_LiveCheckpoint_UC_002_SQ_002; Output: PreLiveViewModel = Resume pending, session RECOVERABLE; Output: LiveEngine = Idle, phase RECOVERABLE kept; Output: PreLiveScreen = Permission request shown, offer still available |

---

### 3.1.9 LiveSessionEnd – End the LIVE Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveSessionEnd_UC_001<br>
**Description:** The SW shall move the session to ENDED when the user holds "Kết thúc" for 1 second or when the Free 30-minute limit is reached, shall stop the ASR and the foreground microphone service, and shall store the actual duration of the session.

#### 3.1.9.1 Main Scenario

##### 3.1.9.1.1 End the Session on User Request

###### 3.1.9.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_001<br>
**Description:** The user holds "Kết thúc" on S10 for 1 second; the session becomes ENDED, the recognizer and the service stop, the end data are stored, the report is handed over, the checkpoint is deleted after the hand over and S11 opens. Trigger: Touch

| Step | LiveScreen | AppNavHost | LiveViewModel | LiveEngine | InterruptionHandler | CheckpointWriter | GuardianEngine | TeleprompterEngine | DirectorClock | FgsController | LiveForegroundService | CheckpointStore | LifecycleDao | AudioFocusMonitor | AudioSettingsGuard | AsrEngine | SessionRepository | LiveStateHolder | TimeSource | AudioManager | ForegroundServiceApi | WindowApi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, screen forced awake | — | LIVE composed | LIVE, elapsed 3600 seconds | — | Writing every 5 s | Armed, mandatory phrases tracked | At sentence 14 of 20 | — | Service started | Running | Checkpoint stored | — | — | — | Running | Phase LIVE | Phase LIVE published | — | — | — | — |
| 1. Hold "Kết thúc" for 1 second | Show the progress of the hold and detect that it reaches 1 second<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call LiveViewModel.onEvent<br>*Interface: LiveViewModel.onEvent* | — | Receive LiveViewModel.onEvent<br>*Interface: LiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call LiveEngine.endLive<br>*Interface: LiveEngine.endLive* | Receive LiveEngine.endLive<br>*Interface: LiveEngine.endLive* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Claim the end: cancel the Free-limit job and ignore a second endLive of the same session (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — |
| ↳ | — | — | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — |
| 2. Call GuardianEngine.mandatoryStatus | — | — | — | Call GuardianEngine.mandatoryStatus<br>*Interface: GuardianEngine.mandatoryStatus* | — | — | Receive GuardianEngine.mandatoryStatus<br>*Interface: GuardianEngine.mandatoryStatus* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Call TeleprompterEngine.sentences | — | — | — | Call TeleprompterEngine.sentences<br>*Interface: TeleprompterEngine.sentences* | — | — | — | Receive TeleprompterEngine.sentences<br>*Interface: TeleprompterEngine.sentences* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Call TeleprompterEngine.position | — | — | — | Call TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | Receive TeleprompterEngine.position<br>*Interface: TeleprompterEngine.position* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Call AsrEngine.stop | — | — | — | Call AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — | — | — | — | — | — | — | — | Receive AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | — | — | — | — |
| 6. Call SessionRepository.updatePhase | — | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — | — | — | — | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | — |
| 7. Call LiveStateWriter.publish | — | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — |
| 8. Call CheckpointWriter.stop | — | — | — | Call CheckpointWriter.stop<br>*Interface: CheckpointWriter.stop* | — | Receive CheckpointWriter.stop<br>*Interface: CheckpointWriter.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Call InterruptionHandler.unwatch | — | — | — | Call InterruptionHandler.unwatch<br>*Interface: InterruptionHandler.unwatch* | Receive InterruptionHandler.unwatch<br>*Interface: InterruptionHandler.unwatch* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 10. Call TeleprompterEngine.stop | — | — | — | Call TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — | — | Receive TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 11. Call DirectorClock.stop | — | — | — | Call DirectorClock.stop<br>*Interface: DirectorClock.stop* | — | — | — | — | Receive DirectorClock.stop<br>*Interface: DirectorClock.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 12. Call GuardianEngine.disarm | — | — | — | Call GuardianEngine.disarm<br>*Interface: GuardianEngine.disarm* | — | — | Receive GuardianEngine.disarm<br>*Interface: GuardianEngine.disarm* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 13. Call FgsController.stop | — | — | — | Call FgsController.stop<br>*Interface: FgsController.stop* | — | — | — | — | — | Receive FgsController.stop<br>*Interface: FgsController.stop* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Call Context.stopService<br>*Interface: Context.stopService* | — | — | — | — | — | — | — | — | — | — | Receive Context.stopService<br>*Interface: Context.stopService* | — |
| 14. the system destroys the service | — | — | — | — | — | — | — | — | — | — | the system destroys the service<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | Call Service.stopForeground<br>*Interface: Service.stopForeground* | — | — | — | — | — | — | — | — | — | Receive Service.stopForeground<br>*Interface: Service.stopForeground* | — |
| 15. Call AudioFocusMonitor.abandonFocus | — | — | — | Call AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — | — | — | — | — | — | — | Receive AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — | — | — | — | — | Receive AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.unregisterAudioDeviceCallback<br>*Interface: AudioManager.unregisterAudioDeviceCallback* | — | — | — | — | — | Receive AudioManager.unregisterAudioDeviceCallback<br>*Interface: AudioManager.unregisterAudioDeviceCallback* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Call AudioManager.unregisterAudioRecordingCallback<br>*Interface: AudioManager.unregisterAudioRecordingCallback* | — | — | — | — | — | Receive AudioManager.unregisterAudioRecordingCallback<br>*Interface: AudioManager.unregisterAudioRecordingCallback* | — | — |
| 16. Call AudioSettingsGuard.restore | — | — | — | Call AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — | — | — | — | — | — | — | — | — | Receive AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | — | — | — | — | — | — |
| 17. Call CheckpointWriter.saveEnd | — | — | — | Call CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | — | Receive CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | — | — | — | — | — | Receive CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Call LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | Receive LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | — | — | — | — | — | — | — | — | — |
| 19. Publish LiveEngine.endEvents | — | — | Receive LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | Publish LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Choose the effects: the report (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call Window.clearFlags<br>*Interface: Window.clearFlags* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Receive Window.clearFlags<br>*Interface: Window.clearFlags* |
| → Output State | S11 opened, screen no longer forced awake | — | Session pane idle after the end | ENDED | — | Stopped | — | — | — | — | Stopped | End data stored, checkpoint deleted at the hand over | — | — | — | Stopped, microphone released | Phase ENDED | ENDED published | — | — | — | — |

###### 3.1.9.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_001

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_001 — End the session on user request   (Scenario: LD_LiveSessionEnd_UC_001_SC_MAIN_001)
Participants: P1=User · P2=System · P3=LiveScreen · P4=AppNavHost · P5=LiveViewModel · P6=LiveEngine · P7=InterruptionHandler · P8=CheckpointWriter · P9=GuardianEngine · P10=TeleprompterEngine · P11=DirectorClock · P12=FgsController · P13=LiveForegroundService · P14=CheckpointStore · P15=LifecycleDao · P16=AudioFocusMonitor · P17=AudioSettingsGuard · P18=AsrEngine · P19=SessionRepository · P20=LiveStateHolder · P21=TimeSource · P22=AudioManager · P23=ForegroundServiceApi · P24=WindowApi
Input States: LiveScreen = S10 shown, screen forced awake; LiveViewModel = LIVE composed; LiveEngine = LIVE, elapsed 3600 seconds; AsrEngine = Running; FgsController = Service started; LiveForegroundService = Running; CheckpointStore = Checkpoint stored; SessionRepository = Phase LIVE; CheckpointWriter = Writing every 5 s; GuardianEngine = Armed, mandatory phrases tracked; TeleprompterEngine = At sentence 14 of 20; LiveStateHolder = Phase LIVE published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | hold "Kết thúc" on S10 for 1 second | — | async |  | Trigger: Touch; thread=Main; LiveScreen shows the progress of the hold and sends the event only when the hold reaches 1 s (PROP-03/U2) |
| 1.1 | LiveScreen | LiveViewModel | LiveViewModel.onEvent(event) | LiveUiEvent → Unit | sync |  | UiEvent EndSession; no confirmation dialog; thread=Main |
| 1.1.1 | LiveViewModel | LiveEngine | LiveEngine.endLive(sessionId, reason) | String, EndReason → Result<EndedHandover> | sync |  | reason USER; main-safe; the work moves to Dispatchers.Default |
| 1.1.1.1 | LiveEngine | LiveEngine | Claim the end: cancel the Free-limit job and ignore a second endLive of the same session (internal) | — | self |  | idempotent under a mutex: the user tap and the limit job cannot both end the session (A-F10-222) |
| 1.1.1.2 | LiveEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | actual_seconds = 3600 s; reason USER |
| 1.1.1.3 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | ended_at |
| 2 | LiveEngine | GuardianEngine | GuardianEngine.mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | sync |  | snapshot taken BEFORE ENDED is published: the current value fills EndedHandover.mandatoryStatus (A-SP-49, A-F10-202) |
| 3 | LiveEngine | TeleprompterEngine | TeleprompterEngine.sentences() | — → StateFlow<List<SentenceUnit>> | sync |  | snapshot before the engines stop: 20 sentences of 5 blocks (A-SP-44) |
| 4 | LiveEngine | TeleprompterEngine | TeleprompterEngine.position() | — → StateFlow<TeleprompterPosition> | sync |  | snapshot of the last position (sentenceIndex 14) for the progress of each block |
| 5 | LiveEngine | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | stopped before ENDED, within 2 s of the request; nothing to stop when the session was paused; Output: AsrEngine = Stopped, microphone released |
| 6 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | phase to ENDED within 2 s of the request; Output: SessionRepository = Phase ENDED |
| 7 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | published right after the write; Output: LiveStateHolder = ENDED published; Output: LiveEngine = ENDED |
| 8 | LiveEngine | CheckpointWriter | CheckpointWriter.stop() | — → Unit | sync |  | no checkpoint is written after the end |
| 9 | LiveEngine | InterruptionHandler | InterruptionHandler.unwatch() | — → Unit | sync |  | also cancels the restarts of a paused session |
| 10 | LiveEngine | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | position no longer needed |
| 11 | LiveEngine | DirectorClock | DirectorClock.stop() | — → Unit | sync |  | elapsed time frozen; `suspend`: it returns after the milestone results are written (at most 500 ms), so the report of step 18 reads them |
| 12 | LiveEngine | GuardianEngine | GuardianEngine.disarm() | — → Unit | sync |  | `suspend`: it waits for the pending violation writes and releases the rule index; it never writes `missed` (A-SP-49, A-F10-221); the missed phrases are derived later by ReportRepository.createFor from the snapshot of step 2 |
| 13 | LiveEngine | FgsController | FgsController.stop() | — → Unit | sync |  | within 2 s of the request |
| 13.1 | FgsController | ForegroundServiceApi | Context.stopService(intent) | Intent → Boolean | sync |  | the service is destroyed by the system |
| 14 | System | LiveForegroundService | the system destroys the service | — | async |  | Trigger: System; thread=Main |
| 14.1 | LiveForegroundService | ForegroundServiceApi | Service.stopForeground(flags) | Int → Unit | sync |  | STOP_FOREGROUND_REMOVE; 0 foreground services of type microphone remain; Output: LiveForegroundService = Stopped |
| 15 | LiveEngine | AudioFocusMonitor | AudioFocusMonitor.abandonFocus() | — → Unit | sync |  | tracking of the signals stops |
| 15.1 | AudioFocusMonitor | AudioManager | AudioManager.abandonAudioFocusRequest(focusRequest) | AudioFocusRequest → Int | sync |  | after this the microphone is not held by the app |
| 15.2 | AudioFocusMonitor | AudioManager | AudioManager.unregisterAudioDeviceCallback(callback) | AudioDeviceCallback → Unit | sync |  | the route callback is removed |
| 15.3 | AudioFocusMonitor | AudioManager | AudioManager.unregisterAudioRecordingCallback(callback) | AudioRecordingCallback → Unit | sync |  | the recording callback is removed |
| 16 | LiveEngine | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = false; within 1 s of ENDED; steps in LD_LiveInterruption_UC_003_SQ_001 |
| 17 | LiveEngine | CheckpointWriter | CheckpointWriter.saveEnd(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | the end data stay in memory when the save fails |
| 17.1 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | thread=Dispatchers.IO; Output: CheckpointWriter = Stopped |
| 17.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.endRun(sessionId, endedAtMs, actualSeconds, nowMs) | String, Long, Int, Long → Int | sync |  | thread=Dispatchers.IO; sets updated_at and dirty (A-SP-20); Output: CheckpointStore = End data stored, checkpoint deleted at the hand over |
| 18 | — | — | — | — | — | ref [LD_LiveSessionEnd_UC_002_SQ_001] | Step 1 only; the hand over of the ended session to the report, with the snapshot of steps 2 to 4 (mandatoryStatus, sentences, last position) |
| 19 | LiveEngine | LiveViewModel | LiveEngine.endEvents() | — → LiveEnded | async |  | LiveEnded(sessionId, reason USER, handover); collector registered in the INIT sequence; thread=Main |
| 19.1 | LiveViewModel | LiveViewModel | Choose the effects: the report (internal) | — | self |  |  |
| 19.2 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect Navigate("report", sessionId); thread=Main; Output: LiveViewModel = Session pane idle after the end |
| 19.2.1 | LiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route report |
| 19.2.2 | LiveScreen | WindowApi | Window.clearFlags(flags) | Int → Unit | sync |  | 0 forced screen-on windows after the end; Output: LiveScreen = S11 opened, screen no longer forced awake |

#### 3.1.9.2 Alternate Scenario

##### 3.1.9.2.1 End the Session at the Free 30-Minute Limit

###### 3.1.9.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_002<br>
**Description:** The Free plan reaches 30 minutes of elapsed time in LIVE; the session becomes ENDED, the recognizer and the service stop, the notice of the limit is shown and S11 opens. Trigger: System

| Step | LiveScreen | AppNavHost | LiveViewModel | LiveEngine | EntitlementRepository | WindowApi |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown | — | Composed | LIVE, elapsed 1799 seconds, Free plan | Free plan, limit 30 minutes | — |
| 1. the one-shot limit job fires at 1,800 seconds of elapsed t | — | — | — | the one-shot limit job fires at 1,800 seconds of elapsed time<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | Call EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | Receive EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — |
| ↳ | — | — | — | Decide to end: the phase is still LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK, 1,800 seconds are reached with the Free plan, reason FREE_LIMIT (internal)<br>*Interface: Not needed* | — | — |
| 3. Publish LiveEngine.endEvents | — | — | Receive LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | Publish LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — |
| ↳ | — | — | Choose the effects: the Free-limit notice with the action "Nâng cấp", then the report (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — |
| ↳ | Call Window.clearFlags<br>*Interface: Window.clearFlags* | — | — | — | — | Receive Window.clearFlags<br>*Interface: Window.clearFlags* |
| 4. tap the action "Nâng cấp" of the snackbar | tap the action "Nâng cấp" of the snackbar<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — |
| → Output State | S13 opened | — | Session pane idle after the end | ENDED with actual_seconds 1800 | — | — |

###### 3.1.9.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_002

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_002 — End the session at the Free 30-minute limit   (Scenario: LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=LiveScreen · P4=AppNavHost · P5=LiveViewModel · P6=LiveEngine · P7=EntitlementRepository · P8=WindowApi
Input States: LiveEngine = LIVE, elapsed 1799 seconds, Free plan; LiveScreen = S10 shown; LiveViewModel = Composed; EntitlementRepository = Free plan, limit 30 minutes
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the one-shot limit job fires at 1,800 seconds of elapsed time | — | async |  | Trigger: System; tolerance 1 s; the paused time counts; thread=Dispatchers.Default |
| 1.1 | LiveEngine | EntitlementRepository | EntitlementRepository.liveLimitMinutes() | — → Int? | sync |  | Free: 30 minutes |
| 1.2 | LiveEngine | LiveEngine | Decide to end: the phase is still LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK, 1,800 seconds are reached with the Free plan, reason FREE_LIMIT (internal) | — | self |  | not before 1,799 seconds; the job does nothing when the session already ended and `endLive` is idempotent (A-F10-222) |
| 2 | — | — | — | — | — | ref [LD_LiveSessionEnd_UC_001_SQ_001] | Steps 2 to 18 only; the snapshot, the stops, phase ENDED, audio restore, end data, the hand over and the checkpoint deletion, with reason FREE_LIMIT and actual_seconds 1800 |
| 3 | LiveEngine | LiveViewModel | LiveEngine.endEvents() | — → LiveEnded | async |  | LiveEnded(sessionId, reason FREE_LIMIT, handover); collector registered in the INIT sequence; thread=Main; Output: LiveEngine = ENDED with actual_seconds 1800 |
| 3.1 | LiveViewModel | LiveViewModel | Choose the effects: the Free-limit notice with the action "Nâng cấp", then the report (internal) | — | self |  |  |
| 3.2 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect ShowSnackbar(free_limit_reached, upgrade); 1 notice; wording outside the SRS (A-F10-232); thread=Main |
| 3.3 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect Navigate("report", sessionId); thread=Main; Output: LiveViewModel = Session pane idle after the end |
| 3.3.1 | LiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route report |
| 3.3.2 | LiveScreen | WindowApi | Window.clearFlags(flags) | Int → Unit | sync |  | 0 forced screen-on windows after the end; Output: LiveScreen = Notice of the Free limit shown, S11 opened |
| 4 | User | LiveScreen | tap the action "Nâng cấp" of the snackbar | — | async | alt [the user taps the action while the notice is visible] | Trigger: Touch; thread=Main; the session is ENDED, never LIVE (A-SP-53, A-F10-229) |
| 4.1 | LiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route plan, sessionId null; Output: LiveScreen = S13 opened |
| 4.2 | — | — | — | — | — | end |  |

##### 3.1.9.2.2 Continue the Session Past 30 Minutes on the Pro Plan

###### 3.1.9.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_003<br>
**Description:** The Pro plan reaches 30 minutes of elapsed time; no limit job exists, so the session stays LIVE, the recognizer and the service keep running and S10 shows the elapsed time beyond 30:00 without a notice. Trigger: System

| Step | LiveScreen | LiveViewModel | ClockPresenter |
| --- | --- | --- | --- |
| Input State | S10 shown | LIVE composed, Pro plan, no limit job scheduled at the start | Elapsed time 30:00 before the mark |
| 1. The elapsed time passes 30 minutes | — | 1. Expose the state of the clock pane<br>2. Build LiveUiState: phase LIVE kept, elapsed time beyond 30:00, no limit notice (internal)<br>*Interface: ClockPresenter.state* | Publish the elapsed time beyond 30:00<br>*Interface: ClockPresenter.state* |
| ↳ | Expose the composed state of S10<br>*Interface: LiveViewModel.uiState* | Render S10 with the elapsed time beyond 30:00 and no notice of a limit<br>*Interface: LiveViewModel.uiState* | — |
| → Output State | S10 shown with the elapsed time beyond 30:00 | LIVE composed, 0 notices of a limit | Elapsed time 31:00 after one more minute |

###### 3.1.9.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_003

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_003 — Continue the session past 30 minutes on the Pro plan   (Scenario: LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=LiveScreen · P3=LiveViewModel · P4=ClockPresenter
Input States: ClockPresenter = Elapsed time 30:00 before the mark; LiveViewModel = LIVE composed, Pro plan, no limit job scheduled at the start; LiveScreen = S10 shown
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ClockPresenter | the elapsed time of the director clock passes 30:00 | — | async |  | Trigger: System; no limit job was scheduled because liveLimitMinutes returned null at the start; thread=Main |
| 1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main; the pane of F09; Output: ClockPresenter = Elapsed time 31:00 after one more minute |
| 1.1.1 | LiveViewModel | LiveViewModel | Build LiveUiState: phase LIVE kept, elapsed time beyond 30:00, no limit notice (internal) | — | self |  | 0 state changes of the session; the recognizer and the service keep running |
| 1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main; Output: LiveViewModel = LIVE composed, 0 notices of a limit; Output: LiveScreen = S10 shown with the elapsed time beyond 30:00 |

##### 3.1.9.2.3 Release "Kết thúc" Before the Hold Lasts 1 Second

###### 3.1.9.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_006<br>
**Description:** The user presses "Kết thúc" on S10 and releases it, or slides the finger off the control, before the hold lasts 1 second; nothing is sent and the session stays LIVE. Trigger: Touch

| Step | LiveScreen |
| --- | --- |
| Input State | S10 shown, session LIVE, no hold in progress |
| 1. Press "Kết thúc" | show the progress of the hold while the finger stays on the control (internal)<br>*Interface: Not needed* |
| 2. Release before 1 second | cancel the hold, remove the progress within 200 ms and send no event (internal)<br>*Interface: Not needed* |
| → Output State | S10 without a progress indication, no dialog and no message, session still LIVE |

###### 3.1.9.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_006

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_006 — Release "Kết thúc" before the hold lasts 1 second   (Scenario: LD_LiveSessionEnd_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=LiveScreen
Input States: LiveScreen = S10 shown, session LIVE, no hold in progress
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | press "Kết thúc" on S10 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | LiveScreen | LiveScreen | show the progress of the hold while the finger stays on the control (internal) | — | self |  | local UI state (A-F10-237) |
| 2 | User | LiveScreen | release the control, or slide the finger off it, before 1 second | — | async |  | thread=Main |
| 2.1 | LiveScreen | LiveScreen | cancel the hold, remove the progress within 200 ms and send no UiEvent (internal) | — | self |  | Output: LiveScreen = S10 without a progress indication, session LIVE (design budget) |

#### 3.1.9.3 Edge Scenario

##### 3.1.9.3.1 Reach the Free Limit While the Session Is PAUSED_INTERRUPTED

###### 3.1.9.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_004<br>
**Description:** The Free plan reaches 30 minutes of elapsed time while the session is PAUSED_INTERRUPTED; the session becomes ENDED, the banner "Mất micro" is removed, the notice is shown and S11 opens. Trigger: System

| Step | LiveScreen | AppNavHost | LiveViewModel | LiveEngine | EntitlementRepository | WindowApi |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown with the banner "Mất micro" | — | Composed | PAUSED_INTERRUPTED, recognizer stopped, elapsed 1799 seconds, Free plan | Free plan, limit 30 minutes | — |
| 1. the one-shot limit job fires at 1,800 seconds of elapsed t | — | — | — | the one-shot limit job fires at 1,800 seconds of elapsed time<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | Call EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | Receive EntitlementRepository.liveLimitMinutes<br>*Interface: EntitlementRepository.liveLimitMinutes* | — |
| ↳ | — | — | — | Decide to end: 1,800 seconds reached with the Free plan, reason FREE_LIMIT (internal)<br>*Interface: Not needed* | — | — |
| 3. Publish LiveEngine.endEvents | — | — | Receive LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | Publish LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — |
| ↳ | — | — | Choose the effects: the Free-limit notice, then the report; remove the banner "Mất micro" (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — |
| ↳ | Call Window.clearFlags<br>*Interface: Window.clearFlags* | — | — | — | — | Receive Window.clearFlags<br>*Interface: Window.clearFlags* |
| → Output State | Banner removed, notice of the Free limit shown, S11 opened | — | Session pane idle after the end | ENDED with actual_seconds 1800, restarts of the recognizer cancelled | — | — |

###### 3.1.9.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_004

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_004 — Reach the Free limit while the session is PAUSED_INTERRUPTED   (Scenario: LD_LiveSessionEnd_UC_001_SC_EDGE_001)
Participants: P1=System · P2=LiveScreen · P3=AppNavHost · P4=LiveViewModel · P5=LiveEngine · P6=EntitlementRepository · P7=WindowApi
Input States: LiveEngine = PAUSED_INTERRUPTED, recognizer stopped, elapsed 1799 seconds, Free plan; LiveScreen = S10 shown with the banner "Mất micro"; LiveViewModel = Composed; EntitlementRepository = Free plan, limit 30 minutes
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the one-shot limit job fires at 1,800 seconds of elapsed time | — | async |  | Trigger: System; tolerance 1 s; the paused time counts; thread=Dispatchers.Default |
| 1.1 | LiveEngine | EntitlementRepository | EntitlementRepository.liveLimitMinutes() | — → Int? | sync |  | Free: 30 minutes |
| 1.2 | LiveEngine | LiveEngine | Decide to end: 1,800 seconds reached with the Free plan, reason FREE_LIMIT (internal) | — | self |  | not before 1,799 seconds |
| 2 | — | — | — | — | — | ref [LD_LiveSessionEnd_UC_001_SQ_001] | Steps 2 to 18 only; the snapshot, the stops, phase ENDED, audio restore, end data, the hand over and the checkpoint deletion, with reason FREE_LIMIT and actual_seconds 1800 |
| 3 | LiveEngine | LiveViewModel | LiveEngine.endEvents() | — → LiveEnded | async |  | LiveEnded(sessionId, reason FREE_LIMIT, handover); collector registered in the INIT sequence; thread=Main; Output: LiveEngine = ENDED with actual_seconds 1800, restarts of the recognizer cancelled |
| 3.1 | LiveViewModel | LiveViewModel | Choose the effects: the Free-limit notice, then the report; remove the banner "Mất micro" (internal) | — | self |  |  |
| 3.2 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect ShowSnackbar(free_limit_reached, upgrade); 1 notice; wording outside the SRS (A-F10-232); thread=Main |
| 3.3 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect Navigate("report", sessionId); thread=Main; Output: LiveViewModel = Session pane idle after the end |
| 3.3.1 | LiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route report |
| 3.3.2 | LiveScreen | WindowApi | Window.clearFlags(flags) | Int → Unit | sync |  | 0 forced screen-on windows after the end; Output: LiveScreen = Banner removed, notice of the Free limit shown, S11 opened |

#### 3.1.9.4 Exception Scenario

##### 3.1.9.4.1 Complete the End When the End Data Cannot Be Saved

###### 3.1.9.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_005<br>
**Description:** The user holds "Kết thúc" for 1 second while the local database cannot be written; the session still becomes ENDED, the recognizer and the service stop, the end data stay in memory, one log entry is written and the save is tried again every 5 seconds. Trigger: Touch

| Step | LiveScreen | AppNavHost | LiveViewModel | LiveEngine | CheckpointWriter | CheckpointStore | LifecycleDao | TechLogStore | SessionRepository | LiveStateHolder | TimeSource | WindowApi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 shown, screen forced awake | — | LIVE composed | LIVE, elapsed 3600 seconds | Writing every 5 s | Database not writable | — | — | Phase LIVE | Phase LIVE published | — | — |
| 1. hold "Kết thúc" on S10 for 1 second | hold "Kết thúc" on S10 for 1 second, with the progress shown<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call LiveViewModel.onEvent<br>*Interface: LiveViewModel.onEvent* | — | Receive LiveViewModel.onEvent<br>*Interface: LiveViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Call LiveEngine.endLive<br>*Interface: LiveEngine.endLive* | Receive LiveEngine.endLive<br>*Interface: LiveEngine.endLive* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — | — | — | — | — | — | Receive TimeSource.elapsedNanos<br>*Interface: TimeSource.elapsedNanos* | — |
| ↳ | — | — | — | Call TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Receive TimeSource.nowMs<br>*Interface: TimeSource.nowMs* | — |
| 3. Call SessionRepository.updatePhase | — | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — |
| 4. Call LiveStateWriter.publish | — | — | — | Call LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — | — | — | — | Receive LiveStateWriter.publish<br>*Interface: LiveStateWriter.publish* | — | — |
| 6. Call CheckpointWriter.saveEnd | — | — | — | Call CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | Receive CheckpointWriter.saveEnd<br>*Interface: CheckpointWriter.saveEnd* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | Receive CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Call LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | Receive LifecycleDao.endRun<br>*Interface: LifecycleDao.endRun* | — | — | — | — | — |
| ↳ | — | — | — | — | Call TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | Receive TechLogStore.append<br>*Interface: TechLogStore.append* | — | — | — | — |
| ↳ | — | — | — | — | Keep ended_at and the actual duration 3600 s in memory (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 7. Publish LiveEngine.endEvents | — | — | Receive LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | Publish LiveEngine.endEvents<br>*Interface: LiveEngine.endEvents* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Choose the effects: the report (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Receive LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | Publish LiveViewModel.effects<br>*Interface: LiveViewModel.effects* | — | — | — | — | — | — | — | — | — |
| ↳ | Call AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | Receive AppNavHost.navigate<br>*Interface: AppNavHost.navigate* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Call Window.clearFlags<br>*Interface: Window.clearFlags* | — | — | — | — | — | — | — | — | — | — | Receive Window.clearFlags<br>*Interface: Window.clearFlags* |
| 8. Retry the write of the phase ENDED | — | — | — | Retry the write of the phase ENDED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — |
| 9. Try to save the end data again | — | — | — | — | Try to save the end data again (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Call CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | Receive CheckpointStore.markEnded<br>*Interface: CheckpointStore.markEnded* | — | — | — | — | — | — |
| → Output State | S11 opened, screen no longer forced awake | — | Session pane idle after the end | ENDED | End data held in memory, retrying every 5 s | No end data stored yet, one log line stored | — | — | Phase ENDED not yet stored | ENDED published | — | — |

###### 3.1.9.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_001_SQ_005

#### Sequence: LD_LiveSessionEnd_UC_001_SQ_005 — Complete the end when the end data cannot be saved   (Scenario: LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=LiveScreen · P3=AppNavHost · P4=LiveViewModel · P5=LiveEngine · P6=CheckpointWriter · P7=CheckpointStore · P8=LifecycleDao · P9=TechLogStore · P10=SessionRepository · P11=LiveStateHolder · P12=TimeSource · P13=WindowApi
Input States: LiveScreen = S10 shown, screen forced awake; LiveViewModel = LIVE composed; LiveEngine = LIVE, elapsed 3600 seconds; CheckpointStore = Database not writable; SessionRepository = Phase LIVE; CheckpointWriter = Writing every 5 s; LiveStateHolder = Phase LIVE published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | hold "Kết thúc" on S10 for 1 second | — | async |  | Trigger: Touch; thread=Main; LiveScreen shows the progress of the hold and sends the event only when the hold reaches 1 s (PROP-03/U2) |
| 1.1 | LiveScreen | LiveViewModel | LiveViewModel.onEvent(event) | LiveUiEvent → Unit | sync |  | UiEvent EndSession; thread=Main |
| 1.1.1 | LiveViewModel | LiveEngine | LiveEngine.endLive(sessionId, reason) | String, EndReason → Result<EndedHandover> | sync |  | reason USER; main-safe; the work moves to Dispatchers.Default |
| 1.1.1.1 | LiveEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | actual_seconds = 3600 s; reason USER |
| 1.1.1.2 | LiveEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | ended_at |
| 2 | — | — | — | — | — | ref [LD_LiveSessionEnd_UC_001_SQ_001] | Steps 2 to 5 only; the snapshot of the mandatory phrases, the sentences and the last position, then the recognizer stops |
| 3 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | fails: the database is not writable; the end continues from memory |
| 4 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | ENDED is published from memory; Output: LiveStateHolder = ENDED published; Output: LiveEngine = ENDED |
| 5 | — | — | — | — | — | ref [LD_LiveSessionEnd_UC_001_SQ_001] | Steps 8 to 16 only; the other stops are drawn there: checkpoint writer, handler, teleprompter, clock, Guardian (suspend disarm), foreground service, audio focus and audio restore |
| 6 | LiveEngine | CheckpointWriter | CheckpointWriter.saveEnd(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | the end data stay in memory when the save fails |
| 6.1 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | thread=Dispatchers.IO; fails |
| 6.1.1 | CheckpointStore | LifecycleDao | LifecycleDao.endRun(sessionId, endedAtMs, actualSeconds, nowMs) | String, Long, Int, Long → Int | sync |  | thread=Dispatchers.IO; throws because the database cannot be written |
| 6.2 | CheckpointWriter | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source checkpoint-writer, message "end save failed"; kept 30 days; best effort (A-SP-32) |
| 6.3 | CheckpointWriter | CheckpointWriter | Keep ended_at and the actual duration 3600 s in memory (internal) | — | self |  | the retry of step 9 is cancelled when the CheckpointWriter of a new session starts (A-F10-224) |
| 7 | LiveEngine | LiveViewModel | LiveEngine.endEvents() | — → LiveEnded | async |  | LiveEnded(sessionId, reason USER, handover); collector registered in the INIT sequence; thread=Main |
| 7.1 | LiveViewModel | LiveViewModel | Choose the effects: the report (internal) | — | self |  |  |
| 7.2 | LiveViewModel | LiveScreen | LiveViewModel.effects() | — → LiveUiEffect | async |  | UiEffect Navigate("report", sessionId); thread=Main; Output: LiveViewModel = Session pane idle after the end |
| 7.2.1 | LiveScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route report |
| 7.2.2 | LiveScreen | WindowApi | Window.clearFlags(flags) | Int → Unit | sync |  | 0 forced screen-on windows after the end; Output: LiveScreen = S11 opened, screen no longer forced awake |
| 8 | LiveEngine | LiveEngine | Retry the write of the phase ENDED (internal) | — | self | loop [every 5 seconds until updatePhase(ENDED) succeeds] | one-shot delay between the attempts; this retry belongs to LiveEngine, not to CheckpointWriter (A-F10-209) |
| 8.1 | LiveEngine | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | the same change as the first attempt; Output: SessionRepository = Phase ENDED not yet stored |
| 8.2 | — | — | — | — | — | end |  |
| 9 | CheckpointWriter | CheckpointWriter | Try to save the end data again (internal) | — | self | loop [every 5 seconds until the save succeeds or the app is closed] | one-shot delay; starts after the phase ENDED is stored, so the order is the same as in the main sequence |
| 9.1 | CheckpointWriter | CheckpointStore | CheckpointStore.markEnded(sessionId, endedAtMs, actualSeconds) | String, Long, Int → Result<Unit> | sync |  | tolerance 1 s between the attempts; if the process dies between the two retries the run stays without end time and the next start offers RECOVERABLE (A-F10-224); Output: CheckpointStore = No end data stored yet, one log line stored; Output: CheckpointWriter = End data held in memory, retrying every 5 s |
| 9.2 | — | — | — | — | — | end |  |

---

### 3.1.10 LiveSessionEnd – Hand Over the Ended Session to the Report

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LiveSessionEnd_UC_002<br>
**Description:** The SW shall move the session from ENDED to REPORTED when the report of the session is created, handing over the actual duration and the violation counters to the report.

#### 3.1.10.1 Main Scenario

##### 3.1.10.1.1 Mark the Session REPORTED When the Report Is Created

###### 3.1.10.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LiveSessionEnd_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_LiveSessionEnd_UC_002_SQ_001<br>
**Description:** The session is ENDED; LiveEngine hands over the actual duration, the violation count and the end time to the report, which moves the session to REPORTED within 1 second; LiveEngine builds the progress of each block from the sentences and the last checkpoint (A-SP-44), and after the report is created it stores the execution rate of the report in the run row (A-SP-27) and deletes the checkpoint. Trigger: System

| Step | LiveEngine | SessionRepository | ReportRepository | ViolationRepository | CheckpointStore | LifecycleDao | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | ENDED, end data stored, snapshot of the mandatory phrases, sentences and last position kept | Phase ENDED | Report not created | Violation events stored | Checkpoint with the farthest sentence stored, run row stored without execution rate | Run row and checkpoint row stored | — |
| 1. the session reached ENDED and the hand over to the report  | the session reached ENDED and the hand over to the report begins<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | Receive ViolationRepository.eventsFor<br>*Interface: ViolationRepository.eventsFor* | — | — | — |
| ↳ | Take the snapshot kept by the end sequence: mandatoryStatus, the 20 sentences of 5 blocks and the last position (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | — | — | Receive CheckpointStore.latest<br>*Interface: CheckpointStore.latest* | — | — |
| ↳ | — | — | — | — | Call LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | Receive LifecycleDao.checkpoint<br>*Interface: LifecycleDao.checkpoint* | — |
| ↳ | Build the progress of each block: its sentences and the sentences up to the farthest sentence read (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call ReportRepository.createFor<br>*Interface: ReportRepository.createFor* | — | Receive ReportRepository.createFor<br>*Interface: ReportRepository.createFor* | — | — | — | — |
| ↳ | — | Receive SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | Call SessionRepository.updatePhase<br>*Interface: SessionRepository.updatePhase* | — | — | — | — |
| ↳ | Call CheckpointStore.saveExecutionRate<br>*Interface: CheckpointStore.saveExecutionRate* | — | — | — | Receive CheckpointStore.saveExecutionRate<br>*Interface: CheckpointStore.saveExecutionRate* | — | — |
| ↳ | — | — | — | — | Call AppDispatchers.io<br>*Interface: AppDispatchers.io* | — | Receive AppDispatchers.io<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | Call LifecycleDao.updateExecutionRate<br>*Interface: LifecycleDao.updateExecutionRate* | Receive LifecycleDao.updateExecutionRate<br>*Interface: LifecycleDao.updateExecutionRate* | — |
| ↳ | Call CheckpointStore.deleteCheckpoint<br>*Interface: CheckpointStore.deleteCheckpoint* | — | — | — | Receive CheckpointStore.deleteCheckpoint<br>*Interface: CheckpointStore.deleteCheckpoint* | — | — |
| ↳ | — | — | — | — | Call LifecycleDao.deleteCheckpoint<br>*Interface: LifecycleDao.deleteCheckpoint* | Receive LifecycleDao.deleteCheckpoint<br>*Interface: LifecycleDao.deleteCheckpoint* | — |
| ↳ | Keep the actual duration and the end time unchanged for the history (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | ENDED handed over, end data unchanged, execution rate stored | Phase REPORTED | Report created | — | Execution rate stored in the run row, checkpoint deleted | execution_rate written, checkpoint row deleted | — |

###### 3.1.10.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveSessionEnd_UC_002_SQ_001

#### Sequence: LD_LiveSessionEnd_UC_002_SQ_001 — Mark the session REPORTED when the report is created   (Scenario: LD_LiveSessionEnd_UC_002_SC_MAIN_001)
Participants: P1=System · P2=LiveEngine · P3=SessionRepository · P4=ReportRepository · P5=ViolationRepository · P6=CheckpointStore · P7=LifecycleDao · P8=AppDispatchers
Input States: LiveEngine = ENDED, end data stored, snapshot of the mandatory phrases, sentences and last position kept; ViolationRepository = Violation events stored; ReportRepository = Report not created; SessionRepository = Phase ENDED; CheckpointStore = Checkpoint with the farthest sentence stored, run row stored without execution rate; LifecycleDao = Run row and checkpoint row stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session reached ENDED and the hand over to the report begins | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 1.1 | LiveEngine | ViolationRepository | ViolationRepository.eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | violationCount = events counted |
| 1.2 | LiveEngine | LiveEngine | Take the snapshot kept by the end sequence: mandatoryStatus, the 20 sentences of 5 blocks and the last position (internal) | — | self |  | the snapshot was taken before ENDED and before the engines stopped (A-SP-44, A-SP-49); `TeleprompterEngine.sentences` is not read again after the stop |
| 1.3 | LiveEngine | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | A-SP-44: sentenceIndex 14 is the farthest sentence read, written at most 5 s before the end; the checkpoint is still stored here and is deleted at the end of this sequence |
| 1.3.1 | CheckpointStore | LifecycleDao | LifecycleDao.checkpoint(sessionId) | String → CheckpointEntity? | sync |  | thread=Dispatchers.IO |
| 1.4 | LiveEngine | LiveEngine | Build the progress of each block: its sentences and the sentences up to the farthest sentence read (internal) | — | self |  | BlockProgress(blockId, sentenceCount, presentedCount), presentedCount = the sentences of the block with index up to the farthest sentence (the larger of the checkpoint and the snapshot position); an empty list when the script has no sentence; presentedCount 0 when nothing was read (A-SP-44) |
| 1.5 | LiveEngine | ReportRepository | ReportRepository.createFor(handover) | EndedHandover → Result<ReportSummary> | sync |  | EndedHandover(sessionId, actualSeconds 3600, violationCount, endedAtMs, mandatoryStatus from the snapshot, blockProgress built above); ReportRepository derives MISSED from the entries of mandatoryStatus that are not SAID (A-SP-49) |
| 1.5.1 | ReportRepository | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | ENDED to REPORTED within 1 s after the report is created; Output: SessionRepository = Phase REPORTED; Output: ReportRepository = Report created |
| 1.6 | LiveEngine | CheckpointStore | CheckpointStore.saveExecutionRate(sessionId, rate) | String, Double? → Result<Unit> | sync |  | rate = execution.rate of the returned ReportSummary, null when the report has none (A-SP-27); called after createFor returns, so the rate is never stored before the report exists; a failure is only logged and does not undo REPORTED |
| 1.6.1 | CheckpointStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room runs on Dispatchers.IO |
| 1.6.2 | CheckpointStore | LifecycleDao | LifecycleDao.updateExecutionRate(sessionId, rate) | String, Double? → Int | sync |  | thread=Dispatchers.IO; the column execution_rate of the run row (live_sessions of SRS section 7.1) |
| 1.7 | LiveEngine | CheckpointStore | CheckpointStore.deleteCheckpoint(sessionId) | String → Result<Unit> | sync |  | 100 percent of the checkpoints deleted; the deletion comes after the hand over because the progress is read from the checkpoint (A-SP-44) and runs even when the hand over failed |
| 1.7.1 | CheckpointStore | LifecycleDao | LifecycleDao.deleteCheckpoint(sessionId) | String → Int | sync |  | thread=Dispatchers.IO; returns 1 row; Output: LifecycleDao = execution_rate written, checkpoint row deleted; Output: CheckpointStore = Execution rate stored in the run row, checkpoint deleted |
| 1.8 | LiveEngine | LiveEngine | Keep the actual duration and the end time unchanged for the history (internal) | — | self |  | 100 percent of actual_seconds and ended_at kept; Output: LiveEngine = ENDED handed over, end data unchanged, execution rate stored |

#### 3.1.10.2 Alternate Scenario

*None defined.*

#### 3.1.10.3 Edge Scenario

*None defined.*

#### 3.1.10.4 Exception Scenario

*None defined.*

---

### 3.1.11 Rehearsal – Run Rehearsal Without Scoring

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Rehearsal_UC_001<br>
**Description:** The SW shall let the user rehearse the script of a READY session by voice on S14 without any scoring, without changing the session state and without storing any session event.

#### 3.1.11.1 Main Scenario

##### 3.1.11.1.1 Rehearse the Script Without Scoring

###### 3.1.11.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_Rehearsal_UC_001_SQ_001<br>
**Description:** The user taps the start control of the rehearsal on S14; the recognizer starts, the script scrolls by the voice, no score is shown and the session stays READY. Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | TeleprompterEngine | AudioSettingsGuard | AsrEngine | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 shown on Pure Black, start control enabled | Ready, 20 sentences loaded, session READY | Idle | Idle | — | Stopped | — |
| 1. Tap the start control | Capture the tap on the start control and send the StartVoice event<br>*Interface: RehearsalViewModel.onEvent* | 1. Receive one user action of S14<br>2. Ask the controller to start the rehearsal by voice<br>*Incoming Interface: RehearsalViewModel.onEvent*<br>*Outgoing Interface: RehearsalController.startVoice* | 1. Stop any reading, start the recognizer and the teleprompter<br>2. Request the Default dispatcher for the rehearsal work<br>*Incoming Interface: RehearsalController.startVoice*<br>*Outgoing Interface: AppDispatchers.default* | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Ask for the engine of the rehearsal<br>*Interface: AsrEngine.prepare* | — | — | Select the engine and return its kind<br>*Interface: AsrEngine.prepare* | — |
| ↳ | — | — | 1. Check the engine kind (internal)<br>2. Record the original volume and mode, then mute the media stream<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | Store the values, then mute the stream<br>*Interface: AudioSettingsGuard.muteForRecognizer* | — | — |
| ↳ | — | — | Start the selected engine<br>*Interface: AsrEngine.start* | — | — | Start capturing the microphone<br>*Interface: AsrEngine.start* | — |
| ↳ | — | — | Start the teleprompter for the rehearsal so that the script scrolls by the voice<br>*Interface: TeleprompterEngine.startRehearsal* | Start at the first sentence, without a phase check and without writing an event<br>*Interface: TeleprompterEngine.startRehearsal* | — | — | — |
| 2. Show the running rehearsal | — | Build RehearsalUiState: rehearsal running, 20 sentences, 0 scoring items (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render the script with the stop control and no scoring item<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — |
| 3. Scroll by the voice | — | 1. Read the sentence position and the scroll mode<br>2. Build RehearsalUiState: the script scrolled to the sentence of the voice (internal)<br>*Interface: TeleprompterEngine.position* | — | 1. Stream the partial results<br>2. Publish the new sentence position<br>*Incoming Interface: AsrEngine.partials*<br>*Outgoing Interface: TeleprompterEngine.position* | — | Deliver the partial text to the teleprompter<br>*Interface: AsrEngine.partials* | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render the scrolled script<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — |
| → Output State | S14 with the script and 0 scoring items | Rehearsal running, session READY | Rehearsal by voice running | Scrolling by the voice | — | Running, delivering text | — |

###### 3.1.11.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_001_SQ_001

#### Sequence: LD_Rehearsal_UC_001_SQ_001 — Rehearse the script without scoring   (Scenario: LD_Rehearsal_UC_001_SC_MAIN_001)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=TeleprompterEngine · P6=AudioSettingsGuard · P7=AsrEngine · P8=AppDispatchers
Input States: RehearsalScreen = S14 shown on Pure Black, start control enabled; RehearsalViewModel = Ready, 20 sentences loaded, session READY; RehearsalController = Idle; AsrEngine = Stopped; TeleprompterEngine = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the start control of the rehearsal on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StartVoice; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.startVoice(sessionId) | String → Result<AsrEngineKind> | sync |  | main-safe; no phase change, no foreground service, no checkpoint |
| 1.1.1.1 | RehearsalController | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the start continues on Dispatchers.Default |
| 1.1.1.2 | RehearsalController | AsrEngine | AsrEngine.prepare(config) | AsrConfig → Result<AsrEngineKind> | sync |  | same selection as at the start of a session; adapter details in LD_LivePrecheck_UC_002_SQ_004 to SQ_006 |
| 1.1.1.3 | RehearsalController | RehearsalController | Check the engine kind (internal) | — | self | alt [platform recognizer chosen] |  |
| 1.1.1.3.1 | RehearsalController | AudioSettingsGuard | AudioSettingsGuard.muteForRecognizer(sessionId) | String → Result<Unit> | sync |  | only with the platform recognizer |
| 1.1.1.3.2 | — | — | — | — | — | end |  |
| 1.1.1.4 | RehearsalController | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | ASR running within 5 s of the tap; audio stays in RAM |
| 1.1.1.5 | RehearsalController | TeleprompterEngine | TeleprompterEngine.startRehearsal(sessionId) | String → Result<Unit> | sync |  | rehearsal start of F07 (A-SP-30): no phase check, no event written, the session stays READY; Output: RehearsalController = Rehearsal by voice running |
| 1.1.2 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: rehearsal running, 20 sentences, 0 scoring items (internal) | — | self |  | no score, no violation, no speed, no coverage |
| 1.1.3 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; session stays READY |
| 2 | AsrEngine | TeleprompterEngine | AsrEngine.partials() | — → AsrPartial | async |  | first text within 5 s of the tap; 0 bytes of audio stored; Output: AsrEngine = Running, delivering text |
| 2.1 | TeleprompterEngine | RehearsalViewModel | TeleprompterEngine.position() | — → TeleprompterPosition | async |  | thread=Main; no violation event and no mandatory event is written; Output: TeleprompterEngine = Scrolling by the voice |
| 2.1.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: the script scrolled to the sentence of the voice (internal) | — | self |  |  |
| 2.1.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 with the script and 0 scoring items; Output: RehearsalViewModel = Rehearsal running, session READY |

#### 3.1.11.2 Alternate Scenario

##### 3.1.11.2.1 Show No Score to a Pro User

###### 3.1.11.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Rehearsal_UC_001_SQ_002<br>
**Description:** A Pro user taps the start control of the rehearsal on S14; the rehearsal runs as in the main sequence and no scoring item is shown because the scoring is deferred. Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController |
| --- | --- | --- | --- |
| Input State | S14 shown on Pure Black, start control enabled | Ready, session READY, Pro plan | Idle |
| 1. tap the start control of the rehearsal on S14 | tap the start control of the rehearsal on S14<br>*Interface: Not needed* | — | — |
| ↳ | Call RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | Receive RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | — |
| ↳ | — | Call RehearsalController.startVoice<br>*Interface: RehearsalController.startVoice* | Receive RehearsalController.startVoice<br>*Interface: RehearsalController.startVoice* |
| 3. Build RehearsalUiState: rehearsal running, 0 scoring items | — | Build RehearsalUiState: rehearsal running, 0 scoring items, whatever the plan (internal)<br>*Interface: Not needed* | — |
| 4. Publish RehearsalViewModel.uiState | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — |
| → Output State | S14 with the script and 0 scoring items for the Pro plan | Rehearsal running, session READY | Rehearsal by voice running |

###### 3.1.11.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_001_SQ_002

#### Sequence: LD_Rehearsal_UC_001_SQ_002 — Show no score to a Pro user   (Scenario: LD_Rehearsal_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController
Input States: RehearsalScreen = S14 shown on Pure Black, start control enabled; RehearsalViewModel = Ready, session READY, Pro plan; RehearsalController = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the start control of the rehearsal on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StartVoice; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.startVoice(sessionId) | String → Result<AsrEngineKind> | sync |  | main-safe; no phase change, no foreground service, no checkpoint; Output: RehearsalController = Rehearsal by voice running |
| 2 | — | — | — | — | — | ref [LD_Rehearsal_UC_001_SQ_001] | Step 1 only, from row 1.1.1.1 on; engine selection, recognizer start and teleprompter start as in the main sequence; only RehearsalController starts the recognizer for a rehearsal (A-SP-55) |
| 3 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: rehearsal running, 0 scoring items, whatever the plan (internal) | — | self |  | scoring is Pro and deferred to P2 (BR-003); the plan is not queried in the MVP |
| 4 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; session stays READY; Output: RehearsalScreen = S14 with the script and 0 scoring items for the Pro plan; Output: RehearsalViewModel = Rehearsal running, session READY |

##### 3.1.11.2.2 End the Rehearsal

###### 3.1.11.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Rehearsal_UC_001_SQ_003<br>
**Description:** The user taps the stop control of the rehearsal on S14; the recognizer stops, the microphone is released within 2 seconds, the session stays READY and nothing is stored. Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | TeleprompterEngine | AudioSettingsGuard | AsrEngine |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 shown on Pure Black, start control enabled | Rehearsal running, session READY | Rehearsal by voice running | Scrolling by the voice | — | Running |
| 1. Tap the stop control | Capture the tap on the stop control and send the StopVoice event<br>*Interface: RehearsalViewModel.onEvent* | 1. Receive one user action of S14<br>2. Ask the controller to stop the rehearsal by voice<br>*Incoming Interface: RehearsalViewModel.onEvent*<br>*Outgoing Interface: RehearsalController.stopVoice* | Stop the teleprompter and the recognizer and release the microphone<br>*Interface: RehearsalController.stopVoice* | — | — | — |
| 2. Stop and release | — | — | Stop the teleprompter<br>*Interface: TeleprompterEngine.stop* | Stop<br>*Interface: TeleprompterEngine.stop* | — | — |
| ↳ | — | — | Stop the recognizer and release the microphone<br>*Interface: AsrEngine.stop* | — | — | Stop the engine and release the microphone<br>*Interface: AsrEngine.stop* |
| ↳ | — | — | 1. Check the engine kind that ran (internal)<br>2. Restore the volume changed for the recognizer<br>*Interface: AudioSettingsGuard.restore* | — | Restore the values and delete the record<br>*Interface: AudioSettingsGuard.restore* | — |
| 3. Show the start control | — | Build RehearsalUiState: rehearsal stopped, start control displayed (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render the script with the start control<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — |
| → Output State | S14 with the script and the start control | Rehearsal stopped, session READY | Idle | Stopped | — | Stopped, microphone released |

###### 3.1.11.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_001_SQ_003

#### Sequence: LD_Rehearsal_UC_001_SQ_003 — End the rehearsal   (Scenario: LD_Rehearsal_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=TeleprompterEngine · P6=AudioSettingsGuard · P7=AsrEngine
Input States: RehearsalScreen = S14 shown on Pure Black, start control enabled; RehearsalViewModel = Rehearsal running, session READY; RehearsalController = Rehearsal by voice running; AsrEngine = Running; TeleprompterEngine = Scrolling by the voice
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the stop control of the rehearsal on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StopVoice; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.stopVoice() | — → Result<Unit> | sync |  | within 2 s of the tap |
| 1.1.1.1 | RehearsalController | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | nothing is stored; Output: TeleprompterEngine = Stopped |
| 1.1.1.2 | RehearsalController | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | microphone released; 0 bytes of audio stored; Output: AsrEngine = Stopped, microphone released |
| 1.1.1.3 | RehearsalController | RehearsalController | Check the engine kind that ran (internal) | — | self | alt [platform recognizer ran] |  |
| 1.1.1.3.1 | RehearsalController | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = false; Output: RehearsalController = Idle |
| 1.1.1.3.2 | — | — | — | — | — | end |  |
| 1.1.2 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: rehearsal stopped, start control displayed (internal) | — | self |  | 0 events and 0 checkpoints stored; session READY |
| 1.1.3 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 with the script and the start control; Output: RehearsalViewModel = Rehearsal stopped, session READY |

#### 3.1.11.3 Edge Scenario

*None defined.*

#### 3.1.11.4 Exception Scenario

##### 3.1.11.4.1 Disable the Rehearsal Start When the Microphone Permission Is Denied

###### 3.1.11.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_Rehearsal_UC_001_SQ_004<br>
**Description:** The user denies the microphone permission request on S14; the start control is disabled and the guidance to the app settings is shown; after the grant the control is enabled again within 1 second. Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | DeviceStatusMonitor | RuntimePermissionApi | ProcessLifecycle | SystemSettingsApi |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 shown, start control enabled | Ready, session READY | Mic permission not granted | — | — | — |
| 1. Request the permission | Capture the tap and send the RequestMicPermission event<br>*Interface: RehearsalViewModel.onEvent* | Receive one user action of S14<br>*Interface: RehearsalViewModel.onEvent* | — | — | — | — |
| ↳ | 1. Stream one-shot effects of S14: permission request and system settings<br>2. Show the system permission dialog<br>*Incoming Interface: RehearsalViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Ask the screen to show the system permission request<br>*Interface: RehearsalViewModel.effects* | — | Show the system permission request<br>*Interface: ActivityResultLauncher.launch* | — | — |
| 2. Handle the denial | Send the PermissionResult event with granted = false<br>*Interface: RehearsalViewModel.onEvent* | 1. Receive one user action of S14<br>2. Read the permission again<br>*Incoming Interface: RehearsalViewModel.onEvent*<br>*Outgoing Interface: DeviceStatusMonitor.snapshot* | 1. Return the snapshot with micGranted = false<br>2. Read the state of the microphone permission<br>*Incoming Interface: DeviceStatusMonitor.snapshot*<br>*Outgoing Interface: ContextCompat.checkSelfPermission* | Return the permission state: denied<br>*Interface: ContextCompat.checkSelfPermission* | — | — |
| ↳ | — | Build RehearsalUiState: start control disabled and the settings guidance (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render the start control as disabled and the guidance to grant the permission in the app settings<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — |
| 3. Grant in the settings and return | Capture the tap and send the OpenAppSettings event<br>*Interface: RehearsalViewModel.onEvent* | Receive one user action of S14<br>*Interface: RehearsalViewModel.onEvent* | — | — | — | — |
| ↳ | 1. Stream one-shot effects of S14: permission request and system settings<br>2. Open the app details screen of the system<br>*Incoming Interface: RehearsalViewModel.effects*<br>*Outgoing Interface: Context.startActivity* | Ask the screen to open the app settings<br>*Interface: RehearsalViewModel.effects* | — | — | — | Open the app details or battery-optimization settings screen<br>*Interface: Context.startActivity* |
| ↳ | — | — | 1. Receive the return of the app to the foreground<br>2. Read the state of the microphone permission again<br>*Incoming Interface: DefaultLifecycleObserver.onStart*<br>*Outgoing Interface: ContextCompat.checkSelfPermission* | Return the permission state: granted<br>*Interface: ContextCompat.checkSelfPermission* | Report that the app is visible again<br>*Interface: DefaultLifecycleObserver.onStart* | — |
| ↳ | — | 1. Stream a new snapshot when permission, battery, charging or foreground changes<br>2. Build RehearsalUiState: start control enabled (internal)<br>*Interface: DeviceStatusMonitor.changes* | Publish the new snapshot<br>*Interface: DeviceStatusMonitor.changes* | — | — | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render the start control as enabled<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — |
| → Output State | Start control disabled, then enabled after the grant | Guidance shown, then closed | Permission granted after the user returns | — | — | — |

###### 3.1.11.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_001_SQ_004

#### Sequence: LD_Rehearsal_UC_001_SQ_004 — Disable the rehearsal start when the microphone permission is denied   (Scenario: LD_Rehearsal_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=DeviceStatusMonitor · P5=RuntimePermissionApi · P6=ProcessLifecycle · P7=SystemSettingsApi
Input States: RehearsalScreen = S14 shown, start control enabled; RehearsalViewModel = Ready, session READY; DeviceStatusMonitor = Mic permission not granted
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the start control of the rehearsal on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent RequestMicPermission; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.effects() | — → RehearsalUiEffect | async |  | UiEffect RequestPermission(RECORD_AUDIO); thread=Main |
| 1.1.1.1 | RehearsalScreen | RuntimePermissionApi | ActivityResultLauncher.launch(input) | String → Unit | sync |  | the user denies |
| 2 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent PermissionResult; thread=Main |
| 2.1 | RehearsalViewModel | DeviceStatusMonitor | DeviceStatusMonitor.snapshot() | — → DeviceSnapshot | sync |  | main-safe |
| 2.1.1 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = denied |
| 2.2 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: start control disabled and the settings guidance (internal) | — | self |  | 0 recognizers started |
| 2.3 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; wording outside the SRS (A-F10-130) |
| 3 | User | RehearsalScreen | tap the guidance to open the app settings | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent OpenAppSettings; thread=Main |
| 3.1.1 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.effects() | — → RehearsalUiEffect | async |  | UiEffect OpenSystemSettings(APP_DETAILS); thread=Main |
| 3.1.1.1 | RehearsalScreen | SystemSettingsApi | Context.startActivity(intent) | Intent → Unit | sync |  | the user grants the microphone permission |
| 4 | ProcessLifecycle | DeviceStatusMonitor | DefaultLifecycleObserver.onStart(owner) | LifecycleOwner → Unit | async |  | 1 s budget starts; thread=Main |
| 4.1 | DeviceStatusMonitor | RuntimePermissionApi | ContextCompat.checkSelfPermission(context, permission) | Context, String → Int | sync |  | RECORD_AUDIO = granted |
| 4.2 | DeviceStatusMonitor | RehearsalViewModel | DeviceStatusMonitor.changes() | — → DeviceSnapshot | async |  | micGranted = true; Output: DeviceStatusMonitor = Permission granted after the user returns |
| 4.2.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: start control enabled (internal) | — | self |  |  |
| 4.2.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; within 1 s of the return; Output: RehearsalScreen = Start control disabled, then enabled after the grant; Output: RehearsalViewModel = Guidance shown, then closed |

---

### 3.1.12 Rehearsal – Listen to the Script with the Device Voice

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Rehearsal_UC_002<br>
**Description:** The SW shall let the user listen to the script of a READY session read aloud sentence by sentence by the text-to-speech voice of the device on S14, marking the sentence being read and showing the estimated duration, without the microphone and without storing any audio.

#### 3.1.12.1 Main Scenario

##### 3.1.12.1.1 Read the Script Aloud with the Device Voice

###### 3.1.12.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_Rehearsal_UC_002_SQ_001<br>
**Description:** The user taps "Nghe thử" on S14 with no microphone permission; the device voice reads the 20 sentences in order, the current sentence is marked, the estimate is shown and the control changes to "Dừng". Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | TeleprompterEngine | AudioFocusMonitor | TtsReader | AudioManager | TextToSpeech |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 shown on Pure Black, control "Nghe thử" displayed | Ready, 20 sentences loaded, session READY | Idle, listen available | Idle | — | Vietnamese voice that runs on the device selected | — | — |
| 1. tap the control "Nghe thử" on S14 | tap the control "Nghe thử" on S14<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Call RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | Receive RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Call RehearsalController.startListening<br>*Interface: RehearsalController.startListening* | Receive RehearsalController.startListening<br>*Interface: RehearsalController.startListening* | — | — | — | — | — |
| ↳ | — | — | Call TeleprompterEngine.startRehearsal<br>*Interface: TeleprompterEngine.startRehearsal* | Receive TeleprompterEngine.startRehearsal<br>*Interface: TeleprompterEngine.startRehearsal* | — | — | — | — |
| ↳ | — | — | Call TeleprompterEngine.sentences<br>*Interface: TeleprompterEngine.sentences* | Receive TeleprompterEngine.sentences<br>*Interface: TeleprompterEngine.sentences* | — | — | — | — |
| ↳ | — | — | Call TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | Receive TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — | — | — |
| ↳ | — | — | Call TtsReader.estimateMs<br>*Interface: TtsReader.estimateMs* | — | — | Receive TtsReader.estimateMs<br>*Interface: TtsReader.estimateMs* | — | — |
| ↳ | — | — | Call AudioFocusMonitor.requestFocus<br>*Interface: AudioFocusMonitor.requestFocus* | — | Receive AudioFocusMonitor.requestFocus<br>*Interface: AudioFocusMonitor.requestFocus* | — | — | — |
| ↳ | — | — | — | — | Call AudioManager.requestAudioFocus<br>*Interface: AudioManager.requestAudioFocus* | — | Receive AudioManager.requestAudioFocus<br>*Interface: AudioManager.requestAudioFocus* | — |
| ↳ | — | — | Call TtsReader.speak<br>*Interface: TtsReader.speak* | — | — | Receive TtsReader.speak<br>*Interface: TtsReader.speak* | — | — |
| ↳ | — | — | — | — | — | Call TextToSpeech.setOnUtteranceProgressListener<br>*Interface: TextToSpeech.setOnUtteranceProgressListener* | — | Receive TextToSpeech.setOnUtteranceProgressListener<br>*Interface: TextToSpeech.setOnUtteranceProgressListener* |
| ↳ | — | — | — | — | — | Queue the utterance of each sentence (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | — | — | Call TextToSpeech.speak<br>*Interface: TextToSpeech.speak* | — | Receive TextToSpeech.speak<br>*Interface: TextToSpeech.speak* |
| ↳ | — | Build RehearsalUiState: reading running, estimate shown, control "Dừng" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — | — |
| 2. Publish UtteranceProgressListener.onStart | — | — | — | — | — | Receive UtteranceProgressListener.onStart<br>*Interface: UtteranceProgressListener.onStart* | — | Publish UtteranceProgressListener.onStart<br>*Interface: UtteranceProgressListener.onStart* |
| ↳ | — | — | Receive TtsReader.events<br>*Interface: TtsReader.events* | — | — | Publish TtsReader.events<br>*Interface: TtsReader.events* | — | — |
| ↳ | — | Receive RehearsalController.progress<br>*Interface: RehearsalController.progress* | Publish RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — | — |
| ↳ | — | Build RehearsalUiState: sentence 1 marked, estimate shown, control "Dừng" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — | — |
| 3. Publish UtteranceProgressListener.onDone | — | — | — | — | — | Receive UtteranceProgressListener.onDone<br>*Interface: UtteranceProgressListener.onDone* | — | Publish UtteranceProgressListener.onDone<br>*Interface: UtteranceProgressListener.onDone* |
| ↳ | — | — | Receive TtsReader.events<br>*Interface: TtsReader.events* | — | — | Publish TtsReader.events<br>*Interface: TtsReader.events* | — | — |
| ↳ | — | — | Check whether the sentence that ended is the last one (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | Call AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | Receive AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — |
| ↳ | — | — | — | — | Call AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — | Receive AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — |
| ↳ | — | Receive RehearsalController.progress<br>*Interface: RehearsalController.progress* | Publish RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — | — |
| ↳ | — | Build RehearsalUiState: reading finished, no sentence marked, control "Nghe thử" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — | — |
| → Output State | S14 with the control "Nghe thử" after the reading | Reading finished, session READY | Idle | Stopped, the sentences were read once | Focus given back | Queue empty | — | — |

###### 3.1.12.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_002_SQ_001

#### Sequence: LD_Rehearsal_UC_002_SQ_001 — Read the script aloud with the device voice   (Scenario: LD_Rehearsal_UC_002_SC_MAIN_001)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=TeleprompterEngine · P6=AudioFocusMonitor · P7=TtsReader · P8=AudioManager · P9=TextToSpeech
Input States: RehearsalScreen = S14 shown on Pure Black, control "Nghe thử" displayed; RehearsalViewModel = Ready, 20 sentences loaded, session READY; RehearsalController = Idle, listen available; TtsReader = Vietnamese voice that runs on the device selected; TeleprompterEngine = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the control "Nghe thử" on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StartListen; no microphone permission needed; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.startListening(sessionId) | String → Result<ListenPlan> | sync |  | main-safe; the reading starts within 2 s |
| 1.1.1.1 | RehearsalController | TeleprompterEngine | TeleprompterEngine.startRehearsal(sessionId) | String → Result<Unit> | sync |  | A-SP-30: the teleprompter is started only to load and split the script; no phase check, no event written, the session stays READY |
| 1.1.1.2 | RehearsalController | TeleprompterEngine | TeleprompterEngine.sentences() | — → StateFlow<List<SentenceUnit>> | sync |  | the first value of the flow (`.value`): 20 sentences, the single source of the split; the texts go to the estimate and to the reading |
| 1.1.1.3 | RehearsalController | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | the teleprompter is not needed for the reading with the device voice; Output: TeleprompterEngine = Stopped, the sentences were read once |
| 1.1.1.4 | RehearsalController | TtsReader | TtsReader.estimateMs(sentences) | List<String> → Long | sync |  | syllables divided by the speaking rate; within 20 percent of the measured duration |
| 1.1.1.5 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.requestFocus(purpose) | FocusPurpose → Boolean | sync |  | FocusPurpose READING |
| 1.1.1.5.1 | AudioFocusMonitor | AudioManager | AudioManager.requestAudioFocus(focusRequest) | AudioFocusRequest → Int | sync |  | AUDIOFOCUS_GAIN_TRANSIENT |
| 1.1.1.6 | RehearsalController | TtsReader | TtsReader.speak(sentences) | List<String> → Unit | sync |  | reading starts within 2 s of the tap; no microphone, no permission request |
| 1.1.1.6.1 | TtsReader | TextToSpeech | TextToSpeech.setOnUtteranceProgressListener(listener) | UtteranceProgressListener → Int | sync |  | API not verified (A-F10-124) |
| 1.1.1.6.2 | TtsReader | TtsReader | Queue the utterance of each sentence (internal) | — | self | loop [for each of the 20 sentences] |  |
| 1.1.1.6.2.1 | TtsReader | TextToSpeech | TextToSpeech.speak(text, queueMode, params, utteranceId) | CharSequence, Int, Bundle?, String → Int | sync |  | QUEUE_ADD; the text stays on the device |
| 1.1.1.6.2.2 | — | — | — | — | — | end |  |
| 1.1.2 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: reading running, estimate shown, control "Dừng" (internal) | — | self |  | session READY; 0 bytes of audio stored |
| 1.1.3 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; S14 on Pure Black |
| 2 | TextToSpeech | TtsReader | UtteranceProgressListener.onStart(utteranceId) | String → Unit | async |  | API not verified (A-F10-124); thread=binder thread of the TTS service |
| 2.1 | TtsReader | RehearsalController | TtsReader.events() | — → TtsEvent | async |  | thread=Dispatchers.Default |
| 2.1.1 | RehearsalController | RehearsalViewModel | RehearsalController.progress() | — → ListenProgress | async |  | the marked sentence is the one whose reading started most recently |
| 2.1.1.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: sentence 1 marked, estimate shown, control "Dừng" (internal) | — | self |  | the estimate is shown within 1 s of the start |
| 2.1.1.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; S14 on Pure Black; Output: RehearsalScreen = S14 with sentence 1 marked, estimate shown and control "Dừng" |
| 3 | TextToSpeech | TtsReader | UtteranceProgressListener.onDone(utteranceId) | String → Unit | async |  | API not verified on a device (A-F10-216); one call per sentence: step 2 and step 3 repeat for each of the 20 sentences; thread=binder thread of the TTS service |
| 3.1 | TtsReader | RehearsalController | TtsReader.events() | — → TtsEvent | async |  | thread=Dispatchers.Default |
| 3.1.1 | RehearsalController | RehearsalController | Check whether the sentence that ended is the last one (internal) | — | self | alt [the sentence is the last of the queue] | an event that arrives while the controller is Idle is ignored (A-F10-225) |
| 3.1.1.1 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.abandonFocus() | — → Unit | sync |  | only the last sentence gives the focus back; the control returns to "Nghe thử" |
| 3.1.1.1.1 | AudioFocusMonitor | AudioManager | AudioManager.abandonAudioFocusRequest(focusRequest) | AudioFocusRequest → Int | sync |  | Output: AudioFocusMonitor = Focus given back |
| 3.1.1.2 | RehearsalController | RehearsalViewModel | RehearsalController.progress() | — → ListenProgress | async |  | no event and no checkpoint stored; Output: RehearsalController = Idle; Output: TtsReader = Queue empty |
| 3.1.1.2.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: reading finished, no sentence marked, control "Nghe thử" (internal) | — | self |  | session READY |
| 3.1.1.2.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 with the control "Nghe thử" after the reading; Output: RehearsalViewModel = Reading finished, session READY |
| 3.1.1.3 | — | — | — | — | — | else [the sentence is not the last] | the focus stays taken and the next sentence starts: step 2 runs again for the next sentence |
| 3.1.1.4 | — | — | — | — | — | end |  |

#### 3.1.12.2 Alternate Scenario

##### 3.1.12.2.1 Stop the Reading When the User Taps Stop

###### 3.1.12.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Rehearsal_UC_002_SQ_002<br>
**Description:** The user taps "Dừng" while sentence 7 is read; the reading stops within 1 second, the mark is removed and the control returns to "Nghe thử". Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | AudioFocusMonitor | TtsReader | AudioManager | TextToSpeech |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 with sentence 7 marked, control "Dừng" displayed | Reading running, session READY | Reading running | Focus held for the reading | Speaking sentence 7 | — | — |
| 1. tap the control "Dừng" on S14 | tap the control "Dừng" on S14<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Call RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | Receive RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Call RehearsalController.stopListening<br>*Interface: RehearsalController.stopListening* | Receive RehearsalController.stopListening<br>*Interface: RehearsalController.stopListening* | — | — | — | — |
| ↳ | — | — | Call TtsReader.stop<br>*Interface: TtsReader.stop* | — | Receive TtsReader.stop<br>*Interface: TtsReader.stop* | — | — |
| ↳ | — | — | — | — | Call TextToSpeech.stop<br>*Interface: TextToSpeech.stop* | — | Receive TextToSpeech.stop<br>*Interface: TextToSpeech.stop* |
| ↳ | — | — | Call AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | Receive AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — |
| ↳ | — | — | — | Call AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — | Receive AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — |
| ↳ | — | Receive RehearsalController.progress<br>*Interface: RehearsalController.progress* | Publish RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — |
| ↳ | — | Build RehearsalUiState: no sentence marked, control "Nghe thử" (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — |
| 2. Publish UtteranceProgressListener.onDone | — | — | — | — | Receive UtteranceProgressListener.onDone<br>*Interface: UtteranceProgressListener.onDone* | — | Publish UtteranceProgressListener.onDone<br>*Interface: UtteranceProgressListener.onDone* |
| ↳ | — | — | Receive TtsReader.events<br>*Interface: TtsReader.events* | — | Publish TtsReader.events<br>*Interface: TtsReader.events* | — | — |
| ↳ | — | — | Ignore the event because the controller is Idle (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | S14 without a mark, control "Nghe thử" displayed | Reading stopped, session READY | Idle | Focus released | Silent | — | — |

###### 3.1.12.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_002_SQ_002

#### Sequence: LD_Rehearsal_UC_002_SQ_002 — Stop the reading when the user taps Dừng   (Scenario: LD_Rehearsal_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=AudioFocusMonitor · P6=TtsReader · P7=AudioManager · P8=TextToSpeech
Input States: RehearsalScreen = S14 with sentence 7 marked, control "Dừng" displayed; RehearsalViewModel = Reading running, session READY; RehearsalController = Reading running; TtsReader = Speaking sentence 7; AudioFocusMonitor = Focus held for the reading
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the control "Dừng" on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StopListen; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.stopListening() | — → Unit | sync |  | audio silent within 1 s |
| 1.1.1.1 | RehearsalController | TtsReader | TtsReader.stop() | — → Unit | sync |  | the queue is cleared |
| 1.1.1.1.1 | TtsReader | TextToSpeech | TextToSpeech.stop() | — → Int | sync |  | API not verified (A-F10-124); Output: TtsReader = Silent |
| 1.1.1.2 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.abandonFocus() | — → Unit | sync |  | focus released |
| 1.1.1.2.1 | AudioFocusMonitor | AudioManager | AudioManager.abandonAudioFocusRequest(focusRequest) | AudioFocusRequest → Int | sync |  | Output: AudioFocusMonitor = Focus released |
| 1.1.1.3 | RehearsalController | RehearsalViewModel | RehearsalController.progress() | — → ListenProgress | async |  | 0 events and 0 checkpoints stored; Output: RehearsalController = Idle |
| 1.1.1.3.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: no sentence marked, control "Nghe thử" (internal) | — | self |  | session READY; within 1 s of the tap |
| 1.1.1.3.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 without a mark, control "Nghe thử" displayed; Output: RehearsalViewModel = Reading stopped, session READY |
| 2 | TextToSpeech | TtsReader | UtteranceProgressListener.onDone(utteranceId) | String → Unit | async |  | a late callback of sentence 7 that was already in flight when the queue was cleared; thread=binder thread of the TTS service |
| 2.1 | TtsReader | RehearsalController | TtsReader.events() | — → TtsEvent | async |  | thread=Dispatchers.Default |
| 2.1.1 | RehearsalController | RehearsalController | Ignore the event because the controller is Idle (internal) | — | self |  | no progress, no UI state and no second abandonFocus (A-F10-225) |

##### 3.1.12.2.2 Switch from the Voice-Following Rehearsal to the Device Voice

###### 3.1.12.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Rehearsal_UC_002_SQ_003<br>
**Description:** The user taps "Nghe thử" while the rehearsal by voice runs; the recognizer stops, the microphone is released and the audio settings are restored before the reading starts, and the session stays READY. Trigger: Touch

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | TeleprompterEngine | AudioSettingsGuard | AsrEngine |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 with the control "Nghe thử" displayed | Rehearsal by voice running, session READY | Rehearsal by voice running | Scrolling by the voice | — | Running, microphone captured |
| 1. tap the control "Nghe thử" on S14 | tap the control "Nghe thử" on S14<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Call RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | Receive RehearsalViewModel.onEvent<br>*Interface: RehearsalViewModel.onEvent* | — | — | — | — |
| ↳ | — | Call RehearsalController.startListening<br>*Interface: RehearsalController.startListening* | Receive RehearsalController.startListening<br>*Interface: RehearsalController.startListening* | — | — | — |
| ↳ | — | — | Call TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | Receive TeleprompterEngine.stop<br>*Interface: TeleprompterEngine.stop* | — | — |
| ↳ | — | — | Call AsrEngine.stop<br>*Interface: AsrEngine.stop* | — | — | Receive AsrEngine.stop<br>*Interface: AsrEngine.stop* |
| ↳ | — | — | Call AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — | Receive AudioSettingsGuard.restore<br>*Interface: AudioSettingsGuard.restore* | — |
| 3. Build RehearsalUiState: reading running, sentence marked,  | — | Build RehearsalUiState: reading running, sentence marked, control "Dừng" (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Publish RehearsalViewModel.uiState | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — |
| → Output State | S14 with the marked sentence and the control "Dừng" | Reading running, session READY | Reading running | Stopped | — | Stopped, microphone released |

###### 3.1.12.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_002_SQ_003

#### Sequence: LD_Rehearsal_UC_002_SQ_003 — Switch from the voice-following rehearsal to the device voice   (Scenario: LD_Rehearsal_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=TeleprompterEngine · P6=AudioSettingsGuard · P7=AsrEngine
Input States: RehearsalScreen = S14 with the control "Nghe thử" displayed; RehearsalViewModel = Rehearsal by voice running, session READY; RehearsalController = Rehearsal by voice running; AsrEngine = Running, microphone captured; TeleprompterEngine = Scrolling by the voice
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | RehearsalScreen | tap the control "Nghe thử" on S14 | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.onEvent(event) | RehearsalUiEvent → Unit | sync |  | UiEvent StartListen; thread=Main |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.startListening(sessionId) | String → Result<ListenPlan> | sync |  | the rehearsal by voice and the reading never run together |
| 1.1.1.1 | RehearsalController | TeleprompterEngine | TeleprompterEngine.stop() | — → Unit | sync |  | nothing is stored; Output: TeleprompterEngine = Stopped |
| 1.1.1.2 | RehearsalController | AsrEngine | AsrEngine.stop() | — → Unit | sync |  | 0 ms of overlap with the reading; Output: AsrEngine = Stopped, microphone released |
| 1.1.1.3 | RehearsalController | AudioSettingsGuard | AudioSettingsGuard.restore(keepRecord) | Boolean → Result<Boolean> | sync |  | keepRecord = false; Output: RehearsalController = Reading running |
| 2 | — | — | — | — | — | ref [LD_Rehearsal_UC_002_SQ_001] | Step 1 only, from row 1.1.1.1 on; the script is read, the focus is taken and the sentences are queued as in the main sequence; the reading starts within 2 s of the tap |
| 3 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: reading running, sentence marked, control "Dừng" (internal) | — | self |  | session READY; 0 events and 0 checkpoints stored |
| 4 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 with the marked sentence and the control "Dừng"; Output: RehearsalViewModel = Reading running, session READY |

#### 3.1.12.3 Edge Scenario

*None defined.*

#### 3.1.12.4 Exception Scenario

##### 3.1.12.4.1 Hide the Listen Control When the Device Has No Usable Vietnamese Voice

###### 3.1.12.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_Rehearsal_UC_002_SQ_004<br>
**Description:** The user opens S14 on a device with no Vietnamese voice that runs without the network; the control "Nghe thử" is hidden, the start control of the rehearsal by voice is unchanged and no error is shown. Trigger: System

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | TtsReader | TextToSpeech |
| --- | --- | --- | --- | --- | --- |
| Input State | S14 being opened | Created | Idle | Not prepared | — |
| 1. Open S14 | Collect the rehearsal state<br>*Interface: RehearsalViewModel.uiState* | 1. Expose the state of S14<br>2. Collect whether the listen control is available<br>*Incoming Interface: RehearsalViewModel.uiState*<br>*Outgoing Interface: RehearsalController.listenAvailable* | Tell whether a usable Vietnamese voice exists<br>*Interface: RehearsalController.listenAvailable* | — | — |
| 2. Look for a usable voice | — | — | Open the text-to-speech service and look for a Vietnamese voice<br>*Interface: TtsReader.prepare* | 1. Open the text-to-speech service and find a Vietnamese voice that needs no network<br>2. List the installed voices<br>*Incoming Interface: TtsReader.prepare*<br>*Outgoing Interface: TextToSpeech.getVoices* | Return the voices, none usable<br>*Interface: TextToSpeech.getVoices* |
| ↳ | — | — | — | Read the language of a voice<br>*Interface: Voice.getLocale* | Read the language of a voice<br>*Interface: Voice.getLocale* |
| ↳ | — | — | — | Read whether the voice needs the network<br>*Interface: Voice.isNetworkConnectionRequired* | Tell whether a voice needs the network<br>*Interface: Voice.isNetworkConnectionRequired* |
| ↳ | — | — | — | Return false: no usable Vietnamese voice (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | Publish listenAvailable = false (internal)<br>*Interface: Not needed* | — | — |
| 3. Hide the control | — | Build RehearsalUiState: listen control hidden, start control of the rehearsal unchanged, no error message (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Expose the state of S14<br>*Interface: RehearsalViewModel.uiState* | Render S14 without the control "Nghe thử" and with the unchanged start control<br>*Interface: RehearsalViewModel.uiState* | — | — | — |
| → Output State | S14 without "Nghe thử", start control unchanged, no error message | Listen hidden, session READY | Idle, listen not available | No usable voice | — |

###### 3.1.12.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_002_SQ_004

#### Sequence: LD_Rehearsal_UC_002_SQ_004 — Hide the listen control when the device has no usable Vietnamese voice   (Scenario: LD_Rehearsal_UC_002_SC_EXCEPTION_001)
Participants: P1=System · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=TtsReader · P6=TextToSpeech
Input States: RehearsalScreen = S14 being opened; RehearsalViewModel = Created; RehearsalController = Idle; TtsReader = Not prepared
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | RehearsalScreen | the user opens S14 and the screen subscribes to its state | — | async |  | Trigger: System; thread=Main |
| 1.1 | RehearsalScreen | RehearsalViewModel | RehearsalViewModel.uiState() | — → StateFlow<RehearsalUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 1.1.1 | RehearsalViewModel | RehearsalController | RehearsalController.listenAvailable() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription) |
| 1.1.1.1 | RehearsalController | TtsReader | TtsReader.prepare() | — → Boolean | sync |  | suspend; the flag is published when the check ends; 0 bytes of the script sent |
| 1.1.1.1.1 | TtsReader | TextToSpeech | TextToSpeech.getVoices() | — → Set<Voice> | sync |  | API not verified (A-F10-124); no Vietnamese voice that runs on the device |
| 1.1.1.1.2 | TtsReader | TextToSpeech | Voice.getLocale() | — → Locale | sync |  | no voice has the language vi-VN, or the voice is not installed |
| 1.1.1.1.3 | TtsReader | TextToSpeech | Voice.isNetworkConnectionRequired() | — → Boolean | sync |  | a Vietnamese voice that needs the network is not used, so the script text never leaves the device |
| 1.1.1.1.4 | TtsReader | TtsReader | Return false: no usable Vietnamese voice (internal) | — | self |  | no reading starts; 0 bytes sent over the network; Output: TtsReader = No usable voice |
| 1.1.1.2 | RehearsalController | RehearsalController | Publish listenAvailable = false (internal) | — | self |  | no error is raised; Output: RehearsalController = Idle, listen not available |
| 1.1.2 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: listen control hidden, start control of the rehearsal unchanged, no error message (internal) | — | self |  | session READY |
| 1.1.3 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; S14 on Pure Black; Output: RehearsalScreen = S14 without "Nghe thử", start control unchanged, no error message; Output: RehearsalViewModel = Listen hidden, session READY |

##### 3.1.12.4.2 Stop the Reading When the Audio Focus Is Lost

###### 3.1.12.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_Rehearsal_UC_002_SC_EXCEPTION_002<br>
**Sequence ID:** LD_Rehearsal_UC_002_SQ_005<br>
**Description:** An incoming call takes the audio focus while sentence 7 is read; the reading stops within 1 second, the mark is removed, the control returns to "Nghe thử" and the reading is not resumed automatically. Trigger: System

| Step | RehearsalScreen | RehearsalViewModel | RehearsalController | AudioFocusMonitor | TtsReader | AudioManager | TextToSpeech |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S14 with sentence 7 marked, control "Dừng" displayed | Reading running, session READY | Reading running | Focus held for the reading | Speaking sentence 7 | Focus held by the app | — |
| 1. an incoming call starts and the system takes the audio foc | — | — | — | — | — | an incoming call starts and the system takes the audio focus<br>*Interface: Not needed* | — |
| ↳ | — | — | — | Receive OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | — | Call OnAudioFocusChangeListener.onAudioFocusChange<br>*Interface: OnAudioFocusChangeListener.onAudioFocusChange* | — |
| ↳ | — | — | — | Convert the operating-system event into the signal FOCUS lost (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | Publish AudioFocusMonitor.signals<br>*Interface: AudioFocusMonitor.signals* | — | — | — |
| ↳ | — | — | Call TtsReader.stop<br>*Interface: TtsReader.stop* | — | Receive TtsReader.stop<br>*Interface: TtsReader.stop* | — | — |
| ↳ | — | — | — | — | Call TextToSpeech.stop<br>*Interface: TextToSpeech.stop* | — | Receive TextToSpeech.stop<br>*Interface: TextToSpeech.stop* |
| ↳ | — | — | Call AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | Receive AudioFocusMonitor.abandonFocus<br>*Interface: AudioFocusMonitor.abandonFocus* | — | — | — |
| ↳ | — | — | — | Call AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — | Receive AudioManager.abandonAudioFocusRequest<br>*Interface: AudioManager.abandonAudioFocusRequest* | — |
| ↳ | — | Receive RehearsalController.progress<br>*Interface: RehearsalController.progress* | Publish RehearsalController.progress<br>*Interface: RehearsalController.progress* | — | — | — | — |
| ↳ | — | Build RehearsalUiState: no sentence marked, control "Nghe thử" (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | Publish RehearsalViewModel.uiState<br>*Interface: RehearsalViewModel.uiState* | — | — | — | — | — |
| → Output State | S14 without a mark, control "Nghe thử" displayed | Reading stopped, session READY | Idle, no automatic resume | Focus given back | Silent | — | — |

###### 3.1.12.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Rehearsal_UC_002_SQ_005

#### Sequence: LD_Rehearsal_UC_002_SQ_005 — Stop the reading when the audio focus is lost   (Scenario: LD_Rehearsal_UC_002_SC_EXCEPTION_002)
Participants: P1=System · P2=RehearsalScreen · P3=RehearsalViewModel · P4=RehearsalController · P5=AudioFocusMonitor · P6=TtsReader · P7=AudioManager · P8=TextToSpeech
Input States: RehearsalScreen = S14 with sentence 7 marked, control "Dừng" displayed; RehearsalViewModel = Reading running, session READY; RehearsalController = Reading running; TtsReader = Speaking sentence 7; AudioFocusMonitor = Focus held for the reading; AudioManager = Focus held by the app
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AudioManager | an incoming call starts and the system takes the audio focus | — | async |  | Trigger: System; the audio focus is taken by another app; thread=Main |
| 1.1 | AudioManager | AudioFocusMonitor | OnAudioFocusChangeListener.onAudioFocusChange(focusChange) | Int → Unit | async |  | AUDIOFOCUS_LOSS_TRANSIENT; thread=Main |
| 1.1.1 | AudioFocusMonitor | AudioFocusMonitor | Convert the operating-system event into the signal FOCUS lost (internal) | — | self |  | only operating-system signals (C-4) |
| 1.1.2 | AudioFocusMonitor | RehearsalController | AudioFocusMonitor.signals() | — → InterruptionSignal | async |  | InterruptionSignal(FOCUS, lost = true); thread=Main to Dispatchers.Default; Output: AudioFocusMonitor = Signal FOCUS lost handled |
| 1.1.2.1 | RehearsalController | TtsReader | TtsReader.stop() | — → Unit | sync |  | audio silent within 1 s; no automatic resume and the focus is not requested again |
| 1.1.2.1.1 | TtsReader | TextToSpeech | TextToSpeech.stop() | — → Int | sync |  | API not verified (A-F10-124); Output: TtsReader = Silent |
| 1.1.2.2 | RehearsalController | AudioFocusMonitor | AudioFocusMonitor.abandonFocus() | — → Unit | sync |  | the focus request of the reading is dropped so that the listener of the app is removed (A-F10-225) |
| 1.1.2.2.1 | AudioFocusMonitor | AudioManager | AudioManager.abandonAudioFocusRequest(focusRequest) | AudioFocusRequest → Int | sync |  | Output: AudioFocusMonitor = Focus given back |
| 1.1.2.3 | RehearsalController | RehearsalViewModel | RehearsalController.progress() | — → ListenProgress | async |  | 0 events and 0 checkpoints stored; the later return of the focus is ignored; Output: RehearsalController = Idle, no automatic resume |
| 1.1.2.3.1 | RehearsalViewModel | RehearsalViewModel | Build RehearsalUiState: no sentence marked, control "Nghe thử" (internal) | — | self |  | session READY; within 1 s of the loss |
| 1.1.2.3.2 | RehearsalViewModel | RehearsalScreen | RehearsalViewModel.uiState() | — → RehearsalUiState | async |  | thread=Main; Output: RehearsalScreen = S14 without a mark, control "Nghe thử" displayed; Output: RehearsalViewModel = Reading stopped, session READY |


## 3.2 Software Modes

The modes follow the ten session phases of SRS section 5.2. LiveEngine is the only writer of the phase through `SessionRepository.updatePhase` (REPORTED is written by PostLiveReport, A-SP-16); it calls `LiveStateWriter.publish` after EVERY phase write, and the other components read the phase through `LiveStateHolder` (`LiveStateReader.state`, A-SP-48); it maps the scroll mode of `TeleprompterEngine.position` to the phase (VOICE to LIVE, MANUAL to PAUSED_MANUAL, TIMER_FALLBACK to FALLBACK, HELD changes nothing); the mapping runs only in LIVE, PAUSED_MANUAL and FALLBACK, and a mode that gives the phase already written is dropped as an echo (A-SP-29). On TIMER_FALLBACK it writes FALLBACK and publishes before `AsrEngine.stop()`; on VOICE while the phase is FALLBACK it calls `AsrEngine.start` (at most 2 s): success writes LIVE, failure or timeout stops the recognizer and the phase stays FALLBACK (A-SP-55, A-F10-204). Every mode works offline: the checklist, the session, the checkpoint, the end and the rehearsal send no network request (A-F10-162, A-F10-166).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Pre-live (READY, PRECHECK) | S08 start and the checklist of S09 | The user taps "Bắt đầu" on S08 and `LiveEngine.beginPrecheck` returns ALLOWED, or OVERRIDDEN after the user confirms the dialog of F04 (second call with `overridden = true`): READY to PRECHECK; a repeated tap while the phase is already PRECHECK returns the kept decision and writes nothing (A-SP-28) | "Bắt đầu Live" succeeds (LIVE); the session stays PRECHECK when the user leaves S09, when the start is refused (not in the foreground, no ASR engine) or when the override is cancelled; with no ASR engine S09 shows the message and the offer of the fixed-pace scroll mode, and accepting the offer starts the session without a recognizer (`startLiveWithoutAsr`, LIVE, A-SP-46) | No foreground service and no recognizer; the 5-second microphone test is the only use of the microphone and it starts only on a tap; the checklist is re-evaluated from `DeviceStatusMonitor.changes`; "Quyền micro" is never overridable; "Bắt đầu Live" is disabled while the permission is missing |
| LIVE | The session runs and the recognizer listens | PRECHECK to LIVE after `startLive` or `startLiveWithoutAsr`; RECOVERABLE to LIVE after `resume`; PAUSED_* and FALLBACK back to LIVE | PAUSED_INTERRUPTED, PAUSED_MANUAL or FALLBACK; ENDED by the user or by the Free limit; the process is killed (the phase stays LIVE in the database until the next start) | Foreground service of type microphone, screen kept awake, audio focus held, `InterruptionHandler` watching, checkpoint every 5 seconds, Guardian, Teleprompter and DirectorClock started; the Free session limit job is scheduled; `LiveActivityGate.isLive` is true |
| PAUSED_INTERRUPTED | Recognition is stopped because an audio resource was lost | `InterruptionHandler` reports the loss of focus, microphone or route as `InterruptionRequest.Pause` on `InterruptionHandler.requests` (also while the phase is PAUSED_MANUAL, A-F10-205) and `LiveEngine` writes the phase | The last lost resource returned and the recognizer restarted (`InterruptionRequest.Resume`, LIVE); ENDED | Banner "Mất micro" on S10; the foreground service, the checkpoint writer and the clock keep running (elapsed time keeps counting, FR-LIVE-014); restart attempts every 2 seconds and a technical log entry per failed start; each failed start is also published on `AsrEngine.errors`, where LiveTeleprompter counts 3 errors in 60 seconds and shows the fixed-pace proposal on its pane (A-SP-29); the scroll mode is not mapped to the phase in this mode, so there is no path to FALLBACK |
| PAUSED_MANUAL | The user paused the teleprompter | The scroll mode MANUAL of `TeleprompterEngine.position`; LiveEngine writes PAUSED_MANUAL | The scroll mode returns to VOICE (LIVE); an audio resource is lost (PAUSED_INTERRUPTED, A-F10-205); ENDED | Owned by LiveTeleprompter (F07); F10 keeps the service, the checkpoint writer and the Free limit counting and allows "Kết thúc"; `isLive` stays true; `InterruptionHandler` keeps the recognizer running as in LIVE (a recognition that ends or a recoverable error is followed by a new start within 2 s), so the Guardian keeps listening, and on the return to LIVE it starts a recognizer that is not running (A-SP-72) |
| FALLBACK | Fixed-pace scroll without recognition | The scroll mode TIMER_FALLBACK of `TeleprompterEngine.position` (F07 counts 3 ASR errors in 60 seconds, shows the proposal and the user accepts it, A-SP-29); LiveEngine writes FALLBACK | The scroll mode returns to VOICE (LIVE); ENDED | Owned by LiveTeleprompter (F07); F10 keeps the service and the checkpoint writer; while the phase is FALLBACK `InterruptionHandler` does not restart the recognizer and ignores the ASR state IDLE, because `LiveEngine` stops the recognizer on entering FALLBACK and starts it again on leaving (A-SP-29, A-SP-55, A-F10-204) |
| ENDED | The session is over and the end data is saved | "Kết thúc" held for 1 second on S10, the Free limit of 30 minutes, or a declined resume | The report is created and PostLiveReport writes REPORTED | Order of A-F10-202: the snapshot of the sentences, the last position and `GuardianEngine.mandatoryStatus` first, the recognizer stops, ENDED is written and published, then the engines stop, `GuardianEngine.disarm` runs, the service stops within 2 seconds, the audio settings are restored within 1 second, the end data is saved (retry every 5 seconds when it fails, A-F10-148), the progress of each block is built from the sentences and the last checkpoint, the handover goes to `ReportRepository.createFor`, the execution rate is stored and then the checkpoint is deleted (A-SP-44) |
| REPORTED | The report exists | PostLiveReport (F11) writes ENDED to REPORTED | - | F10 does nothing; the session leaves the live flow |
| RECOVERABLE | The process died during a live session and a checkpoint exists | `LiveEngine.recoverableSession` finds an open run in a live phase at the first start and writes RECOVERABLE | "Tiếp tục phiên" (LIVE); the user declines (ENDED); no checkpoint exists (READY) | S03 offers "Tiếp tục phiên" with the session name and the checkpoint time; the original volume is restored first (A-F10-136); S03 (`SessionListViewModel` of F02) shows the offer and "Bỏ phiên" calls `LiveEngine.declineResume`; "Tiếp tục phiên" opens S09 for the session and `PreLiveViewModel` runs the resume (A-F10-212); no service and no recognizer run; the microphone permission is checked on resume and the session stays RECOVERABLE when it is missing |
| Free plan limit | LIVE with a 30-minute limit | `EntitlementRepository.liveLimitMinutes()` returns 30 after the phase becomes LIVE | ENDED at 1,800 s of elapsed time (pauses and the restored time count); no limit job for the Pro plan | One one-shot job; no warning before the end (A-F10-147); one notice "free_limit_reached" on S10 before S11 |
| Rehearsal by voice | S14 without scoring | The user taps the start control of S14 while the session is READY and the microphone permission is granted | The user stops; the user leaves S14; the user starts the listen mode | The recognizer and the teleprompter (`TeleprompterEngine.startRehearsal`, A-SP-30) run; no Guardian, no violation event, no checkpoint, no foreground service, no phase change, no Free limit (A-F10-155) |
| Rehearsal listen | S14 reads the script with the device voice | The user taps "Nghe thử" and a Vietnamese voice that needs no network exists | The reading ends, the user taps "Dừng", the audio focus is lost, or the user starts the voice rehearsal | The sentences come from `TeleprompterEngine.sentences` (the teleprompter is started and stopped at once to read them, A-SP-30); audio focus (READING) held; one utterance per sentence; the marked sentence follows the reader; the original audio settings are restored before the first sentence; no resume after the focus returns (A-F10-156) |
| Thermal hint | A hint over LIVE when the device is hot | `DeviceStatusMonitor.thermal` reports SEVERE or higher (API 29 and later, A-F10-123) | The level falls below SEVERE | `thermalHint` in `SessionPaneState` makes the panes reduce non-essential effects for 5 seconds and suggests a charger or removing the case; alerts of severity 3 are never reduced (A-F10-154) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers` (A-SP-18). The hot path from a partial result to an alert within 300 ms belongs to LiveGuardian (F08) and LiveTeleprompter (F07); F10 takes no part in it and does no I/O on Main (A-F10-160).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | PreLiveScreen, LiveScreen, RehearsalScreen, PreLiveViewModel, LiveViewModel, RehearsalViewModel; platform callbacks of `SpeechRecognizer`, `AudioManager` and `TextToSpeech`; LiveForegroundService entry points | Main dispatcher (`AppDispatchers.main`) | UI | Each UiEvent; each Flow emission; each platform callback | `PreLiveUiState`, `LiveUiState`, `RehearsalUiState`; effect channels | StateFlow with each ViewModel as single writer; `busy` flag drops overlapping start commands; effects through `Channel(BUFFERED).receiveAsFlow()`; callbacks only forward the event to a Flow and return |
| Default | LiveEngine, InterruptionHandler, CheckpointWriter, AsrEngine, RehearsalController, MicTestService, ChecklistEvaluator | Dispatchers.Default (`AppDispatchers.default`) | Normal | The commands of the ViewModels; each interruption signal; every 5 seconds (checkpoint); one-shot job at 1,800 s (Free limit); every 2 seconds while a restart fails; the 5-second retry of the end data | Phase `StateFlow` of LiveEngine, lost-resource set, ASR state, end data kept in RAM | LiveEngine is the single writer of the phase and serializes its commands with a `Mutex`; the lost-resource set is confined to the one coroutine of InterruptionHandler; `AsrEngine.stop` ends the capture coroutine before any new `start`; jobs are cancelled at ENDED |
| asr-capture | SherpaOnnxAdapter (capture and decoding of the offline engine) | One dedicated single-thread dispatcher created by AsrEngine inside module `asr` (not from `AppDispatchers`, because `AudioRecord.read` blocks) | Audio (`THREAD_PRIORITY_URGENT_AUDIO`) | While the session runs with the offline model engine | `AudioRecord` buffer, model in RAM | The thread owns both; results leave through `flowOn(AppDispatchers.default)`; the buffer is dropped after each decode (BR-004) |
| IO | CheckpointStore, LifecycleDao, DeviceStatusMonitor, AudioSettingsGuard, MicLevelProbe | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | Each checkpoint write; each run write; the log entries of `TechLogStore`; each device read; the 5-second microphone test | Room tables `checkpoints`, `live_runs`, `audio_backup`; `AudioRecord` of the test | Room transactions per call; the checkpoint row is overwritten by one writer (CheckpointWriter); one microphone test at a time (a second tap is ignored while `running` is true) |

## 3.4 Resource Usage

The SRS gives no CPU or RAM requirement for this function; the constraints are NFR-PERF-003 (start within 5 seconds), NFR-BAT-001 (battery 20 percent or less in 60 minutes, a POC target) and NFR-THERM-001. The numbers below are one estimate, recorded as A-F10-161 and not yet measured ("chưa đo"), for a 2019 mid-range phone with 3 GB RAM, one LIVE session and the offline model engine.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | PreLiveScreen, LiveScreen, RehearsalScreen, PreLiveViewModel, LiveViewModel, RehearsalViewModel | 12 | 3 | 10 | CPU steady of the function 25 % or less (ASSUMPTION A-F10-161) | UiState objects and the script of at most 20 sentences; the panes of F07, F08 and F09 are counted in their own SAD |
| 2 | Default | LiveEngine, InterruptionHandler, CheckpointWriter, AsrEngine, RehearsalController, MicTestService, ChecklistEvaluator | 6 | 2 | 8 | CPU steady of the function 25 % or less (ASSUMPTION A-F10-161) | One checkpoint of about 100 bytes every 5 seconds; the peak is a restart of the recognizer |
| 3 | asr-capture | SherpaOnnxAdapter | 120 | 12 | 40 | NFR-PERF-003: model loaded and ASR running within 5 s of the tap; NFR-BAT-001 | ASSUMPTION A-F10-161: model of about 100 MB in RAM; the peak is the model load at the start; with the platform recognizer this row is replaced by about 5 MB, because the recognition runs in the system process |
| 4 | IO | CheckpointStore, LifecycleDao, DeviceStatusMonitor, AudioSettingsGuard, MicLevelProbe | 3 | 1 | 10 | NFR-PERF-001: no I/O on Main; the microphone test lasts 5 s ± 0.5 s | The peak is the 5-second microphone test, which does not overlap the LIVE session; the technical log is kept by `TechLogStore` of F01 |
| 5 | Total | All components of the function | 141 | 18 | 40 | CPU steady of the function 25 % or less (ASSUMPTION A-F10-161) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together; battery is measured only in the POC on 3 devices (SRS Q28) |
