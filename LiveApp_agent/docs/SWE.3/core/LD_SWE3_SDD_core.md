---
component: core
module: core
component_id: CMP-CORE
project_code: LD
diagram_mode: text
pipeline_status:
  PHASE_A: DONE
  PHASE_B: DONE
  PHASE_C: DONE
  PHASE_DD_REVIEW: DONE
  PHASE_BASELINE_ALIGN: SKIPPED
  PHASE_D: DONE
  PHASE_CODE_REVIEW: DONE
last_skill: design-code-review
last_updated: 2026-12-24
dd_reviewed_hash: 12b2d78b131cde6e66a0d225185c760e3d5e53bbf3549ac47534b4db22972386
phase_a_overview: APPROVED
item_interaction: {}
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
---
Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — core

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | 2026-12-24 |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-24 | 0.1 | Initial detailed design of the F08 LiveGuardian part of the module | SWE.3 F08 | AI agent (SWE.3) |  |  |

# 1 Introduction
Tài liệu này mô tả phần F08 LiveGuardian của module `core` (CMP-CORE): lưu sự kiện vi phạm và câu bắt buộc, cùng các port của module `core` mà F08 cần.
## 1.1 Purpose
Làm cơ sở cho hiện thực Kotlin và kiểm thử; danh sách port là hợp đồng cho Function sở hữu.
## 1.2 Scope
Trong phạm vi: ViolationRepository, GuardianEventDao (chỉ hợp đồng), kiểu sự kiện, port khai báo cho F08. Ngoài phạm vi: Room database và annotation (CMP-CORE-DB), hiện thực của mọi port, đồng bộ, xuất và xóa dữ liệu (F01). Các phần khác của module `core` sẽ được thêm khi thiết kế Function của chúng.
## 1.3 Definitions, Acronyms, and Abbreviations
Unit ID: `CMP-CORE` thành `CMP_CORE`. SEQ ID dùng nguyên văn Use Case ID của SWE.1.

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| 1 | DAO | Data Access Object của Room |
| 2 | Port | Interface liên Function, chủ sở hữu hiện thực sau |
| 3 | Dấu hàng | ownerId, updatedAtMs, deletedAtMs, dirty (A-SP-20) |

## 1.4 References

| **No.** | **Document** | **Version** | **Note** |
| --- | --- | --- | --- |
| 1 | LD_SWE1_LiveGuardian_SRS.md | v0.4 | SRS F08 |
| 2 | LD_SWE2_SAD_LiveGuardian.md | v1.0.6 | SAD F08 |
| 3 | shared_ports.md | v1.3 | Chữ ký port |
| 4 | component_registry.md | - | Package của component |

## 1.5 Overview
Mục 2 phân rã module thành unit; mục 3 đặc tả từng unit; mục 4 mô tả động; mục 5 là từ điển dữ liệu; mục 6 là cấu trúc mã nguồn và bảng ánh xạ unit sang file.

# 2 Software Unit Decomposition
## 2.1 Software Unit Decomposition (Class Overview — text)

#### Class Overview: CO_core — Lưu sự kiện Guardian và port của module core

| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
| --- | --- | --- | --- | --- | --- | --- |
| ViolationRepository | app.livedirector.core.violation | data | CMP_CORE_UT_001 | Lưu, đọc và dọn sự kiện vi phạm và câu bắt buộc; đóng dấu chủ sở hữu. | — | GuardianEventDao, AuthRepository, TimeSource, AppDispatchers |
| MandatoryState | app.livedirector.core.violation | core | Model | Trạng thái câu bắt buộc | — | — |
| ViolationEvent | app.livedirector.core.violation | core | Model | Sự kiện vi phạm (không âm thanh, không transcript) | — | — |
| MandatoryEvent | app.livedirector.core.violation | core | Model | Sự kiện câu bắt buộc | — | — |
| ViolationEventEntity | app.livedirector.core.violation | core | Model | Hàng bảng violation_events | — | — |
| MandatoryEventEntity | app.livedirector.core.violation | core | Model | Hàng bảng mandatory_events | — | — |
| GuardianEventDao | app.livedirector.core.violation | data | Dao | Truy cập hai bảng sự kiện | — | — |
| AuthRepository | app.livedirector.core.auth | core | Interface | Chủ sở hữu bản ghi | — | — |
| TimeSource | app.livedirector.core.time | core | Interface | Đồng hồ | — | — |
| AppDispatchers | app.livedirector.core.dispatch | core | Interface | Dispatcher được tiêm | — | — |
| LiveStateReader | app.livedirector.core.gate | core | Interface | Pha phiên live | — | — |
| LiveSessionState | app.livedirector.core.gate | core | Model | Trạng thái phiên | — | — |
| SessionPhase | app.livedirector.core.gate | core | Model | Pha phiên | — | — |
| AppStartGate | app.livedirector.core.start | core | Interface | Chờ nạp xong khi khởi động | — | — |
| SessionRepository | app.livedirector.core.session | core | Interface | Cấu hình phiên | — | — |
| SessionConfig | app.livedirector.core.session | core | Model | Cấu hình phiên | — | — |
| ProductRef | app.livedirector.core.session | core | Model | Sản phẩm rút gọn của phiên | — | — |
| ProductRepository | app.livedirector.core.product | core | Interface | Sản phẩm của phiên | — | — |
| ProductRecord | app.livedirector.core.product | core | Model | Sản phẩm | — | — |
| PersonalKeywordStore | app.livedirector.core.keywords | core | Interface | Từ khóa riêng | — | — |
| AppSettingsStore | app.livedirector.core.settings | core | Interface | Cài đặt phản hồi | — | — |
| FeedbackSettings | app.livedirector.core.settings | core | Model | Cài đặt rung và âm | — | — |
| HapticLevel | app.livedirector.core.settings | core | Model | Mức rung | — | — |
| HapticPlayer | app.livedirector.core.feedback | core | Interface | Phát xung rung | — | — |
| ViolationLogger | app.livedirector.live.log | — | External | Bên ghi (SDD live-engine) | — | — |
| GuardianEngine | app.livedirector.live.guardian | — | External | Đọc sự kiện said khi arm | — | — |
| ReportRepository | app.livedirector.core.report | — | External | F11: đọc sự kiện sau phiên | — | — |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
| --- | --- | --- | --- | --- | --- |
| ViolationRepository | insert | method | suspend fun insert(event: ViolationEvent) | public | CMP_CORE_UT_001_MT_001 |
| ViolationRepository | insertMandatory | method | suspend fun insertMandatory(event: MandatoryEvent) | public | CMP_CORE_UT_001_MT_002 |
| ViolationRepository | eventsFor | method | suspend fun eventsFor(sessionId: String): List<ViolationEvent> | public | CMP_CORE_UT_001_MT_003 |
| ViolationRepository | mandatoryEventsFor | method | suspend fun mandatoryEventsFor(sessionId: String): List<MandatoryEvent> | public | CMP_CORE_UT_001_MT_004 |
| ViolationRepository | purgeOlderThan | method | suspend fun purgeOlderThan(cutoffMs: Long): Int | public | CMP_CORE_UT_001_MT_005 |
| ViolationRepository | toViolationEntity | method | private fun toViolationEntity(event: ViolationEvent, ownerId: String, nowMs: Long): ViolationEventEntity | private | CMP_CORE_UT_001_MT_006 |
| ViolationRepository | toMandatoryEntity | method | private fun toMandatoryEntity(event: MandatoryEvent, ownerId: String, nowMs: Long): MandatoryEventEntity | private | CMP_CORE_UT_001_MT_007 |
| ViolationRepository | toViolationEvent | method | private fun toViolationEvent(entity: ViolationEventEntity): ViolationEvent | private | CMP_CORE_UT_001_MT_008 |
| ViolationRepository | toMandatoryEvent | method | private fun toMandatoryEvent(entity: MandatoryEventEntity): MandatoryEvent | private | CMP_CORE_UT_001_MT_009 |
| MandatoryState | PENDING | field | PENDING | public | — |
| MandatoryState | SAID | field | SAID | public | — |
| MandatoryState | REMINDED | field | REMINDED | public | — |
| MandatoryState | MISSED | field | MISSED | public | — |
| ViolationEvent | sessionId | field | val sessionId: String | public | — |
| ViolationEvent | entryId | field | val entryId: String | public | — |
| ViolationEvent | severity | field | val severity: Int | public | — |
| ViolationEvent | atMs | field | val atMs: Long | public | — |
| ViolationEvent | matchedText | field | val matchedText: String | public | — |
| ViolationEvent | replacement | field | val replacement: String? | public | — |
| ViolationEvent | elapsedSec | field | val elapsedSec: Int | public | — |
| ViolationEvent | source | field | val source: SourceLabel | public | — |
| MandatoryEvent | sessionId | field | val sessionId: String | public | — |
| MandatoryEvent | phraseId | field | val phraseId: String | public | — |
| MandatoryEvent | status | field | val status: MandatoryState | public | — |
| MandatoryEvent | atMs | field | val atMs: Long | public | — |
| MandatoryEvent | elapsedSec | field | val elapsedSec: Int | public | — |
| ViolationEventEntity | id | field | val id: String | public | — |
| ViolationEventEntity | sessionId | field | val sessionId: String | public | — |
| ViolationEventEntity | entryId | field | val entryId: String | public | — |
| ViolationEventEntity | severity | field | val severity: Int | public | — |
| ViolationEventEntity | matchedText | field | val matchedText: String | public | — |
| ViolationEventEntity | replacement | field | val replacement: String? | public | — |
| ViolationEventEntity | elapsedSec | field | val elapsedSec: Int | public | — |
| ViolationEventEntity | atMs | field | val atMs: Long | public | — |
| ViolationEventEntity | source | field | val source: String | public | — |
| ViolationEventEntity | ownerId | field | val ownerId: String | public | — |
| ViolationEventEntity | updatedAtMs | field | val updatedAtMs: Long | public | — |
| ViolationEventEntity | deletedAtMs | field | val deletedAtMs: Long? | public | — |
| ViolationEventEntity | dirty | field | val dirty: Boolean | public | — |
| MandatoryEventEntity | id | field | val id: String | public | — |
| MandatoryEventEntity | sessionId | field | val sessionId: String | public | — |
| MandatoryEventEntity | phraseId | field | val phraseId: String | public | — |
| MandatoryEventEntity | status | field | val status: String | public | — |
| MandatoryEventEntity | elapsedSec | field | val elapsedSec: Int | public | — |
| MandatoryEventEntity | atMs | field | val atMs: Long | public | — |
| MandatoryEventEntity | ownerId | field | val ownerId: String | public | — |
| MandatoryEventEntity | updatedAtMs | field | val updatedAtMs: Long | public | — |
| MandatoryEventEntity | deletedAtMs | field | val deletedAtMs: Long? | public | — |
| MandatoryEventEntity | dirty | field | val dirty: Boolean | public | — |
| GuardianEventDao | insertViolation | method | suspend fun insertViolation(entity: ViolationEventEntity) | public | — |
| GuardianEventDao | insertMandatory | method | suspend fun insertMandatory(entity: MandatoryEventEntity) | public | — |
| GuardianEventDao | violationsFor | method | suspend fun violationsFor(sessionId: String): List<ViolationEventEntity> | public | — |
| GuardianEventDao | mandatoryFor | method | suspend fun mandatoryFor(sessionId: String): List<MandatoryEventEntity> | public | — |
| GuardianEventDao | purgeOlderThan | method | suspend fun purgeOlderThan(cutoffMs: Long): Int | public | — |
| AuthRepository | ownerId | method | fun ownerId(): StateFlow<String> | public | — |
| TimeSource | nowMs | method | fun nowMs(): Long | public | — |
| TimeSource | elapsedNanos | method | fun elapsedNanos(): Long | public | — |
| AppDispatchers | main | method | fun main(): CoroutineDispatcher | public | — |
| AppDispatchers | io | method | fun io(): CoroutineDispatcher | public | — |
| AppDispatchers | default | method | fun default(): CoroutineDispatcher | public | — |
| AppDispatchers | matcher | method | fun matcher(): CoroutineDispatcher | public | — |
| LiveStateReader | state | method | fun state(): StateFlow<LiveSessionState> | public | — |
| LiveSessionState | sessionId | field | val sessionId: String | public | — |
| LiveSessionState | phase | field | val phase: SessionPhase | public | — |
| LiveSessionState | sinceElapsedMs | field | val sinceElapsedMs: Long | public | — |
| SessionPhase | DRAFT | field | DRAFT | public | — |
| SessionPhase | READY | field | READY | public | — |
| SessionPhase | PRECHECK | field | PRECHECK | public | — |
| SessionPhase | LIVE | field | LIVE | public | — |
| SessionPhase | PAUSED_MANUAL | field | PAUSED_MANUAL | public | — |
| SessionPhase | PAUSED_INTERRUPTED | field | PAUSED_INTERRUPTED | public | — |
| SessionPhase | FALLBACK | field | FALLBACK | public | — |
| SessionPhase | ENDED | field | ENDED | public | — |
| SessionPhase | REPORTED | field | REPORTED | public | — |
| SessionPhase | RECOVERABLE | field | RECOVERABLE | public | — |
| AppStartGate | await | method | suspend fun await() | public | — |
| SessionRepository | config | method | suspend fun config(sessionId: String): SessionConfig | public | — |
| SessionConfig | sessionId | field | val sessionId: String | public | — |
| SessionConfig | sessionType | field | val sessionType: SessionType | public | — |
| SessionConfig | plannedMinutes | field | val plannedMinutes: Int | public | — |
| SessionConfig | platform | field | val platform: Platform | public | — |
| SessionConfig | categories | field | val categories: List<String> | public | — |
| SessionConfig | products | field | val products: List<ProductRef> | public | — |
| SessionConfig | sponsored | field | val sponsored: Boolean | public | — |
| ProductRef | id | field | val id: String | public | — |
| ProductRef | name | field | val name: String | public | — |
| ProductRef | category | field | val category: String | public | — |
| ProductRef | pinCode | field | val pinCode: String? | public | — |
| ProductRepository | products | method | suspend fun products(sessionId: String): List<ProductRecord> | public | — |
| ProductRecord | id | field | val id: String | public | — |
| ProductRecord | name | field | val name: String | public | — |
| ProductRecord | category | field | val category: String | public | — |
| ProductRecord | pinCode | field | val pinCode: String? | public | — |
| PersonalKeywordStore | current | method | fun current(): StateFlow<List<PersonalKeyword>> | public | — |
| AppSettingsStore | feedback | method | fun feedback(): StateFlow<FeedbackSettings> | public | — |
| FeedbackSettings | vibrateOn | field | val vibrateOn: Boolean | public | — |
| FeedbackSettings | vibrateLevel | field | val vibrateLevel: HapticLevel | public | — |
| FeedbackSettings | tingOn | field | val tingOn: Boolean | public | — |
| HapticLevel | LIGHT | field | LIGHT | public | — |
| HapticLevel | MEDIUM | field | MEDIUM | public | — |
| HapticLevel | STRONG | field | STRONG | public | — |
| HapticPlayer | pulse | method | fun pulse(level: HapticLevel) | public | — |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| calls | ViolationRepository | GuardianEventDao | depend | 1 → 1 | CMP_CORE_UT_001_MT_001..005 |
| reads | ViolationRepository | AuthRepository | depend | 1 → 1 | ownerId khi ghi |
| uses | ViolationRepository | TimeSource | depend | 1 → 1 | updatedAtMs |
| uses | ViolationRepository | AppDispatchers | depend | 1 → 1 | io |
| uses | ViolationRepository | ViolationEvent | depend | 1 → 1 | insert, eventsFor |
| uses | ViolationRepository | MandatoryEvent | depend | 1 → 1 | insertMandatory, mandatoryEventsFor |
| uses | ViolationRepository | ViolationEventEntity | depend | 1 → 1 | ánh xạ |
| uses | ViolationRepository | MandatoryEventEntity | depend | 1 → 1 | ánh xạ |
| uses | ViolationRepository | MandatoryState | depend | 1 → 1 | tên enum trong hàng |
| uses | GuardianEventDao | ViolationEventEntity | depend | 1 → 1 | insertViolation, violationsFor |
| uses | GuardianEventDao | MandatoryEventEntity | depend | 1 → 1 | insertMandatory, mandatoryFor |
| compose | MandatoryEvent | MandatoryState | compose | 1 → 1 | field status |
| uses | LiveStateReader | LiveSessionState | depend | 1 → 1 | state() |
| compose | LiveSessionState | SessionPhase | compose | 1 → 1 | field phase |
| uses | SessionRepository | SessionConfig | depend | 1 → 1 | config() |
| compose | SessionConfig | ProductRef | compose | 1 → * | field products |
| uses | ProductRepository | ProductRecord | depend | 1 → 1 | products() |
| uses | AppSettingsStore | FeedbackSettings | depend | 1 → 1 | feedback() |
| compose | FeedbackSettings | HapticLevel | compose | 1 → 1 | field vibrateLevel |
| uses | HapticPlayer | HapticLevel | depend | 1 → 1 | pulse() |

*Description:* ViolationRepository là unit duy nhất của phần này; các interface còn lại là port do module core sở hữu, F08 chỉ khai báo phần method nó dùng, chủ sở hữu sẽ bổ sung và hiện thực.

## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | CMP_CORE_UT_001 | ViolationRepository | Lưu, đọc và dọn sự kiện vi phạm và câu bắt buộc; đóng dấu chủ sở hữu. | CMP-CORE-VIOL | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| 1 | MandatoryState | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; SP-08; NEW |
| 2 | ViolationEvent | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; SP-08; NEW |
| 3 | MandatoryEvent | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 4 | ViolationEventEntity | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW; A-002 |
| 5 | MandatoryEventEntity | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW; A-002 |
| 6 | GuardianEventDao | Dao | Hợp đồng Room, hiện thực do Room sinh | Owner: F08; NEW; A-002 |
| 7 | AuthRepository | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F01 (SP-14); một phần |
| 8 | TimeSource | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho Core (SP-18) |
| 9 | AppDispatchers | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho Core (SP-18); A-005 |
| 10 | LiveStateReader | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho Core (SP-28); một phần |
| 11 | LiveSessionState | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F10 (shared_ports §2) |
| 12 | SessionPhase | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F10 (shared_ports §2) |
| 13 | AppStartGate | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho Core (SP-29); một phần |
| 14 | SessionRepository | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F02 (SP-03); một phần |
| 15 | SessionConfig | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F02 (shared_ports §2) |
| 16 | ProductRef | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F02 (shared_ports §2) |
| 17 | ProductRepository | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F02 (SP-03); một phần |
| 18 | ProductRecord | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F02 (shared_ports §2) |
| 19 | PersonalKeywordStore | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F14 (SP-15); một phần |
| 20 | AppSettingsStore | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F14 (SP-15); một phần |
| 21 | FeedbackSettings | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F14 (shared_ports §2) |
| 22 | HapticLevel | Model | Kiểu dữ liệu, không có hành vi | Port khai báo bởi SWE.3 F08 cho F14 (shared_ports §2) |
| 23 | HapticPlayer | Interface | Port: chỉ khai báo, chưa hiện thực | Port khai báo bởi SWE.3 F08 cho F14 (SP-16); một phần |

# 3 Software Unit Specifications
Chỉ ViolationRepository là Software Unit.

## 3.1 ViolationRepository
Điểm truy cập duy nhất tới hai bảng sự kiện của F08.

- Unit ID: CMP_CORE_UT_001
- Description: Stores, reads and purges the violation and mandatory events through GuardianEventDao.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-CORE-VIOL

### 3.1.1 Responsibility
Unit đổi sự kiện domain thành hàng của bảng (id, chủ sở hữu, thời điểm cập nhật, cờ dirty), ghi và đọc qua `GuardianEventDao` trên dispatcher IO, dọn hàng cũ hơn mốc. Hai bảng chỉ ở máy: không gọi đồng bộ (A-F08-135).

### 3.1.2 Internal State
This unit is stateless — no persistent attributes.

### 3.1.3 Data Structures Definition
Không định nghĩa cấu trúc riêng.

### 3.1.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | Hai bảng violation_events, mandatory_events | Room | Read/Write | — | Một transaction cho purge (DAO) |

### 3.1.5 Algorithm Design
Không có thuật toán riêng; method chỉ chuyển tiếp hoặc ánh xạ.

### 3.1.6 Interface Specification
#### 3.1.6.1 insert
- Method ID: CMP_CORE_UT_001_MT_001
- Signature: `suspend fun insert(event: ViolationEvent)`
- Description: Store one violation event.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| event.severity | SIG_Violation_002 | Mức |
| event.atMs | SIG_Violation_008 | Khóa sắp xếp |
| event.source | SIG_Violation_006 | Nguồn |
| event.elapsedSec | SIG_Violation_007 | Giây kể từ arm |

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
| 1 | Một hàng được thêm với ownerId hiện tại, dirty = true |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| STORE_FAILED | DAO ném exception | Không bắt: ném lên bên gọi | ViolationLogger ghi log kỹ thuật |

#### 3.1.6.2 insertMandatory
- Method ID: CMP_CORE_UT_001_MT_002
- Signature: `suspend fun insertMandatory(event: MandatoryEvent)`
- Description: Store one mandatory event.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| event.status | SIG_Violation_005 | SAID, REMINDED, MISSED |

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
| 1 | Không có |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| STORE_FAILED | DAO ném exception | Không bắt: ném lên bên gọi | ViolationLogger ghi log kỹ thuật |

#### 3.1.6.3 eventsFor
- Method ID: CMP_CORE_UT_001_MT_003
- Signature: `suspend fun eventsFor(sessionId: String): List<ViolationEvent>`
- Description: Violation events of a session, oldest first.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| sessionId | SIG_Violation_001 | Phiên |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| List<ViolationEvent> | Sắp theo atMs, bỏ hàng đã xóa (A-004) |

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

#### 3.1.6.4 mandatoryEventsFor
- Method ID: CMP_CORE_UT_001_MT_004
- Signature: `suspend fun mandatoryEventsFor(sessionId: String): List<MandatoryEvent>`
- Description: Mandatory events of a session, oldest first.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| sessionId | SIG_Violation_001 | Phiên |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryEvent> | Sắp theo atMs, bỏ hàng đã xóa (A-004) |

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

#### 3.1.6.5 purgeOlderThan
- Method ID: CMP_CORE_UT_001_MT_005
- Signature: `suspend fun purgeOlderThan(cutoffMs: Long): Int`
- Description: Delete both kinds of events older than the cutoff.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| cutoffMs | SIG_Violation_003 | Mốc của bên gọi |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| Int | Số hàng đã xóa ở cả hai bảng |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | DAO xóa trong một transaction (A-F08-136) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.6 toViolationEntity
- Method ID: CMP_CORE_UT_001_MT_006
- Signature: `private fun toViolationEntity(event: ViolationEvent, ownerId: String, nowMs: Long): ViolationEventEntity`
- Description: Map a violation event to a row and stamp it.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| ownerId | SIG_Violation_004 | Id người dùng hoặc guest |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| ViolationEventEntity | id là UUID ngẫu nhiên |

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

#### 3.1.6.7 toMandatoryEntity
- Method ID: CMP_CORE_UT_001_MT_007
- Signature: `private fun toMandatoryEntity(event: MandatoryEvent, ownerId: String, nowMs: Long): MandatoryEventEntity`
- Description: Map a mandatory event to a row and stamp it.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| ownerId | SIG_Violation_004 | Id người dùng hoặc guest |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Return

| **Type** | **Description** |
| --- | --- |
| MandatoryEventEntity | status lưu bằng tên enum |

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

#### 3.1.6.8 toViolationEvent
- Method ID: CMP_CORE_UT_001_MT_008
- Signature: `private fun toViolationEvent(entity: ViolationEventEntity): ViolationEvent`
- Description: Map a row back to the domain event.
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
| ViolationEvent | Không mang dấu hàng |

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

#### 3.1.6.9 toMandatoryEvent
- Method ID: CMP_CORE_UT_001_MT_009
- Signature: `private fun toMandatoryEvent(entity: MandatoryEventEntity): MandatoryEvent`
- Description: Map a row back to the domain event.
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
| MandatoryEvent | Không mang dấu hàng |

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
Not applicable — unit không có vòng đời trạng thái riêng.

# 4 Dynamic Design
Scenario không chạm lưu trữ được ghi là một bước bỏ qua, để thấy rõ không có lời gọi nào.

## 4.1 Sequence Diagrams

### 4.1.1 LD_GuardianAlert_UC_001: Cảnh báo cụm từ cấm khi đang live

#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_GuardianAlert_UC_001_SQ_001 | SEQ_LD_GuardianAlert_UC_001_Main_RestoreAndStore_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Main_RestoreAndStore_DD — Đọc sự kiện khi arm rồi lưu vi phạm   (Scenario: LD_GuardianAlert_UC_001_SC_MAIN_001)
Participants: P1=ViolationLogger[ext] · P2=GuardianEngine[ext] · P3=ReportRepository[ext] · P4=ViolationRepository · P5=GuardianEventDao · P6=AuthRepository · P7=TimeSource · P8=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | ViolationRepository | mandatoryEventsFor(sessionId) | String → List<MandatoryEvent> | sync |  | khi arm |
| 1.1 | ViolationRepository | GuardianEventDao | GuardianEventDao.mandatoryFor(sessionId) | String → List<MandatoryEventEntity> | sync |  |  |
| 1.2 | ViolationRepository | ViolationRepository | toMandatoryEvent(entity) | — | self |  | mỗi hàng |
| 2 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 2.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 2.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 2.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 2.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |
| 3 | ReportRepository | ViolationRepository | eventsFor(sessionId) | String → List<ViolationEvent> | sync |  | sau phiên (F11) |
| 3.1 | ViolationRepository | GuardianEventDao | GuardianEventDao.violationsFor(sessionId) | String → List<ViolationEventEntity> | sync |  |  |
| 3.2 | ViolationRepository | ViolationRepository | toViolationEvent(entity) | — | self |  | mỗi hàng |

#### 4.1.1.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SQ_002 | SEQ_LD_GuardianAlert_UC_001_Alt_StoreSeverityTwo_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StoreSeverityTwo_DD — Lưu vi phạm mức 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine; severity 2 |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | LD_GuardianAlert_UC_001_SQ_003 | SEQ_LD_GuardianAlert_UC_001_Alt_StoreSeverityOne_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StoreSeverityOne_DD — Lưu vi phạm mức 1   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_002)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine; severity 1 |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | LD_GuardianAlert_UC_001_SQ_004 | SEQ_LD_GuardianAlert_UC_001_Alt_StoreFinal_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StoreFinal_DD — Lưu vi phạm từ final   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_003)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | LD_GuardianAlert_UC_001_SQ_005 | SEQ_LD_GuardianAlert_UC_001_Alt_StoreOffline_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StoreOffline_DD — Lưu khi offline   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_004)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Không có mạng
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine; chỉ ghi cục bộ |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | LD_GuardianAlert_UC_001_SQ_006 | SEQ_LD_GuardianAlert_UC_001_Alt_ResumeNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_ResumeNoWrite_DD — Tiếp tục không ghi gì   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_005)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | tiếp tục sau tạm dừng; không gọi ViolationRepository, state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | LD_GuardianAlert_UC_001_SQ_007 | SEQ_LD_GuardianAlert_UC_001_Alt_StoreVibrationOff_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StoreVibrationOff_DD — Lưu khi tắt rung   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_006)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | LD_GuardianAlert_UC_001_SQ_008 | SEQ_LD_GuardianAlert_UC_001_Alt_StorePersonalTwo_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StorePersonalTwo_DD — Lưu từ khóa riêng mức 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_007)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine; source PERSONAL |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | LD_GuardianAlert_UC_001_SQ_009 | SEQ_LD_GuardianAlert_UC_001_Alt_StorePersonalThree_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_StorePersonalThree_DD — Lưu từ khóa riêng mức 3   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_008)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine; source PERSONAL |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

#### 4.1.1.3 Edge Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

#### 4.1.1.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | LD_GuardianAlert_UC_001_SQ_010 | SEQ_LD_GuardianAlert_UC_001_Exc_FallbackNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_FallbackNoWrite_DD — Không ghi ở FALLBACK   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_001)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | mode PAUSED; không gọi ViolationRepository, state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | LD_GuardianAlert_UC_001_SQ_011 | SEQ_LD_GuardianAlert_UC_001_Exc_InterruptedNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_InterruptedNoWrite_DD — Không ghi khi gián đoạn   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_002)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | mode PAUSED; không gọi ViolationRepository, state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | LD_GuardianAlert_UC_001_SQ_012 | SEQ_LD_GuardianAlert_UC_001_Exc_StoreFailure_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_StoreFailure_DD — DAO ghi lỗi   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_003)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database không ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |
| 2 | — | — | — | — | — | alt [STORE_FAILED] |  |
| 3 | ViolationRepository | ViolationLogger | throw exception | — → Throwable | return |  | repository không bắt; bên gọi ghi log kỹ thuật |
| 4 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | LD_GuardianAlert_UC_001_SQ_013 | SEQ_LD_GuardianAlert_UC_001_Exc_DeafNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_DeafNoWrite_DD — ASR không nghe   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_004)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | không có văn bản ASR; không gọi ViolationRepository, state unchanged |

### 4.1.2 LD_GuardianAlert_UC_002: Kiểm soát cảnh báo lặp và báo động giả

#### 4.1.2.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_MAIN_001 | LD_GuardianAlert_UC_002_SQ_001 | SEQ_LD_GuardianAlert_UC_002_Main_SuppressedNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Main_SuppressedNoWrite_DD — Cảnh báo lặp không ghi   (Scenario: LD_GuardianAlert_UC_002_SC_MAIN_001)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | trong cửa sổ 10 s; không gọi ViolationRepository, state unchanged |

#### 4.1.2.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | LD_GuardianAlert_UC_002_SQ_002 | SEQ_LD_GuardianAlert_UC_002_Alt_StoreOtherTerm_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_StoreOtherTerm_DD — Lưu cụm khác   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | LD_GuardianAlert_UC_002_SQ_003 | SEQ_LD_GuardianAlert_UC_002_Alt_AllowlistNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_AllowlistNoWrite_DD — Allowlist không ghi   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_002)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | allowlist; không gọi ViolationRepository, state unchanged |

#### 4.1.2.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_001 | LD_GuardianAlert_UC_002_SQ_004 | SEQ_LD_GuardianAlert_UC_002_Edge_StoreAfterTenSeconds_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_StoreAfterTenSeconds_DD — Lưu lại sau 10 giây   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insert(event) | ViolationEvent → Unit | async |  | writer coroutine |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toViolationEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertViolation(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_002 | LD_GuardianAlert_UC_002_SQ_005 | SEQ_LD_GuardianAlert_UC_002_Edge_NearMissNoWrite_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_NearMissNoWrite_DD — Gần giống không ghi   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_002)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | không khớp; không gọi ViolationRepository, state unchanged |

#### 4.1.2.4 Exception Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

### 4.1.3 LD_MandatoryPhrase_UC_001: Nhắc câu bắt buộc

#### 4.1.3.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_MAIN_001 | LD_MandatoryPhrase_UC_001_SQ_001 | SEQ_LD_MandatoryPhrase_UC_001_Main_StoreReminded_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Main_StoreReminded_DD — Lưu reminded   (Scenario: LD_MandatoryPhrase_UC_001_SC_MAIN_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = REMINDED |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

#### 4.1.3.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | LD_MandatoryPhrase_UC_001_SQ_002 | SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreRemindedProduct_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreRemindedProduct_DD — Lưu reminded khi đổi sản phẩm   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = REMINDED |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | LD_MandatoryPhrase_UC_001_SQ_003 | SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreSaid_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreSaid_DD — Lưu said   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = SAID |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | LD_MandatoryPhrase_UC_001_SQ_004 | SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreSaidNoCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreSaidNoCard_DD — Lưu said khi không có thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = SAID |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | LD_MandatoryPhrase_UC_001_SQ_005 | SEQ_LD_MandatoryPhrase_UC_001_Alt_RecentlySaidNoWrite_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_RecentlySaidNoWrite_DD — Không nhắc, không ghi   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | đã nói trong 15 phút; không gọi ViolationRepository, state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | LD_MandatoryPhrase_UC_001_SQ_006 | SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreMissed_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_StoreMissed_DD — Lưu missed   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = MISSED |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

#### 4.1.3.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_001 | LD_MandatoryPhrase_UC_001_SQ_007 | SEQ_LD_MandatoryPhrase_UC_001_Edge_StoreAtFifteen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_StoreAtFifteen_DD — Lưu reminded ở 15:00   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_001)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = REMINDED |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_002 | LD_MandatoryPhrase_UC_001_SQ_008 | SEQ_LD_MandatoryPhrase_UC_001_Edge_StoreFourteen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_StoreFourteen_DD — Lưu said ở 14/17   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_002)
Participants: P1=ViolationLogger[ext] · P2=ViolationRepository · P3=GuardianEventDao · P4=AuthRepository · P5=TimeSource · P6=AppDispatchers
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ViolationLogger | ViolationRepository | insertMandatory(event) | MandatoryEvent → Unit | async |  | writer coroutine; status = SAID |
| 1.1 | ViolationRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  |  |
| 1.2 | ViolationRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  |  |
| 1.3 | ViolationRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.4 | ViolationRepository | ViolationRepository | toMandatoryEntity(event, ownerId, nowMs) | — | self |  | dirty = true; không transcript (BR-004) |
| 1.5 | ViolationRepository | GuardianEventDao | GuardianEventDao.insertMandatory(entity) | — | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_003 | LD_MandatoryPhrase_UC_001_SQ_009 | SEQ_LD_MandatoryPhrase_UC_001_Edge_ThirteenNoWrite_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_ThirteenNoWrite_DD — 13/17 không ghi   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_003)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | ratio < 0.80; không gọi ViolationRepository, state unchanged |

#### 4.1.3.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | LD_MandatoryPhrase_UC_001_SQ_010 | SEQ_LD_MandatoryPhrase_UC_001_Exc_PausedNoWrite_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Exc_PausedNoWrite_DD — Mốc khi tạm dừng không ghi   (Scenario: LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001)
Participants: P1=GuardianEngine[ext]
Input States: Database ghi được
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | skip event (internal) | — | self |  | mode PAUSED; không gọi ViolationRepository, state unchanged |

# 5 Data Dictionary

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_Violation_001 | sessionId | String | không rỗng | - | always | Định danh phiên |
| 2 | SIG_Violation_002 | severity | Int | 1, 2, 3 | - | always | Mức của vi phạm |
| 3 | SIG_Violation_003 | cutoffMs | Long | >= 0 | ms | always | Hàng có atMs nhỏ hơn bị xóa |
| 4 | SIG_Violation_004 | ownerId | String | user id hoặc guest | - | always | Chủ sở hữu bản ghi |
| 5 | SIG_Violation_005 | mandatoryState | Enum | SAID, REMINDED, MISSED | - | khi lưu | Trạng thái sự kiện câu bắt buộc |
| 6 | SIG_Violation_006 | source | Enum | DICTIONARY, PERSONAL | - | always | Nguồn của mục luật |
| 7 | SIG_Violation_007 | elapsedSec | Int | >= 0 | s | always | Giây kể từ lần arm gần nhất |
| 8 | SIG_Violation_008 | atMs | Long | >= 0 | ms | always | Giờ tường; khóa sắp xếp |

# 6 Source Code Construction
## 6.1 Application Source Code Structure

```text
src/core/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/core/
    ├── violation/
    │   ├── ViolationRepository.kt              - unit
    │   ├── GuardianEventDao.kt
    │   ├── ViolationEvent.kt
    │   ├── MandatoryEvent.kt
    │   ├── MandatoryState.kt
    │   ├── ViolationEventEntity.kt
    │   └── MandatoryEventEntity.kt
    ├── auth/
    │   └── AuthRepository.kt
    ├── time/
    │   └── TimeSource.kt
    ├── dispatch/
    │   └── AppDispatchers.kt
    ├── gate/
    │   ├── LiveStateReader.kt
    │   ├── LiveSessionState.kt
    │   └── SessionPhase.kt
    ├── start/
    │   └── AppStartGate.kt
    ├── session/
    │   ├── SessionRepository.kt
    │   ├── SessionConfig.kt
    │   └── ProductRef.kt
    ├── product/
    │   ├── ProductRepository.kt
    │   └── ProductRecord.kt
    ├── keywords/
    │   └── PersonalKeywordStore.kt
    ├── settings/
    │   ├── AppSettingsStore.kt
    │   ├── FeedbackSettings.kt
    │   └── HapticLevel.kt
    └── feedback/
        └── HapticPlayer.kt
```

| **Layer** | **Package** | **Role** | **Software Unit?** |
| --- | --- | --- | --- |
| Data | core/violation | Repository, DAO, entity | ViolationRepository |
| Core | core/violation | Sự kiện và trạng thái dùng chung | Non-unit |
| Core | core/{auth,time,dispatch,gate,start,session,product,keywords,settings,feedback} | Port chưa hiện thực | Non-unit |

## 6.2 Software Unit to Source Code Mapping

| Unit ID | Unit Name | Source File Path | Function / Method Name | Method ID |
| --- | --- | --- | --- | --- |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | suspend fun insert(event: ViolationEvent) | CMP_CORE_UT_001_MT_001 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | suspend fun insertMandatory(event: MandatoryEvent) | CMP_CORE_UT_001_MT_002 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | suspend fun eventsFor(sessionId: String): List<ViolationEvent> | CMP_CORE_UT_001_MT_003 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | suspend fun mandatoryEventsFor(sessionId: String): List<MandatoryEvent> | CMP_CORE_UT_001_MT_004 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | suspend fun purgeOlderThan(cutoffMs: Long): Int | CMP_CORE_UT_001_MT_005 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | private fun toViolationEntity(event: ViolationEvent, ownerId: String, nowMs: Long): ViolationEventEntity | CMP_CORE_UT_001_MT_006 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | private fun toMandatoryEntity(event: MandatoryEvent, ownerId: String, nowMs: Long): MandatoryEventEntity | CMP_CORE_UT_001_MT_007 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | private fun toViolationEvent(entity: ViolationEventEntity): ViolationEvent | CMP_CORE_UT_001_MT_008 |
| CMP_CORE_UT_001 | ViolationRepository | violation/ViolationRepository.kt | private fun toMandatoryEvent(entity: MandatoryEventEntity): MandatoryEvent | CMP_CORE_UT_001_MT_009 |
