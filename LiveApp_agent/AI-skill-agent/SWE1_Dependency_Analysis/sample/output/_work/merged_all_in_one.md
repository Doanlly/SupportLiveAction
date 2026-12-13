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
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 In-memory Term Index (Usage)](#541-in-memory-term-index-usage)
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
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory; LD_NFR_PERFORMANCE_001 (NFR-Timing) — partial result to alert display ≤ 300 ms (p95) |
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
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory; LD_NFR_PERFORMANCE_001 (NFR-Timing) — partial result to alert display ≤ 300 ms (p95) |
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
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001 (State) — an alert for the same term was shown less than 10 seconds ago; LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory |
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
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory |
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
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory |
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
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 (State) — Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory; "the session category requires the TPBVSK mandatory phrase" (Data): GAP Q-spec-01 |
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

## 3.4 LivePrecheck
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

## 3.5 LiveInterruption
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
| Impact Description | The SW shall vibrate the device for 200 ms when a severity 3 alert is raised. |
| Severity | Low |
| Risk | None identified. Alerts are suppressed for the same term within 10 seconds, so vibration frequency is bounded. |

## 5.2 Operating System Impact
No impact identified in this sample beyond the foreground microphone service owned by LiveSessionLifecycle.

## 5.3 Communication Impact
No impact identified. Guardian runs fully on the device and requires no network.

## 5.4 Memory / Storage Impact

### 5.4.1 In-memory Term Index (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_MAIN_002 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall hold the effective rule index in memory for the whole LIVE session so that lookups need no disk or network access. |
| Severity | Low |
| Risk | None identified for the MVP seed size (≥300 terms). |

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
