---
component: live-engine
module: live-engine
component_id: CMP-LIVE
project_code: LD
diagram_mode: text
pipeline_status:
  PHASE_A: DONE
  PHASE_B: DONE
  PHASE_C: DONE
  PHASE_DD_REVIEW: DONE
  PHASE_BASELINE_ALIGN: SKIPPED
  PHASE_D: DONE
  PHASE_CODE_REVIEW: PENDING
last_skill: design-code-review
last_updated: 2026-12-24
dd_reviewed_hash: f43d4e17be54121c895d148246f4d9a8a45c446c411106bf131a1d124fe7c1c1
phase_a_overview: APPROVED
item_interaction: {}
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
---
Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — live-engine

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | 2026-12-24 |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-24 | 0.1 | Initial detailed design of the F08 LiveGuardian part of the module | SWE.3 F08 | AI agent (SWE.3) |  |  |

# 1 Introduction
Tài liệu này mô tả thiết kế chi tiết phần F08 LiveGuardian của module `live-engine` (CMP-LIVE): đánh giá văn bản ASR, cảnh báo, chống lặp, nhắc câu bắt buộc, cờ cảnh báo tắt và ghi sự kiện.
## 1.1 Purpose
Làm cơ sở cho hiện thực Kotlin, kiểm thử unit và truy vết từ SRS F08 tới code.
## 1.2 Scope
Trong phạm vi: 3 use case, 28 scenario của SRS F08 ở phần thuộc live-engine. Ngoài phạm vi: máy trạng thái phiên, FGS, ASR, teleprompter và director clock (F07, F09, F10); vẽ màn hình (SDD ui); lưu Room (SDD core). Các phần khác của module `live-engine` sẽ được thêm vào tài liệu này khi thiết kế Function của chúng.

Ràng buộc: không lưu âm thanh hay văn bản ASR (BR-004); đường cảnh báo không I/O, không mạng; ngân sách 300 ms từ partial tới cảnh báo (NFR-PERF-001).
## 1.3 Definitions, Acronyms, and Abbreviations
Unit ID dùng Component ID của module: `CMP-LIVE` thành `CMP_LIVE`; Component ID chi tiết của SAD ghi ở cột SWE.2 Reference. SEQ ID dùng nguyên văn Use Case ID của SWE.1. Package theo SAD và component registry (`app.livedirector.live.*`), khác quy ước `app.livedirector.liveengine` của bộ agent (A-014).

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| 1 | Guardian | Phần cảnh báo từ cấm và nhắc câu bắt buộc khi đang live |
| 2 | Partial / final | Văn bản ASR tạm (tích lũy) và văn bản chốt của một câu nói |
| 3 | Hit | Một lần một mục luật xuất hiện trong văn bản (MatchHit) |
| 4 | Cooldown | Cửa sổ 10 giây không báo lặp cùng một mục |
| 5 | Continuing sighting | Cùng mục còn nằm trong partial tích lũy, khe <= 2 giây, không thêm lần xuất hiện |
| 6 | Milestone | Mốc của director clock: lặp hoặc đổi sản phẩm |
| 7 | Warnings off | Trạng thái Guardian không nghe được; hiện dòng 'Cảnh báo từ cấm đang tắt' |

## 1.4 References

| **No.** | **Document** | **Version** | **Note** |
| --- | --- | --- | --- |
| 1 | LD_SWE1_LiveGuardian_SRS.md | v0.4 | SRS F08 |
| 2 | LD_SWE2_SAD_LiveGuardian.md | v1.0.6 | SAD F08 |
| 3 | shared_ports.md | v1.3 | Hợp đồng liên Function |
| 4 | LD_SWE3_SDD_matcher.md | v0.2 | Matcher được dùng |

## 1.5 Overview
Mục 2 phân rã module thành unit; mục 3 đặc tả từng unit; mục 4 mô tả động; mục 5 là từ điển dữ liệu; mục 6 là cấu trúc mã nguồn và bảng ánh xạ unit sang file.

# 2 Software Unit Decomposition
## 2.1 Software Unit Decomposition (Class Overview — text)

#### Class Overview: CO_live-engine — Guardian của module live-engine

| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
| --- | --- | --- | --- | --- | --- | --- |
| GuardianEngine | app.livedirector.live.guardian | domain | CMP_LIVE_UT_001 | Vòng đời Guardian: arm/disarm, đường nóng ASR tới cảnh báo, pha phiên, cờ cảnh báo tắt, câu bắt buộc. | — | AlertCooldown, MandatoryPhraseTracker, AlertSink, ViolationJournal, Matcher |
| AlertCooldown | app.livedirector.live.guardian | domain | CMP_LIVE_UT_002 | Chọn tối đa một hit mỗi kết quả; chống lặp 10 giây và 'nhìn thấy liên tục' 2 giây. | — | MatchHit |
| MandatoryPhraseTracker | app.livedirector.live.guardian | domain | CMP_LIVE_UT_003 | Trạng thái từng câu bắt buộc: nhắc theo mốc, đã nói khi đủ 80 %, bỏ lỡ khi kết thúc. | — | Matcher |
| AlertDispatcher | app.livedirector.live.alert | data | CMP_LIVE_UT_004 | Cài AlertSink: rung một lần cho cảnh báo cấm severity 3 khi cài đặt Rung bật. | AlertSink | AppSettingsStore, HapticPlayer |
| ViolationLogger | app.livedirector.live.log | data | CMP_LIVE_UT_005 | Ghi bất đồng bộ sự kiện vi phạm và câu bắt buộc; ghi lỗi thì ghi log kỹ thuật. | ViolationJournal | ViolationRepository, GuardianTechLog |
| GuardianTechLog | app.livedirector.live.log | data | CMP_LIVE_UT_006 | Log kỹ thuật dạng tệp trong thư mục riêng của app, giữ 30 ngày. | — | TechLogEntry |
| GuardianAlert | app.livedirector.live.guardian | domain | Model | Một cảnh báo hoặc thẻ nhắc | — | — |
| AlertKind | app.livedirector.live.guardian | domain | Model | Loại cảnh báo | — | — |
| GuardianMilestone | app.livedirector.live.guardian | domain | Model | Mốc đạo diễn gửi vào Guardian | — | — |
| MilestoneKind | app.livedirector.live.guardian | domain | Model | Loại mốc | — | — |
| MandatoryStatus | app.livedirector.live.guardian | domain | Model | Trạng thái một câu | — | — |
| MandatorySetup | app.livedirector.live.guardian | domain | Model | Đầu vào nạp tracker | — | — |
| MandatoryDecision | app.livedirector.live.guardian | domain | Model | Quyết định của tracker (sealed) | — | — |
| GuardianError | app.livedirector.live.guardian | domain | Model | Lỗi của arm (sealed, kế thừa Exception) | — | — |
| AlertSink | app.livedirector.live.guardian | domain | Interface | Port phản hồi thiết bị do Domain sở hữu | — | — |
| ViolationJournal | app.livedirector.live.guardian | domain | Interface | Port ghi sự kiện do Domain sở hữu; giữ hằng lưu log 30 ngày | — | — |
| TechLogEntry | app.livedirector.live.log | data | Model | Một mục log kỹ thuật | — | — |
| AsrEngine | app.livedirector.asr | — | External | Port SP-01 (F10): partials, finals, state | — | — |
| LiveStateReader | app.livedirector.core.gate | — | External | Port SP-28: pha phiên | — | — |
| LiveEngine | app.livedirector.live | — | External | F10: gọi arm và disarm | — | — |
| DirectorClock | app.livedirector.live.clock | — | External | F09: phát mốc | — | — |
| GuardianPresenter | app.livedirector.ui.live.alert | — | External | Bên thu trên màn S10 (SDD ui) | — | — |
| Matcher | app.livedirector.matcher | — | External | F05: buildIndex, findForbidden, coverage | — | — |
| EffectiveRulesResolver | app.livedirector.matcher.rules | — | External | F05: luật hiệu lực | — | — |
| SessionRepository | app.livedirector.core.session | — | External | F02: cấu hình phiên | — | — |
| ProductRepository | app.livedirector.core.product | — | External | F02: sản phẩm của phiên | — | — |
| DictionaryStore | app.livedirector.dict | — | External | F12: snapshot từ điển | — | — |
| PersonalKeywordStore | app.livedirector.core.keywords | — | External | F14: từ khóa riêng | — | — |
| EntitlementRepository | app.livedirector.billing.entitlement | — | External | F13: gói người dùng | — | — |
| AppStartGate | app.livedirector.core.start | — | External | Chờ nạp kho khi khởi động | — | — |
| ViolationRepository | app.livedirector.core.violation | — | External | Lưu sự kiện (SDD core) | — | — |
| AppSettingsStore | app.livedirector.core.settings | — | External | F14: cài đặt phản hồi | — | — |
| HapticPlayer | app.livedirector.core.feedback | — | External | F14: xung rung | — | — |
| TimeSource | app.livedirector.core.time | — | External | Đồng hồ tường và đơn điệu | — | — |
| AppDispatchers | app.livedirector.core.dispatch | — | External | Dispatcher được tiêm | — | — |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
| --- | --- | --- | --- | --- | --- |
| GuardianEngine | mode | field | private var mode: Mode | private | SIG_LiveEngine_011 |
| GuardianEngine | index | field | private var index: ForbiddenIndex | private | — |
| GuardianEngine | arm | method | suspend fun arm(sessionId: String): Result<Unit> | public | CMP_LIVE_UT_001_MT_001 |
| GuardianEngine | disarm | method | suspend fun disarm() | public | CMP_LIVE_UT_001_MT_002 |
| GuardianEngine | alerts | method | fun alerts(): SharedFlow<GuardianAlert> | public | CMP_LIVE_UT_001_MT_003 |
| GuardianEngine | mandatoryStatus | method | fun mandatoryStatus(): StateFlow<List<MandatoryStatus>> | public | CMP_LIVE_UT_001_MT_004 |
| GuardianEngine | onMilestone | method | fun onMilestone(milestone: GuardianMilestone) | public | CMP_LIVE_UT_001_MT_005 |
| GuardianEngine | warningsOff | method | fun warningsOff(): StateFlow<Boolean> | public | CMP_LIVE_UT_001_MT_006 |
| GuardianEngine | load | method | private suspend fun load(sessionId: String) | private | CMP_LIVE_UT_001_MT_007 |
| GuardianEngine | startCollectors | method | private fun startCollectors() | private | CMP_LIVE_UT_001_MT_008 |
| GuardianEngine | evaluate | method | private suspend fun evaluate(text: String, receivedAtNanos: Long, isFinal: Boolean) | private | CMP_LIVE_UT_001_MT_009 |
| GuardianEngine | report | method | private suspend fun report(hit: MatchHit, receivedAtNanos: Long, nowNanos: Long) | private | CMP_LIVE_UT_001_MT_010 |
| GuardianEngine | apply | method | private suspend fun apply(decisions: List<MandatoryDecision>) | private | CMP_LIVE_UT_001_MT_011 |
| GuardianEngine | recordMandatory | method | private suspend fun recordMandatory(phraseId: String, status: MandatoryState) | private | CMP_LIVE_UT_001_MT_012 |
| GuardianEngine | onPhase | method | private suspend fun onPhase(state: LiveSessionState) | private | CMP_LIVE_UT_001_MT_013 |
| GuardianEngine | onAsrState | method | private fun onAsrState(state: AsrState) | private | CMP_LIVE_UT_001_MT_014 |
| GuardianEngine | updateWarningsOff | method | private fun updateWarningsOff() | private | CMP_LIVE_UT_001_MT_015 |
| GuardianEngine | finishSession | method | private suspend fun finishSession() | private | CMP_LIVE_UT_001_MT_016 |
| GuardianEngine | release | method | private fun release() | private | CMP_LIVE_UT_001_MT_017 |
| GuardianEngine | elapsedSeconds | method | private fun elapsedSeconds(nowNanos: Long): Int | private | CMP_LIVE_UT_001_MT_018 |
| AlertCooldown | sightings | field | private val sightings: HashMap<String, Sighting> | private | A-F08-210 |
| AlertCooldown | select | method | fun select(hits: List<MatchHit>, nowNanos: Long): MatchHit? | public | CMP_LIVE_UT_002_MT_001 |
| AlertCooldown | clear | method | fun clear() | public | CMP_LIVE_UT_002_MT_002 |
| AlertCooldown | endUtterance | method | fun endUtterance() | public | CMP_LIVE_UT_002_MT_003 |
| AlertCooldown | isSuppressed | method | private fun isSuppressed(memory: Sighting, count: Int, nowNanos: Long): Boolean | private | CMP_LIVE_UT_002_MT_004 |
| MandatoryPhraseTracker | states | field | private val states: LinkedHashMap<String, PhraseState> | private | — |
| MandatoryPhraseTracker | load | method | fun load(setup: MandatorySetup) | public | CMP_LIVE_UT_003_MT_001 |
| MandatoryPhraseTracker | onSpeech | method | fun onSpeech(text: String, nowNanos: Long): List<MandatoryDecision> | public | CMP_LIVE_UT_003_MT_002 |
| MandatoryPhraseTracker | onMilestone | method | fun onMilestone(milestone: GuardianMilestone, nowNanos: Long): List<MandatoryDecision> | public | CMP_LIVE_UT_003_MT_003 |
| MandatoryPhraseTracker | finish | method | fun finish(): List<MandatoryDecision> | public | CMP_LIVE_UT_003_MT_004 |
| MandatoryPhraseTracker | snapshot | method | fun snapshot(): List<MandatoryStatus> | public | CMP_LIVE_UT_003_MT_005 |
| MandatoryPhraseTracker | restore | method | private fun restore(events: List<MandatoryEvent>, nowMs: Long, nowNanos: Long) | private | CMP_LIVE_UT_003_MT_006 |
| MandatoryPhraseTracker | isTarget | method | private fun isTarget(rule: MandatoryRule, milestone: GuardianMilestone): Boolean | private | CMP_LIVE_UT_003_MT_007 |
| MandatoryPhraseTracker | isDue | method | private fun isDue(state: PhraseState, nowNanos: Long): Boolean | private | CMP_LIVE_UT_003_MT_008 |
| AlertDispatcher | dispatch | method | override fun dispatch(alert: GuardianAlert) | public | CMP_LIVE_UT_004_MT_001 |
| ViolationLogger | queue | field | private var queue: Channel<PendingWrite>? | private | @Volatile |
| ViolationLogger | start | method | override fun start(retentionCutoffMs: Long) | public | CMP_LIVE_UT_005_MT_001 |
| ViolationLogger | record | method | override suspend fun record(event: ViolationEvent) | public | CMP_LIVE_UT_005_MT_002 |
| ViolationLogger | recordMandatory | method | override suspend fun recordMandatory(event: MandatoryEvent) | public | CMP_LIVE_UT_005_MT_003 |
| ViolationLogger | flush | method | override suspend fun flush() | public | CMP_LIVE_UT_005_MT_004 |
| ViolationLogger | enqueue | method | private fun enqueue(write: PendingWrite) | private | CMP_LIVE_UT_005_MT_005 |
| ViolationLogger | store | method | private suspend fun store(write: PendingWrite) | private | CMP_LIVE_UT_005_MT_006 |
| GuardianTechLog | failedWrites | field | var failedWrites: Int | private | Đếm lỗi ghi tệp |
| GuardianTechLog | write | method | suspend fun write(entry: TechLogEntry) | public | CMP_LIVE_UT_006_MT_001 |
| GuardianTechLog | purgeOlderThan | method | suspend fun purgeOlderThan(cutoffMs: Long): Int | public | CMP_LIVE_UT_006_MT_002 |
| GuardianTechLog | deleteExpired | method | private fun deleteExpired(cutoffMs: Long): Int | private | CMP_LIVE_UT_006_MT_003 |
| GuardianAlert | alertId | field | val alertId: String | public | — |
| GuardianAlert | entryId | field | val entryId: String | public | — |
| GuardianAlert | phrase | field | val phrase: String | public | — |
| GuardianAlert | replacement | field | val replacement: String? | public | — |
| GuardianAlert | severity | field | val severity: Int | public | — |
| GuardianAlert | kind | field | val kind: AlertKind | public | — |
| GuardianAlert | source | field | val source: SourceLabel | public | — |
| GuardianAlert | receivedAtNanos | field | val receivedAtNanos: Long | public | — |
| AlertKind | FORBIDDEN | field | FORBIDDEN | public | — |
| AlertKind | MANDATORY_REMINDER | field | MANDATORY_REMINDER | public | — |
| GuardianMilestone | kind | field | val kind: MilestoneKind | public | — |
| GuardianMilestone | productId | field | val productId: String? | public | — |
| GuardianMilestone | category | field | val category: String? | public | — |
| GuardianMilestone | phraseId | field | val phraseId: String? | public | — |
| MilestoneKind | REPEAT | field | REPEAT | public | — |
| MilestoneKind | PRODUCT_CHANGE | field | PRODUCT_CHANGE | public | — |
| MandatoryStatus | phraseId | field | val phraseId: String | public | — |
| MandatoryStatus | status | field | val status: MandatoryState | public | — |
| MandatorySetup | rules | field | val rules: List<MandatoryRule> | public | — |
| MandatorySetup | productCategories | field | val productCategories: Map<String, String> | public | — |
| MandatorySetup | restoredEvents | field | val restoredEvents: List<MandatoryEvent> | public | — |
| MandatorySetup | nowMs | field | val nowMs: Long | public | — |
| MandatorySetup | nowNanos | field | val nowNanos: Long | public | — |
| MandatoryDecision | Remind | field | Remind | public | — |
| MandatoryDecision | Said | field | Said | public | — |
| MandatoryDecision | Missed | field | Missed | public | — |
| GuardianError | RulesUnavailable | field | RulesUnavailable | public | — |
| GuardianError | SessionNotFound | field | SessionNotFound | public | — |
| AlertSink | dispatch | method | fun dispatch(alert: GuardianAlert) | public | — |
| ViolationJournal | start | method | fun start(retentionCutoffMs: Long) | public | — |
| ViolationJournal | record | method | suspend fun record(event: ViolationEvent) | public | — |
| ViolationJournal | recordMandatory | method | suspend fun recordMandatory(event: MandatoryEvent) | public | — |
| ViolationJournal | flush | method | suspend fun flush() | public | — |
| ViolationJournal | TECH_LOG_RETENTION_MS | field | const val TECH_LOG_RETENTION_MS: Long | public | — |
| TechLogEntry | source | field | val source: String | public | — |
| TechLogEntry | code | field | val code: String | public | — |
| TechLogEntry | atMs | field | val atMs: Long | public | — |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| uses | GuardianEngine | AlertCooldown | compose | 1 → 1 | CMP_LIVE_UT_001_MT_009 gọi select, endUtterance |
| uses | GuardianEngine | MandatoryPhraseTracker | compose | 1 → 1 | CMP_LIVE_UT_001_MT_009, MT_016 |
| calls | GuardianEngine | AlertSink | depend | 1 → 1 | CMP_LIVE_UT_001_MT_010, MT_011 |
| calls | GuardianEngine | ViolationJournal | depend | 1 → 1 | CMP_LIVE_UT_001_MT_007, MT_010, MT_012 |
| uses | GuardianEngine | GuardianAlert | depend | 1 → 1 | alerts() |
| uses | GuardianEngine | AlertKind | depend | 1 → 1 | report, apply |
| uses | GuardianEngine | GuardianMilestone | depend | 1 → 1 | onMilestone |
| uses | GuardianEngine | MandatoryStatus | depend | 1 → 1 | mandatoryStatus |
| uses | GuardianEngine | MandatorySetup | depend | 1 → 1 | load |
| uses | GuardianEngine | MandatoryDecision | depend | 1 → 1 | apply |
| uses | GuardianEngine | GuardianError | depend | 1 → 1 | arm |
| uses | MandatoryPhraseTracker | MandatorySetup | depend | 1 → 1 | load |
| uses | MandatoryPhraseTracker | MandatoryDecision | depend | 1 → 1 | kết quả |
| uses | MandatoryPhraseTracker | MandatoryStatus | depend | 1 → 1 | snapshot |
| uses | MandatoryPhraseTracker | GuardianMilestone | depend | 1 → 1 | onMilestone |
| uses | MandatoryPhraseTracker | MilestoneKind | depend | 1 → 1 | isTarget |
| implement | AlertDispatcher | AlertSink | implement | 1 → 1 | override dispatch |
| implement | ViolationLogger | ViolationJournal | implement | 1 → 1 | override 4 method |
| calls | ViolationLogger | GuardianTechLog | depend | 1 → 1 | CMP_LIVE_UT_005_MT_001, MT_006 |
| uses | ViolationLogger | TechLogEntry | depend | 1 → 1 | store |
| uses | GuardianTechLog | TechLogEntry | depend | 1 → 1 | write |
| uses | GuardianTechLog | ViolationJournal | depend | 1 → 1 | hằng TECH_LOG_RETENTION_MS |
| calls | GuardianEngine | Matcher | depend | 1 → 1 | buildIndex, findForbidden |
| calls | MandatoryPhraseTracker | Matcher | depend | 1 → 1 | coverage |
| subscribes | GuardianEngine | AsrEngine | depend | 1 → 1 | partials, finals, state |
| subscribes | GuardianEngine | LiveStateReader | depend | 1 → 1 | state |
| calls | GuardianEngine | EffectiveRulesResolver | depend | 1 → 1 | load |
| reads | GuardianEngine | SessionRepository | depend | 1 → 1 | load |
| reads | GuardianEngine | ProductRepository | depend | 1 → 1 | load |
| reads | GuardianEngine | DictionaryStore | depend | 1 → 1 | load |
| reads | GuardianEngine | PersonalKeywordStore | depend | 1 → 1 | load |
| reads | GuardianEngine | EntitlementRepository | depend | 1 → 1 | load |
| calls | GuardianEngine | AppStartGate | depend | 1 → 1 | load |
| reads | GuardianEngine | ViolationRepository | depend | 1 → 1 | mandatoryEventsFor |
| calls | ViolationLogger | ViolationRepository | depend | 1 → 1 | insert, insertMandatory |
| reads | AlertDispatcher | AppSettingsStore | depend | 1 → 1 | feedback |
| calls | AlertDispatcher | HapticPlayer | depend | 1 → 1 | pulse |
| uses | GuardianEngine | TimeSource | depend | 1 → 1 | elapsedNanos, nowMs |
| uses | GuardianEngine | AppDispatchers | depend | 1 → 1 | matcher, default |

*Description:* GuardianEngine giữ đường nóng và trạng thái trên một luồng; AlertCooldown và MandatoryPhraseTracker là hai quyết định thuần tách riêng để kiểm thử; hai port AlertSink và ViolationJournal giữ Domain không phụ thuộc Data. Mọi thành phần ngoài module được tiêm qua interface hoặc lớp của module sở hữu.

## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | CMP_LIVE_UT_001 | GuardianEngine | Vòng đời Guardian: arm/disarm, đường nóng ASR tới cảnh báo, pha phiên, cờ cảnh báo tắt, câu bắt buộc. | CMP-LIVE-GUARD | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 |
| 2 | CMP_LIVE_UT_002 | AlertCooldown | Chọn tối đa một hit mỗi kết quả; chống lặp 10 giây và 'nhìn thấy liên tục' 2 giây. | CMP-LIVE-GUARD | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002 |
| 3 | CMP_LIVE_UT_003 | MandatoryPhraseTracker | Trạng thái từng câu bắt buộc: nhắc theo mốc, đã nói khi đủ 80 %, bỏ lỡ khi kết thúc. | CMP-LIVE-GRD-MAND | LD_MandatoryPhrase_UC_001 |
| 4 | CMP_LIVE_UT_004 | AlertDispatcher | Cài AlertSink: rung một lần cho cảnh báo cấm severity 3 khi cài đặt Rung bật. | CMP-LIVE-ALERT | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 |
| 5 | CMP_LIVE_UT_005 | ViolationLogger | Ghi bất đồng bộ sự kiện vi phạm và câu bắt buộc; ghi lỗi thì ghi log kỹ thuật. | CMP-LIVE-LOG | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 |
| 6 | CMP_LIVE_UT_006 | GuardianTechLog | Log kỹ thuật dạng tệp trong thư mục riêng của app, giữ 30 ngày. | CMP-LIVE-GRD-TLOG | LD_GuardianAlert_UC_001 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| 1 | GuardianAlert | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; SP-08; NEW |
| 2 | AlertKind | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 3 | GuardianMilestone | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; SP-08; NEW |
| 4 | MilestoneKind | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 5 | MandatoryStatus | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; SP-08; NEW |
| 6 | MandatorySetup | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 7 | MandatoryDecision | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 8 | GuardianError | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW; A-008 |
| 9 | AlertSink | Interface | Chỉ khai báo hợp đồng | Owner: F08; SP-08; NEW |
| 10 | ViolationJournal | Interface | Chỉ khai báo hợp đồng | Owner: F08; NEW; A-001 |
| 11 | TechLogEntry | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |

# 3 Software Unit Specifications
Mọi hàm của file unit, kể cả private, có Method ID.

## 3.1 GuardianEngine
Lõi Guardian, chủ port SP-08.

- Unit ID: CMP_LIVE_UT_001
- Description: Arms from the effective rules, evaluates every ASR result, publishes alerts, mandatory status and the warnings-off flag, and follows the session phase.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-LIVE-GUARD

### 3.1.1 Responsibility
Unit nạp luật hiệu lực của phiên, đánh giá mọi partial/final trên luồng matcher, phát tối đa một cảnh báo mỗi kết quả, chuyển cảnh báo cho AlertSink rồi xếp sự kiện cho ViolationJournal, tạm dừng/tiếp tục/kết thúc theo pha phiên và công bố `warningsOff` (PROP-03/U4). Quyết định chống lặp nằm ở AlertCooldown, quyết định câu bắt buộc nằm ở MandatoryPhraseTracker.

### 3.1.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | mode | Mode | DISARMED | Chế độ engine, SIG_LiveEngine_011 |
| 2 | sessionId | String | "" | Phiên đang arm |
| 3 | index | ForbiddenIndex | NotReady | Chỉ mục luật của phiên |
| 4 | phase | SessionPhase? | null | Pha cuối của đúng phiên này |
| 5 | armedAtNanos | Long | 0 | Mốc đơn điệu để tính elapsedSec (A-F08-215) |
| 6 | alertCount | Long | 0 | Bộ đếm sinh alertId (A-F08-143) |
| 7 | silentTooLong | Boolean | false | ASR không LISTENING quá 2 s |
| 8 | silenceTimer | Job? | null | Bộ đếm 2 s |
| 9 | collectorScope | CoroutineScope? | null | Scope các collector của một lần arm |
| 10 | milestones | Channel<GuardianMilestone>? | null | Hàng đợi mốc, @Volatile |
| 11 | lifecycle | Mutex | mở | Tuần tự hóa arm và disarm; không dùng trên đường nóng (A-025) |

### 3.1.3 Data Structures Definition
| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | Mode | private enum class | DISARMED, ARMING, LISTENING, PAUSED, FINISHED | Chế độ (SAD §3.2) | SWE.3-Defined — Source: SAD §3.2 |

### 3.1.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | mode, index, phase, tracker, cooldown | các kiểu trên | Read/Write | CMP_LIVE_UT_002, CMP_LIVE_UT_003 | Chỉ chạm trên AppDispatchers.matcher(); không khóa (A-F08-125) |
| 2 | milestones | Channel | Write từ luồng bất kỳ | — | @Volatile + trySend |

### 3.1.5 Algorithm Design
| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Đường nóng | Từ văn bản ASR tới cảnh báo không I/O (NFR-PERF-001) | 1. Bỏ qua nếu mode khác LISTENING. 2. now = elapsedNanos. 3. hits = findForbidden(text, index). 4. hit = cooldown.select(hits, now). 5. Nếu severity >= 2: tạo GuardianAlert, phát alerts(), rồi AlertSink.dispatch (A-F08-211). 6. Đọc nowMs, xếp ViolationEvent. 7. Nếu phiên có câu bắt buộc: tracker.onSpeech (A-F08-140). | CMP_LIVE_UT_001_MT_009, CMP_LIVE_UT_001_MT_010 |
| 2 | Cờ cảnh báo tắt | Công bố trạng thái Guardian không nghe được (PROP-03/U4, A-SP-72) | true khi pha FALLBACK hoặc PAUSED_INTERRUPTED; khi pha LIVE hoặc PAUSED_MANUAL thì bằng cờ 'không LISTENING quá 2000 ms' (timer chờ 2001 ms để khe đúng 2 s không hiện); các trường hợp khác false. | CMP_LIVE_UT_001_MT_014, CMP_LIVE_UT_001_MT_015 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Mutex quanh trạng thái trên đường nóng | Một luồng matcher đã đủ; khóa thêm độ trễ. Mutex chỉ dùng cho arm và disarm vì hai hàm này có điểm suspend. |

### 3.1.6 Interface Specification
#### 3.1.6.1 arm
- Method ID: CMP_LIVE_UT_001_MT_001
- Signature: `suspend fun arm(sessionId: String): Result<Unit>`
- Description: Load the rules of the session and start listening; on a read failure stay disarmed and register nothing.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| sessionId | SIG_LiveEngine_017 | Phiên chuẩn bị vào LIVE |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Result<Unit> | failure(GuardianError.SessionNotFound hoặc RulesUnavailable) |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Gọi trước AsrEngine.start (A-SP-54) |
| 2 | Tự chuyển sang luồng matcher |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Thành công: mode = LISTENING, collector đã đăng ký khi hàm trả về |
| 2 | Thất bại: mode = DISARMED, không collector, journal chưa mở |
| 3 | Đang armed: nhả phiên cũ trước (A-009) |
| 4 | Chạy tuần tự với disarm và lần arm khác (A-025) |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| SESSION_NOT_FOUND | config ném NoSuchElementException | Result.failure, DISARMED | LiveEngine hủy bắt đầu |
| RULES_UNAVAILABLE | lỗi đọc khác | Result.failure, DISARMED | LiveEngine hủy bắt đầu |

#### 3.1.6.2 disarm
- Method ID: CMP_LIVE_UT_001_MT_002
- Signature: `suspend fun disarm()`
- Description: Run the end handling if the phase is ENDED and not yet done, release the session and wait for queued writes.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Tự chuyển sang luồng matcher |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | mode = DISARMED; chỉ mục, tracker, cooldown được nhả |
| 2 | Sự kiện đã xếp được ghi (chờ tối đa 2 s) |
| 3 | mandatoryStatus giữ nguyên tới lần arm sau (A-011) |
| 4 | Gọi lần hai trả về ngay |
| 5 | Gọi khi arm đang nạp: chạy sau arm (A-025) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.3 alerts
- Method ID: CMP_LIVE_UT_001_MT_003
- Signature: `fun alerts(): SharedFlow<GuardianAlert>`
- Description: Stream of raised alerts and reminder cards.
- Type: Event
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| alert.kind | SIG_LiveEngine_013 | FORBIDDEN hoặc MANDATORY_REMINDER |
| alert.alertId | SIG_LiveEngine_020 | Số đếm của phiên |

- Return

| **Type** | **Description** |
| --- | --- |
| SharedFlow<GuardianAlert> | replay 0, buffer 16, DROP_OLDEST |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không phát lại cảnh báo cũ cho bên thu mới |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.4 mandatoryStatus
- Method ID: CMP_LIVE_UT_001_MT_004
- Signature: `fun mandatoryStatus(): StateFlow<List<MandatoryStatus>>`
- Description: Current state of every mandatory phrase of the session.
- Type: Observe
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| status | SIG_LiveEngine_014 | PENDING, SAID, REMINDED, MISSED |

- Return

| **Type** | **Description** |
| --- | --- |
| StateFlow<List<MandatoryStatus>> | rỗng khi phiên không có câu bắt buộc |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.5 onMilestone
- Method ID: CMP_LIVE_UT_001_MT_005
- Signature: `fun onMilestone(milestone: GuardianMilestone)`
- Description: Queue a director milestone and return at once.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| milestone | SIG_LiveEngine_018 | REPEAT (phraseId) hoặc PRODUCT_CHANGE (productId/category) |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Gọi từ luồng bất kỳ |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | DISARMED: mốc bị bỏ |
| 2 | PAUSED/FINISHED: mốc bị bỏ, không phát lại |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.6 warningsOff
- Method ID: CMP_LIVE_UT_001_MT_006
- Signature: `fun warningsOff(): StateFlow<Boolean>`
- Description: True while the forbidden-phrase warnings cannot work.
- Type: Observe
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| warningsOff | SIG_LiveEngine_019 | Vẽ dòng 'Cảnh báo từ cấm đang tắt' |

- Return

| **Type** | **Description** |
| --- | --- |
| StateFlow<Boolean> | false khi DISARMED |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.7 load
- Method ID: CMP_LIVE_UT_001_MT_007
- Signature: `private suspend fun load(sessionId: String)`
- Description: Read the session data, build the index, load the tracker and open the journal.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| sessionId | SIG_LiveEngine_017 | Phiên |
| retention | SIG_LiveEngine_010 | Cutoff log kỹ thuật = nowMs - 30 ngày |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |
| 2 | AppStartGate.await() trước khi đọc kho (A-F08-205) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | index = Ready, dựng trên AppDispatchers.default() |
| 2 | tracker nạp kèm sự kiện said đã lưu (A-F08-129) |
| 3 | journal.start được gọi sau khi mọi lần đọc thành công |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.8 startCollectors
- Method ID: CMP_LIVE_UT_001_MT_008
- Signature: `private fun startCollectors()`
- Description: Subscribe to partials, finals, ASR state, session phase and the milestone queue on the matcher thread.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Mọi collector chạy UNDISPATCHED nên đã đăng ký khi hàm trả về (A-006) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.9 evaluate
- Method ID: CMP_LIVE_UT_001_MT_009
- Signature: `private suspend fun evaluate(text: String, receivedAtNanos: Long, isFinal: Boolean)`
- Description: Evaluate one ASR partial or final result.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_LiveEngine_001 | Văn bản partial hoặc final, không được giữ lại (BR-004) |
| receivedAtNanos | - | Thời điểm nhận văn bản |
| isFinal | - | true: kết thúc một câu nói |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | mode khác LISTENING: không làm gì |
| 2 | Tối đa một cảnh báo cho một kết quả |
| 3 | isFinal: gọi AlertCooldown.endUtterance sau khi xử lý (A-024) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.10 report
- Method ID: CMP_LIVE_UT_001_MT_010
- Signature: `private suspend fun report(hit: MatchHit, receivedAtNanos: Long, nowNanos: Long)`
- Description: Raise the alert of a selected hit (severity 2 and 3) and queue its violation event.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| hit.severity | SIG_LiveEngine_002 | 1: chỉ ghi; 2, 3: cảnh báo |
| receivedAtNanos | - | Mốc đo 300 ms |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | severity >= 2: alerts() phát trước AlertSink.dispatch |
| 2 | Đúng một ViolationEvent được xếp |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.11 apply
- Method ID: CMP_LIVE_UT_001_MT_011
- Signature: `private suspend fun apply(decisions: List<MandatoryDecision>)`
- Description: Publish the mandatory status, raise reminder cards and queue the mandatory events.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| decisions | SIG_LiveEngine_014 | Remind, Said, Missed |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Trạng thái được công bố trước khi phát thẻ nhắc (A-010) |
| 2 | Danh sách rỗng: không làm gì |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.12 recordMandatory
- Method ID: CMP_LIVE_UT_001_MT_012
- Signature: `private suspend fun recordMandatory(phraseId: String, status: MandatoryState)`
- Description: Queue one mandatory event.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| status | SIG_LiveEngine_014 | SAID, REMINDED hoặc MISSED |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.13 onPhase
- Method ID: CMP_LIVE_UT_001_MT_013
- Signature: `private suspend fun onPhase(state: LiveSessionState)`
- Description: Follow the phase of the armed session: listen, pause or finish.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| state.phase | SIG_LiveEngine_015 | Pha phiên |
| state.sessionId | SIG_LiveEngine_017 | Pha của phiên khác bị bỏ qua (A-004) |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | FINISHED không quay lại |
| 2 | warningsOff được tính lại |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.14 onAsrState
- Method ID: CMP_LIVE_UT_001_MT_014
- Signature: `private fun onAsrState(state: AsrState)`
- Description: Start or cancel the 2-second silence timer of the ASR.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| state | SIG_LiveEngine_016 | Chỉ LISTENING được coi là đang nghe |
| delay | SIG_LiveEngine_005 | Quá 2000 ms mới báo |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | LISTENING: hủy timer, cờ về false |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.15 updateWarningsOff
- Method ID: CMP_LIVE_UT_001_MT_015
- Signature: `private fun updateWarningsOff()`
- Description: Recompute the warnings-off flag from the phase and the silence flag.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| warningsOff | SIG_LiveEngine_019 | Giá trị mới |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.16 finishSession
- Method ID: CMP_LIVE_UT_001_MT_016
- Signature: `private suspend fun finishSession()`
- Description: Enter FINISHED and record the missed phrases once.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | mode = FINISHED |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.17 release
- Method ID: CMP_LIVE_UT_001_MT_017
- Signature: `private fun release()`
- Description: Cancel the collectors and drop the index, the tracker state and the cooldown memory.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.matcher() (một luồng) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | mode = DISARMED, warningsOff = false |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.18 elapsedSeconds
- Method ID: CMP_LIVE_UT_001_MT_018
- Signature: `private fun elapsedSeconds(nowNanos: Long): Int`
- Description: Whole seconds since the last arm, from the monotonic clock.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Int | >= 0 |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

### 3.1.7 State Machines (Optional)
#### State Machine: SM_CMP_LIVE_UT_001 — Chế độ của GuardianEngine
Initial: DISARMED · Final: DISARMED

| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DISARMED | arm(sessionId) | — | ARMING | nạp luật | A-F08-139 |
| 2 | ARMING | arm(sessionId) thành công | — | LISTENING | đăng ký collector | A-F08-204 |
| 3 | ARMING | arm(sessionId) lỗi đọc | — | DISARMED | Result.failure(GuardianError) | A-008 |
| 4 | LISTENING | onPhase(state) | phase ngoài PRECHECK, LIVE, PAUSED_MANUAL, ENDED | PAUSED | bỏ văn bản và mốc | A-007 |
| 5 | PAUSED | onPhase(state) | phase PRECHECK, LIVE hoặc PAUSED_MANUAL | LISTENING | không phát lại | SRS ALTERNATE_005 |
| 6 | LISTENING | onPhase(state) | phase ENDED | FINISHED | ghi missed | A-F08-130 |
| 7 | PAUSED | onPhase(state) | phase ENDED | FINISHED | ghi missed | A-F08-130 |
| 8 | LISTENING | disarm() | — | DISARMED | thả chỉ mục, flush | A-F08-201 |
| 9 | PAUSED | disarm() | — | DISARMED | thả chỉ mục, flush | A-F08-201 |
| 10 | FINISHED | disarm() | — | DISARMED | thả chỉ mục, flush | A-F08-201 |

## 3.2 AlertCooldown
Bộ nhớ chống báo lặp, tách khỏi GuardianEngine (A-002).

- Unit ID: CMP_LIVE_UT_002
- Description: Chooses the hit to raise and remembers, per entry, the last alert and the last sighting.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002
- SWE.2 Reference: CMP-LIVE-GUARD

### 3.2.1 Responsibility
Unit nhận mọi `MatchHit` của một kết quả, bỏ hit allowlisted, mục đang trong cửa sổ 10 giây và mục đang được nhìn thấy liên tục, rồi trả hit có severity cao nhất (bằng nhau thì cụm đứng trước).

### 3.2.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | sightings | HashMap<String, Sighting> | rỗng | Theo entryId: lastAlertNanos, lastSeenNanos, seenCount |

### 3.2.3 Data Structures Definition
| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | Sighting | private data class | lastAlertNanos; lastSeenNanos; seenCount | Bộ nhớ một mục | SWE.3-Defined — Source: A-F08-210 |

### 3.2.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | sightings | HashMap | Read/Write | CMP_LIVE_UT_001 | Chỉ gọi từ luồng matcher |

### 3.2.5 Algorithm Design
| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Chọn hit | Một cảnh báo mỗi kết quả, không lặp trên partial tích lũy (A-F08-122, A-F08-210) | Gom hit theo entryId. Mục bị chặn khi (đã thấy cách <= 2 s và số lần xuất hiện không tăng) hoặc (cách lần báo gần nhất < 10 s); mục bị chặn cập nhật lần thấy. Trong các mục còn lại chọn severity lớn nhất, rồi startChar nhỏ nhất; chỉ mục được chọn được ghi nhớ. Mục đủ điều kiện nhưng không được chọn không bị đánh dấu, nên được báo ở kết quả kế tiếp (A-003). Kết quả final kết thúc câu nói: endUtterance đặt seenCount = 0, nên câu nói kế tiếp không bị coi là 'nhìn thấy liên tục' (A-024). | CMP_LIVE_UT_002_MT_001, CMP_LIVE_UT_002_MT_003, CMP_LIVE_UT_002_MT_004 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Cửa sổ trượt gia hạn mỗi lần thấy | Cụm nói lại sau 10 giây sẽ không bao giờ được báo (SRS EDGE_001). |

### 3.2.6 Interface Specification
#### 3.2.6.1 select
- Method ID: CMP_LIVE_UT_002_MT_001
- Signature: `fun select(hits: List<MatchHit>, nowNanos: Long): MatchHit?`
- Description: Return the hit to raise for one ASR result, or null.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| hit.severity | SIG_LiveEngine_002 | Mức của hit |
| nowNanos | SIG_LiveEngine_003 | Đồng hồ đơn điệu cho cửa sổ 10 s |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| MatchHit? | null khi mọi mục bị chặn hoặc không có hit |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Đúng 10 000 ms thì báo lại (nửa mở) |
| 2 | Chỉ mục được trả về đổi lastAlertNanos |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.2.6.2 clear
- Method ID: CMP_LIVE_UT_002_MT_002
- Signature: `fun clear()`
- Description: Forget every sighting.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | sightings rỗng |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.2.6.3 endUtterance
- Method ID: CMP_LIVE_UT_002_MT_003
- Signature: `fun endUtterance()`
- Description: Mark the end of an utterance: the next text is not a continuation.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | seenCount = 0 cho mọi mục; lastAlertNanos giữ nguyên nên cửa sổ 10 s vẫn áp (A-024) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.2.6.4 isSuppressed
- Method ID: CMP_LIVE_UT_002_MT_004
- Signature: `private fun isSuppressed(memory: Sighting, count: Int, nowNanos: Long): Boolean`
- Description: Tell whether a known entry is a continuing sighting or inside the 10-second window.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| gap | SIG_LiveEngine_004 | Khe 'nhìn thấy liên tục' 2000 ms |
| window | SIG_LiveEngine_003 | Cửa sổ 10 000 ms |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true thì bỏ hit |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

### 3.2.7 State Machines (Optional)
Not applicable — unit không có vòng đời trạng thái riêng.

## 3.3 MandatoryPhraseTracker
Component thuần của Domain, không có bộ đếm riêng.

- Unit ID: CMP_LIVE_UT_003
- Description: Keeps the state of every mandatory phrase and returns decisions to the engine.
- SWE.1 Reference: LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-LIVE-GRD-MAND

### 3.3.1 Responsibility
Unit nhận luật bắt buộc của phiên, nhận dạng câu đã nói (ratio >= 0.80), quyết định nhắc ở mốc khi 15 phút qua chưa nói, tối đa một thẻ mở, và trả Missed cho câu còn ở trạng thái reminded khi phiên kết thúc.

### 3.3.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | rules | List<MandatoryRule> | rỗng | Theo thứ tự luật |
| 2 | productCategories | Map<String, String> | rỗng | productId tới category (A-F08-128) |
| 3 | states | LinkedHashMap<String, PhraseState> | rỗng | Theo phraseId |

### 3.3.3 Data Structures Definition
| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | PhraseState | private class | status: MandatoryState; cardOpen: Boolean; saidAtNanos: Long? | Trạng thái một câu | SWE.3-Defined — Source: A-F08-127, A-F08-209 |

### 3.3.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | states | Map | Read/Write | CMP_LIVE_UT_001 | Chỉ gọi từ luồng matcher |

### 3.3.5 Algorithm Design
| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Nhận dạng | FR-LIVE-007 | Với mọi luật gọi coverage; ratio >= 0.80 thì làm mới saidAtNanos; trả Said khi lần trước cách >= 10 s hoặc thẻ đang mở (A-F08-210). | CMP_LIVE_UT_003_MT_002 |
| 2 | Nhắc | BR-008, SRS MAIN_001/EDGE_001 | Nếu đã có thẻ mở: rỗng. Lấy luật khớp mốc (phraseId với REPEAT, category với PRODUCT_CHANGE; bỏ luật session_start theo SAD A-F08-128); luật đầu tiên chưa nói hoặc nói cách >= 15 phút thì REMINDED và mở thẻ. | CMP_LIVE_UT_003_MT_003, CMP_LIVE_UT_003_MT_007, CMP_LIVE_UT_003_MT_008 |

### 3.3.6 Interface Specification
#### 3.3.6.1 load
- Method ID: CMP_LIVE_UT_003_MT_001
- Signature: `fun load(setup: MandatorySetup)`
- Description: Replace the state with the rules of a session.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| setup.restoredEvents | SIG_LiveEngine_014 | Sự kiện đã lưu của phiên |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Mọi câu PENDING, trừ câu có sự kiện đã lưu |
| 2 | Thẻ đang mở không được dựng lại |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.2 onSpeech
- Method ID: CMP_LIVE_UT_003_MT_002
- Signature: `fun onSpeech(text: String, nowNanos: Long): List<MandatoryDecision>`
- Description: Recognize mandatory phrases in an ASR text.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_LiveEngine_001 | Văn bản ASR |
| threshold | SIG_LiveEngine_006 | ratio >= 0.80 |
| repeatWindow | SIG_LiveEngine_008 | 10 000 ms |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryDecision> | Said cho mỗi câu vừa được nhận dạng |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Partial của cùng một câu nói chỉ cho một Said |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.3 onMilestone
- Method ID: CMP_LIVE_UT_003_MT_003
- Signature: `fun onMilestone(milestone: GuardianMilestone, nowNanos: Long): List<MandatoryDecision>`
- Description: Decide at most one reminder for a director milestone.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| milestone | SIG_LiveEngine_018 | REPEAT hoặc PRODUCT_CHANGE |
| window | SIG_LiveEngine_007 | 900 000 ms, nửa mở |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryDecision> | rỗng hoặc đúng một Remind |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Đúng 15:00 thì nhắc; 14:59 thì không |
| 2 | Đã có thẻ mở thì không nhắc |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.4 finish
- Method ID: CMP_LIVE_UT_003_MT_004
- Signature: `fun finish(): List<MandatoryDecision>`
- Description: Mark every phrase that is still reminded as missed.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryDecision> | Missed theo thứ tự luật |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Gọi lần hai trả rỗng |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.5 snapshot
- Method ID: CMP_LIVE_UT_003_MT_005
- Signature: `fun snapshot(): List<MandatoryStatus>`
- Description: Current status of every phrase.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| status | SIG_LiveEngine_014 | Trạng thái từng câu |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryStatus> | Theo thứ tự luật |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.6 restore
- Method ID: CMP_LIVE_UT_003_MT_006
- Signature: `private fun restore(events: List<MandatoryEvent>, nowMs: Long, nowNanos: Long)`
- Description: Rebuild the last status and recognition time from the stored events of the session.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| events | SIG_LiveEngine_014 | Sắp theo atMs |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | said: saidAtNanos = nowNanos - (nowMs - atMs) |
| 2 | reminded cuối: status REMINDED, không thẻ (A-012) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.7 isTarget
- Method ID: CMP_LIVE_UT_003_MT_007
- Signature: `private fun isTarget(rule: MandatoryRule, milestone: GuardianMilestone): Boolean`
- Description: Tell whether a milestone concerns a rule.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| milestone | SIG_LiveEngine_018 | Loại mốc |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | REPEAT: cùng phraseId; PRODUCT_CHANGE: cùng category; luôn false với SESSION_START (A-013) |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.3.6.8 isDue
- Method ID: CMP_LIVE_UT_003_MT_008
- Signature: `private fun isDue(state: PhraseState, nowNanos: Long): Boolean`
- Description: Tell whether the phrase was not recognized during the reminder window.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| window | SIG_LiveEngine_007 | 900 000 ms |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi chưa từng nói hoặc cách >= cửa sổ |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

### 3.3.7 State Machines (Optional)
#### State Machine: SM_CMP_LIVE_UT_003 — Trạng thái một câu bắt buộc
Initial: PENDING · Final: PENDING, SAID, MISSED

| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PENDING | onMilestone(milestone) | đến hạn và không có thẻ mở | REMINDED | Remind | A-F08-209 |
| 2 | SAID | onMilestone(milestone) | đã nói cách >= 15 phút và không có thẻ mở | REMINDED | Remind | SRS EDGE_001 |
| 3 | PENDING | onSpeech(text) | ratio >= 0.80 | SAID | Said(hadCard=false) | SRS ALTERNATE_003 |
| 4 | REMINDED | onSpeech(text) | ratio >= 0.80 | SAID | Said(hadCard) | SRS ALTERNATE_002 |
| 5 | SAID | onSpeech(text) | ratio >= 0.80 | SAID | làm mới thời điểm | A-F08-210 |
| 6 | REMINDED | finish() | — | MISSED | Missed | SRS ALTERNATE_005 |

## 3.4 AlertDispatcher
Adapter phản hồi thiết bị.

- Unit ID: CMP_LIVE_UT_004
- Description: Implements AlertSink: one haptic pulse for a severity 3 alert.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-LIVE-ALERT

### 3.4.1 Responsibility
Unit đọc cài đặt phản hồi trong RAM và gọi HapticPlayer đúng một lần cho cảnh báo FORBIDDEN severity 3; các cảnh báo khác không đọc cài đặt và không rung (A-F08-137).

### 3.4.2 Internal State
This unit is stateless — no persistent attributes.

### 3.4.3 Data Structures Definition
Không định nghĩa cấu trúc riêng.

### 3.4.4 Global Variable / Shared Data Analysis
Không có dữ liệu dùng chung.

### 3.4.5 Algorithm Design
Không có thuật toán riêng; method chỉ chuyển tiếp hoặc ánh xạ.

### 3.4.6 Interface Specification
#### 3.4.6.1 dispatch
- Method ID: CMP_LIVE_UT_004_MT_001
- Signature: `override fun dispatch(alert: GuardianAlert)`
- Description: Give the device feedback of a raised alert.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| alert.kind | SIG_LiveEngine_013 | Chỉ FORBIDDEN |
| alert.severity | SIG_LiveEngine_002 | Chỉ 3 |
| feedback | SIG_LiveEngine_012 | vibrateOn, vibrateLevel |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không chặn: pulse trả về ngay |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Tối đa một xung cho một cảnh báo |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

### 3.4.7 State Machines (Optional)
Not applicable — unit không có vòng đời trạng thái riêng.

## 3.5 ViolationLogger
Cài ViolationJournal (A-001).

- Unit ID: CMP_LIVE_UT_005
- Description: Queues events and writes them on the IO dispatcher.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-LIVE-LOG

### 3.5.1 Responsibility
Unit xếp sự kiện vào hàng đợi không giới hạn và ghi trên IO qua ViolationRepository; ghi lỗi thì bỏ sự kiện và ghi đúng một mục GuardianTechLog; `flush` đóng hàng đợi và chờ tối đa 2 giây (A-F08-126, A-F08-206).

### 3.5.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | scope | CoroutineScope | SupervisorJob + io | Scope riêng, sống lâu hơn collector |
| 2 | queue | Channel<PendingWrite>? | null | Hàng đợi của lần arm hiện tại |
| 3 | writer | Job? | null | Coroutine ghi |

### 3.5.3 Data Structures Definition
| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | PendingWrite | private sealed interface | Violation(event); Mandatory(event) | Một mục chờ ghi | SWE.3-Defined — Source: A-F08-126 |

### 3.5.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | queue | Channel | Write từ matcher, đọc trên IO | CMP_LIVE_UT_001 | Channel an toàn luồng |

### 3.5.5 Algorithm Design
Không có thuật toán riêng; method chỉ chuyển tiếp hoặc ánh xạ.

### 3.5.6 Interface Specification
#### 3.5.6.1 start
- Method ID: CMP_LIVE_UT_005_MT_001
- Signature: `override fun start(retentionCutoffMs: Long)`
- Description: Open a new queue, purge old technical log files and start the writer.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| retentionCutoffMs | SIG_LiveEngine_010 | nowMs - 30 ngày |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàng đợi cũ (nếu có) được đóng |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.5.6.2 record
- Method ID: CMP_LIVE_UT_005_MT_002
- Signature: `override suspend fun record(event: ViolationEvent)`
- Description: Queue a violation event and return at once.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| event.severity | SIG_LiveEngine_002 | Mức |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | start đã được gọi |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không chạm đĩa |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.5.6.3 recordMandatory
- Method ID: CMP_LIVE_UT_005_MT_003
- Signature: `override suspend fun recordMandatory(event: MandatoryEvent)`
- Description: Queue a mandatory event and return at once.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| event.status | SIG_LiveEngine_014 | Trạng thái |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | start đã được gọi |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.5.6.4 flush
- Method ID: CMP_LIVE_UT_005_MT_004
- Signature: `override suspend fun flush()`
- Description: Close the queue and wait for the queued writes.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| budget | SIG_LiveEngine_009 | Tối đa 2000 ms |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Quá hạn: coroutine ghi vẫn tiếp tục cho tới khi cạn hàng đợi |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.5.6.5 enqueue
- Method ID: CMP_LIVE_UT_005_MT_005
- Signature: `private fun enqueue(write: PendingWrite)`
- Description: Put a write on the queue without blocking.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàng đợi chưa mở: mục bị bỏ (không xảy ra với GuardianEngine, A-015) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.5.6.6 store
- Method ID: CMP_LIVE_UT_005_MT_006
- Signature: `private suspend fun store(write: PendingWrite)`
- Description: Store one event; on failure write one technical log entry.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chạy trên AppDispatchers.io() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| STORE_FAILED | insert ném exception (trừ CancellationException) | Bỏ sự kiện, ghi đúng một TechLogEntry | Không |

### 3.5.7 State Machines (Optional)
Not applicable — unit không có vòng đời trạng thái riêng.

## 3.6 GuardianTechLog
Không dùng Room vì phải ghi được khi Room lỗi (A-F08-207).

- Unit ID: CMP_LIVE_UT_006
- Description: Appends technical entries to day files and deletes files older than 30 days.
- SWE.1 Reference: LD_GuardianAlert_UC_001
- SWE.2 Reference: CMP-LIVE-GRD-TLOG

### 3.6.1 Responsibility
Unit ghi một dòng (thời điểm, nguồn, mã) vào tệp theo ngày và xóa tệp mà cả ngày đã cũ hơn mốc; không bao giờ ghi cụm khớp hay văn bản ASR (BR-004).

### 3.6.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | directory | File | tiêm qua @Named | Thư mục riêng của app |
| 2 | failedWrites | Int | 0 | Số lần ghi tệp lỗi (không còn nơi khác để báo) |

### 3.6.3 Data Structures Definition
Không định nghĩa cấu trúc riêng.

### 3.6.4 Global Variable / Shared Data Analysis
Không có dữ liệu dùng chung.

### 3.6.5 Algorithm Design
Không có thuật toán riêng; method chỉ chuyển tiếp hoặc ánh xạ.

### 3.6.6 Interface Specification
#### 3.6.6.1 write
- Method ID: CMP_LIVE_UT_006_MT_001
- Signature: `suspend fun write(entry: TechLogEntry)`
- Description: Append one entry and drop expired files.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| retention | SIG_LiveEngine_010 | 30 ngày |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Unit | Không trả giá trị |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Tự chuyển sang AppDispatchers.io() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Một dòng được thêm vào tệp của ngày entry.atMs |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| LOG_WRITE_FAILED | IOException | failedWrites tăng 1, không ném | Không |

#### 3.6.6.2 purgeOlderThan
- Method ID: CMP_LIVE_UT_006_MT_002
- Signature: `suspend fun purgeOlderThan(cutoffMs: Long): Int`
- Description: Delete the day files that are wholly older than the cutoff.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| cutoffMs | SIG_LiveEngine_010 | Mốc |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Int | Số tệp đã xóa |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Tự chuyển sang AppDispatchers.io() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.6.6.3 deleteExpired
- Method ID: CMP_LIVE_UT_006_MT_003
- Signature: `private fun deleteExpired(cutoffMs: Long): Int`
- Description: Delete expired day files.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Int | Số tệp đã xóa |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Tệp không đúng mẫu tên được giữ nguyên |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

### 3.6.7 State Machines (Optional)
Not applicable — unit không có vòng đời trạng thái riêng.

# 4 Dynamic Design
Mỗi scenario có một khối T-SEQ. Message tới `GuardianEngine` từ collector ghi tên method xử lý; nguồn Flow ghi ở Note. Hàng `self` là method private của cùng unit.

## 4.1 Sequence Diagrams

### 4.1.1 LD_GuardianAlert_UC_001: Cảnh báo cụm từ cấm khi đang live

#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_GuardianAlert_UC_001_SQ_001 | SEQ_LD_GuardianAlert_UC_001_Main_PartialSeverityThree_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Main_PartialSeverityThree_DD — Arm rồi cảnh báo mức 3 từ partial   (Scenario: LD_GuardianAlert_UC_001_SC_MAIN_001)
Participants: P1=LiveEngine[ext] · P2=AsrEngine[ext] · P3=LiveStateReader[ext] · P4=GuardianPresenter[ext] · P5=GuardianEngine · P6=AlertCooldown · P7=MandatoryPhraseTracker · P8=AlertSink · P9=AlertDispatcher · P10=ViolationJournal · P11=ViolationLogger · P12=GuardianTechLog · P13=AppStartGate[ext] · P14=SessionRepository[ext] · P15=ProductRepository[ext] · P16=DictionaryStore[ext] · P17=PersonalKeywordStore[ext] · P18=EntitlementRepository[ext] · P19=EffectiveRulesResolver[ext] · P20=Matcher[ext] · P21=ViolationRepository[ext] · P22=AppSettingsStore[ext] · P23=HapticPlayer[ext] · P24=TimeSource[ext] · P25=AppDispatchers[ext]
Input States: GuardianEngine = DISARMED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveEngine | GuardianEngine | arm(sessionId) | String → Result<Unit> | sync |  | trước AsrEngine.start |
| 1.1 | GuardianEngine | GuardianEngine | load(sessionId) | — | self |  |  |
| 1.1.1 | GuardianEngine | AppStartGate | AppStartGate.await() | — | sync |  |  |
| 1.1.2 | GuardianEngine | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  |  |
| 1.1.3 | GuardianEngine | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  |  |
| 1.1.4 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  |  |
| 1.1.5 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.1.6 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.1.7 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  |  |
| 1.1.8 | GuardianEngine | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  |  |
| 1.1.9 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  |  |
| 1.1.10 | GuardianEngine | ViolationRepository | ViolationRepository.mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  |  |
| 1.1.11 | GuardianEngine | MandatoryPhraseTracker | load(setup) | MandatorySetup → Unit | sync |  |  |
| 1.1.11.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | restore(events, nowMs, nowNanos) | — | self |  |  |
| 1.1.12 | GuardianEngine | AlertCooldown | clear() | — | sync |  |  |
| 1.1.13 | GuardianEngine | ViolationJournal | ViolationJournal.start(retentionCutoffMs) | Long → Unit | sync |  |  |
| 1.1.13.1 | ViolationJournal | ViolationLogger | start(retentionCutoffMs) | Long → Unit | sync |  |  |
| 1.1.13.1.1 | ViolationLogger | GuardianTechLog | purgeOlderThan(cutoffMs) | Long → Int | sync |  |  |
| 1.1.13.1.1.1 | GuardianTechLog | GuardianTechLog | deleteExpired(cutoffMs) | — | self |  |  |
| 1.1.14 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 1.2 | GuardianEngine | GuardianEngine | startCollectors() | — | self |  | đăng ký xong trước khi arm trả về. State: ARMING -> LISTENING |
| 1.2.1 | GuardianEngine | AsrEngine | AsrEngine.partials() | — → Flow<AsrPartial> | async |  |  |
| 1.2.2 | GuardianEngine | AsrEngine | AsrEngine.finals() | — → Flow<AsrFinal> | async |  |  |
| 1.2.3 | GuardianEngine | AsrEngine | AsrEngine.state() | — → StateFlow<AsrState> | async |  |  |
| 1.2.4 | GuardianEngine | LiveStateReader | LiveStateReader.state() | — → StateFlow<LiveSessionState> | async |  |  |
| 2 | GuardianPresenter | GuardianEngine | alerts() | — → SharedFlow<GuardianAlert> | async |  |  |
| 3 | GuardianPresenter | GuardianEngine | mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | async |  |  |
| 4 | GuardianPresenter | GuardianEngine | warningsOff() | — → StateFlow<Boolean> | async |  |  |
| 5 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 5.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 5.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 5.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 5.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 5.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 5.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 5.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 5.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 5.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 5.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 5.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 5.4.2.1.4 | — | — | — | — | — | end |  |
| 5.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 5.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 5.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 5.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 5.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 6 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 6.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

#### 4.1.1.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SQ_002 | SEQ_LD_GuardianAlert_UC_001_Alt_SeverityTwo_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_SeverityTwo_DD — Cảnh báo mức 2, không rung   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_001)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; "tốt nhất" mức 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 2; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  | severity 2: không đọc cài đặt, không rung |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | LD_GuardianAlert_UC_001_SQ_003 | SEQ_LD_GuardianAlert_UC_001_Alt_SeverityOne_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_SeverityOne_DD — Mức 1 chỉ ghi nhận   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_002)
Participants: P1=AsrEngine[ext] · P2=GuardianEngine · P3=AlertCooldown · P4=ViolationJournal · P5=ViolationLogger · P6=Matcher[ext] · P7=ViolationRepository[ext] · P8=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; mục mức 1
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  | severity 1: chỉ ghi sự kiện, không alerts(), không dispatch |
| 1.4.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.3 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.3.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | LD_GuardianAlert_UC_001_SQ_004 | SEQ_LD_GuardianAlert_UC_001_Alt_FinalResult_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_FinalResult_DD — Cảnh báo từ kết quả final   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_003)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=HapticPlayer[ext] · P13=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; "trị dứt điểm" mức 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.finals(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 1.5 | GuardianEngine | AlertCooldown | endUtterance() | — | sync |  | final kết thúc một câu nói (A-024) |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | LD_GuardianAlert_UC_001_SQ_005 | SEQ_LD_GuardianAlert_UC_001_Alt_Offline_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_Offline_DD — Cảnh báo khi không có mạng   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_004)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=HapticPlayer[ext] · P13=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; thiết bị offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu; không lời gọi mạng nào trên đường này |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | LD_GuardianAlert_UC_001_SQ_006 | SEQ_LD_GuardianAlert_UC_001_Alt_ResumeFromPause_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_ResumeFromPause_DD — Tiếp tục sau FALLBACK hoặc gián đoạn   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_005)
Participants: P1=AsrEngine[ext] · P2=LiveStateReader[ext] · P3=GuardianPresenter[ext] · P4=GuardianEngine · P5=AlertCooldown · P6=AlertSink · P7=AlertDispatcher · P8=ViolationJournal · P9=ViolationLogger · P10=Matcher[ext] · P11=ViolationRepository[ext] · P12=AppSettingsStore[ext] · P13=HapticPlayer[ext] · P14=TimeSource[ext]
Input States: GuardianEngine = PAUSED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveStateReader | GuardianEngine | onPhase(state) | LiveSessionState | async |  | phase LIVE. State: PAUSED -> LISTENING |
| 1.1 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | false khi ASR đang LISTENING; không phát lại cảnh báo |
| 1.1.1 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  |  |
| 2 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu; kết quả đầu tiên sau khi tiếp tục |
| 2.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 2.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 2.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 2.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 2.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 2.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 2.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 2.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 2.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 2.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 2.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 2.4.2.1.4 | — | — | — | — | — | end |  |
| 2.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 2.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 2.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 2.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 3 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 3.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | LD_GuardianAlert_UC_001_SQ_007 | SEQ_LD_GuardianAlert_UC_001_Alt_VibrationOff_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_VibrationOff_DD — Mức 3 khi tắt rung   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_006)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; Rung = TẮT
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | vibrateOn = false: không gọi HapticPlayer.pulse; banner và viền không đổi |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | LD_GuardianAlert_UC_001_SQ_008 | SEQ_LD_GuardianAlert_UC_001_Alt_PersonalLevelTwo_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_PersonalLevelTwo_DD — Từ khóa riêng mức 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_007)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; từ khóa riêng "shop đối thủ" mức 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 2; source = PERSONAL, replacement = null; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  | severity 2: không đọc cài đặt, không rung |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | LD_GuardianAlert_UC_001_SQ_009 | SEQ_LD_GuardianAlert_UC_001_Alt_PersonalLevelThree_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_PersonalLevelThree_DD — Từ khóa riêng mức 3   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_008)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=HapticPlayer[ext] · P13=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; từ khóa riêng mức 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; source = PERSONAL; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

#### 4.1.1.3 Edge Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

#### 4.1.1.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | LD_GuardianAlert_UC_001_SQ_010 | SEQ_LD_GuardianAlert_UC_001_Exc_Fallback_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_Fallback_DD — Tạm dừng ở FALLBACK   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_001)
Participants: P1=AsrEngine[ext] · P2=LiveStateReader[ext] · P3=GuardianPresenter[ext] · P4=GuardianEngine
Input States: GuardianEngine = LISTENING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveStateReader | GuardianEngine | onPhase(state) | LiveSessionState | async |  | phase FALLBACK. State: LISTENING -> PAUSED |
| 1.1 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | true: hiện dòng cảnh báo tắt |
| 1.1.1 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  |  |
| 2 | — | — | — | — | — | alt [mode = PAUSED] |  |
| 3 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | trả về ngay: không tra cứu, không sự kiện; state unchanged |
| 4 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | LD_GuardianAlert_UC_001_SQ_011 | SEQ_LD_GuardianAlert_UC_001_Exc_Interrupted_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_Interrupted_DD — Tạm dừng ở PAUSED_INTERRUPTED   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_002)
Participants: P1=AsrEngine[ext] · P2=LiveStateReader[ext] · P3=GuardianPresenter[ext] · P4=GuardianEngine
Input States: GuardianEngine = LISTENING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveStateReader | GuardianEngine | onPhase(state) | LiveSessionState | async |  | phase PAUSED_INTERRUPTED. State: LISTENING -> PAUSED |
| 1.1 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | true: hiện dòng cảnh báo tắt |
| 1.1.1 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  |  |
| 2 | — | — | — | — | — | alt [mode = PAUSED] |  |
| 3 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | trả về ngay: không tra cứu, không sự kiện; state unchanged |
| 4 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | LD_GuardianAlert_UC_001_SQ_012 | SEQ_LD_GuardianAlert_UC_001_Exc_StoreFailure_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_StoreFailure_DD — Ghi sự kiện thất bại   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_003)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=GuardianTechLog · P10=Matcher[ext] · P11=ViolationRepository[ext] · P12=AppSettingsStore[ext] · P13=HapticPlayer[ext] · P14=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; database không ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |
| 3 | — | — | — | — | — | alt [STORE_FAILED] |  |
| 4 | ViolationLogger | GuardianTechLog | write(entry) | TechLogEntry → Unit | sync |  | đúng một mục, giữ 30 ngày |
| 4.1 | GuardianTechLog | GuardianTechLog | deleteExpired(cutoffMs) | — | self |  |  |
| 4.2 | — | — | — | — | — | alt [LOG_WRITE_FAILED] |  |
| 4.3 | GuardianTechLog | GuardianTechLog | count failed write (internal) | — | self |  | failedWrites tăng 1; không ném |
| 4.4 | — | — | — | — | — | end |  |
| 5 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | LD_GuardianAlert_UC_001_SQ_013 | SEQ_LD_GuardianAlert_UC_001_Exc_AsrNotListening_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_AsrNotListening_DD — ASR không nghe quá 2 giây   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_004)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine
Input States: pha LIVE hoặc PAUSED_MANUAL; AsrEngine = LISTENING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | onAsrState(state) | AsrState | async |  | RESTARTING: bật timer 2 s |
| 1.1 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | chưa quá 2 s: false |
| 2 | — | — | — | — | — | alt [không LISTENING quá 2 s] |  |
| 3 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | timer hết: true; pha phiên không đổi |
| 3.1 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  |  |
| 4 | — | — | — | — | — | else [LISTENING lại trong 2 s] |  |
| 5 | AsrEngine | GuardianEngine | onAsrState(state) | AsrState | async |  | hủy timer; dòng hiện 0 lần; state unchanged |
| 6 | — | — | — | — | — | end |  |
| 7 | AsrEngine | GuardianEngine | onAsrState(state) | AsrState | async |  | LISTENING |
| 7.1 | GuardianEngine | GuardianEngine | updateWarningsOff() | — | self |  | false: gỡ dòng |
| 7.1.1 | GuardianEngine | GuardianPresenter | GuardianEngine.warningsOff() | — → Boolean | async |  |  |

### 4.1.2 LD_GuardianAlert_UC_002: Kiểm soát cảnh báo lặp và báo động giả

#### 4.1.2.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_MAIN_001 | LD_GuardianAlert_UC_002_SQ_001 | SEQ_LD_GuardianAlert_UC_002_Main_RepeatWithinWindow_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Main_RepeatWithinWindow_DD — Lặp trong 10 giây bị chặn   (Scenario: LD_GuardianAlert_UC_002_SC_MAIN_001)
Participants: P1=AsrEngine[ext] · P2=GuardianEngine · P3=AlertCooldown · P4=Matcher[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; đã báo mục này dưới 10 s trước
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  |  |
| 1.2 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  | trả null; state unchanged |
| 1.2.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | true |

#### 4.1.2.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | LD_GuardianAlert_UC_002_SQ_002 | SEQ_LD_GuardianAlert_UC_002_Alt_OtherTerm_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_OtherTerm_DD — Cụm khác trong 10 giây vẫn báo   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_001)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=HapticPlayer[ext] · P13=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; vừa báo một mục khác
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu; mục khác với mục vừa báo |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | LD_GuardianAlert_UC_002_SQ_003 | SEQ_LD_GuardianAlert_UC_002_Alt_Allowlisted_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_Allowlisted_DD — Ngữ cảnh allowlist   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_002)
Participants: P1=AsrEngine[ext] · P2=GuardianEngine · P3=AlertCooldown · P4=Matcher[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; có allowlist "không cam kết 100%"
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | rỗng vì allowlist |
| 1.2 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  | null: không cảnh báo, không sự kiện |

#### 4.1.2.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_001 | LD_GuardianAlert_UC_002_SQ_004 | SEQ_LD_GuardianAlert_UC_002_Edge_ExactlyTenSeconds_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_ExactlyTenSeconds_DD — Đúng 10 giây thì báo lại   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_001)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=Matcher[ext] · P10=ViolationRepository[ext] · P11=AppSettingsStore[ext] · P12=HapticPlayer[ext] · P13=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; đã báo đúng 10 000 ms trước
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | collector AsrEngine.partials(); thread=matcher; ngân sách 300 ms bắt đầu; 10 000 ms không còn trong cửa sổ nửa mở |
| 1.1 | GuardianEngine | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  |  |
| 1.2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | đường nóng, không I/O, không mạng |
| 1.3 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  |  |
| 1.3.1 | AlertCooldown | AlertCooldown | isSuppressed(memory, count, nowNanos) | — | self |  | chỉ cho mục đã có bộ nhớ; hit được chọn khi không bị chặn |
| 1.4 | GuardianEngine | GuardianEngine | report(hit, receivedAtNanos, nowNanos) | — | self |  |  |
| 1.4.1 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | severity 3; phát trước khi rung (A-F08-211) |
| 1.4.2 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 1.4.2.1.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 1.4.2.1.2 | — | — | — | — | — | alt [severity 3 và vibrateOn] |  |
| 1.4.2.1.3 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | SIG_LiveEngine_012; MEDIUM = 200 ms |
| 1.4.2.1.4 | — | — | — | — | — | end |  |
| 1.4.3 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.4.4 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4.5 | GuardianEngine | ViolationJournal | ViolationJournal.record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1 | ViolationJournal | ViolationLogger | record(event) | ViolationEvent → Unit | sync |  |  |
| 1.4.5.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trySend, trả về ngay, không chạm đĩa |
| 2 | ViolationLogger | ViolationLogger | store(write) | — | self |  | coroutine ghi trên IO, ngoài đường cảnh báo |
| 2.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | thread=IO; đặc tả ở SDD core |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_002 | LD_GuardianAlert_UC_002_SQ_005 | SEQ_LD_GuardianAlert_UC_002_Edge_OneSyllableNearMiss_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_OneSyllableNearMiss_DD — Từ một âm tiết gần giống   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_002)
Participants: P1=AsrEngine[ext] · P2=GuardianEngine · P3=AlertCooldown · P4=Matcher[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; mục một âm tiết "fake"
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | rỗng: mục một âm tiết khớp chính xác |
| 1.2 | GuardianEngine | AlertCooldown | select(hits, nowNanos) | List<MatchHit>, Long → MatchHit? | sync |  | null |

#### 4.1.2.4 Exception Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

### 4.1.3 LD_MandatoryPhrase_UC_001: Nhắc câu bắt buộc

#### 4.1.3.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_MAIN_001 | LD_MandatoryPhrase_UC_001_SQ_001 | SEQ_LD_MandatoryPhrase_UC_001_Main_RepeatMilestone_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Main_RepeatMilestone_DD — Nhắc ở mốc lặp 15 phút   (Scenario: LD_MandatoryPhrase_UC_001_SC_MAIN_001)
Participants: P1=DirectorClock[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu TPBVSK PENDING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DirectorClock | GuardianEngine | onMilestone(milestone) | GuardianMilestone → Unit | async |  | mốc REPEAT, phraseId; chỉ xếp hàng |
| 2 | GuardianEngine | MandatoryPhraseTracker | onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | bộ tiêu thụ mốc trên luồng matcher |
| 2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | isTarget(rule, milestone) | — | self |  |  |
| 2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | isDue(state, nowNanos) | — | self |  |  |
| 3 | — | — | — | — | — | alt [đến hạn: chưa nói trong 15 phút] |  |
| 4 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Remind |
| 4.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 4.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | REMINDED công bố trước thẻ nhắc |
| 4.3 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 4.3.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  | MANDATORY_REMINDER: không rung |
| 4.4 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thẻ xanh trong 1 s |
| 4.5 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = REMINDED |
| 4.5.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 4.5.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 4.5.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |
| 5 | — | — | — | — | — | end |  |
| 6 | GuardianPresenter | GuardianEngine | mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | async |  |  |

#### 4.1.3.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | LD_MandatoryPhrase_UC_001_SQ_002 | SEQ_LD_MandatoryPhrase_UC_001_Alt_ProductChange_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_ProductChange_DD — Nhắc khi chuyển sang sản phẩm TPBVSK   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001)
Participants: P1=DirectorClock[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu TPBVSK PENDING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DirectorClock | GuardianEngine | onMilestone(milestone) | GuardianMilestone → Unit | async |  | mốc PRODUCT_CHANGE, productId của sản phẩm TPBVSK; chỉ xếp hàng |
| 2 | GuardianEngine | MandatoryPhraseTracker | onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | bộ tiêu thụ mốc trên luồng matcher |
| 2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | isTarget(rule, milestone) | — | self |  |  |
| 2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | isDue(state, nowNanos) | — | self |  |  |
| 3 | — | — | — | — | — | alt [đến hạn: chưa nói trong 15 phút] |  |
| 4 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Remind |
| 4.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 4.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | REMINDED công bố trước thẻ nhắc |
| 4.3 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 4.3.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  | MANDATORY_REMINDER: không rung |
| 4.4 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thẻ xanh trong 1 s |
| 4.5 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = REMINDED |
| 4.5.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 4.5.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 4.5.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |
| 5 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | LD_MandatoryPhrase_UC_001_SQ_003 | SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithCard_DD — Nói đủ khi thẻ đang mở   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=ViolationJournal · P6=ViolationLogger · P7=Matcher[ext] · P8=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | câu bắt buộc không chứa cụm cấm |
| 1.2 | GuardianEngine | MandatoryPhraseTracker | onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  |  |
| 1.2.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | ratio >= 0.80 (SIG_LiveEngine_006) |
| 1.3 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Said; hadCard = true |
| 1.3.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | SAID: pane đánh dấu trong 1 s |
| 1.3.3 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = SAID |
| 1.3.3.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.3.3.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.3.3.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | LD_MandatoryPhrase_UC_001_SQ_004 | SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithoutCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithoutCard_DD — Nói đủ khi chưa có thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=ViolationJournal · P6=ViolationLogger · P7=Matcher[ext] · P8=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu PENDING
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | câu bắt buộc không chứa cụm cấm |
| 1.2 | GuardianEngine | MandatoryPhraseTracker | onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  |  |
| 1.2.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | ratio = 1.0 |
| 1.3 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Said; hadCard = false |
| 1.3.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | SAID: pane đánh dấu trong 1 s |
| 1.3.3 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = SAID |
| 1.3.3.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.3.3.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.3.3.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | LD_MandatoryPhrase_UC_001_SQ_005 | SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidRecently_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidRecently_DD — Đã nói 10 phút trước   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004)
Participants: P1=DirectorClock[ext] · P2=GuardianEngine · P3=MandatoryPhraseTracker
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu SAID cách 10 phút
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DirectorClock | GuardianEngine | onMilestone(milestone) | GuardianMilestone → Unit | async |  | mốc REPEAT |
| 2 | GuardianEngine | MandatoryPhraseTracker | onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | trả rỗng: không thẻ, không sự kiện; state unchanged |
| 2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | isTarget(rule, milestone) | — | self |  |  |
| 2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | isDue(state, nowNanos) | — | self |  | false |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | LD_MandatoryPhrase_UC_001_SQ_006 | SEQ_LD_MandatoryPhrase_UC_001_Alt_EndedWithCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_EndedWithCard_DD — Kết thúc khi thẻ đang mở   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005)
Participants: P1=LiveEngine[ext] · P2=LiveStateReader[ext] · P3=GuardianEngine · P4=AlertCooldown · P5=MandatoryPhraseTracker · P6=ViolationJournal · P7=ViolationLogger · P8=TimeSource[ext]
Input States: câu REMINDED; pha LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveStateReader | GuardianEngine | onPhase(state) | LiveSessionState | async |  | phase ENDED. State: LISTENING -> FINISHED |
| 1.1 | GuardianEngine | GuardianEngine | finishSession() | — | self |  |  |
| 1.1.1 | GuardianEngine | MandatoryPhraseTracker | finish() | — → List<MandatoryDecision> | sync |  |  |
| 1.1.2 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Missed |
| 1.1.2.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 1.1.2.2 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = MISSED |
| 1.1.2.2.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.1.2.2.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.1.2.2.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.1.2.2.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.1.2.2.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |
| 2 | LiveEngine | GuardianEngine | mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | sync |  | trạng thái cuối |
| 3 | LiveEngine | GuardianEngine | disarm() | — | sync |  | State: FINISHED -> DISARMED |
| 3.1 | GuardianEngine | GuardianEngine | release() | — | self |  |  |
| 3.1.1 | GuardianEngine | AlertCooldown | clear() | — | sync |  |  |
| 3.2 | GuardianEngine | ViolationJournal | ViolationJournal.flush() | — | sync |  |  |
| 3.2.1 | ViolationJournal | ViolationLogger | flush() | — | sync |  | tối đa 2 s (SIG_LiveEngine_009) |

#### 4.1.3.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_001 | LD_MandatoryPhrase_UC_001_SQ_007 | SEQ_LD_MandatoryPhrase_UC_001_Edge_FifteenMinutes_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_FifteenMinutes_DD — Đúng 15 phút thì nhắc   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_001)
Participants: P1=DirectorClock[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=AlertSink · P6=AlertDispatcher · P7=ViolationJournal · P8=ViolationLogger · P9=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu SAID cách đúng 15:00
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DirectorClock | GuardianEngine | onMilestone(milestone) | GuardianMilestone → Unit | async |  | mốc REPEAT; 15:00 thì nhắc, 14:59 thì không; chỉ xếp hàng |
| 2 | GuardianEngine | MandatoryPhraseTracker | onMilestone(milestone, nowNanos) | GuardianMilestone, Long → List<MandatoryDecision> | sync |  | bộ tiêu thụ mốc trên luồng matcher |
| 2.1 | MandatoryPhraseTracker | MandatoryPhraseTracker | isTarget(rule, milestone) | — | self |  |  |
| 2.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | isDue(state, nowNanos) | — | self |  |  |
| 3 | — | — | — | — | — | alt [đã qua >= 900 000 ms] |  |
| 4 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Remind |
| 4.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 4.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | REMINDED công bố trước thẻ nhắc |
| 4.3 | GuardianEngine | AlertSink | AlertSink.dispatch(alert) | GuardianAlert → Unit | sync |  |  |
| 4.3.1 | AlertSink | AlertDispatcher | dispatch(alert) | GuardianAlert → Unit | sync |  | MANDATORY_REMINDER: không rung |
| 4.4 | GuardianEngine | GuardianPresenter | GuardianEngine.alerts() | — → GuardianAlert | async |  | thẻ xanh trong 1 s |
| 4.5 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = REMINDED |
| 4.5.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 4.5.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 4.5.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 4.5.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |
| 5 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_002 | LD_MandatoryPhrase_UC_001_SQ_008 | SEQ_LD_MandatoryPhrase_UC_001_Edge_FourteenOfSeventeen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_FourteenOfSeventeen_DD — 14 trên 17 âm tiết   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_002)
Participants: P1=AsrEngine[ext] · P2=GuardianPresenter[ext] · P3=GuardianEngine · P4=MandatoryPhraseTracker · P5=ViolationJournal · P6=ViolationLogger · P7=Matcher[ext] · P8=TimeSource[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  |  |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | câu bắt buộc không chứa cụm cấm |
| 1.2 | GuardianEngine | MandatoryPhraseTracker | onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  |  |
| 1.2.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | 14/17 = 0.824 >= 0.80 |
| 1.3 | GuardianEngine | GuardianEngine | apply(decisions) | — | self |  | Said; hadCard = true |
| 1.3.1 | GuardianEngine | MandatoryPhraseTracker | snapshot() | — → List<MandatoryStatus> | sync |  |  |
| 1.3.2 | GuardianEngine | GuardianPresenter | GuardianEngine.mandatoryStatus() | — → List<MandatoryStatus> | async |  | SAID: pane đánh dấu trong 1 s |
| 1.3.3 | GuardianEngine | GuardianEngine | recordMandatory(phraseId, status) | — | self |  | status = SAID |
| 1.3.3.1 | GuardianEngine | GuardianEngine | elapsedSeconds(nowNanos) | — | self |  | giây kể từ arm |
| 1.3.3.2 | GuardianEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.3.3.3 | GuardianEngine | ViolationJournal | ViolationJournal.recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1 | ViolationJournal | ViolationLogger | recordMandatory(event) | MandatoryEvent → Unit | sync |  |  |
| 1.3.3.3.1.1 | ViolationLogger | ViolationLogger | enqueue(write) | — | self |  | trả về ngay |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_003 | LD_MandatoryPhrase_UC_001_SQ_009 | SEQ_LD_MandatoryPhrase_UC_001_Edge_ThirteenOfSeventeen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_ThirteenOfSeventeen_DD — 13 trên 17 âm tiết   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_003)
Participants: P1=AsrEngine[ext] · P2=GuardianEngine · P3=MandatoryPhraseTracker · P4=Matcher[ext]
Input States: GuardianEngine = LISTENING; chỉ mục Ready; câu REMINDED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AsrEngine | GuardianEngine | evaluate(text, receivedAtNanos, isFinal) | String, Long, Boolean | async |  | 13/17 = 0.765 < 0.80: không quyết định, thẻ giữ nguyên; state unchanged |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | câu bắt buộc không chứa cụm cấm |
| 1.2 | GuardianEngine | MandatoryPhraseTracker | onSpeech(text, nowNanos) | String, Long → List<MandatoryDecision> | sync |  |  |
| 1.2.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | 13/17 = 0.765 |

#### 4.1.3.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | LD_MandatoryPhrase_UC_001_SQ_010 | SEQ_LD_MandatoryPhrase_UC_001_Exc_MilestoneWhilePaused_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Exc_MilestoneWhilePaused_DD — Mốc đến khi đang tạm dừng   (Scenario: LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001)
Participants: P1=DirectorClock[ext] · P2=GuardianEngine
Input States: GuardianEngine = PAUSED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — | alt [mode = PAUSED] |  |
| 2 | DirectorClock | GuardianEngine | onMilestone(milestone) | GuardianMilestone → Unit | async |  | bộ tiêu thụ bỏ mốc: không thẻ, không sự kiện, không phát lại; state unchanged |
| 3 | — | — | — | — | — | end |  |

# 5 Data Dictionary

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_LiveEngine_001 | asrText | String | văn bản tiếng Việt | - | LISTENING | Văn bản partial/final; không lưu (BR-004) |
| 2 | SIG_LiveEngine_002 | severity | Int | 1, 2, 3 | - | always | 1 chỉ ghi; 2 banner vàng; 3 viền đỏ, banner và rung |
| 3 | SIG_LiveEngine_003 | cooldownWindow | Long | 10000 | ms | theo entryId | Không báo lặp cùng mục; nửa mở [0, 10 s) |
| 4 | SIG_LiveEngine_004 | sightingGap | Long | 2000 | ms | theo entryId | Khe tối đa để coi là còn nhìn thấy cụm (A-F08-210) |
| 5 | SIG_LiveEngine_005 | warningsOffDelay | Long | > 2000 | ms | pha LIVE hoặc PAUSED_MANUAL | Thời gian ASR không LISTENING trước khi hiện dòng cảnh báo tắt |
| 6 | SIG_LiveEngine_006 | coverageThreshold | Double | >= 0.80 | tỷ lệ | always | Ngưỡng coi câu bắt buộc là đã nói |
| 7 | SIG_LiveEngine_007 | reminderWindow | Long | 900000 | ms | tại mốc | Cửa sổ nhắc 15 phút, nửa mở (BR-008) |
| 8 | SIG_LiveEngine_008 | saidRepeatWindow | Long | 10000 | ms | không có thẻ mở | Không ghi said lặp của cùng câu |
| 9 | SIG_LiveEngine_009 | flushBudget | Long | 0..2000 | ms | disarm | Thời gian chờ ghi xong hàng đợi |
| 10 | SIG_LiveEngine_010 | techLogRetention | Long | 30 | ngày | always | Thời gian giữ log kỹ thuật |
| 11 | SIG_LiveEngine_011 | engineMode | Enum | DISARMED, ARMING, LISTENING, PAUSED, FINISHED | - | always | Chế độ engine |
| 12 | SIG_LiveEngine_012 | feedback | FeedbackSettings | vibrateOn: true/false; vibrateLevel: LIGHT, MEDIUM, STRONG | - | severity 3 | Cài đặt rung; MEDIUM = 200 ms |
| 13 | SIG_LiveEngine_013 | alertKind | Enum | FORBIDDEN, MANDATORY_REMINDER | - | always | Loại cảnh báo |
| 14 | SIG_LiveEngine_014 | mandatoryState | Enum | PENDING, SAID, REMINDED, MISSED | - | always | Trạng thái câu bắt buộc |
| 15 | SIG_LiveEngine_015 | sessionPhase | Enum | DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE | - | always | Pha phiên do F10 công bố |
| 16 | SIG_LiveEngine_016 | asrState | Enum | IDLE, STARTING, LISTENING, RESTARTING, FAILED | - | always | Trạng thái ASR |
| 17 | SIG_LiveEngine_017 | sessionId | String | không rỗng | - | always | Định danh phiên |
| 18 | SIG_LiveEngine_018 | milestone | GuardianMilestone | REPEAT, PRODUCT_CHANGE | - | LIVE | Mốc đạo diễn |
| 19 | SIG_LiveEngine_019 | warningsOff | Boolean | true/false | - | always | Cờ dòng 'Cảnh báo từ cấm đang tắt' |
| 20 | SIG_LiveEngine_020 | alertId | String | số đếm từ 1 | - | mỗi lần arm | Định danh cảnh báo trong phiên |

# 6 Source Code Construction
## 6.1 Application Source Code Structure

```text

src/live-engine/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/live/
    ├── guardian/                               - domain
    │   ├── GuardianEngine.kt                   - unit
    │   ├── AlertCooldown.kt                    - unit
    │   ├── MandatoryPhraseTracker.kt           - unit
    │   ├── AlertSink.kt                        - port
    │   ├── ViolationJournal.kt                 - port
    │   ├── GuardianAlert.kt
    │   ├── AlertKind.kt
    │   ├── GuardianMilestone.kt
    │   ├── MilestoneKind.kt
    │   ├── MandatoryStatus.kt
    │   ├── MandatorySetup.kt
    │   ├── MandatoryDecision.kt
    │   └── GuardianError.kt
    ├── alert/                                  - data
    │   └── AlertDispatcher.kt                  - unit
    └── log/                                    - data
        ├── ViolationLogger.kt                  - unit
        ├── GuardianTechLog.kt                  - unit
        └── TechLogEntry.kt
```

| **Layer** | **Package** | **Role** | **Software Unit?** |
| --- | --- | --- | --- |
| Domain | live/guardian | Engine, chống lặp, tracker, port | GuardianEngine, AlertCooldown, MandatoryPhraseTracker |
| Data | live/alert | Phản hồi thiết bị | AlertDispatcher |
| Data | live/log | Ghi sự kiện và log kỹ thuật | ViolationLogger, GuardianTechLog |

## 6.2 Software Unit to Source Code Mapping

| Unit ID | Unit Name | Source File Path | Function / Method Name | Method ID |
| --- | --- | --- | --- | --- |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | suspend fun arm(sessionId: String): Result<Unit> | CMP_LIVE_UT_001_MT_001 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | suspend fun disarm() | CMP_LIVE_UT_001_MT_002 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | fun alerts(): SharedFlow<GuardianAlert> | CMP_LIVE_UT_001_MT_003 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | fun mandatoryStatus(): StateFlow<List<MandatoryStatus>> | CMP_LIVE_UT_001_MT_004 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | fun onMilestone(milestone: GuardianMilestone) | CMP_LIVE_UT_001_MT_005 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | fun warningsOff(): StateFlow<Boolean> | CMP_LIVE_UT_001_MT_006 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun load(sessionId: String) | CMP_LIVE_UT_001_MT_007 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private fun startCollectors() | CMP_LIVE_UT_001_MT_008 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun evaluate(text: String, receivedAtNanos: Long, isFinal: Boolean) | CMP_LIVE_UT_001_MT_009 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun report(hit: MatchHit, receivedAtNanos: Long, nowNanos: Long) | CMP_LIVE_UT_001_MT_010 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun apply(decisions: List<MandatoryDecision>) | CMP_LIVE_UT_001_MT_011 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun recordMandatory(phraseId: String, status: MandatoryState) | CMP_LIVE_UT_001_MT_012 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun onPhase(state: LiveSessionState) | CMP_LIVE_UT_001_MT_013 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private fun onAsrState(state: AsrState) | CMP_LIVE_UT_001_MT_014 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private fun updateWarningsOff() | CMP_LIVE_UT_001_MT_015 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private suspend fun finishSession() | CMP_LIVE_UT_001_MT_016 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private fun release() | CMP_LIVE_UT_001_MT_017 |
| CMP_LIVE_UT_001 | GuardianEngine | guardian/GuardianEngine.kt | private fun elapsedSeconds(nowNanos: Long): Int | CMP_LIVE_UT_001_MT_018 |
| CMP_LIVE_UT_002 | AlertCooldown | guardian/AlertCooldown.kt | fun select(hits: List<MatchHit>, nowNanos: Long): MatchHit? | CMP_LIVE_UT_002_MT_001 |
| CMP_LIVE_UT_002 | AlertCooldown | guardian/AlertCooldown.kt | fun clear() | CMP_LIVE_UT_002_MT_002 |
| CMP_LIVE_UT_002 | AlertCooldown | guardian/AlertCooldown.kt | fun endUtterance() | CMP_LIVE_UT_002_MT_003 |
| CMP_LIVE_UT_002 | AlertCooldown | guardian/AlertCooldown.kt | private fun isSuppressed(memory: Sighting, count: Int, nowNanos: Long): Boolean | CMP_LIVE_UT_002_MT_004 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | fun load(setup: MandatorySetup) | CMP_LIVE_UT_003_MT_001 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | fun onSpeech(text: String, nowNanos: Long): List<MandatoryDecision> | CMP_LIVE_UT_003_MT_002 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | fun onMilestone(milestone: GuardianMilestone, nowNanos: Long): List<MandatoryDecision> | CMP_LIVE_UT_003_MT_003 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | fun finish(): List<MandatoryDecision> | CMP_LIVE_UT_003_MT_004 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | fun snapshot(): List<MandatoryStatus> | CMP_LIVE_UT_003_MT_005 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | private fun restore(events: List<MandatoryEvent>, nowMs: Long, nowNanos: Long) | CMP_LIVE_UT_003_MT_006 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | private fun isTarget(rule: MandatoryRule, milestone: GuardianMilestone): Boolean | CMP_LIVE_UT_003_MT_007 |
| CMP_LIVE_UT_003 | MandatoryPhraseTracker | guardian/MandatoryPhraseTracker.kt | private fun isDue(state: PhraseState, nowNanos: Long): Boolean | CMP_LIVE_UT_003_MT_008 |
| CMP_LIVE_UT_004 | AlertDispatcher | alert/AlertDispatcher.kt | override fun dispatch(alert: GuardianAlert) | CMP_LIVE_UT_004_MT_001 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | override fun start(retentionCutoffMs: Long) | CMP_LIVE_UT_005_MT_001 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | override suspend fun record(event: ViolationEvent) | CMP_LIVE_UT_005_MT_002 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | override suspend fun recordMandatory(event: MandatoryEvent) | CMP_LIVE_UT_005_MT_003 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | override suspend fun flush() | CMP_LIVE_UT_005_MT_004 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | private fun enqueue(write: PendingWrite) | CMP_LIVE_UT_005_MT_005 |
| CMP_LIVE_UT_005 | ViolationLogger | log/ViolationLogger.kt | private suspend fun store(write: PendingWrite) | CMP_LIVE_UT_005_MT_006 |
| CMP_LIVE_UT_006 | GuardianTechLog | log/GuardianTechLog.kt | suspend fun write(entry: TechLogEntry) | CMP_LIVE_UT_006_MT_001 |
| CMP_LIVE_UT_006 | GuardianTechLog | log/GuardianTechLog.kt | suspend fun purgeOlderThan(cutoffMs: Long): Int | CMP_LIVE_UT_006_MT_002 |
| CMP_LIVE_UT_006 | GuardianTechLog | log/GuardianTechLog.kt | private fun deleteExpired(cutoffMs: Long): Int | CMP_LIVE_UT_006_MT_003 |
