# LD
Software Requirement Specification — LiveGuardian (MẪU MINH HỌA của skill SWE1_Functional_Analysis — 2 Feature, 2 UC; mục 4/5 chờ skill anh em)

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial draft of Sections 1-3 (GuardianAlert, MandatoryPhrase) from the source spec v1.0 | Worked example of the SWE.1 Functional Analysis skill | Claude | - | - |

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
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveGuardian** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0. Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng Guardian (giám sát từ cấm theo thời gian thực và nhắc câu bắt buộc) dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2/SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Trong phạm vi: FR-LIVE-005, FR-LIVE-006, FR-LIVE-007, AC-LIVE-006, BR-007, BR-008, NFR-PERF-001 của SRS nguồn. Tham chiếu hỗ trợ (thuộc Function khác, chỉ trích dẫn): FR-LIVE-004 (fallback ASR), FR-TML-003 (mốc lặp), BR-004 (không lưu âm thanh), BR-001 (luật hiệu lực). Thuật toán chuẩn hóa/so khớp âm tiết (BR-006) thuộc chức năng TextMatcher — chỉ dùng kết quả khớp/không khớp. Hai Feature: GuardianAlert (3.2) và MandatoryPhrase (3.3).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| ASR | Nhận dạng giọng nói; partial = kết quả tạm, final = kết quả chốt câu |
| Guardian | Bộ giám sát từ cấm chạy trong Live Mode (S10) |
| Severity | Mức độ vi phạm: 1 = chỉ ghi báo cáo, 2 = cảnh báo vàng, 3 = nghiêm trọng |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| UC / SC | Use Case / Scenario |
| A-nnn | ASSUMPTION do agent tự quyết, ghi trong QA Log |
| T.B.D | To Be Determined — chỉ dành cho quyết định sản phẩm (Q-prod) và field Dependency |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) — nguồn của mọi Source reference |
| 2 | LD_SWE1_QA_Log.md | 2026-12-13 | Nhật ký giả định A-nnn và câu hỏi Q-spec / Q-beh / Q-prod |

## 1.5 Overview
- Section 2: ngữ cảnh hệ thống (thực thể ngoài, giao diện, phạm vi, chế độ vận hành).
- Section 3: Use Case/Scenario theo Feature (3.2 GuardianAlert, 3.3 MandatoryPhrase) và Condition definition (3.1).
- Section 4: yêu cầu phi chức năng; Section 5: tác động môi trường vận hành; Section 6: truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveGuardian: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản — không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveGuardian |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Nói vào micro; nhìn banner, viền và thẻ nhắc; cảm nhận rung |
| EXT-ASR | Engine ASR trên thiết bị | Internal service | Cấp partial/final text liên tục cho Guardian |
| EXT-DICT | Từ điển cục bộ (SQLite) | Data store | Cấp luật hiệu lực của phiên (BR-001) |
| EXT-HAPTIC | Bộ rung của thiết bị | Hardware | Rung khi cảnh báo severity 3 |
| EXT-VIOLOG | Nhật ký vi phạm của phiên (SQLite) | Data store | Nhận bản ghi vi phạm và sự kiện câu bắt buộc |
| EXT-TIMELINE | Timeline của phiên | Internal service | Phát mốc lặp 15 phút và mốc đổi sản phẩm (FR-TML-003) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → Guardian | partial/final text + timestamp | Kết quả nhận dạng liên tục |
| IF-DICT-RULES | Dict → Guardian | danh sách luật hiệu lực | Nạp lúc bắt đầu phiên |
| IF-UI-ALERT | Guardian → UI | alert (severity, cụm, thay thế) hoặc thẻ nhắc | Hiển thị banner, viền, thẻ nhắc |
| IF-HAPTIC | Guardian → Rung | xung 200 ms | Cảnh báo severity 3 |
| IF-VIOLATION-LOG | Guardian → Log | term id, severity, thời điểm, cụm khớp | Ghi vi phạm và sự kiện câu bắt buộc, không lưu âm thanh (BR-004) |
| IF-TIMELINE-EVENT | Timeline → Guardian | mốc lặp / mốc đổi sản phẩm | Kích hoạt nhắc câu bắt buộc |

## 2.2 SW Boundary
**In Scope**
- Tra cứu từng partial/final ASR trên chỉ mục từ cấm trong bộ nhớ, không lặp trong 10 giây (FR-LIVE-005).
- Cảnh báo theo 3 mức độ (FR-LIVE-006) và độ trễ ≤300 ms (AC-LIVE-006, NFR-PERF-001).
- Kiểm soát báo động giả theo độ dài cụm (BR-007).
- Nhắc câu bắt buộc bằng thẻ xanh dương và đánh dấu khi đã nói (FR-LIVE-007, BR-008).

**Out of Scope**
- Thuật toán chuẩn hóa và so khớp âm tiết — chức năng TextMatcher (BR-006).
- Nhận dạng giọng nói, quản lý micro, dịch vụ nền — chức năng LiveSessionLifecycle (FR-LIVE-004, FR-LIVE-014, C-3).
- Đồng bộ và biên tập từ điển — chức năng DictionarySync (FR-DICT-001, FR-DICT-002).
- Mốc timeline và việc người dùng đổi sản phẩm — chức năng Timeline (FR-TML-003).

## 2.3 Operating Modes
Guardian chỉ hoạt động ở `LIVE`; ở `FALLBACK` và `PAUSED_INTERRUPTED` Guardian tạm dừng (trích từ vòng đời phiên §5.2 của SRS nguồn).

#### State Machine: SM_LIVEGUARDIAN_MODES — Chế độ vận hành liên quan
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Guardian nạp luật hiệu lực và bắt đầu nghe | §5.2 |
| 2 | LIVE | ASR lỗi ≥3 lần trong 60 giây | — | FALLBACK | Guardian tạm dừng, gợi ý fallback | FR-LIVE-004 |
| 3 | FALLBACK | ASR phục hồi | — | LIVE | Guardian tiếp tục | §5.2 |
| 4 | LIVE | cuộc gọi đến hoặc mất micro | — | PAUSED_INTERRUPTED | Guardian tạm dừng | FR-LIVE-014 |
| 5 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Guardian tiếp tục | §5.2 |
| 6 | LIVE | Kết thúc phiên | — | ENDED | Guardian dừng | §5.2 |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with the replacement "hỗ trợ cải thiện". |
| 3 | the dictionary contains the severity 2 term "tốt nhất" | The term exists in the effective rules of the session. |
| 4 | the dictionary contains a severity 1 term | At least one term with severity 1 exists in the effective rules of the session. |
| 5 | the TPBVSK mandatory phrase was not recognized in the last 15 minutes | The session category requires the TPBVSK mandatory phrase (BR-008) AND no ASR text matched at least 80% of its syllables in the last 15 minutes. |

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
| | Audio | ASR partial text contains the phrase |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3<br>Replacement phrase = "hỗ trợ cải thiện" |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner = "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện", shown for 5 seconds |
| | Data | One violation event recorded (term id, severity 3, elapsed time, matched text only) |
| Acceptance Criteria | | 1. The Guardian state shall become Alerting (severity 3) within 300 ms (p95) after the partial result is received.<br>2. The red border shall appear within 300 ms (p95) after the partial result is received and shall flash for 3 seconds at no more than 3 times per second.<br>3. The device shall vibrate for 200 ms within 300 ms (p95) after the partial result is received.<br>4. The banner shall appear within 300 ms (p95) after the partial result is received and shall remain visible for 5 seconds.<br>5. The violation event shall contain only the term id, severity 3, the elapsed time and the matched text; no audio and no full transcript shall be stored. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tra cứu trên chỉ mục trong bộ nhớ, AC đo được trên 5 thiết bị tham chiếu |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trie trong bộ nhớ<br>FR-LIVE-006: cảnh báo severity 3 (viền đỏ, rung 200 ms, banner 5 giây)<br>AC-LIVE-006: ≤300 ms (p95)<br>NFR-PERF-001: partial → cảnh báo ≤300 ms (p95)<br>BR-004: không lưu âm thanh |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES, IF-UI-ALERT, IF-HAPTIC, IF-VIOLATION-LOG |

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Alert on Severity 2 Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 2 term "tốt nhất" |
| | When | The system receives an ASR partial result containing "tốt nhất" |
| | Then | The SW shall display a yellow banner<br>The SW shall not vibrate the device |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains the phrase |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 2 |
| Output Data | State | Guardian state = Alerting (severity 2) |
| | Audio | Unchanged |
| | UI | Alert banner = Yellow `#FBBF24`, shown for 3 seconds<br>Vibration = None |
| | Data | One violation event recorded (term id, severity 2, elapsed time, matched text only) |
| Acceptance Criteria | | 1. The Guardian state shall become Alerting (severity 2) within 300 ms (p95) after the partial result is received.<br>2. The yellow banner shall appear within 300 ms (p95) after the partial result is received and shall remain visible for 3 seconds.<br>3. The device shall not vibrate: 0 vibration pulses shall be produced for the match.<br>4. One violation event shall be recorded with severity 2. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cơ chế tra cứu và hiển thị của MAIN_001 |
| Source reference | | FR-LIVE-006: severity 2 = banner vàng 3 giây, không rung<br>FR-LIVE-005: tra từng partial/final<br>NFR-PERF-001: ≤300 ms (p95) |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES, IF-UI-ALERT, IF-VIOLATION-LOG |

⚠️ Not yet confirmed (Q1): Mức severity 2 của cụm "tốt nhất" là đề xuất của đội ngũ (SRS nguồn Phụ lục A: "mức độ do đội ngũ đề xuất"); ai biên tập từ điển đã được chốt là AI (Q-prod-01 ✅ Answered, PD-04); bước "reviewed" do checklist DICTIONARY_RULES thực hiện.

##### 3.2.1.2.2 Record Severity 1 Phrase Without Live Alert

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains a severity 1 term |
| | When | The system receives an ASR partial result containing the severity 1 term |
| | Then | The SW shall record the match in the session report<br>The SW shall not display a live alert |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains the severity 1 term |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 1 |
| Output Data | State | Unchanged |
| | Audio | Unchanged |
| | UI | Unchanged |
| | Data | One violation event recorded (term id, severity 1, elapsed time, matched text only) |
| Acceptance Criteria | | 1. The Guardian state shall remain Listening after the match.<br>2. No banner, no border flash and no vibration shall be produced: 0 alert components shall be shown for the match.<br>3. One violation event shall be recorded with severity 1. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ ghi bản ghi, không có hiển thị |
| Source reference | | FR-LIVE-006: severity 1 chỉ ghi vào báo cáo |
| Interfaces | | IF-ASR-TEXT, IF-DICT-RULES, IF-VIOLATION-LOG |

##### 3.2.1.2.3 Suppress Repeated Alert Within 10 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" <br>AND an alert for the same term was shown less than 10 seconds ago |
| | When | The system receives another ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall not show a new alert for that term |
| Input Data | State | Session state = LIVE<br>Time since the last alert of the term = less than 10 seconds |
| | Audio | ASR partial text contains the same term |
| | UI | Screen = S10 (Live Mode) |
| | Data | Same term id |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged |
| | UI | Unchanged |
| | Data | Unchanged |
| Acceptance Criteria | | 1. The Guardian state shall remain Listening after the repeated match.<br>2. No new border, banner or vibration shall be produced for the same term within 10 seconds after the previous alert.<br>3. No additional violation event shall be recorded for the repeated match; the count of violation events for the term shall remain 1. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh mốc thời gian của lần báo gần nhất |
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
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the one-syllable term "fake" |
| | When | The system receives an ASR partial result containing a one-syllable word that differs from "fake" by one character |
| | Then | The SW shall not raise an alert |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains a near-miss of the one-syllable term |
| | UI | Screen = S10 (Live Mode) |
| | Data | Term length = 1 syllable<br>Match mode = Exact |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged |
| | UI | Unchanged |
| | Data | Unchanged |
| Acceptance Criteria | | 1. The Guardian state shall remain Listening after the near-miss.<br>2. A one-syllable term shall match only when the spoken syllable is identical to the term; a near-miss shall produce 0 alerts.<br>3. No violation event shall be recorded for the near-miss. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so khớp chính xác theo độ dài cụm |
| Source reference | | BR-007: cụm 1 âm tiết chỉ khớp chính xác (kiểm soát báo động giả) |
| Interfaces | | IF-ASR-TEXT |

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Pause Guardian When ASR Is Unavailable

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects 3 or more ASR errors within 60 seconds |
| | Then | The SW shall pause the Guardian<br>The SW shall suggest the fallback scroll mode |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR not delivering text |
| | UI | Screen = S10 (Live Mode) |
| | Data | ASR error count in the last 60 seconds = 3 or more |
| Output Data | State | Session state = FALLBACK<br>Guardian state = Paused |
| | Audio | Unchanged |
| | UI | Fallback suggestion banner = Displayed |
| | Data | ASR error count recorded in the technical log |
| Acceptance Criteria | | 1. The session state shall change to FALLBACK within 1 second after the third ASR error is detected within 60 seconds.<br>2. The Guardian state shall be Paused and the Guardian shall raise 0 alerts while paused.<br>3. The fallback suggestion banner shall be displayed within 1 second after the state change.<br>4. The ASR error count shall be recorded in the technical log. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — thời gian chuyển trạng thái 1 giây là giả định A-001 (Q-beh-01) |
| Source reference | | FR-LIVE-004: tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây<br>§5.2: LIVE → FALLBACK (ASR lỗi ≥3/60s hoặc người dùng chọn) |
| Interfaces | | IF-ASR-TEXT, IF-UI-ALERT |

⚠️ Not yet confirmed (Q2): Acceptance Criteria 1 và 3 — ngưỡng 1 giây là giả định của agent (ASSUMPTION A-001 (Q-beh-01)); SRS nguồn không nêu thời gian.
⚠️ Not yet confirmed (Q3): FR-LIVE-004 chỉ nói "tự đề xuất fallback"; agent hiểu là chuyển sang FALLBACK tự động kèm banner gợi ý theo nhãn chuyển trạng thái §5.2 (ASSUMPTION A-005 (Q-spec-02)).

## 3.3 MandatoryPhrase
Description: Nhắc người dùng nói các câu bắt buộc theo ngành/loại phiên khi chưa được ghi nhận, và đánh dấu khi đã nói.

### 3.3.1 MandatoryPhrase – Remind Missing Mandatory Phrase
ID: LD_MandatoryPhrase_UC_001<br>
Description: The SW shall remind the user to say the mandatory phrase when the phrase was not recognized in the last 15 minutes at a reminder trigger, and shall mark the phrase as said when the user says it.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show Blue Reminder Card at Repeat Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the TPBVSK mandatory phrase was not recognized in the last 15 minutes |
| | When | The system reaches the repeat milestone of the mandatory phrase |
| | Then | The SW shall display the blue reminder card "Nhắc: hãy nói …" with the mandatory phrase |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = Not recognized in the last 15 minutes |
| | Audio | No ASR text matched at least 80% of the phrase syllables in the last 15 minutes |
| | UI | Screen = S10 (Live Mode) |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>Repeat interval = 15 minutes |
| Output Data | State | Mandatory phrase status = Reminded |
| | Audio | Unchanged |
| | UI | Reminder card = Blue `#60A5FA`, showing "Nhắc: hãy nói …" and the mandatory phrase |
| | Data | One mandatory-phrase event recorded (phrase id, status Reminded, elapsed time) |
| Acceptance Criteria | | 1. The mandatory phrase status shall become Reminded within 1 second after the repeat milestone is reached.<br>2. The blue reminder card shall appear within 1 second after the repeat milestone is reached and shall show the full mandatory phrase.<br>3. One mandatory-phrase event shall be recorded with the phrase id, status Reminded and the elapsed time. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thẻ hiển thị cục bộ; ngưỡng 1 giây là giả định A-002 (Q-beh-02) |
| Source reference | | FR-LIVE-007: nhắc câu bắt buộc bằng thẻ xanh dương khi chưa ghi nhận trong 15 phút<br>BR-008: câu bắt buộc TPBVSK<br>FR-TML-003: mốc lặp mỗi 15 phút |
| Interfaces | | IF-TIMELINE-EVENT, IF-UI-ALERT, IF-VIOLATION-LOG |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 1 và 2 — ngưỡng 1 giây là giả định của agent (ASSUMPTION A-002 (Q-beh-02)); SRS nguồn không nêu thời gian hiện thẻ.
⚠️ Not yet confirmed (Q5): Việc câu của ngành khác (vd mỹ phẩm) có được nhắc như câu bắt buộc hay chỉ là khuyến nghị (SRS nguồn Phụ lục B ghi mỹ phẩm là "khuyến nghị") là quyết định sản phẩm Q-prod-02 (T.B.D, không chặn); scenario này chỉ dùng câu TPBVSK của BR-008.

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Show Reminder Card When Switching to a TPBVSK Product

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the TPBVSK mandatory phrase was not recognized in the last 15 minutes |
| | When | The system reaches the timeline point where the active product changes to a TPBVSK product |
| | Then | The SW shall display the blue reminder card "Nhắc: hãy nói …" with the mandatory phrase |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = Not recognized in the last 15 minutes |
| | Audio | No ASR text matched at least 80% of the phrase syllables in the last 15 minutes |
| | UI | Screen = S10 (Live Mode) |
| | Data | Active product category = TPBVSK<br>Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Output Data | State | Mandatory phrase status = Reminded |
| | Audio | Unchanged |
| | UI | Reminder card = Blue `#60A5FA`, showing "Nhắc: hãy nói …" and the mandatory phrase |
| | Data | One mandatory-phrase event recorded (phrase id, status Reminded, elapsed time) |
| Acceptance Criteria | | 1. The mandatory phrase status shall become Reminded within 1 second after the product change point is reached.<br>2. The blue reminder card shall appear within 1 second after the product change point is reached and shall show the full mandatory phrase.<br>3. One mandatory-phrase event shall be recorded with the phrase id, status Reminded and the elapsed time. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dùng cùng thẻ nhắc của MAIN_001; nguồn của mốc đổi sản phẩm là giả định A-003 (Q-spec-01) |
| Source reference | | FR-LIVE-007: nhắc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc mà chưa ghi nhận<br>FR-TML-003: nhắc mỗi lần đổi sản phẩm TPBVSK<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-TIMELINE-EVENT, IF-UI-ALERT, IF-VIOLATION-LOG |

⚠️ Not yet confirmed (Q6): SRS nguồn không nói việc "đổi sản phẩm" trong Live Mode do ai/bước nào thực hiện; agent giả định đó là mốc của timeline phát sự kiện cho Guardian (ASSUMPTION A-003 (Q-spec-01)). Dùng thời hạn 1 giây giống MAIN_001 (A-002).

##### 3.3.1.2.2 Mark Mandatory Phrase as Said

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the reminder card of the mandatory phrase is displayed |
| | When | The system receives an ASR result matching at least 80% of the syllables of the mandatory phrase |
| | Then | The SW shall mark the reminder card with ✓ |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = Reminded |
| | Audio | ASR result matches 14 of the 17 phrase syllables (82%) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>Match ratio = 82% |
| Output Data | State | Mandatory phrase status = Said |
| | Audio | Unchanged |
| | UI | Reminder card = Marked with ✓ |
| | Data | The mandatory-phrase event updated (status Said, elapsed time) |
| Acceptance Criteria | | 1. The mandatory phrase status shall become Said within 1 second after the matching ASR result is received.<br>2. The reminder card shall show the ✓ mark within 1 second after the matching ASR result is received.<br>3. The mandatory-phrase event shall be updated to status Said; no additional event shall be created. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khớp theo tỉ lệ âm tiết do TextMatcher cung cấp; ngưỡng 1 giây là giả định A-004 (Q-beh-02) |
| Source reference | | FR-LIVE-007: nói đủ (khớp ≥80% âm tiết) thì đánh dấu ✓<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-ASR-TEXT, IF-UI-ALERT, IF-VIOLATION-LOG |

⚠️ Not yet confirmed (Q7): Acceptance Criteria 1 và 2 — ngưỡng 1 giây là giả định của agent (ASSUMPTION A-004 (Q-beh-02)).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Do Not Mark Phrase as Said Below 80% Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the reminder card of the mandatory phrase is displayed |
| | When | The system receives an ASR result matching 13 of the 17 syllables of the mandatory phrase |
| | Then | The SW shall keep the reminder card without the ✓ mark |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = Reminded |
| | Audio | ASR result matches 13 of the 17 phrase syllables (76%) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Match ratio = 76% |
| Output Data | State | Unchanged |
| | Audio | Unchanged |
| | UI | Unchanged |
| | Data | Unchanged |
| Acceptance Criteria | | 1. The mandatory phrase status shall remain Reminded after a match ratio of 76%, which is below the 80% threshold.<br>2. The reminder card shall remain displayed without the ✓ mark.<br>3. No additional mandatory-phrase event shall be recorded: the event count shall remain 1. |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh tỉ lệ khớp với ngưỡng 80% |
| Source reference | | FR-LIVE-007: ghi nhận khi khớp ≥80% âm tiết<br>BR-008: câu bắt buộc TPBVSK (17 âm tiết) |
| Interfaces | | IF-ASR-TEXT, IF-UI-ALERT |

#### 3.3.1.4 Exception Scenario
None. Đã rà SW → State → External → HW: (1) SW — việc hiện thẻ và ghi sự kiện chạy cục bộ, nguồn không nêu lỗi riêng; (2) State — khi ASR lỗi phiên chuyển FALLBACK và Guardian tạm dừng (không nhắc), được mô tả ở LD_GuardianAlert_UC_001_SC_EXCEPTION_001; (3) External — không dùng dịch vụ ngoài; (4) HW — không dùng phần cứng ngoài màn hình.

# 4 Non-functional Requirements
<Section 4 do skill SWE1_Non-functional_Analysis viết. Chưa phân tích.>

## 4.1 Performance Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis. (Gợi ý đầu vào: NFR-PERF-001 đã được cite trong Source reference của GuardianAlert MAIN_001 và ALTERNATE_001.)

## 4.2 Reliability & Availability Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.3 Security & Privacy Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.4 Usability & Accessibility Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.5 Resource Constraints Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.6 Maintainability & Portability Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

# 5 Operating environment impact analysis
<Section 5 do skill SWE1_Environment_Impact_Analysis viết. Chưa phân tích.>

## 5.1 Hardware Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.2 Operating System Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.3 Communication Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.4 Memory / Storage Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

# 6 Traceability
Bản tạm do skill SWE1_Functional_Analysis điền; umbrella tổng hợp toàn cục.

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-005 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_003 |
| FR-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002 |
| FR-LIVE-007 | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| AC-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| BR-007 | LD_GuardianAlert_UC_001_SC_EDGE_001 |
| BR-008 | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| NFR-PERF-001 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| FR-LIVE-004 (hỗ trợ, Function khác) | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 |
| FR-TML-003 (hỗ trợ, Function khác) | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 |
| BR-004 (hỗ trợ, ràng buộc) | LD_GuardianAlert_UC_001_SC_MAIN_001 |
