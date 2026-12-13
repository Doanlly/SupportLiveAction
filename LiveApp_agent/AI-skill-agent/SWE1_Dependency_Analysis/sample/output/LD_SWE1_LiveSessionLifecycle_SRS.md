# LD
Software Requirement Specification — LiveSessionLifecycle (FIXTURE MINH HỌA DEPENDENCY CHÉO FILE — chỉ 2 UC; không phải SRS thật, xem ASSUMPTION A-003)

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Fixture tối thiểu cho skill SWE1_Dependency_Analysis | Minh họa phụ thuộc chéo file (Guardian cần LIVE do vòng đời phiên tạo ra) | Claude | - | - |

# Table of Contents

<!-- TOC:BEGIN -->
- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms, and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Overview](#15-overview)
- [2 System Context](#2-system-context)
  - [2.1 SW Context Diagram](#21-sw-context-diagram)
  - [2.2 SW Boundary](#22-sw-boundary)
  - [2.3 Operating Modes](#23-operating-modes)
- [3 Functional Requirements](#3-functional-requirements)
  - [3.1 Condition definition](#31-condition-definition)
  - [3.2 LivePrecheck](#32-liveprecheck)
    - [3.2.1 LivePrecheck – Start Live After Checklist](#321-liveprecheck--start-live-after-checklist)
  - [3.3 LiveInterruption](#33-liveinterruption)
    - [3.3.1 LiveInterruption – Resume Live After ASR Recovery](#331-liveinterruption--resume-live-after-asr-recovery)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Cold Start Time](#411-cold-start-time)
    - [4.1.2 ASR Model Load Time](#412-asr-model-load-time)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
    - [4.2.1 ASR Self-Recovery](#421-asr-self-recovery)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Foreground Service microphone (Usage)](#521-foreground-service-microphone-usage)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu fixture mô tả phần tối thiểu của chức năng **LiveSessionLifecycle** (bắt đầu Live sau tiền kiểm, tiếp tục Live sau khi ASR phục hồi) của ứng dụng Trợ lý Đạo diễn Livestream (LD), chỉ để có một file SRS thứ hai cho phân tích dependency chéo file.

## 1.1 Purpose
Cung cấp scenario "tạo ra" các trạng thái mà chức năng LiveGuardian cần (Session state = LIVE, ASR đang chạy, luật hiệu lực đã nạp) và scenario "dùng" trạng thái FALLBACK do LiveGuardian tạo ra.

## 1.2 Scope
Phạm vi: FR-LIVE-001, FR-LIVE-004, FR-LIVE-016, FR-PRE-004, C-3, NFR-PERF-003, NFR-REL-002 của SRS nguồn. Tiền kiểm (FR-PRE-*) và thiết lập phiên (FR-SES-*) thuộc chức năng khác (chưa có file).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| FGS | Foreground Service loại microphone |
| PRECHECK / LIVE / FALLBACK | Trạng thái phiên (SRS nguồn §5.2) |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) |

## 1.5 Overview
- Section 2 ngữ cảnh; Section 3 hai Use Case; Section 4 hai NFR hiệu năng và một NFR độ tin cậy; Section 5 một khối tác động; Section 6 truy vết.

# 2 System Context
Dạng văn bản, không sơ đồ.

## 2.1 SW Context Diagram

| Entity ID | Entity | Type | Interaction with LiveSessionLifecycle |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC | Actor | Bấm bắt đầu Live, xác nhận override |
| EXT-MIC | Micro thiết bị | Hardware | Nguồn âm thanh cho ASR |
| EXT-ASR | Engine ASR (`AsrEngine`) | Internal service | Được khởi động/khởi động lại bởi vòng đời phiên |
| EXT-DICT | Từ điển cục bộ (SQLite) | Data store | Cấp luật hiệu lực nạp vào bộ nhớ lúc bắt đầu Live |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → Guardian | partial/final text + timestamp | Kết quả nhận dạng liên tục |
| IF-DICT-RULES | Dict → Guardian | danh sách luật hiệu lực | Nạp lúc bắt đầu phiên |

## 2.2 SW Boundary
**In Scope**
- Bắt đầu phiên Live từ PRECHECK (FR-LIVE-001, FR-LIVE-016, C-3, FR-PRE-004).
- Quay lại LIVE khi ASR phục hồi (FR-LIVE-004, NFR-REL-002).

**Out of Scope**
- Nội dung checklist và tiền kiểm kịch bản (FR-PRE-001..003) — chức năng PreCheck.
- Tạo phiên/chọn loại phiên (FR-SES-*) — chức năng SessionSetup.

## 2.3 Operating Modes

#### State Machine: SM_LIVESESSION_MODES — Chế độ vận hành liên quan
Initial: PRECHECK · Final: LIVE
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Khởi động FGS micro, ASR, nạp luật | |
| 2 | LIVE | ASR lỗi ≥3 lần/60 giây | — | FALLBACK | Guardian tạm dừng | do LiveGuardian mô tả |
| 3 | FALLBACK | ASR phục hồi | — | LIVE | Khởi động lại ASR, Guardian tiếp tục | |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa điều kiện nguyên tử dùng trong mệnh đề **Given**.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in PRECHECK state | 1. Session state = PRECHECK. |
| 2 | The session is in FALLBACK state | 1. Session state = FALLBACK. 2. Guardian state = Paused. |

## 3.2 LivePrecheck
Description: Bắt đầu phiên Live sau khi qua màn hình tiền kiểm (checklist).

### 3.2.1 LivePrecheck – Start Live After Checklist
ID: LD_LivePrecheck_UC_001<br>
Description: The SW shall start a LIVE session from the PRECHECK state when the checklist allows it or the user overrides the remaining severity 3 findings.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Start Live When Checklist Has No Blocking Item

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the microphone permission is granted <br>AND the pre-check checklist has no blocking item |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall start the microphone foreground service<br>The SW shall start the ASR engine<br>The SW shall load the effective dictionary rules into memory<br>The SW shall display the Live Mode screen |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission granted; microphone idle |
| | UI | Pre-live checklist screen displayed |
| | Data | Checklist blocking items = 0 |
| Output Data | State | Session state = LIVE<br>ASR state = Running<br>Guardian state = Listening |
| | Audio | Microphone active; ASR delivering partial/final text |
| | UI | Live Mode screen displayed; screen kept on |
| | Data | Effective dictionary rules loaded in memory |
| Acceptance Criteria | | 1. The ASR engine shall be running within 5 seconds after the user taps the button.<br>2. The microphone foreground service shall be started only while the app is in the foreground. |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_003 (NFR-Timing) — ASR running ≤ 5 s after the user taps the start button |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — nút Bắt đầu nằm ở tiền cảnh nên FGS microphone hợp lệ (C-3) |
| Source reference | | FR-LIVE-001: checklist trước khi lên sóng<br>FR-LIVE-016: FGS microphone khởi chạy lúc bấm Bắt đầu<br>C-3: chỉ start khi app ở tiền cảnh<br>NFR-PERF-003: tải model ASR ≤5 giây |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES |

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Show Override Dialog When A Severity 3 Finding Remains

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the pre-check checklist has a severity 3 finding |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall display the override confirmation dialog<br>The SW shall keep the session in PRECHECK state |
| Input Data | State | Session state = PRECHECK |
| | Audio | Any |
| | UI | Pre-live checklist screen displayed |
| | Data | Severity 3 findings remaining >= 1 |
| Output Data | State | Session state = PRECHECK<br>Override dialog = Displayed |
| | Audio | Microphone remains idle |
| | UI | Override confirmation dialog displayed |
| | Data | No override recorded yet |
| Acceptance Criteria | | 1. The dialog shall list the 1 or more severity 3 findings that remain.<br>2. The session shall remain in PRECHECK state until the user confirms. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hộp thoại xác nhận chuẩn |
| Source reference | | FR-PRE-004: bấm Bắt đầu Live khi còn severity 3 thì hiện hộp xác nhận |
| Interfaces | | T.B.D |

##### 3.2.1.2.2 Start Live After The User Confirms The Override

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the microphone permission is granted <br>AND the override confirmation dialog is displayed |
| | When | The user confirms the override in the dialog |
| | Then | The SW shall record the override in the log<br>The SW shall start the microphone foreground service<br>The SW shall start the ASR engine<br>The SW shall load the effective dictionary rules into memory<br>The SW shall display the Live Mode screen |
| Input Data | State | Session state = PRECHECK<br>Override dialog = Displayed |
| | Audio | Microphone permission granted; microphone idle |
| | UI | Override confirmation dialog displayed |
| | Data | Severity 3 findings remaining >= 1 |
| Output Data | State | Session state = LIVE<br>ASR state = Running<br>Guardian state = Listening |
| | Audio | Microphone active; ASR delivering partial/final text |
| | UI | Live Mode screen displayed; screen kept on |
| | Data | One override event recorded; effective dictionary rules loaded in memory |
| Acceptance Criteria | | 1. The ASR engine shall be running within 5 seconds after the user confirms.<br>2. Exactly 1 override event shall be recorded per confirmation. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 (State) — the override confirmation dialog is displayed; LD_NFR_PERFORMANCE_003 (NFR-Timing) — ASR running ≤ 5 s after the user confirms the override |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường khởi động với MAIN_001 |
| Source reference | | FR-PRE-004: cho phép override và ghi log<br>FR-LIVE-016: FGS microphone khởi chạy lúc bấm Bắt đầu |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES |

#### 3.2.1.3 Edge Scenario
None. Không có ngưỡng biên riêng: các ngưỡng thời gian đã nêu trong AC của SC_MAIN_001.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Block Start When The Microphone Permission Is Missing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the microphone permission is not granted |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall not start the microphone foreground service<br>The SW shall show the microphone permission request |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission not granted |
| | UI | Pre-live checklist screen displayed |
| | Data | Any |
| Output Data | State | Session state = PRECHECK |
| | Audio | Microphone remains idle |
| | UI | Microphone permission request displayed |
| | Data | No ASR engine started |
| Acceptance Criteria | | 1. The microphone foreground service shall not be started while the permission is not granted (0 starts). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — kiểm tra quyền RECORD_AUDIO trước khi start FGS |
| Source reference | | FR-LIVE-001: quyền micro là mục đầu của checklist<br>C-3 |
| Interfaces | | T.B.D |

## 3.3 LiveInterruption
Description: Quay lại Live sau khi ASR phục hồi từ chế độ dự phòng.

### 3.3.1 LiveInterruption – Resume Live After ASR Recovery
ID: LD_LiveInterruption_UC_001<br>
Description: The SW shall resume the LIVE session from the FALLBACK state when the cause of the ASR errors has ended.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Resume Live When ASR Recovers

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state |
| | When | The system detects that the cause of the ASR errors has ended |
| | Then | The SW shall restart the ASR engine<br>The SW shall resume the Guardian<br>The SW shall hide the fallback suggestion banner |
| Input Data | State | Session state = FALLBACK<br>Guardian state = Paused |
| | Audio | ASR not delivering text |
| | UI | Fallback suggestion banner displayed |
| | Data | Any |
| Output Data | State | Session state = LIVE<br>ASR state = Running<br>Guardian state = Listening |
| | Audio | Microphone active; ASR delivering partial/final text |
| | UI | Fallback suggestion banner hidden |
| | Data | Recovery recorded in technical log |
| Acceptance Criteria | | 1. The ASR engine shall restart within 2 seconds after the cause ends.<br>2. The Guardian shall raise alerts again once the session state is LIVE. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 (State) — Session state = FALLBACK AND Guardian state = Paused; LD_NFR_RELIABILITY_001 (NFR-Reliability) — ASR restarts ≤ 2 s after the error or interruption ends |
| Priority | | High |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — khởi động lại AsrEngine sau khi nguồn lỗi hết |
| Source reference | | FR-LIVE-004: fallback khi ASR lỗi<br>§5.2: FALLBACK → LIVE<br>NFR-REL-002: ASR tự phục hồi ≤2 giây |
| Interfaces | | IF-ASR-TEXT |

#### 3.3.1.2 Alternate Scenario
None. Biến thể hợp lệ khác (PAUSED_INTERRUPTED → LIVE) thuộc UC tiếp theo của chức năng đầy đủ.

#### 3.3.1.3 Edge Scenario
None. Ngưỡng 2 giây đã nằm trong AC của SC_MAIN_001.

#### 3.3.1.4 Exception Scenario
None. Trường hợp ASR vẫn lỗi sau khi khởi động lại được mô tả trong chức năng đầy đủ (ngoài fixture).

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Cold Start Time

| ID | LD_NFR_PERFORMANCE_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall start the application cold within 3 seconds after the user launches it from a terminated process. |
| Acceptance Criteria | The time from launch to the first interactive frame shall be 3 seconds or less. |
| Verification | Test |
| Source reference | NFR-PERF-003: khởi động nguội ≤3 giây |
| Priority | Medium |

### 4.1.2 ASR Model Load Time

| ID | LD_NFR_PERFORMANCE_003 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall load the ASR model within 5 seconds after the ASR engine is started for a LIVE session. |
| Acceptance Criteria | The time from ASR engine start to the model being ready shall be 5 seconds or less. |
| Verification | Test |
| Source reference | NFR-PERF-003: tải model ASR ≤5 giây |
| Priority | High |

## 4.2 Reliability & Availability Requirements

### 4.2.1 ASR Self-Recovery

| ID | LD_NFR_RELIABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall restart the ASR engine within 2 seconds after the error or interruption that stopped it has ended, measured by fault injection on the 5 reference devices. |
| Acceptance Criteria | The time from the end of the error or interruption to the ASR engine running again shall be 2 seconds or less. |
| Verification | Test |
| Source reference | NFR-REL-002: ASR tự phục hồi ≤2 giây sau lỗi/ngắt |
| Priority | High |

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified in this fixture.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified in this fixture.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified in this fixture.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified in this fixture.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified in this fixture.

## 5.2 Operating System Impact

### 5.2.1 Foreground Service microphone (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_MAIN_001,<br>LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| OS Element | Foreground Service (microphone) |
| Impact Type | Constraint |
| Impact Description | The SW shall start the microphone foreground service only while the app is in the foreground. |
| Severity | High |
| Risk | Starting from the background is rejected by Android 14+; the button is only reachable in the foreground. |

## 5.3 Communication Impact
No impact identified. Start Live runs fully on the device.

## 5.4 Memory / Storage Impact
No impact identified in this fixture.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-001 | LD_LivePrecheck_UC_001_SC_MAIN_001, LD_LivePrecheck_UC_001_SC_EXCEPTION_001 |
| FR-LIVE-004 | LD_LiveInterruption_UC_001_SC_MAIN_001 |
| FR-LIVE-016 | LD_LivePrecheck_UC_001_SC_MAIN_001, LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| FR-PRE-004 | LD_LivePrecheck_UC_001_SC_ALTERNATE_001, LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| C-3 | LD_LivePrecheck_UC_001_SC_MAIN_001, LD_LivePrecheck_UC_001_SC_EXCEPTION_001 |
| NFR-PERF-003 | LD_NFR_PERFORMANCE_002, LD_NFR_PERFORMANCE_003 |
| NFR-REL-002 | LD_NFR_RELIABILITY_001 |
