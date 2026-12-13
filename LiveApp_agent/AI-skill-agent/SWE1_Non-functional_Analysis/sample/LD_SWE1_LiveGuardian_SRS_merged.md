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
    - [4.2.1 Guardian Stability and Alert Timeliness in a 120-minute Session](#421-guardian-stability-and-alert-timeliness-in-a-120-minute-session)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
    - [4.3.1 No Audio or Transcript Persistence by Guardian](#431-no-audio-or-transcript-persistence-by-guardian)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
    - [4.4.1 Alert Flash Rate Limit](#441-alert-flash-rate-limit)
    - [4.4.2 Alert Text Contrast](#442-alert-text-contrast)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
    - [4.5.1 Guardian Rule Index Memory Footprint](#451-guardian-rule-index-memory-footprint)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
    - [4.6.1 Guardian Terms and Strings Outside Code](#461-guardian-terms-and-strings-outside-code)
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
| Description | The SW shall display a Guardian alert (severity 2 banner, or severity 3 border, vibration and banner) within 300 ms (p95) after an ASR partial result containing a prohibited phrase is received, with the session in LIVE state, ASR running and the screen on, measured by timestamp logs on the 5 reference devices. |
| Acceptance Criteria | 1. The time from partial-result receipt to the first displayed alert frame shall be 300 ms or less at the 95th percentile on each of the 5 reference devices, computed from at least 200 alert events per device.<br>2. The measurement shall be made with at least 300 effective rule terms loaded (the MVP seed size). |
| Verification | Test |
| Source reference | NFR-PERF-001: Từ partial result đến cảnh báo từ cấm ≤300ms (p95); đo: log thời điểm trên 5 thiết bị tham chiếu<br>AC-LIVE-006: Trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung và banner hiện gợi ý thay thế<br>FR-LIVE-005: Cảnh báo trong ≤300ms từ lúc nhận partial<br>Phụ lục E.2: Ngân sách 300ms tính từ partial result |
| Priority | Critical |

⚠️ Not yet confirmed (Q3): Acceptance Criteria 1 và 2 — cách đo "p95 riêng từng thiết bị, ≥200 sự kiện mỗi thiết bị, ≥300 mục luật nạp sẵn" là giả định của agent (ASSUMPTION A-003); SRS nguồn chỉ nêu "log thời điểm trên 5 thiết bị tham chiếu", và AC-LIVE-006 không nói mốc bắt đầu đo (đã chốt theo NFR-PERF-001 và Phụ lục E.2: từ lúc nhận partial, độ trễ của chính ASR nằm ngoài ngân sách).

Ghi chú phạm vi: NFR-ACC-001 (độ chính xác khớp từ khóa) thuộc Function TextMatcher; NFR-PERF-002 (cuộn teleprompter) thuộc LiveTeleprompter; NFR-PERF-003 chưa được registry gán cho Function nào (xem Q-spec-03 trong QA Log).

## 4.2 Reliability & Availability Requirements

### 4.2.1 Guardian Stability and Alert Timeliness in a 120-minute Session

| ID | LD_NFR_RELIABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Pro |
| Status | Draft |
| Description | The SW shall run the Guardian through a continuous 120-minute LIVE session without any Guardian-attributed crash and shall keep the alert latency within 300 ms (p95) in every 30-minute window of that session, measured by 3 soak runs on each of the 5 reference devices with scripted prohibited phrases. |
| Acceptance Criteria | 1. In each of the 15 soak runs (3 runs x 5 devices) of 120 minutes, the Guardian shall cause 0 crashes.<br>2. In each run, with 1 scripted prohibited phrase injected per minute (at least 120 alert events), the 95th-percentile time from partial-result receipt to alert display shall be 300 ms or less in each of the 4 consecutive 30-minute windows. |
| Verification | Demonstration |
| Source reference | NFR-REL-001: Phiên 120 phút: 0 crash, ASR không hoạt động ≤1% thời gian; đo 3 lần × 5 thiết bị<br>NFR-PERF-001: Từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-003: Free giới hạn 30 phút/phiên, Pro không giới hạn |
| Priority | Critical |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 1 và 2 — tiêu chí riêng của Guardian (p95 ≤300 ms trong từng cửa sổ 30 phút, 1 cụm cấm mỗi phút, Product Variant = Pro vì Free bị chặn ở 30 phút/phiên) là giả định của agent (ASSUMPTION A-004); NFR-REL-001 nguồn chỉ nêu 0 crash và ASR không hoạt động ≤1% ở mức cả phiên.

Ghi chú phạm vi: NFR-REL-002 (khôi phục khi hệ thống kill), NFR-OEM-001 (OEM kill nền) và ngưỡng ASR không hoạt động <=1% thuộc LiveSessionLifecycle; Function này chỉ chịu NFR-REL-001 (ổn định 120 phút) ở trên (lát cắt riêng của Guardian, xem Q-spec-04).

## 4.3 Security & Privacy Requirements

### 4.3.1 No Audio or Transcript Persistence by Guardian

| ID | LD_NFR_PRIVACY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep no audio and no ASR text other than the matched phrase of each violation event in local storage, and shall send no audio or ASR text to any server, while the Guardian is active with transcript consent FR-ACC-003(b) OFF, measured by inspecting the app storage and a network capture after a LIVE session. |
| Acceptance Criteria | 1. After a LIVE session of at least 30 minutes with at least 20 alert events and transcript consent OFF, the app-private storage (database, files, cache and technical log) shall contain 0 audio files and 0 stored ASR text strings other than the matched phrases of the violation events.<br>2. During the same session, the network capture shall show 0 requests carrying audio or ASR text. |
| Verification | Inspection |
| Source reference | BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>FR-SET-002: Chế độ riêng tư mặc định BẬT: chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ)<br>FR-ACC-003: (b) lưu transcript, mặc định TẮT |
| Priority | Critical |

⚠️ Not yet confirmed (Q5): Acceptance Criteria 1 và 2 — cỡ phiên kiểm (≥30 phút, ≥20 cảnh báo) và phạm vi quét (DB, file, cache, log kỹ thuật, bắt gói mạng) là giả định của agent (ASSUMPTION A-005); BR-004 là điều cấm tuyệt đối nhưng SRS nguồn không nêu cách kiểm chứng.

Ghi chú phạm vi: NFR-SEC-* không áp dụng cho LiveGuardian (chạy offline trong Live, không gọi server; C-1 không liên quan); NFR-PRIV-001 và NFR-PRIV-002 (quyền riêng tư/xóa dữ liệu) thuộc AccountPrivacy; Function này chỉ chịu BR-004 (không lưu audio/transcript) ở trên.

## 4.4 Usability & Accessibility Requirements

### 4.4.1 Alert Flash Rate Limit

| ID | LD_NFR_ACCESSIBILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall flash the Guardian severity 3 alert border at no more than 3 flashes per second, measured by frame-by-frame analysis of screen recordings of severity 3 alerts on the 5 reference devices. |
| Acceptance Criteria | 1. In recordings made at 60 frames per second or higher, covering at least 10 severity 3 alerts per device, no 1-second window of any alert shall contain more than 3 flashes.<br>2. No alert shall contain more than 9 flashes in total (3 flashes per second for 3 seconds). |
| Verification | Test |
| Source reference | NFR-A11Y-001: Nhấp nháy ≤3 lần/giây (kiểm tra)<br>FR-LIVE-006: Severity 3: viền đỏ nhấp nháy 3 giây (≤3 lần/giây) |
| Priority | High |

⚠️ Not yet confirmed (Q6): Acceptance Criteria 1 — cách đo (quay ≥60 khung hình/giây, ≥10 cảnh báo mỗi thiết bị) là giả định của agent (ASSUMPTION A-006); SRS nguồn chỉ nêu ngưỡng ≤3 lần/giây.

### 4.4.2 Alert Text Contrast

| ID | LD_NFR_ACCESSIBILITY_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall display the text of the Guardian banners and of the mandatory-phrase reminder card in LIVE state with a contrast ratio of at least 7:1 against the background directly behind the text, measured by computing the WCAG 2.x contrast ratio from the rendered colors in screenshots. |
| Acceptance Criteria | 1. For every text element of the severity 2 banner, the severity 3 banner and the reminder card, the contrast ratio between text color and background color shall be 7:1 or higher, computed from a screenshot taken on each of the 5 reference devices.<br>2. Text on a `#000000` background shall not be rendered in `#DC2626` or `#6B7280`, because their contrast ratios (4.35:1 and 4.34:1) are below 7:1. |
| Verification | Analysis |
| Source reference | NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-LIVE-006: Severity 2 banner vàng, severity 3 viền đỏ #DC2626<br>FR-LIVE-007: Thẻ xanh dương "Nhắc: hãy nói …"<br>§6: Bảng màu Pure Black (nền #000000, nhấn #FBBF24, nguy hiểm #DC2626, thông tin #60A5FA, dòng đã đọc #6B7280) |
| Priority | High |

⚠️ Not yet confirmed (Q7): Acceptance Criteria 1 và 2 — việc áp ngưỡng 7:1 cho CHỮ (viền đỏ #DC2626 là thành phần không chữ nên không bị áp) và danh sách màu chữ được phép (#FFFFFF 21:1, #FBBF24 12.58:1, #60A5FA 8.26:1 trên #000000) là diễn giải của agent (ASSUMPTION A-007); NFR-A11Y-001 nguồn không nói áp cho chữ hay cho mọi thành phần.

Ghi chú phạm vi: NFR-USE-001 (thao tác một tay) và yêu cầu TalkBack/accessibility toàn app thuộc AppSettings; Function này chỉ giữ hai ràng buộc về tốc độ nháy và độ tương phản của cảnh báo ở trên (lát cắt riêng của Guardian, xem Q-spec-04).

## 4.5 Resource Constraints Requirements

### 4.5.1 Guardian Rule Index Memory Footprint

| ID | LD_NFR_RESOURCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall hold the effective Guardian rule index in memory using no more than 10 MB of heap for 1,500 terms, so that lookups need no disk access, measured by a heap dump taken during a LIVE session on the 5 reference devices. |
| Acceptance Criteria | 1. With 1,500 effective terms loaded, the heap retained by the Guardian rule index shall be 10 MB or less on each of the 5 reference devices.<br>2. Between minute 10 and minute 120 of a LIVE session, the heap retained by the Guardian shall grow by no more than 5 MB. |
| Verification | Test |
| Source reference | FR-LIVE-005: Tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>Phụ lục E.2: Matcher chạy luồng riêng với chỉ mục trie trong bộ nhớ<br>§2.2: Môi trường: RAM ≥4GB |
| Priority | Medium |

⚠️ Not yet confirmed (Q8): Acceptance Criteria 1 và 2 — ngân sách 10 MB cho 1,500 mục và mức tăng ≤5 MB là giả định của agent (ASSUMPTION A-008); SRS nguồn không nêu số bộ nhớ cho Guardian, chỉ nêu RAM ≥4GB và seed ≥300 mục; cần kiểm chứng ở POC tuần 1–2.

Ghi chú phạm vi: NFR-BAT-001 (pin) và NFR-THERM-001 (nhiệt) thuộc LiveSessionLifecycle; xem Q-beh-01 trong QA Log về xung đột giữa giảm tải nhiệt và viền nháy cảnh báo.

## 4.6 Maintainability & Portability Requirements

### 4.6.1 Guardian Terms and Strings Outside Code

| ID | LD_NFR_MAINTAINABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep the prohibited terms and mandatory phrases that the Guardian enforces in the versioned dictionary data, and all user-visible Guardian strings in string resources, with 0 hard-coded terms and 0 hard-coded user-visible literals in the Guardian source, measured by a static scan of the Guardian source. |
| Acceptance Criteria | 1. A scan of the Guardian source for the 9 seed rows of the sample dictionary (Appendix A) and the 4 sample mandatory phrases (Appendix B) shall find 0 occurrences outside test code and dictionary seed data.<br>2. A static analysis of the Guardian user-interface source shall report 0 hard-coded user-visible Vietnamese string literals. |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: Từ điển, prompt tách khỏi code, có phiên bản; 100% chuỗi trong tài nguyên; đo: review kiến trúc<br>FR-SET-003: Mọi chuỗi PHẢI đặt trong file tài nguyên (MVP chỉ có tiếng Việt)<br>FR-DICT-001: Đồng bộ delta theo dict_version; APK đóng gói sẵn bản từ điển nền |
| Priority | Medium |

⚠️ Not yet confirmed (Q9): Acceptance Criteria 1 và 2 — phạm vi "chỉ mã và UI của Guardian" và cách quét tĩnh là giả định của agent (ASSUMPTION A-009); NFR-MAINT-001 nguồn nói "100% chuỗi trong tài nguyên" cho toàn app và đo bằng review kiến trúc.

Ghi chú phạm vi: Phần tái sử dụng giao diện matcher/ASR (interface) thuộc các Function TextMatcher và LiveSessionLifecycle; Function này chỉ chịu ràng buộc không hard-code thuật ngữ/chuỗi ở trên (lát cắt riêng của Guardian, xem Q-spec-04).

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
