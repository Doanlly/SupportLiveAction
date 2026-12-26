---
component: ui
module: ui
component_id: CMP-UI
project_code: LD
diagram_mode: text
pipeline_status:
  PHASE_A: DONE
  PHASE_B: DONE
  PHASE_C: DONE
  PHASE_DD_REVIEW: DONE
  PHASE_BASELINE_ALIGN: SKIPPED
  PHASE_D: PENDING
  PHASE_CODE_REVIEW: PENDING
last_skill: design-code-review
last_updated: 2026-12-24
dd_reviewed_hash: 4bb7a2a3a83b8114805913ba535c5c5e04bfe4ee4a4ac7896c5a7da3c48c5a3f
phase_a_overview: APPROVED
item_interaction: {}
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
---
Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — ui

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | 2026-12-24 |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-24 | 0.1 | Initial detailed design of the F08 LiveGuardian part of the module | SWE.3 F08 | AI agent (SWE.3) |  |  |

# 1 Introduction
Tài liệu này mô tả phần F08 LiveGuardian của module `ui` (CMP-UI): pane cảnh báo trên màn S10.
## 1.1 Purpose
Làm cơ sở cho hiện thực presenter, Composable và kiểm thử.
## 1.2 Scope
Trong phạm vi: GuardianPresenter, AlertUiState và hợp đồng hiển thị của AlertOverlay. Ngoài phạm vi: LiveViewModel, LiveScreen (F10), bố cục pixel và theme (F14). Các pane khác của S10 được thêm khi thiết kế Function của chúng.

Hợp đồng hiển thị cho người viết AlertOverlay: viền #DC2626 nháy tối đa 3 lần/giây theo LiveDisplayStandards.flashSchedule; banner mức 3 chữ #FFFFFF nền #000000 khung #DC2626; banner mức 2 chữ #000000 nền #FBBF24; thẻ chữ #000000 nền #60A5FA; banner và dòng cảnh báo tắt nằm ngoài vùng đọc (1/3 trên) và dưới câu đang đọc (PROP-03/U4, U6). Chuỗi (khóa tài nguyên): alert_banner_replace "Đã nói: %1$s → Hãy nói: %2$s", alert_banner_said_only "Đã nói: %1$s", alert_label_personal "từ do bạn thêm", guardian_off_line "Cảnh báo từ cấm đang tắt", reminder_card_text "Nhắc: hãy nói %1$s".
## 1.3 Definitions, Acronyms, and Abbreviations
Unit ID: `CMP-UI` thành `CMP_UI`. SEQ ID dùng nguyên văn Use Case ID của SWE.1.

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| 1 | S10 | Màn hình Live Mode |
| 2 | Pane | Vùng của một Function trên S10 |
| 3 | Reading zone | Một phần ba phía trên màn hình, nơi đọc kịch bản |

## 1.4 References

| **No.** | **Document** | **Version** | **Note** |
| --- | --- | --- | --- |
| 1 | LD_SWE1_LiveGuardian_SRS.md | v0.4 | SRS F08 |
| 2 | LD_SWE2_SAD_LiveGuardian.md | v1.0.6 | SAD F08 |
| 3 | LD_SWE3_SDD_live-engine.md | v0.1 | GuardianEngine |

## 1.5 Overview
Mục 2 phân rã module thành unit; mục 3 đặc tả từng unit; mục 4 mô tả động; mục 5 là từ điển dữ liệu; mục 6 là cấu trúc mã nguồn và bảng ánh xạ unit sang file.

# 2 Software Unit Decomposition
## 2.1 Software Unit Decomposition (Class Overview — text)

#### Class Overview: CO_ui — Pane Guardian của màn S10

| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
| --- | --- | --- | --- | --- | --- | --- |
| GuardianPresenter | app.livedirector.ui.live.alert | presentation | CMP_UI_UT_001 | Biến cảnh báo, trạng thái câu bắt buộc và cờ tắt thành AlertUiState, giữ các bộ đếm hiển thị. | — | GuardianEngine, AppDispatchers |
| AlertOverlay | app.livedirector.ui.live.alert | ui | Composable | Vẽ viền đỏ, banner, thẻ xanh, dòng cảnh báo tắt | — | LiveDisplayStandards |
| AlertUiState | app.livedirector.ui.live.alert | presentation | Model | Trạng thái pane | — | — |
| BorderUi | app.livedirector.ui.live.alert | presentation | Model | Viền nháy | — | — |
| BannerUi | app.livedirector.ui.live.alert | presentation | Model | Banner cảnh báo | — | — |
| BannerStyle | app.livedirector.ui.live.alert | presentation | Model | Kiểu banner | — | — |
| ReminderCardUi | app.livedirector.ui.live.alert | presentation | Model | Thẻ nhắc | — | — |
| AlertUiEvent | app.livedirector.ui.live.alert | presentation | Model | Sự kiện pane (sealed) | — | — |
| GuardianEngine | app.livedirector.live.guardian | — | External | Ba luồng của Guardian (SDD live-engine) | — | — |
| AppDispatchers | app.livedirector.core.dispatch | — | External | Dispatcher Main | — | — |
| LiveViewModel | app.livedirector.ui.live | — | External | F10: ghép pane vào LiveUiState | — | — |
| LiveScreen | app.livedirector.ui.live | — | External | F10: gọi AlertOverlay | — | — |
| LiveDisplayStandards | app.livedirector.ui.settings.domain | — | External | F14: lịch nháy tối đa 3 lần/giây | — | — |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
| --- | --- | --- | --- | --- | --- |
| GuardianPresenter | ui | field | private val ui: MutableStateFlow<AlertUiState> | private | single source of truth |
| GuardianPresenter | state | method | fun state(): StateFlow<AlertUiState> | public | CMP_UI_UT_001_MT_001 |
| GuardianPresenter | onEvent | method | fun onEvent(event: AlertUiEvent) | public | CMP_UI_UT_001_MT_002 |
| GuardianPresenter | attach | method | private fun attach() | private | CMP_UI_UT_001_MT_003 |
| GuardianPresenter | detach | method | private fun detach() | private | CMP_UI_UT_001_MT_004 |
| GuardianPresenter | onAlert | method | private fun onAlert(alert: GuardianAlert) | private | CMP_UI_UT_001_MT_005 |
| GuardianPresenter | showForbidden | method | private fun showForbidden(alert: GuardianAlert) | private | CMP_UI_UT_001_MT_006 |
| GuardianPresenter | showReminder | method | private fun showReminder(alert: GuardianAlert) | private | CMP_UI_UT_001_MT_007 |
| GuardianPresenter | onStatus | method | private fun onStatus(statuses: List<MandatoryStatus>) | private | CMP_UI_UT_001_MT_008 |
| GuardianPresenter | restart | method | private fun restart(previous: Job?, afterMs: Long, change: (AlertUiState) -> AlertUiState): Job? | private | CMP_UI_UT_001_MT_009 |
| AlertOverlay | render | method | fun render(state: AlertUiState) | public | — |
| AlertUiState | border | field | val border: BorderUi? | public | — |
| AlertUiState | banner | field | val banner: BannerUi? | public | — |
| AlertUiState | card | field | val card: ReminderCardUi? | public | — |
| AlertUiState | warningsOff | field | val warningsOff: Boolean | public | — |
| BorderUi | flashing | field | val flashing: Boolean | public | — |
| BannerUi | alertId | field | val alertId: String | public | — |
| BannerUi | style | field | val style: BannerStyle | public | — |
| BannerUi | phrase | field | val phrase: String | public | — |
| BannerUi | replacement | field | val replacement: String? | public | — |
| BannerUi | personalLabel | field | val personalLabel: Boolean | public | — |
| BannerStyle | SEVERITY_3 | field | SEVERITY_3 | public | — |
| BannerStyle | SEVERITY_2 | field | SEVERITY_2 | public | — |
| ReminderCardUi | phraseId | field | val phraseId: String | public | — |
| ReminderCardUi | phrase | field | val phrase: String | public | — |
| ReminderCardUi | checked | field | val checked: Boolean | public | — |
| AlertUiEvent | PaneAttached | field | PaneAttached | public | — |
| AlertUiEvent | PaneDetached | field | PaneDetached | public | — |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| subscribes | GuardianPresenter | GuardianEngine | depend | 1 → 1 | CMP_UI_UT_001_MT_003 |
| uses | GuardianPresenter | AppDispatchers | depend | 1 → 1 | main |
| uses | GuardianPresenter | AlertUiState | compose | 1 → 1 | field ui |
| uses | GuardianPresenter | AlertUiEvent | depend | 1 → 1 | onEvent |
| uses | GuardianPresenter | BorderUi | depend | 1 → 1 | showForbidden |
| uses | GuardianPresenter | BannerUi | depend | 1 → 1 | showForbidden |
| uses | GuardianPresenter | BannerStyle | depend | 1 → 1 | showForbidden |
| uses | GuardianPresenter | ReminderCardUi | depend | 1 → 1 | showReminder |
| reads | AlertOverlay | AlertUiState | depend | 1 → 1 | render |
| calls | AlertOverlay | LiveDisplayStandards | depend | 1 → 1 | flashSchedule (A-F08-208) |
| compose | AlertUiState | BorderUi | compose | 1 → 1 | field border |
| compose | AlertUiState | BannerUi | compose | 1 → 1 | field banner |
| compose | AlertUiState | ReminderCardUi | compose | 1 → 1 | field card |
| compose | BannerUi | BannerStyle | compose | 1 → 1 | field style |

*Description:* GuardianPresenter rút gọn ba luồng của GuardianEngine thành AlertUiState; AlertOverlay chỉ vẽ trạng thái đó.

## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | CMP_UI_UT_001 | GuardianPresenter | Biến cảnh báo, trạng thái câu bắt buộc và cờ tắt thành AlertUiState, giữ các bộ đếm hiển thị. | CMP-UI-ALERTPRES | LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| 1 | AlertOverlay | Composable | Chỉ vẽ, không logic nghiệp vụ | Owner: F08; NEW; CHƯA SINH MÃ (A-001) |
| 2 | AlertUiState | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 3 | BorderUi | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 4 | BannerUi | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 5 | BannerStyle | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 6 | ReminderCardUi | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |
| 7 | AlertUiEvent | Model | Kiểu dữ liệu, không có hành vi | Owner: F08; NEW |

# 3 Software Unit Specifications
Chỉ GuardianPresenter là Software Unit; AlertOverlay chưa sinh mã (A-001).

## 3.1 GuardianPresenter
Presenter của pane Guardian, do LiveViewModel tạo.

- Unit ID: CMP_UI_UT_001
- Description: Reduces the Guardian streams to AlertUiState on the Main dispatcher and runs the display timers.
- SWE.1 Reference: LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001
- SWE.2 Reference: CMP-UI-ALERTPRES

### 3.1.1 Responsibility
Unit thu `alerts`, `mandatoryStatus`, `warningsOff` khi pane gắn, dựng `AlertUiState`, giữ bộ đếm: viền 3 s, banner 5 s (mức 3) hoặc 3 s (mức 2), thẻ gỡ 3 s sau dấu ✓. Chỉ giữ cụm đang hiện (BR-004).

### 3.1.2 Internal State
| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | ui | MutableStateFlow<AlertUiState> | AlertUiState() | Trạng thái pane |
| 2 | scope | CoroutineScope? | null | Sống từ PaneAttached tới PaneDetached |
| 3 | borderTimer, bannerTimer, cardTimer | Job? | null | Ba bộ đếm độc lập |

### 3.1.3 Data Structures Definition
Không định nghĩa cấu trúc riêng.

### 3.1.4 Global Variable / Shared Data Analysis
| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | ui | StateFlow<AlertUiState> | Write trên Main, đọc bởi LiveViewModel | — | StateFlow |

### 3.1.5 Algorithm Design
| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Rút gọn cảnh báo | Một banner tại một thời điểm (A-F08-132) | FORBIDDEN mức 3: bật viền, chạy lại bộ đếm viền; mức 2 hoặc 3: thay banner, chạy lại bộ đếm banner. Cảnh báo mức 2 không tắt viền đang chạy của cảnh báo trước (A-002). MANDATORY_REMINDER: mở thẻ rồi đối chiếu ngay với mandatoryStatus().value. | CMP_UI_UT_001_MT_005, CMP_UI_UT_001_MT_006, CMP_UI_UT_001_MT_007 |
| 2 | Đánh dấu thẻ | SRS MandatoryPhrase ALTERNATE_002 | Thẻ đang mở và câu SAID: checked = true, gỡ sau 3 s. Câu REMINDED: giữ. Câu MISSED, PENDING hoặc không còn trong danh sách: gỡ ngay (A-003). | CMP_UI_UT_001_MT_008, CMP_UI_UT_001_MT_004 |

### 3.1.6 Interface Specification
#### 3.1.6.1 state
- Method ID: CMP_UI_UT_001_MT_001
- Signature: `fun state(): StateFlow<AlertUiState>`
- Description: Pane state that LiveViewModel composes.
- Type: Observe
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| — | - | Không có |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| state | SIG_GuardianUi_010 | Viền, banner, thẻ, dòng cảnh báo tắt |

- Return

| **Type** | **Description** |
| --- | --- |
| StateFlow<AlertUiState> | replay giá trị mới nhất |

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

#### 3.1.6.2 onEvent
- Method ID: CMP_UI_UT_001_MT_002
- Signature: `fun onEvent(event: AlertUiEvent)`
- Description: Attach or detach the pane.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| event | SIG_GuardianUi_009 | PaneAttached(sessionId) hoặc PaneDetached |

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
| 1 | Chạy trên AppDispatchers.main() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.3 attach
- Method ID: CMP_UI_UT_001_MT_003
- Signature: `private fun attach()`
- Description: Start collecting the three Guardian streams.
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
| 1 | Chạy trên AppDispatchers.main() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Gắn lần hai: hủy bộ thu cũ trước |
| 2 | Bộ thu đăng ký xong khi hàm trả về |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.4 detach
- Method ID: CMP_UI_UT_001_MT_004
- Signature: `private fun detach()`
- Description: Cancel the collectors and timers and clear the pane.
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
| 1 | Chạy trên AppDispatchers.main() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Viền, banner, dòng tắt được xóa; thẻ nhắc chưa đánh dấu được giữ cho lần gắn lại (A-004) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.5 onAlert
- Method ID: CMP_UI_UT_001_MT_005
- Signature: `private fun onAlert(alert: GuardianAlert)`
- Description: Route an alert by its kind.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| alert.kind | SIG_GuardianUi_005 | FORBIDDEN hoặc MANDATORY_REMINDER |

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
| 1 | Chạy trên AppDispatchers.main() |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không có |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.6 showForbidden
- Method ID: CMP_UI_UT_001_MT_006
- Signature: `private fun showForbidden(alert: GuardianAlert)`
- Description: Show the banner and, at level 3, the border.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| alert.severity | SIG_GuardianUi_006 | 2 hoặc 3 |
| border | SIG_GuardianUi_001 | 3000 ms |
| banner3 | SIG_GuardianUi_002 | 5000 ms |
| banner2 | SIG_GuardianUi_003 | 3000 ms |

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
| 1 | personalLabel = true khi source = PERSONAL |
| 2 | Cảnh báo mới thay banner cũ và chạy lại bộ đếm |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.7 showReminder
- Method ID: CMP_UI_UT_001_MT_007
- Signature: `private fun showReminder(alert: GuardianAlert)`
- Description: Open the reminder card.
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
| 1 | Đọc GuardianEngine.mandatoryStatus().value để không bỏ lỡ SAID (A-005) |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.8 onStatus
- Method ID: CMP_UI_UT_001_MT_008
- Signature: `private fun onStatus(statuses: List<MandatoryStatus>)`
- Description: Check or remove the open card.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| status | SIG_GuardianUi_007 | Trạng thái câu của thẻ |
| cardDone | SIG_GuardianUi_004 | 3000 ms sau dấu ✓ |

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
| 1 | Không có thẻ: không đổi gì |

- Error handling

Không có lỗi dự kiến; unit không bắt exception ở method này.

#### 3.1.6.9 restart
- Method ID: CMP_UI_UT_001_MT_009
- Signature: `private fun restart(previous: Job?, afterMs: Long, change: (AlertUiState) -> AlertUiState): Job?`
- Description: Cancel a display timer and start it again.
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
| Job? | null khi pane đã gỡ |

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
Nguồn Flow của GuardianEngine được ghi ở Note; scenario không đổi pane ghi một bước bỏ qua.

## 4.1 Sequence Diagrams

### 4.1.1 LD_GuardianAlert_UC_001: Cảnh báo cụm từ cấm khi đang live

#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_GuardianAlert_UC_001_SQ_001 | SEQ_LD_GuardianAlert_UC_001_Main_BorderAndBanner_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Main_BorderAndBanner_DD — Gắn pane rồi hiện cảnh báo mức 3   (Scenario: LD_GuardianAlert_UC_001_SC_MAIN_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter · P6=AppDispatchers[ext]
Input States: Pane chưa gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | LiveViewModel | GuardianPresenter | onEvent(event) | AlertUiEvent → Unit | sync |  | PaneAttached |
| 1.1 | GuardianPresenter | GuardianPresenter | attach() | — | self |  |  |
| 1.1.1 | GuardianPresenter | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  |  |
| 1.1.2 | GuardianPresenter | GuardianEngine | GuardianEngine.alerts() | — → SharedFlow<GuardianAlert> | async |  |  |
| 1.1.3 | GuardianPresenter | GuardianEngine | GuardianEngine.mandatoryStatus() | — → StateFlow<List<MandatoryStatus>> | async |  |  |
| 1.1.4 | GuardianPresenter | GuardianEngine | GuardianEngine.warningsOff() | — → StateFlow<Boolean> | async |  |  |
| 2 | LiveViewModel | GuardianPresenter | state() | — → StateFlow<AlertUiState> | sync |  |  |
| 3 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 3.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 3.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 7 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 8 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 8.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 8.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

#### 4.1.1.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SQ_002 | SEQ_LD_GuardianAlert_UC_001_Alt_YellowBanner_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_YellowBanner_DD — Banner vàng mức 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 2: banner vàng 3 s, không viền |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 2: banner vàng 3 s, không viền |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ banner |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | LD_GuardianAlert_UC_001_SQ_003 | SEQ_LD_GuardianAlert_UC_001_Alt_NothingForLevelOne_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_NothingForLevelOne_DD — Mức 1 không hiện gì   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_002)
Participants: P1=GuardianEngine[ext]
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | mức 1 không tạo GuardianAlert; pane state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | LD_GuardianAlert_UC_001_SQ_004 | SEQ_LD_GuardianAlert_UC_001_Alt_FinalBanner_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_FinalBanner_DD — Cảnh báo từ final   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_003)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | LD_GuardianAlert_UC_001_SQ_005 | SEQ_LD_GuardianAlert_UC_001_Alt_OfflineBanner_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_OfflineBanner_DD — Cảnh báo khi offline   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_004)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | LD_GuardianAlert_UC_001_SQ_006 | SEQ_LD_GuardianAlert_UC_001_Alt_RemoveOffLine_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_RemoveOffLine_DD — Gỡ dòng cảnh báo tắt   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_005)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Đang hiện dòng cảnh báo tắt
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | emit warningsOff (internal) | — → Boolean | async |  | collector warningsOff() = false |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | gỡ dòng cảnh báo tắt |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | LD_GuardianAlert_UC_001_SQ_007 | SEQ_LD_GuardianAlert_UC_001_Alt_BannerNoVibration_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_BannerNoVibration_DD — Mức 3 khi tắt rung   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_006)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | LD_GuardianAlert_UC_001_SQ_008 | SEQ_LD_GuardianAlert_UC_001_Alt_PersonalYellow_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_PersonalYellow_DD — Từ khóa riêng mức 2   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_007)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main; nhãn 'từ do bạn thêm' |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 2: banner vàng 3 s, không viền |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 2: banner vàng 3 s, không viền |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ banner |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | LD_GuardianAlert_UC_001_SQ_009 | SEQ_LD_GuardianAlert_UC_001_Alt_PersonalRed_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Alt_PersonalRed_DD — Từ khóa riêng mức 3   (Scenario: LD_GuardianAlert_UC_001_SC_ALTERNATE_008)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main; nhãn 'từ do bạn thêm' |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

#### 4.1.1.3 Edge Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

#### 4.1.1.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | LD_GuardianAlert_UC_001_SQ_010 | SEQ_LD_GuardianAlert_UC_001_Exc_OffLineFallback_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_OffLineFallback_DD — Hiện dòng cảnh báo tắt ở FALLBACK   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — | alt [FALLBACK] |  |
| 2 | GuardianEngine | GuardianPresenter | emit warningsOff (internal) | — → Boolean | async |  | collector warningsOff() = true |
| 3 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | hiện dòng cảnh báo tắt |
| 3.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 3.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 4 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | LD_GuardianAlert_UC_001_SQ_011 | SEQ_LD_GuardianAlert_UC_001_Exc_OffLineInterrupted_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_OffLineInterrupted_DD — Hiện dòng khi gián đoạn   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_002)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — | alt [PAUSED_INTERRUPTED] |  |
| 2 | GuardianEngine | GuardianPresenter | emit warningsOff (internal) | — → Boolean | async |  | collector warningsOff() = true |
| 3 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | hiện dòng cảnh báo tắt |
| 3.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 3.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 4 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | LD_GuardianAlert_UC_001_SQ_012 | SEQ_LD_GuardianAlert_UC_001_Exc_BannerDespiteStore_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_BannerDespiteStore_DD — Ghi lỗi không ảnh hưởng pane   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_003)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — | alt [STORE_FAILED] |  |
| 2 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 2.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 2.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 3 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 3.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 3.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 4 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 5 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 5.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 5.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 6 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 7 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 7.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 7.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 8 | — | — | — | — | — | end |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | LD_GuardianAlert_UC_001_SQ_013 | SEQ_LD_GuardianAlert_UC_001_Exc_OffLineDeaf_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_001_Exc_OffLineDeaf_DD — Hiện rồi gỡ dòng khi ASR không nghe   (Scenario: LD_GuardianAlert_UC_001_SC_EXCEPTION_004)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — | alt [ASR_NOT_LISTENING] |  |
| 2 | GuardianEngine | GuardianPresenter | emit warningsOff (internal) | — → Boolean | async |  | collector warningsOff() = true |
| 3 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | hiện dòng cảnh báo tắt |
| 3.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 3.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 4 | — | — | — | — | — | end |  |
| 5 | GuardianEngine | GuardianPresenter | emit warningsOff (internal) | — → Boolean | async |  | collector warningsOff() = false |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | gỡ dòng cảnh báo tắt |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

### 4.1.2 LD_GuardianAlert_UC_002: Kiểm soát cảnh báo lặp và báo động giả

#### 4.1.2.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_MAIN_001 | LD_GuardianAlert_UC_002_SQ_001 | SEQ_LD_GuardianAlert_UC_002_Main_NoRepeat_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Main_NoRepeat_DD — Cảnh báo lặp không tới pane   (Scenario: LD_GuardianAlert_UC_002_SC_MAIN_001)
Participants: P1=GuardianEngine[ext]
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | engine chặn trong 10 s; pane state unchanged |

#### 4.1.2.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | LD_GuardianAlert_UC_002_SQ_002 | SEQ_LD_GuardianAlert_UC_002_Alt_ReplaceBanner_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_ReplaceBanner_DD — Banner mới thay banner cũ   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Đang hiện banner
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main; thay banner |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | LD_GuardianAlert_UC_002_SQ_003 | SEQ_LD_GuardianAlert_UC_002_Alt_NoBannerAllowlist_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Alt_NoBannerAllowlist_DD — Allowlist không hiện   (Scenario: LD_GuardianAlert_UC_002_SC_ALTERNATE_002)
Participants: P1=GuardianEngine[ext]
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | allowlist; pane state unchanged |

#### 4.1.2.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_001 | LD_GuardianAlert_UC_002_SQ_004 | SEQ_LD_GuardianAlert_UC_002_Edge_BannerAgain_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_BannerAgain_DD — Hiện lại sau 10 giây   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | collector alerts(); thread=Main |
| 1.1 | GuardianPresenter | GuardianPresenter | showForbidden(alert) | — | self |  | mức 3: viền 3 s, banner 5 s |
| 1.1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | SIG_GuardianUi_001..003 |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | mức 3: viền 3 s, banner 5 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ viền |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 5 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 5 s gỡ banner |
| 6 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 6.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 6.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_GuardianAlert_UC_002_SC_EDGE_002 | LD_GuardianAlert_UC_002_SQ_005 | SEQ_LD_GuardianAlert_UC_002_Edge_NoBannerNearMiss_DD |

#### Sequence: SEQ_LD_GuardianAlert_UC_002_Edge_NoBannerNearMiss_DD — Gần giống không hiện   (Scenario: LD_GuardianAlert_UC_002_SC_EDGE_002)
Participants: P1=GuardianEngine[ext]
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | không khớp; pane state unchanged |

#### 4.1.2.4 Exception Scenario

Not applicable — SRS F08 không định nghĩa scenario loại này cho use case.

### 4.1.3 LD_MandatoryPhrase_UC_001: Nhắc câu bắt buộc

#### 4.1.3.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_MAIN_001 | LD_MandatoryPhrase_UC_001_SQ_001 | SEQ_LD_MandatoryPhrase_UC_001_Main_ShowCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Main_ShowCard_DD — Hiện thẻ nhắc   (Scenario: LD_MandatoryPhrase_UC_001_SC_MAIN_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | MANDATORY_REMINDER |
| 1.1 | GuardianPresenter | GuardianPresenter | showReminder(alert) | — | self |  |  |
| 1.1.1 | GuardianPresenter | GuardianPresenter | onStatus(statuses) | — | self |  | đối chiếu trạng thái hiện tại |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thẻ xanh trong 1 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

#### 4.1.3.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | LD_MandatoryPhrase_UC_001_SQ_002 | SEQ_LD_MandatoryPhrase_UC_001_Alt_ShowCardProduct_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_ShowCardProduct_DD — Thẻ nhắc khi đổi sản phẩm   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | MANDATORY_REMINDER; sản phẩm TPBVSK |
| 1.1 | GuardianPresenter | GuardianPresenter | showReminder(alert) | — | self |  |  |
| 1.1.1 | GuardianPresenter | GuardianPresenter | onStatus(statuses) | — | self |  | đối chiếu trạng thái hiện tại |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thẻ xanh trong 1 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | LD_MandatoryPhrase_UC_001_SQ_003 | SEQ_LD_MandatoryPhrase_UC_001_Alt_CheckCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_CheckCard_DD — Đánh dấu rồi gỡ thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Đang hiện thẻ
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onStatus(statuses) | List<MandatoryStatus> → Unit | async |  | SAID |
| 1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | gỡ thẻ sau 3 s |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | dấu ✓ trong 1 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ thẻ |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | LD_MandatoryPhrase_UC_001_SQ_004 | SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithoutCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_SaidWithoutCard_DD — SAID khi không có thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003)
Participants: P1=GuardianEngine[ext] · P2=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onStatus(statuses) | List<MandatoryStatus> → Unit | async |  | không có thẻ: pane state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | LD_MandatoryPhrase_UC_001_SQ_005 | SEQ_LD_MandatoryPhrase_UC_001_Alt_NoCard_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_NoCard_DD — Không có thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004)
Participants: P1=GuardianEngine[ext]
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | không nhắc; pane state unchanged |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | LD_MandatoryPhrase_UC_001_SQ_006 | SEQ_LD_MandatoryPhrase_UC_001_Alt_RemoveCardAtEnd_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Alt_RemoveCardAtEnd_DD — Kết thúc khi thẻ đang mở   (Scenario: LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Đang hiện thẻ
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onStatus(statuses) | List<MandatoryStatus> → Unit | async |  | MISSED: gỡ thẻ |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | LiveViewModel | GuardianPresenter | onEvent(event) | AlertUiEvent → Unit | sync |  | PaneDetached |
| 3.1 | GuardianPresenter | GuardianPresenter | detach() | — | self |  | hủy bộ thu và bộ đếm |

#### 4.1.3.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_001 | LD_MandatoryPhrase_UC_001_SQ_007 | SEQ_LD_MandatoryPhrase_UC_001_Edge_ShowCardAtFifteen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_ShowCardAtFifteen_DD — Thẻ ở đúng 15 phút   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_001)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Pane đã gắn
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onAlert(alert) | GuardianAlert → Unit | async |  | MANDATORY_REMINDER |
| 1.1 | GuardianPresenter | GuardianPresenter | showReminder(alert) | — | self |  |  |
| 1.1.1 | GuardianPresenter | GuardianPresenter | onStatus(statuses) | — | self |  | đối chiếu trạng thái hiện tại |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | thẻ xanh trong 1 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_002 | LD_MandatoryPhrase_UC_001_SQ_008 | SEQ_LD_MandatoryPhrase_UC_001_Edge_CheckCardFourteen_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_CheckCardFourteen_DD — ✓ ở 14/17   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_002)
Participants: P1=GuardianEngine[ext] · P2=LiveScreen[ext] · P3=AlertOverlay · P4=LiveViewModel[ext] · P5=GuardianPresenter
Input States: Đang hiện thẻ
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianPresenter | onStatus(statuses) | List<MandatoryStatus> → Unit | async |  | SAID; 14/17 |
| 1.1 | GuardianPresenter | GuardianPresenter | restart(previous, afterMs, change) | — | self |  | gỡ thẻ sau 3 s |
| 2 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  | dấu ✓ trong 1 s |
| 2.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 2.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |
| 3 | GuardianPresenter | GuardianPresenter | expire timer (internal) | — | self |  | sau 3 s gỡ thẻ |
| 4 | GuardianPresenter | LiveViewModel | GuardianPresenter.state() | — → AlertUiState | async |  |  |
| 4.1 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  |  |
| 4.2 | LiveScreen | AlertOverlay | AlertOverlay.render(state) | AlertUiState → Unit | sync |  |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EDGE_003 | LD_MandatoryPhrase_UC_001_SQ_009 | SEQ_LD_MandatoryPhrase_UC_001_Edge_CardStays_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Edge_CardStays_DD — 13/17 thẻ giữ nguyên   (Scenario: LD_MandatoryPhrase_UC_001_SC_EDGE_003)
Participants: P1=GuardianEngine[ext]
Input States: Đang hiện thẻ
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | chưa đủ 80 %; pane state unchanged |

#### 4.1.3.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | LD_MandatoryPhrase_UC_001_SQ_010 | SEQ_LD_MandatoryPhrase_UC_001_Exc_NoCardPaused_DD |

#### Sequence: SEQ_LD_MandatoryPhrase_UC_001_Exc_NoCardPaused_DD — Tạm dừng không hiện thẻ   (Scenario: LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001)
Participants: P1=GuardianEngine[ext]
Input States: Guardian đang tạm dừng
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | GuardianEngine | no emission (internal) | — | self |  | mốc bị bỏ; pane state unchanged |

# 5 Data Dictionary

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_GuardianUi_001 | borderDuration | Long | 3000 | ms | mức 3 | Thời gian viền đỏ |
| 2 | SIG_GuardianUi_002 | bannerDurationHigh | Long | 5000 | ms | mức 3 | Thời gian banner mức 3 |
| 3 | SIG_GuardianUi_003 | bannerDurationMedium | Long | 3000 | ms | mức 2 | Thời gian banner vàng |
| 4 | SIG_GuardianUi_004 | cardRemoveDelay | Long | 3000 | ms | sau dấu ✓ | Thời gian giữ thẻ đã đánh dấu |
| 5 | SIG_GuardianUi_005 | alertKind | Enum | FORBIDDEN, MANDATORY_REMINDER | - | always | Loại cảnh báo |
| 6 | SIG_GuardianUi_006 | severity | Int | 2, 3 | - | FORBIDDEN | Mức tới được pane |
| 7 | SIG_GuardianUi_007 | mandatoryState | Enum | PENDING, SAID, REMINDED, MISSED | - | always | Trạng thái câu của thẻ |
| 8 | SIG_GuardianUi_009 | paneEvent | AlertUiEvent | PaneAttached, PaneDetached | - | always | Sự kiện pane |
| 9 | SIG_GuardianUi_010 | paneState | AlertUiState | border, banner, card, warningsOff | - | always | Trạng thái hiển thị |

# 6 Source Code Construction
## 6.1 Application Source Code Structure

```text

src/ui/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/ui/
    └── live/
        └── alert/
            ├── GuardianPresenter.kt                - unit
            ├── AlertOverlay.kt                     - Composable, chưa sinh (A-001)
            ├── AlertUiState.kt
            ├── BorderUi.kt
            ├── BannerUi.kt
            ├── BannerStyle.kt
            ├── ReminderCardUi.kt
            └── AlertUiEvent.kt
```

| **Layer** | **Package** | **Role** | **Software Unit?** |
| --- | --- | --- | --- |
| Presentation | ui/live/alert | Presenter và UiState | GuardianPresenter |
| UI | ui/live/alert | Composable pane Guardian | Non-unit |

## 6.2 Software Unit to Source Code Mapping

| Unit ID | Unit Name | Source File Path | Function / Method Name | Method ID |
| --- | --- | --- | --- | --- |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | fun state(): StateFlow<AlertUiState> | CMP_UI_UT_001_MT_001 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | fun onEvent(event: AlertUiEvent) | CMP_UI_UT_001_MT_002 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun attach() | CMP_UI_UT_001_MT_003 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun detach() | CMP_UI_UT_001_MT_004 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun onAlert(alert: GuardianAlert) | CMP_UI_UT_001_MT_005 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun showForbidden(alert: GuardianAlert) | CMP_UI_UT_001_MT_006 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun showReminder(alert: GuardianAlert) | CMP_UI_UT_001_MT_007 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun onStatus(statuses: List<MandatoryStatus>) | CMP_UI_UT_001_MT_008 |
| CMP_UI_UT_001 | GuardianPresenter | live/alert/GuardianPresenter.kt | private fun restart(previous: Job?, afterMs: Long, change: (AlertUiState) -> AlertUiState): Job? | CMP_UI_UT_001_MT_009 |
