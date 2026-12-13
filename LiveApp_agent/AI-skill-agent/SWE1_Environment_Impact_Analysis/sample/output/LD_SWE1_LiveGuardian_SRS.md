# LD
Software Requirement Specification — LiveGuardian (MẪU MINH HỌA ĐỊNH DẠNG — chỉ 2 UC; bản đầy đủ do skill `/swe1-write-srs` sinh)

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-12 | 0.1 | Bản mẫu định dạng cho agent SWE.1 | Minh họa template | Claude | - | - |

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
  - [3.2 GuardianAlert](#32-guardianalert)
    - [3.2.1 GuardianAlert – Alert on Prohibited Phrase](#321-guardianalert--alert-on-prohibited-phrase)
  - [3.3 MandatoryPhrase](#33-mandatoryphrase)
    - [3.3.1 MandatoryPhrase – Remind Missing Mandatory Phrase](#331-mandatoryphrase--remind-missing-mandatory-phrase)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Guardian Alert Latency](#411-guardian-alert-latency)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 Vibration Motor (Usage)](#511-vibration-motor-usage)
    - [5.1.2 CPU (SoC compute) (Constraint)](#512-cpu-soc-compute-constraint)
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 RAM (Usage)](#541-ram-usage)
    - [5.4.2 Room / SQLite database (Usage)](#542-room--sqlite-database-usage)
    - [5.4.3 Room / SQLite database (Constraint)](#543-room--sqlite-database-constraint)
    - [5.4.4 Internal storage (app-private files) (Usage)](#544-internal-storage-app-private-files-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveGuardian** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng Guardian (giám sát từ cấm theo thời gian thực và nhắc câu bắt buộc) dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2/SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi: FR-LIVE-005, FR-LIVE-006, FR-LIVE-007, BR-007, BR-008, NFR-PERF-001 của SRS nguồn. Thuật toán so khớp (BR-006) thuộc chức năng `TextMatcher` — chỉ tham chiếu kết quả (khớp/không khớp), không mô tả lại.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| ASR | Nhận dạng giọng nói; partial = kết quả tạm, final = chốt câu |
| Guardian | Bộ giám sát từ cấm chạy trong Live Mode |
| Severity | 1 = Lưu ý, 2 = Cảnh báo, 3 = Nghiêm trọng |
| UC / SC | Use Case / Scenario |
| T.B.D | To Be Determined |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) — nguồn của mọi Source reference |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case/Scenario theo feature (3.2 GuardianAlert, 3.3 MandatoryPhrase).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveGuardian: thực thể bên ngoài, ranh giới phần mềm, chế độ vận hành. (Dạng văn bản — không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveGuardian |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Nói vào micro; nhìn banner/viền cảnh báo; cảm nhận rung |
| EXT-MIC | Micro thiết bị | Hardware | Cung cấp âm thanh cho ASR (ASR nằm ngoài chức năng này) |
| EXT-ASR | Engine ASR (`AsrEngine`) | Internal service | Cấp partial/final text cho Guardian |
| EXT-DICT | Từ điển cục bộ (SQLite) | Data store | Cấp luật hiệu lực của phiên (BR-001) |
| EXT-HAPTIC | Bộ rung | Hardware | Rung khi cảnh báo severity 3 |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → Guardian | partial/final text + timestamp | Kết quả nhận dạng liên tục |
| IF-DICT-RULES | Dict → Guardian | danh sách luật hiệu lực | Nạp lúc bắt đầu phiên |
| IF-UI-ALERT | Guardian → UI | alert (severity, phrase, replacement) | Hiển thị banner/viền |
| IF-HAPTIC | Guardian → Rung | xung 200 ms | Cảnh báo severity 3 |

## 2.2 SW Boundary
**In Scope**
- Tra cứu từng partial/final ASR trên chỉ mục từ cấm trong bộ nhớ (FR-LIVE-005).
- Cảnh báo theo mức độ (FR-LIVE-006) và nhắc câu bắt buộc (FR-LIVE-007).

**Out of Scope**
- Thuật toán chuẩn hóa/so khớp âm tiết (BR-006) — chức năng TextMatcher.
- Nhận dạng giọng nói và quản lý micro — chức năng LiveSessionLifecycle/ASR.
- Đồng bộ từ điển (FR-DICT-001/002) — chức năng DictionarySync.
- Xử lý audio trong nền (C-3, BR-004 chỉ ràng buộc: không lưu âm thanh).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2). Guardian chỉ hoạt động ở `LIVE` và `FALLBACK`.

#### State Machine: SM_LIVEGUARDIAN_MODES — Chế độ vận hành liên quan
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Guardian nạp luật và bắt đầu nghe | |
| 2 | LIVE | ASR lỗi ≥3 lần/60 giây | — | FALLBACK | Guardian tạm dừng, hiện gợi ý | |
| 3 | FALLBACK | ASR phục hồi | — | LIVE | Guardian tiếp tục | |
| 4 | LIVE | mất micro / cuộc gọi | — | PAUSED_INTERRUPTED | Guardian tạm dừng | |
| 5 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Guardian tiếp tục | |
| 6 | LIVE | Kết thúc | — | ENDED | Guardian dừng | |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with the replacement "hỗ trợ cải thiện". |

## 3.2 GuardianAlert
Description: Giám sát từ cấm theo thời gian thực và cảnh báo người dùng theo mức độ, hoàn toàn trên thiết bị, không cần mạng.

### 3.2.1 GuardianAlert – Alert on Prohibited Phrase
ID: LD_GuardianAlert_UC_001<br>
Description: The SW shall detect a prohibited phrase in the ASR partial/final text of a LIVE session and shall alert the user according to the phrase severity.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Alert on Severity 3 Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The system receives an ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall flash the screen border red<br>The SW shall vibrate the device<br>The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | Microphone active; ASR partial text contains the phrase |
| | UI | Live Mode screen displayed |
| | Data | Matched term severity = 3; replacement = "hỗ trợ cải thiện" |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Microphone remains active |
| | UI | Red border `#DC2626` flashing for 3 seconds at no more than 3 times per second; banner shown for 5 seconds |
| | Data | One violation event recorded (term id, severity 3, elapsed time, matched text only) |
| Acceptance Criteria | | 1. The red border, vibration of 200 ms and banner shall appear within 300 ms (p95) after the partial result is received.<br>2. The banner shall remain visible for 5 seconds.<br>3. The border shall flash no more than 3 times per second.<br>4. Only the matched phrase shall be stored in the violation event; no audio and no full transcript. |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Given/When/Then rõ, AC đo được, phụ thuộc hợp lệ |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trie trong bộ nhớ<br>FR-LIVE-006: cảnh báo severity 3<br>AC-LIVE-006: ≤300 ms (p95)<br>BR-004: không lưu âm thanh |
| Interfaces | | IF-ASR-TEXT, IF-UI-ALERT, IF-HAPTIC |

##### 3.2.1.1.2 Alert on Severity 2 Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the effective rules contain the severity 2 term "tốt nhất" |
| | When | The system receives an ASR partial result containing "tốt nhất" |
| | Then | The SW shall display a yellow banner for 3 seconds<br>The SW shall not vibrate the device |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains the phrase |
| | UI | Live Mode screen displayed |
| | Data | Matched term severity = 2 |
| Output Data | State | Guardian state = Alerting (severity 2) |
| | Audio | Microphone remains active |
| | UI | Yellow banner `#FBBF24` shown for 3 seconds; no vibration |
| | Data | One violation event recorded (severity 2) |
| Acceptance Criteria | | 1. The banner shall appear within 300 ms (p95) after the partial result is received.<br>2. The banner shall disappear 3 seconds after it appears.<br>3. The device shall not vibrate. |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Given/When/Then rõ, AC đo được |
| Source reference | | FR-LIVE-006: cảnh báo severity 2 (banner vàng 3 giây, không rung)<br>FR-LIVE-005 |
| Interfaces | | IF-ASR-TEXT, IF-UI-ALERT |

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Suppress Repeated Alert Within 10 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND an alert for the same term was shown less than 10 seconds ago |
| | When | The system receives another ASR partial result containing the same term |
| | Then | The SW shall not show a new alert for that term |
| Input Data | State | Last alert time of the term < 10 seconds ago |
| | Audio | ASR partial text contains the same term |
| | UI | Live Mode screen displayed |
| | Data | Same term id |
| Output Data | State | Guardian state = Listening |
| | Audio | Microphone remains active |
| | UI | No new border, banner or vibration |
| | Data | No additional violation event for the repeated match |
| Acceptance Criteria | | 1. No alert shall be shown for the same term within 10 seconds after the previous alert.<br>2. A match of the same term 10 seconds or more after the previous alert shall raise a new alert. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Given/When/Then rõ, AC đo được |
| Source reference | | FR-LIVE-005: cùng một mục không báo lặp trong 10 giây |
| Interfaces | | IF-ASR-TEXT |

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Single-Syllable Term Matches Exactly Only

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the effective rules contain the one-syllable term "fake" |
| | When | The system receives an ASR partial result containing a one-syllable word that differs from "fake" by one character |
| | Then | The SW shall not raise an alert |
| Input Data | State | Session state = LIVE |
| | Audio | ASR partial text contains a near-miss of the one-syllable term |
| | UI | Live Mode screen displayed |
| | Data | Term length = 1 syllable; match mode = exact |
| Output Data | State | Guardian state = Listening |
| | Audio | Microphone remains active |
| | UI | No alert |
| | Data | No violation event |
| Acceptance Criteria | | 1. A one-syllable term shall match only when the syllable is identical to the term (accent-sensitive).<br>2. A near-miss of a one-syllable term shall raise no alert. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Given/When/Then rõ, AC đo được |
| Source reference | | BR-007: cụm 1 âm tiết chỉ khớp chính xác |
| Interfaces | | IF-ASR-TEXT |

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Guardian Pauses While ASR Is Unavailable

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects 3 or more ASR errors within 60 seconds |
| | Then | The SW shall pause the Guardian<br>The SW shall suggest the fallback scroll mode |
| Input Data | State | Session state = LIVE<br>ASR error count in last 60 seconds >= 3 |
| | Audio | ASR not delivering text |
| | UI | Live Mode screen displayed |
| | Data | Any |
| Output Data | State | Session state = FALLBACK<br>Guardian state = Paused |
| | Audio | Microphone state per ASR recovery policy |
| | UI | Fallback suggestion banner displayed |
| | Data | Error count recorded in technical log |
| Acceptance Criteria | | 1. The session state shall change to FALLBACK within 1 second after the third ASR error is detected within 60 seconds.<br>2. The Guardian shall raise no alert while paused. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — thời gian chuyển trạng thái 1 giây là giả định (Q1) |
| Source reference | | FR-LIVE-004: tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây<br>§5.2: LIVE → FALLBACK |
| Interfaces | | IF-ASR-TEXT |

⚠️ Not yet confirmed (Q1): Acceptance Criteria 1 — ngưỡng 1 giây là giả định của agent (ASSUMPTION A-001), SRS nguồn không nêu.

## 3.3 MandatoryPhrase
Description: Nhắc người dùng nói các câu bắt buộc theo ngành/loại phiên khi chưa được ghi nhận.

### 3.3.1 MandatoryPhrase – Remind Missing Mandatory Phrase
ID: LD_MandatoryPhrase_UC_001<br>
Description: The SW shall remind the user to say a mandatory phrase when the phrase has not been recognized in the last 15 minutes at a reminder trigger.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show Blue Reminder Card at Repeat Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session category requires the TPBVSK mandatory phrase<br>AND the phrase was not recognized in the last 15 minutes |
| | When | The repeat milestone for the mandatory phrase is reached |
| | Then | The SW shall display the blue card "Nhắc: hãy nói …" with the mandatory phrase |
| Input Data | State | Session state = LIVE; mandatory phrase status = missed in last 15 minutes |
| | Audio | No ASR text matches the phrase at 80% syllable level in the last 15 minutes |
| | UI | Live Mode screen displayed |
| | Data | Mandatory phrase: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Output Data | State | Mandatory phrase status = reminded |
| | Audio | Microphone remains active |
| | UI | Blue card `#60A5FA` shown with the phrase |
| | Data | One mandatory event recorded (phrase id, status = reminded, elapsed time) |
| Acceptance Criteria | | 1. The reminder card shall appear within 1 second after the milestone is reached.<br>2. The card shall show the full mandatory phrase.<br>3. When the user later says the phrase (match >= 80% of syllables), the card shall be marked ✓ and the status shall become said. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — thời gian hiện thẻ 1 giây là giả định (Q2) |
| Source reference | | FR-LIVE-007: nhắc câu bắt buộc<br>BR-008: câu bắt buộc TPBVSK<br>FR-TML-003: mốc lặp mỗi 15 phút |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES, IF-UI-ALERT |

⚠️ Not yet confirmed (Q2): Acceptance Criteria 1 — ngưỡng 1 giây là giả định (ASSUMPTION A-002).

#### 3.3.1.2 Alternate Scenario
None. Biến thể thành công duy nhất là người dùng tự nói câu bắt buộc trước mốc nhắc — được mô tả như điều kiện Given (câu đã được ghi nhận → không nhắc) trong SC_MAIN_001, không có hành vi UI riêng.

#### 3.3.1.3 Edge Scenario
None. Ngưỡng 80% âm tiết và chu kỳ 15 phút đã được nêu trong AC của SC_MAIN_001.

#### 3.3.1.4 Exception Scenario
None. Khi ASR lỗi, Guardian tạm dừng và không nhắc (xem LD_GuardianAlert_UC_001_SC_EXCEPTION_001).

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Guardian Alert Latency

| ID | LD_NFR_PERFORMANCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall raise a Guardian alert within 300 ms (p95) after an ASR partial result containing a prohibited phrase is received, measured on the 5 reference devices. |
| Acceptance Criteria | The time from partial-result receipt to alert display shall be 300 ms or less at the 95th percentile. |
| Verification | Test |
| Source reference | NFR-PERF-001: partial → cảnh báo ≤300 ms (p95) |
| Priority | Critical |

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified in this sample.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified in this sample (BR-004 được đảm bảo qua AC của LD_GuardianAlert_UC_001_SC_MAIN_001).

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified in this sample.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified in this sample.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified in this sample.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 Vibration Motor (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| HW Element | Vibration Motor |
| Impact Type | Usage |
| Impact Description | The SW shall use the Vibration Motor to vibrate the device with one 200 ms pulse when a severity 3 alert is raised. |
| Severity | Low |
| Risk | Mechanical noise from the vibration pulse may be picked up by the active microphone and degrade the next ASR partial results - because the vibration motor shares the device body with the built-in microphone, which stays active during the pulse. |

⚠️ Not yet confirmed (Q3): Risk giả định micro tích hợp là nguồn vào đang chọn (ASSUMPTION A-003); SRS nguồn §6 cho chọn micro ngoài, khi đó nhiễu do rung giảm.

### 5.1.2 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_MAIN_002 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to complete the prohibited-phrase lookup and alert dispatch within 300 ms (p95) after each ASR partial result is received. |
| Severity | High |
| Risk | Sustained real-time processing may raise device temperature and trigger thermal throttling that lengthens alert latency - because lookup and alert dispatch share the same SoC with continuous ASR and screen rendering for the whole LIVE session. |

⚠️ Not yet confirmed (Q4): ngân sách 300 ms (NFR-PERF-001, AC-LIVE-006) được quy cho tài nguyên CPU (ASSUMPTION A-004); Severity High vì SC_MAIN_001 có Priority = Critical.

## 5.2 Operating System Impact

No impact identified. LiveGuardian runs inside the foreground microphone service and relies on the microphone owned by LiveSessionLifecycle (see 2.2 Out of Scope); these scenarios add no operating system service, permission, audio focus or background-execution requirement of their own.

## 5.3 Communication Impact

No impact identified. LiveGuardian runs fully on the device and requires no network, because Live Mode needs no connection (SRS source section 6).

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_MAIN_002,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_001_SC_EDGE_001,<hr>LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the effective prohibited-phrase rule index, the last alert time of each term and the recognition status of each mandatory phrase for the whole LIVE session, so that every ASR partial or final result is checked without disk or network access. |
| Severity | Low |
| Risk | None identified. The requirement describes one session-scoped data set loaded at session start, not repeated allocation or growth during the session. |

⚠️ Not yet confirmed (Q5): trạng thái ghi nhận câu bắt buộc trong cửa sổ 15 phút được giả định chỉ nằm trong RAM, không lưu xuống đĩa (ASSUMPTION A-005).

### 5.4.2 Room / SQLite database (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_MAIN_002,<hr>LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Resource Type | Room / SQLite database |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room / SQLite database to record one violation event for each alert that is raised and one mandatory-phrase event for each reminder that is shown. |
| Severity | Low |
| Risk | None identified. Each scenario records a single small event row, and the 10-second suppression of the same term bounds repeated writes for that term. |

### 5.4.3 Room / SQLite database (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| Resource Type | Room / SQLite database |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Room / SQLite database to store only the matched phrase, severity, term identifier and elapsed time of a violation, and shall not store audio or the full transcript. |
| Severity | High |
| Risk | Audio or full transcript text could be persisted in local storage and breach BR-004 - because the violation record is written during LIVE while the ASR text stream contains the entire spoken sentence, not only the matched phrase. |

Note: giới hạn này nêu trực tiếp ở AC 4 và Source reference (BR-004) của SC_MAIN_001; mọi bản ghi sự kiện khác (SC_MAIN_002, MandatoryPhrase) chỉ ghi id/mức/thời gian nên không cần liệt kê lại.

### 5.4.4 Internal storage (app-private files) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 |
| Resource Type | Internal storage (app-private files) |
| Impact Type | Usage |
| Impact Description | The SW shall use the Internal storage (app-private files) to keep the technical log entry that records the number of ASR errors detected before the session state changes to FALLBACK. |
| Severity | Low |
| Risk | None identified. Each fallback transition writes a single technical log entry; the scenario describes no repeated or continuous writing. |

⚠️ Not yet confirmed (Q6): SRS nguồn §7.2 chỉ nêu "log kỹ thuật 30 ngày", không nêu nơi lưu; giả định lưu tệp riêng của app (ASSUMPTION A-006), SWE.2 có thể chuyển sang bảng Room.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-005 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_MAIN_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| FR-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_MAIN_002 |
| FR-LIVE-007 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| AC-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| BR-007 | LD_GuardianAlert_UC_001_SC_EDGE_001 |
| BR-008 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| NFR-PERF-001 | LD_NFR_PERFORMANCE_001 |
