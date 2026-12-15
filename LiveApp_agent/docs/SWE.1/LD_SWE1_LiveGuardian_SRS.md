# LD
Software Requirement Specification — LiveGuardian

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (3 UC) | Viết đầy đủ function F08 LiveGuardian theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): B0 — ghi chú Q5 của severity 3 và ghi chú mục 4.4 thành dòng Đã chốt, màu banner giữ nguyên; B5 — rung theo cài đặt (sửa LD_GuardianAlert_UC_001_SC_MAIN_001, thêm LD_GuardianAlert_UC_001_SC_ALTERNATE_006); C2 — thêm LD_GuardianAlert_UC_001_SC_ALTERNATE_007 và LD_GuardianAlert_UC_001_SC_ALTERNATE_008 cho từ khóa riêng. Tổng: 3 UC, 27 scenario, 1 NFR | Áp dụng gói PROP-01 (B0, B5, C2); không đổi hoặc đánh số lại ID có sẵn; ghi chú Q5 của severity 3 thành dòng Đã chốt (Q5 vẫn dùng cho banner vàng và thẻ nhắc) | Claude | - | - |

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
    - [3.2.2 GuardianAlert – Suppress Repeated and Allowed Alerts](#322-guardianalert--suppress-repeated-and-allowed-alerts)
  - [3.3 MandatoryPhrase](#33-mandatoryphrase)
    - [3.3.1 MandatoryPhrase – Remind and Acknowledge Mandatory Phrase](#331-mandatoryphrase--remind-and-acknowledge-mandatory-phrase)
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
    - [5.4.2 Room (Usage)](#542-room-usage)
    - [5.4.3 Room (Constraint)](#543-room-constraint)
    - [5.4.4 Internal storage (Usage)](#544-internal-storage-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveGuardian** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng Guardian trong Live Mode (màn hình S10): giám sát từ cấm theo thời gian thực trên văn bản ASR, cảnh báo theo mức độ và nhắc câu bắt buộc, dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-LIVE-005, FR-LIVE-006, FR-LIVE-007, AC-LIVE-006, BR-008, NFR-PERF-001. Module đích: `live-engine` và `matcher`.

Chỉ trích dẫn (thuộc function khác): BR-006 và BR-007 (thuộc TextMatcher; Guardian chỉ nhận kết quả khớp và không mô tả lại thuật toán so khớp), BR-004 (thuộc AccountPrivacy), FR-LIVE-004 (thuộc LiveTeleprompter), FR-TML-003 (thuộc TimelinePlanner và LiveDirectorClock), NFR-ACC-001 (thuộc TextMatcher). Theo PROP-01 còn trích: cài đặt "Rung" của mục "Phản hồi cảnh báo" (B5, thuộc AppSettings), từ khóa riêng đã hợp nhất vào bộ luật hiệu lực (C2, thuộc AppSettings và TextMatcher) và bảng màu Live (B0, thuộc AppSettings). Dữ liệu dùng: §7.1 `violation_events`, `mandatory_events`, `mandatory_phrases` và Phụ lục B (câu bắt buộc mẫu).

Guardian chỉ nhắc và gợi ý; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| ASR | Nhận dạng giọng nói; partial = kết quả tạm thời của câu đang nói, final = kết quả chốt của câu |
| Guardian | Bộ giám sát từ cấm và nhắc câu bắt buộc chạy trong Live Mode, hoạt động trên văn bản ASR |
| Severity | Mức của từ cấm: 1 = lưu ý (chỉ ghi nhận), 2 = cảnh báo, 3 = nghiêm trọng |
| Sự kiện vi phạm | Bản ghi `violation_events` của một lần báo; chỉ chứa mã mục, severity, thời điểm (giây) và cụm khớp; không có âm thanh và không có transcript |
| Sự kiện câu bắt buộc | Bản ghi `mandatory_events` của một câu bắt buộc với trạng thái said, reminded hoặc missed |
| Câu bắt buộc | Câu người bán phải nói theo ngành hàng; câu TPBVSK lấy nguyên văn theo BR-008 |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| Mốc lặp | Thời điểm đồng hồ đạo diễn yêu cầu nhắc lại câu bắt buộc (mặc định TPBVSK mỗi 15 phút, FR-TML-003) |
| Thẻ nhắc | Thẻ xanh dương `#60A5FA` hiện chữ "Nhắc: hãy nói …" kèm câu bắt buộc |
| Allowlist | Ngữ cảnh được phép của một cụm cấm (ví dụ "không cam kết 100%"), do TextMatcher quyết định (BR-007) |
| Từ khóa riêng | Cụm do người dùng tự thêm ở S12 (mục "Từ khóa riêng"), lưu cục bộ, hợp nhất vào bộ luật hiệu lực với mức người dùng chọn (mặc định 2); hiển thị nhãn "từ do bạn thêm" (PROP-01/C2, P2) |
| Cài đặt phản hồi cảnh báo | Mục "Phản hồi cảnh báo" ở S12: "Rung" bật/tắt và mức "Nhẹ", "Vừa", "Mạnh"; "Âm Ting" bật/tắt. Viền, banner và nhấp nháy luôn bật (PROP-01/B5, P2) |
| p95 | Phân vị thứ 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Quy tắc từ điển (`DICTIONARY_RULES.md`) | - | Quy tắc nội dung từ điển, allowlist (5.7) và câu bắt buộc (5.8) |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/LiveGuardian_QA.md` |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 GuardianAlert, 3.3 MandatoryPhrase).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveGuardian: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveGuardian |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Nói vào micro; nhìn viền, banner và thẻ nhắc; cảm nhận rung; tự nói câu bắt buộc |
| EXT-MIC | Micro thiết bị | Hardware | Cung cấp âm thanh cho ASR; Guardian không truy cập micro và không lưu âm thanh (BR-004) |
| EXT-ASR | Engine ASR qua interface `AsrEngine` | Internal service | Cấp partial/final text cho Guardian |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher) | Internal service | Nhận văn bản ASR; trả kết quả khớp (mục từ điển hoặc từ khóa riêng, severity hoặc mức đã chọn, gợi ý thay thế của mục từ điển, nhãn nguồn "từ do bạn thêm" của mục riêng, tỷ lệ âm tiết khớp của câu bắt buộc) hoặc "không khớp" |
| EXT-DICT | Từ điển cục bộ | Data store | Cấp luật hiệu lực của phiên (BR-001), gồm cả từ khóa riêng đã hợp nhất (PROP-01/C2), và câu bắt buộc theo ngành |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Nhận `violation_events`, `mandatory_events` và log kỹ thuật; cấp lại sự kiện `said` khi khôi phục phiên |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị viền, banner và thẻ nhắc trên S10 |
| EXT-HAPTIC | Bộ rung | Hardware | Rung khi cảnh báo mức 3: 200 ms ở cài đặt mặc định (mức "Vừa"), không rung khi người dùng tắt "Rung" (PROP-01/B5) |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát đổi trạng thái LIVE, FALLBACK, PAUSED_INTERRUPTED, ENDED, RECOVERABLE |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock) | Internal service | Phát mốc lặp câu bắt buộc và mốc đổi sản phẩm |
| EXT-APP-SETTINGS | Cài đặt (chức năng AppSettings) | Internal service | Cấp cài đặt "Rung" (bật/tắt, mức) của mục "Phản hồi cảnh báo" (PROP-01/B5, P2); Guardian chỉ đọc |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → Guardian | partial/final text + timestamp | Kết quả nhận dạng liên tục |
| IF-MATCH-RESULT | TextMatcher → Guardian | kết quả khớp (mục, severity hoặc mức đã chọn của từ khóa riêng, gợi ý thay thế, nhãn nguồn, tỷ lệ âm tiết khớp của câu bắt buộc) hoặc không khớp | Guardian chỉ dùng kết quả này, không tự so khớp |
| IF-DICT-RULES | Dict → Guardian | danh sách luật hiệu lực (gồm từ khóa riêng đã hợp nhất) và câu bắt buộc của phiên (BR-001) | Nạp lúc tạo/bắt đầu phiên |
| IF-UI-ALERT | Guardian → UI | alert (severity, phrase, replacement) / thẻ nhắc / dấu ✓ | Viền, banner, thẻ nhắc trên S10 |
| IF-HAPTIC | Guardian → Rung | xung rung theo mức người dùng chọn (mặc định 200 ms); không có xung khi "Rung" TẮT | Cảnh báo mức 3 |
| IF-LOCALDB | Guardian ↔ Room | ghi `violation_events`, `mandatory_events`, log kỹ thuật; đọc `said` | Offline-first |
| IF-GUARDIAN-SESSION-STATE | Trạng thái phiên → Guardian | LIVE / FALLBACK / PAUSED_INTERRUPTED / ENDED / RECOVERABLE | Guardian tạm dừng, tiếp tục hoặc dừng theo trạng thái |
| IF-GUARDIAN-MILESTONE | Đồng hồ đạo diễn → Guardian | mốc lặp câu bắt buộc; mốc đổi sang sản phẩm có câu bắt buộc | Kích hoạt nhắc câu bắt buộc |
| IF-APP-SETTINGS | AppSettings → Guardian | cài đặt "Rung": bật/tắt và mức ("Nhẹ", "Vừa", "Mạnh"); mặc định BẬT, mức "Vừa" | Quyết định cảnh báo mức 3 có rung không và rung bao lâu; viền và banner không phụ thuộc cài đặt này |

## 2.2 SW Boundary
**In Scope**
- Tra cứu từng partial/final của ASR qua chỉ mục luật trong bộ nhớ, trong ≤300 ms (p95), không báo lặp cùng một mục trong 10 giây (FR-LIVE-005, NFR-PERF-001, AC-LIVE-006).
- Cảnh báo theo severity: 1 chỉ ghi nhận, 2 banner vàng 3 giây không rung, 3 viền đỏ `#DC2626` kèm rung (mặc định 200 ms, theo cài đặt "Rung" của PROP-01/B5) và banner 5 giây (FR-LIVE-006).
- Rung theo cài đặt "Rung": TẮT thì 0 rung nhưng viền và banner vẫn hiện; viền, banner và nhấp nháy (≤3 lần/giây) luôn bật, không tắt được (PROP-01/B5, P2).
- Cảnh báo cho từ khóa riêng theo mức người dùng chọn (mặc định 2: banner vàng 3 giây, không rung), kèm nhãn "từ do bạn thêm" và không nêu là vi phạm pháp lý (PROP-01/C2, P2).
- Ghi sự kiện vi phạm chỉ gồm cụm khớp, không lưu âm thanh và transcript (§7.1 `violation_events`; BR-004 chỉ trích).
- Nhắc câu bắt buộc theo mốc lặp và theo đổi sản phẩm, thẻ xanh dương, đánh dấu ✓ khi nói đủ, ghi `said`/`reminded`/`missed` (FR-LIVE-007, BR-008, §7.1 `mandatory_events`).
- Phản ứng của Guardian với trạng thái phiên: tạm dừng ở FALLBACK và PAUSED_INTERRUPTED, tiếp tục khi quay về LIVE.

**Out of Scope**
- Chuẩn hóa văn bản, so khớp âm tiết, allowlist, độ chính xác của so khớp (BR-006, BR-007, BR-001, NFR-ACC-001) — chức năng TextMatcher; Guardian chỉ nhận kết quả khớp.
- Đồng bộ và quản trị từ điển, nội dung từ điển và câu bắt buộc theo ngành (FR-DICT-001, FR-DICT-002, FR-ADM-001, FR-ADM-002) — chức năng DictionarySync.
- Việc chuyển vào/ra FALLBACK, cuộn theo WPM, Smart Pause và điều khiển Bluetooth (FR-LIVE-002, FR-LIVE-003, FR-LIVE-004, FR-LIVE-012) — chức năng LiveTeleprompter.
- Gián đoạn micro/cuộc gọi, checkpoint, khôi phục crash, kết thúc phiên, Foreground Service (FR-LIVE-014, FR-LIVE-015, NFR-REL-001, NFR-REL-002, C-3) — chức năng LiveSessionLifecycle.
- Phát mốc lặp và mốc đổi sản phẩm (FR-TML-001, FR-TML-003, FR-LIVE-009) — chức năng TimelinePlanner và LiveDirectorClock; Guardian chỉ phản ứng khi nhận mốc.
- Báo cáo sau live và Rehearsal (FR-RPT-001, FR-LIVE-017) — chức năng PostLiveReport và LiveSessionLifecycle; chỉ đọc `violation_events` và `mandatory_events`.
- Chèn câu bắt buộc vào kịch bản (FR-PRE-003, FR-AI-003) — chức năng PreCheck và ScriptAI.
- Tương phản, cỡ chữ, giới hạn nhấp nháy toàn app (NFR-A11Y-001, FR-SET-001) — chức năng AppSettings.
- Cài đặt phản hồi cảnh báo (bật/tắt rung, mức rung, âm "Ting"; PROP-01/B5) và quản lý từ khóa riêng (thêm, sửa, xóa; PROP-01/C2) — chức năng AppSettings; việc hợp nhất từ khóa riêng vào bộ luật hiệu lực — chức năng TextMatcher (EffectiveRules). Guardian chỉ đọc cài đặt và cảnh báo trên kết quả khớp.
- Không có hành vi nào của Guardian khẳng định phiên live "tuân thủ": cảnh báo và thẻ nhắc chỉ là gợi ý (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). Guardian (cảnh báo từ cấm và nhắc câu bắt buộc) chỉ hoạt động ở `LIVE`. Nguồn không nêu rõ Guardian làm gì ở FALLBACK; vì Guardian dựa trên văn bản ASR còn FALLBACK là cuộn theo WPM không có ASR (FR-LIVE-004), Guardian tạm dừng ở FALLBACK; tương tự ở PAUSED_INTERRUPTED (mất micro, FR-LIVE-014).

#### State Machine: SM_LIVEGUARDIAN_MODES — Chế độ vận hành liên quan
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Guardian nạp luật hiệu lực vào bộ nhớ và bắt đầu nghe (Listening) | |
| 2 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | Guardian vẫn nghe vì ASR vẫn chạy | Xem Q1 |
| 3 | PAUSED_MANUAL | tiếp tục | — | LIVE | Guardian vẫn nghe | |
| 4 | LIVE | người dùng chọn cuộn đều (kể cả chấp nhận đề xuất khi ASR lỗi ≥3 lần trong 60 giây; xem A-011 ở QA Log) | — | FALLBACK | Guardian tạm dừng: 0 cảnh báo, 0 nhắc, 0 sự kiện | Xem Q2 |
| 5 | FALLBACK | người dùng chọn quay lại theo giọng nói (xem A-011 ở QA Log) | — | LIVE | Guardian tiếp tục đánh giá văn bản ASR mới | |
| 6 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Guardian tạm dừng | Xem Q2 |
| 7 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Guardian tiếp tục đánh giá văn bản ASR mới | |
| 8 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Guardian dừng; ghi `missed` cho câu đã nhắc mà chưa nói | |
| 9 | LIVE | crash | — | RECOVERABLE | Bộ nhớ của Guardian (chỉ mục, thời điểm báo, lịch sử 15 phút) mất | |
| 10 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Guardian nghe lại; lịch sử 15 phút dựng lại từ sự kiện `said` đã lưu | Xem Q3 |

⚠️ Not yet confirmed (Q1): T-STM dòng 2 và 3 — ở PAUSED_MANUAL Guardian vẫn lắng nghe vì "tạm dừng" chỉ áp cho cuộn teleprompter, ASR vẫn chạy; không có scenario riêng (ASSUMPTION A-F08-007, Q-beh-F08-02).

⚠️ Not yet confirmed (Q2): T-STM dòng 4 và 6 — Guardian tạm dừng ở FALLBACK và PAUSED_INTERRUPTED vì không có văn bản ASR; áp dụng cả cho nhắc câu bắt buộc (ASSUMPTION A-F08-006, Q-beh-F08-01).

⚠️ Not yet confirmed (Q3): T-STM dòng 10 — sau crash Guardian bắt đầu lại ở Listening với bộ nhớ chống báo lặp 10 giây rỗng; lịch sử 15 phút của câu bắt buộc dựng lại từ các sự kiện `said` đã lưu (ASSUMPTION A-F08-008, Q-beh-F08-03).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | The Guardian is paused | 1. Session state = FALLBACK or PAUSED_INTERRUPTED. 2. ASR is not delivering partial/final text to the Guardian. 3. The Guardian raises no alert and no reminder and records no event. |
| 3 | The device is offline | No network connectivity is available. |
| 4 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with severity 3 and the replacement "hỗ trợ cải thiện". |
| 5 | the dictionary contains the severity 3 term "chữa khỏi" | The term exists in the effective rules of the session with severity 3 and the replacement "hỗ trợ cải thiện". |
| 6 | the dictionary contains the severity 3 term "cam kết 100%" | The term exists in the effective rules of the session with severity 3 and the replacement "nhiều khách phản hồi tích cực". |
| 7 | the dictionary contains the severity 2 term "tốt nhất" | The term exists in the effective rules of the session with severity 2 and the replacement "được nhiều khách yêu thích". |
| 8 | the dictionary contains a severity 1 term | The effective rules of the session contain at least one term with severity 1; the term and its replacement are defined by the dictionary. |
| 9 | the dictionary contains the allowlist context "không cam kết 100%" | The effective rules of the session contain the allowlist context "không cam kết 100%" for the term "cam kết 100%" (BR-007). |
| 10 | the dictionary contains the one-syllable term "fake" | The effective rules of the session contain the term "fake" with the exact-syllable match mode (BR-007). |
| 11 | the local database cannot be written | A write of the Guardian to the local database fails, for example because the internal storage is full. |
| 12 | an alert for the term "trị dứt điểm" was raised 5 seconds ago | The last alert of the Guardian for the term "trị dứt điểm" was raised 5 seconds before the current ASR result. |
| 13 | an alert for the term "trị dứt điểm" was raised exactly 10 seconds ago | The last alert of the Guardian for the term "trị dứt điểm" was raised exactly 10 seconds before the current ASR result. |
| 14 | the session contains a product of the TPBVSK category | At least one product of the session belongs to the TPBVSK category, and the effective rules of the session contain the TPBVSK mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (BR-008) with the per-product trigger and the repeat interval of 15 minutes. |
| 15 | the TPBVSK mandatory phrase was not recognized in the last 15 minutes | No ASR result matching at least 80% of the syllables of the TPBVSK mandatory phrase was received in the 15 minutes before the trigger. |
| 16 | the TPBVSK mandatory phrase was recognized 10 minutes ago | The last ASR result matching at least 80% of the syllables of the TPBVSK mandatory phrase was received 10 minutes before the trigger. |
| 17 | the TPBVSK mandatory phrase was last recognized exactly 15 minutes ago | The last ASR result matching at least 80% of the syllables of the TPBVSK mandatory phrase was received exactly 15 minutes before the trigger. |
| 18 | the blue reminder card is displayed | The blue reminder card of the TPBVSK mandatory phrase is displayed on S10 (Live Mode) and is not yet marked with ✓. |
| 19 | no reminder card is displayed | No reminder card of a mandatory phrase is displayed on S10 (Live Mode). |

## 3.2 GuardianAlert
Description: Giám sát từ cấm theo thời gian thực trên văn bản ASR (partial/final), cảnh báo người dùng theo mức severity và ghi sự kiện vi phạm (chỉ cụm khớp), hoàn toàn trên thiết bị và không cần mạng. Chuẩn hóa và so khớp âm tiết do TextMatcher thực hiện; Guardian chỉ nhận kết quả khớp.

### 3.2.1 GuardianAlert – Alert on Prohibited Phrase
ID: LD_GuardianAlert_UC_001<br>
Description: The SW shall detect a prohibited phrase (or a personal keyword added by the user) in the ASR partial or final text of a LIVE session and shall alert the user according to the severity of the phrase (or the level chosen for the personal keyword), fully on the device.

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
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall vibrate the device according to the vibration setting (200 ms at the default level "Vừa")<br>The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện"<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Vibration setting = ON, level "Vừa" (default) |
| | Audio | ASR partial text contains "trị dứt điểm"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; replacement = "hỗ trợ cải thiện"; no alert for this term in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms (default setting: vibration ON, level "Vừa")<br>Alert banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event recorded (term id, severity 3, elapsed seconds, matched text "trị dứt điểm"; no audio, no transcript) |
| Acceptance Criteria | | 1. The red border `#DC2626` shall start flashing within 300 ms (p95) after the ASR partial result is received.<br>2. The red border shall flash for 3 seconds at no more than 3 times per second.<br>3. The device shall vibrate for 200 ms (the duration of the default level "Vừa") within 300 ms (p95) after the ASR partial result is received when the vibration setting is ON, and 0 times when it is OFF.<br>4. The banner shall be displayed within 300 ms (p95) after the ASR partial result is received and shall remain visible for 5 seconds.<br>5. The violation event shall store only the term id, severity 3, the elapsed time in seconds and the matched phrase; it shall store no audio and no transcript. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ mục luật nằm sẵn trong RAM nên đường cảnh báo không cần truy cập đĩa hay mạng; viền nhấp nháy và rung 200 ms là khả năng chuẩn của Android; ngân sách 300 ms (p95) được kiểm trên 5 máy tham chiếu (LD_NFR_PERFORMANCE_001) |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục theo âm tiết trong bộ nhớ; cảnh báo trong ≤300ms từ lúc nhận partial<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms, banner "Đã nói: … → Hãy nói: …" giữ 5 giây<br>AC-LIVE-006: người nói "trị dứt điểm" → trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung, banner gợi ý thay thế<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-004: không lưu âm thanh; sự kiện vi phạm chỉ lưu cụm khớp (§7.1 violation_events)<br>PROP-01/B5: rung theo cài đặt "Rung"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14)<br>PROP-01/B0: banner giữ chữ `#FFFFFF` trên nền `#000000` có khung `#DC2626` (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 1, 3 và 4 — mốc bắt đầu đo là lúc Guardian nhận partial theo FR-LIVE-005 và NFR-PERF-001; AC-LIVE-006 viết "khi người nói" và không có mốc đầu ASR (ASSUMPTION A-F08-001, Q-spec-F08-01).

Đã chốt (PROP-01/B0): banner severity 3 giữ chữ `#FFFFFF` (21,00:1 trên `#000000`) trên nền `#000000` có khung `#DC2626`; `#DC2626` chỉ dùng cho viền, khung và vạch (thành phần không phải chữ, 4,35:1, đạt ngưỡng 3:1); không có chữ nằm trên nền `#DC2626`; chữ nguy hiểm, nếu cần, dùng `#FF6B6B` (7,57:1). SRS nguồn chỉ nêu màu viền; nền và chữ banner là lựa chọn của SWE.1 phù hợp quy tắc màu này.

Business Rule: Mỗi lần khớp được cảnh báo theo severity của mục từ điển; khi trùng cụm thì lấy severity cao nhất (BR-001, do TextMatcher quyết định). Guardian chỉ nhận kết quả khớp, không tự chuẩn hóa hay so khớp (BR-006 và BR-007 thuộc TextMatcher). Sự kiện vi phạm là nơi duy nhất Guardian lưu nội dung nói và chỉ chứa cụm khớp (BR-004, FR-SET-002); banner chỉ là hiển thị tạm.

Business Rule: Rung theo cài đặt "Rung" ở S12 (PROP-01/B5, P2): mặc định BẬT, mức "Vừa" = 200 ms (FR-LIVE-006); TẮT thì 0 rung nhưng viền đỏ và banner vẫn hiện (xem LD_GuardianAlert_UC_001_SC_ALTERNATE_006). Các scenario severity 3 khác của function này mô tả cài đặt mặc định (rung BẬT, mức "Vừa"); "máy rung" của AC-LIVE-006 áp dụng khi "Rung" BẬT (ASSUMPTION A-F08-024).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Alert on Severity 2 Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 2 term "tốt nhất" |
| | When | The system receives an ASR partial result containing "tốt nhất" |
| | Then | The SW shall display the yellow banner "Đã nói: tốt nhất → Hãy nói: được nhiều khách yêu thích" for 3 seconds<br>The SW shall not vibrate the device<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "tốt nhất"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 2; replacement = "được nhiều khách yêu thích"; no alert for this term in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 2) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert banner "Đã nói: tốt nhất → Hãy nói: được nhiều khách yêu thích" = Yellow `#FBBF24` with text `#000000`, shown for 3 seconds<br>Vibration = none |
| | Data | One violation event recorded (term id, severity 2, elapsed seconds, matched text "tốt nhất") |
| Acceptance Criteria | | 1. The yellow banner shall be displayed within 300 ms (p95) after the ASR partial result is received.<br>2. The banner shall disappear 3 seconds after it is displayed.<br>3. The device shall vibrate 0 times.<br>4. The violation event shall store only the term id, severity 2, the elapsed time in seconds and the matched phrase. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường tra cứu trong RAM như severity 3; banner là thành phần UI chuẩn và không cần rung |
| Source reference | | FR-LIVE-006: severity 2 — banner vàng 3 giây, không rung<br>FR-LIVE-005: tra từng partial/final; cảnh báo trong ≤300ms từ lúc nhận partial<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-003: Free có toàn bộ severity 3 và câu bắt buộc, Pro có bộ luật theo ngành đầy đủ (§10.1: severity 1–2) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q5): Output UI — màu chữ `#000000` trên nền banner `#FBBF24` (tương phản 12,58:1) là giả định; SRS nguồn chỉ nêu "banner vàng" (ASSUMPTION A-F08-002, Q-spec-F08-02).

⚠️ Not yet confirmed (Q6): Then/Output UI — nội dung banner severity 2 theo cùng mẫu "Đã nói: … → Hãy nói: …" như severity 3; SRS nguồn chỉ nêu "banner vàng 3 giây, không rung" (ASSUMPTION A-F08-003, Q-spec-F08-03).

⚠️ Not yet confirmed (Q7): Product Variant = Pro — BR-003 và §10.1 gán mục severity 1–2 cho bộ chuyên sâu của gói Pro, nhưng Phụ lục A đặt "tốt nhất" ở nền tảng "all", ngành "all", mức 2 (ASSUMPTION A-F08-004, Q-spec-F08-04).

Business Rule: Mức severity 2 của "tốt nhất" là đề xuất của đội ngũ (Phụ lục A), không phải danh sách chính thức của sàn (A-5); app chỉ nhắc, không khẳng định tuân thủ.

##### 3.2.1.2.2 Record Severity 1 Phrase Without Live Alert

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains a severity 1 term |
| | When | The system receives an ASR partial result containing the severity 1 term |
| | Then | The SW shall record one violation event with severity 1<br>The SW shall not display any alert component<br>The SW shall not vibrate the device |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains the severity 1 term; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 1 |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged — microphone remains active |
| | UI | No alert border, no banner and no vibration; Screen = S10 (Live Mode) unchanged |
| | Data | One violation event recorded (term id, severity 1, elapsed seconds, matched text) |
| Acceptance Criteria | | 1. The Guardian shall display 0 alert components (border, banner or card) for a severity 1 match.<br>2. The device shall vibrate 0 times for a severity 1 match.<br>3. Exactly 1 violation event with severity 1 shall be recorded for the match; it shall store only the term id, the elapsed time in seconds and the matched phrase. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_PhraseMatch_UC_001_SC_MAIN_001 (Service) — returns match of ASR text with severity and replacement |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ ghi một dòng sự kiện, không có thành phần UI hay rung |
| Source reference | | FR-LIVE-006: severity 1 — chỉ ghi vào báo cáo<br>FR-LIVE-005: tra từng partial/final qua chỉ mục trong bộ nhớ<br>BR-003: mục severity 1–2 thuộc bộ chuyên sâu của gói Pro (§10.1) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-LOCALDB |

⚠️ Not yet confirmed (Q7): Product Variant = Pro; Phụ lục A không có mục severity 1 nên "a severity 1 term" là mục minh họa tổng quát, không bịa cụm cụ thể (ASSUMPTION A-F08-004, Q-spec-F08-04).

Business Rule: Sự kiện severity 1 chỉ xuất hiện ở báo cáo sau live (FR-RPT-001, thuộc PostLiveReport); Live Mode không có tín hiệu trực quan hay rung.

##### 3.2.1.2.3 Alert on Phrase Found in ASR Final Result

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "chữa khỏi" |
| | When | The system receives an ASR final result containing "chữa khỏi" |
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall vibrate the device<br>The SW shall display the banner "Đã nói: chữa khỏi → Hãy nói: hỗ trợ cải thiện"<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR final text contains "chữa khỏi"; no earlier partial result of the utterance contained the term |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; replacement = "hỗ trợ cải thiện"; no alert for this term in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner "Đã nói: chữa khỏi → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event recorded (term id, severity 3, elapsed seconds, matched text "chữa khỏi"; no audio, no transcript) |
| Acceptance Criteria | | 1. The red border `#DC2626`, the vibration of 200 ms and the banner shall appear within 300 ms (p95) after the ASR final result is received.<br>2. The red border shall flash for 3 seconds at no more than 3 times per second and the banner shall remain visible for 5 seconds.<br>3. Exactly 1 violation event with severity 3 and the matched phrase "chữa khỏi" shall be recorded. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_PhraseMatch_UC_001_SC_MAIN_001 (Service) — returns match of ASR text with severity and replacement |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ASR cấp cả kết quả partial lẫn final qua cùng một interface; Guardian xử lý hai loại như nhau |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trong bộ nhớ<br>FR-LIVE-006: severity 3 — viền đỏ, rung 200ms, banner giữ 5 giây<br>NFR-PERF-001: ngân sách ≤300ms (p95) nêu cho partial |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

⚠️ Not yet confirmed (Q8): Acceptance Criteria 1 — SRS nguồn chỉ nêu ngân sách ≤300 ms tính từ partial; áp dụng cùng ngân sách tính từ lúc nhận final là giả định (ASSUMPTION A-F08-005, Q-spec-F08-05).

##### 3.2.1.2.4 Alert While the Device Is Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The device is offline <br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The system receives an ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall raise the severity 3 alert (red border, vibration and banner) in the same way as with a network connection<br>The SW shall record one violation event on the device<br>The SW shall send no network request |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "trị dứt điểm"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; network = unavailable; no alert for this term in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event stored on the device only; 0 network requests sent |
| Acceptance Criteria | | 1. With the device offline, the red border, the vibration of 200 ms and the banner shall appear within 300 ms (p95) after the ASR partial result is received.<br>2. The violation event shall be stored on the device only.<br>3. The Guardian shall send 0 network requests while it raises the alert and records the violation event. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — luật và chỉ mục nằm sẵn trên thiết bị; đường cảnh báo và ghi sự kiện không gọi mạng |
| Source reference | | AC-ACC-001: tắt mạng và mở Live Mode → phiên chạy đầy đủ teleprompter và guardian<br>FR-LIVE-005: tra từng partial/final qua chỉ mục trong bộ nhớ<br>FR-LIVE-006: severity 3 — viền đỏ, rung 200ms, banner giữ 5 giây<br>NFR-PERF-001: từ partial result đến cảnh báo ≤300ms (p95) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

Business Rule: Live Mode chạy hoàn toàn offline (SRS nguồn §6 "Live Mode không cần mạng"; AC-ACC-001); Guardian không dùng mạng ở bất kỳ bước nào.

##### 3.2.1.2.5 Resume Guardian When the Session Returns to LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Guardian is paused |
| | When | The system detects that the session state returns to LIVE |
| | Then | The SW shall resume the Guardian<br>The SW shall evaluate every ASR partial and final result received after the return to LIVE |
| Input Data | State | Session state = FALLBACK or PAUSED_INTERRUPTED<br>Guardian state = Paused |
| | Audio | ASR recovered and delivering partial/final text again |
| | UI | Screen = S10 (Live Mode) |
| | Data | Effective rule index still loaded in memory |
| Output Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR delivering partial/final text to the Guardian |
| | UI | No alert and no reminder displayed at the moment of resuming |
| | Data | No violation event and no mandatory event recorded at resume |
| Acceptance Criteria | | 1. The Guardian shall evaluate 100% of the ASR partial and final results received after the session state returns to LIVE.<br>2. A prohibited phrase in the first ASR partial result after the return shall raise its alert within 300 ms (p95) after that result is received.<br>3. The Guardian shall raise 0 alerts at the moment of resuming, before any new ASR result is received. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001; LD_GuardianAlert_UC_001_SC_EXCEPTION_002; LD_LiveInterruption_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | High |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — trạng thái phiên do live-engine phát; Guardian chỉ đổi cờ tạm dừng/tiếp tục và chỉ mục luật vẫn nằm trong RAM (không đồng bộ khi LIVE) |
| Source reference | | FR-LIVE-005: tra từng partial/final do ASR cấp<br>NFR-PERF-001: từ partial result đến cảnh báo ≤300ms (p95) |
| Interfaces | | IF-ASR-TEXT, IF-GUARDIAN-SESSION-STATE |

⚠️ Not yet confirmed (Q9): Acceptance Criteria 3 và Output Data — văn bản/nhắc bị chặn trong lúc tạm dừng không được đánh giá hồi tố hay nhắc bù khi quay về LIVE (§5.2: FALLBACK → LIVE và PAUSED_INTERRUPTED → LIVE khi ASR phục hồi) (ASSUMPTION A-F08-009, Q-beh-F08-04).

##### 3.2.1.2.6 Alert on Severity 3 Phrase Without Vibration When the User Turned Vibration Off

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_006 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the dictionary contains the severity 3 term "trị dứt điểm"<br>AND the user turned off the vibration in the alert feedback settings |
| | When | The system receives an ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall not vibrate the device<br>The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện"<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Vibration setting = OFF |
| | Audio | ASR partial text contains "trị dứt điểm"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; replacement = "hỗ trợ cải thiện"; no alert for this term in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = none<br>Alert banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event recorded (term id, severity 3, elapsed seconds, matched text "trị dứt điểm"; no audio, no transcript) |
| Acceptance Criteria | | 1. The red border `#DC2626` and the banner shall appear within 300 ms (p95) after the ASR partial result is received, with the same timing as when the vibration is ON.<br>2. The red border shall flash for 3 seconds at no more than 3 times per second and the banner shall remain visible for 5 seconds.<br>3. The device shall vibrate 0 times for the alert.<br>4. Exactly 1 violation event with severity 3 and the matched phrase "trị dứt điểm" shall be recorded. |
| Verification | | Test |
| Dependency | | LD_AlertFeedback_UC_001_SC_MAIN_001 (State) — the user turned off the vibration in the alert feedback settings; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_PhraseMatch_UC_001_SC_MAIN_001 (Service) — the dictionary contains the severity 3 term 'trị dứt điểm'; LD_NFR_PERFORMANCE_001 (NFR-Timing) — partial result to alert display ≤ 300 ms (p95) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — rung là một lệnh riêng của cảnh báo; bỏ lệnh rung không đổi đường vẽ viền và banner nên ngân sách 300 ms (p95) giữ nguyên |
| Source reference | | FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms, banner "Đã nói: … → Hãy nói: …" giữ 5 giây<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>PROP-01/B5: bật/tắt rung theo cài đặt; viền, banner và nhấp nháy luôn bật, không tắt được (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-APP-SETTINGS, IF-LOCALDB |

⚠️ Not yet confirmed (Q22): Then và Acceptance Criteria — FR-LIVE-006 và AC-LIVE-006 cố định "rung 200ms"; PROP-01/B5 cho người dùng tắt rung hoặc đổi mức. Giả định: "Rung" TẮT thì 0 rung và mọi thành phần khác của cảnh báo giữ nguyên; "máy rung" của AC-LIVE-006 áp dụng khi "Rung" BẬT; thời lượng của mức "Nhẹ" và "Mạnh" do AppSettings quy định (ASSUMPTION A-F08-024, Q-spec-F08-11).

Business Rule: Phát hành P2 (PROP-01/B5) — không thuộc MVP; không chặn việc phát hành MVP. Cài đặt "Rung" chỉ ảnh hưởng việc rung; viền đỏ, banner và nhấp nháy (≤3 lần/giây) luôn bật, không tắt được (NFR-A11Y-001 do AppSettings sở hữu).

##### 3.2.1.2.7 Alert on a Personal Keyword at the Default Level 2

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the effective rules of the session contain the personal keyword "shop đối thủ" at the default level 2 |
| | When | The system receives an ASR partial result containing "shop đối thủ" |
| | Then | The SW shall display the yellow banner "Đã nói: shop đối thủ" with the label "từ do bạn thêm" for 3 seconds<br>The SW shall not vibrate the device<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "shop đối thủ"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched entry = personal keyword "shop đối thủ" (source label "từ do bạn thêm"), level = 2 (default); no replacement; no alert for this entry in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (level 2) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert banner "Đã nói: shop đối thủ" with the label "từ do bạn thêm" = Yellow `#FBBF24` with text `#000000`, shown for 3 seconds<br>Vibration = none |
| | Data | One violation event recorded (personal keyword id, severity 2, elapsed seconds, matched text "shop đối thủ"; no audio, no transcript) |
| Acceptance Criteria | | 1. The yellow banner with the label "từ do bạn thêm" shall be displayed within 300 ms (p95) after the ASR partial result is received.<br>2. The banner shall disappear 3 seconds after it is displayed.<br>3. The device shall vibrate 0 times.<br>4. The banner and the label shall contain 0 words that state a legal or platform-policy violation.<br>5. The violation event shall store only the entry id, severity 2, the elapsed time in seconds and the matched phrase. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules of the session contain the personal keyword 'shop đối thủ' at the default level 2; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_NFR_PERFORMANCE_001 (NFR-Timing) — partial result to alert display ≤ 300 ms (p95) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mục riêng nằm trong cùng chỉ mục luật hiệu lực trong RAM (do TextMatcher hợp nhất) nên đường cảnh báo giống severity 2, không cần mạng và không cần truy cập đĩa |
| Source reference | | FR-LIVE-006: severity 2 — banner vàng 3 giây, không rung<br>FR-LIVE-005: tra từng partial/final qua chỉ mục trong bộ nhớ; cảnh báo trong ≤300ms từ lúc nhận partial<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>PROP-01/C2: từ khóa riêng, mức mặc định 2 (vàng), nhãn "từ do bạn thêm", không nói là vi phạm pháp lý (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-DICT-RULES, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q23): Then, Output UI và Output Data — PROP-01/C2 chốt nhãn "từ do bạn thêm", mức mặc định 2 (vàng) và không nói là vi phạm pháp lý, nhưng không nêu nội dung banner và cách ghi sự kiện. Giả định: banner chỉ nêu "Đã nói: <cụm>" kèm nhãn (không có "→ Hãy nói: …" vì mục riêng không có gợi ý thay thế), cùng màu và thời lượng như severity 2; sự kiện ghi vào `violation_events` với `term_id` là mã cục bộ của từ khóa riêng và severity = mức đã chọn; "shop đối thủ" là cụm minh họa do người dùng thêm, không phải nội dung từ điển (ASSUMPTION A-F08-025, Q-spec-F08-12).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Từ khóa riêng là ý người dùng, không phải kết luận pháp lý: banner và nhãn không dùng chữ nêu vi phạm pháp luật hay chính sách sàn (PD-05, BR-005). Cùng quy tắc không báo lặp trong 10 giây theo từng mục (FR-LIVE-005). Mức 1 chỉ ghi nhận như severity 1 (không hiện gì trên Live Mode); mức 3 xem LD_GuardianAlert_UC_001_SC_ALTERNATE_008.

##### 3.2.1.2.8 Alert on a Personal Keyword at the Level 3 Chosen by the User

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_ALTERNATE_008 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the effective rules of the session contain the personal keyword "shop đối thủ" at the level 3 chosen by the user |
| | When | The system receives an ASR partial result containing "shop đối thủ" |
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall vibrate the device according to the vibration setting (200 ms at the default level "Vừa")<br>The SW shall display the banner "Đã nói: shop đối thủ" with the label "từ do bạn thêm" for 5 seconds<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Vibration setting = ON, level "Vừa" (default) |
| | Audio | ASR partial text contains "shop đối thủ"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched entry = personal keyword "shop đối thủ" (source label "từ do bạn thêm"), level = 3 (chosen by the user); no replacement; no alert for this entry in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (level 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms (default setting: vibration ON, level "Vừa")<br>Alert banner "Đã nói: shop đối thủ" with the label "từ do bạn thêm" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event recorded (personal keyword id, severity 3, elapsed seconds, matched text "shop đối thủ"; no audio, no transcript) |
| Acceptance Criteria | | 1. The red border `#DC2626`, the vibration of 200 ms and the banner with the label "từ do bạn thêm" shall appear within 300 ms (p95) after the ASR partial result is received.<br>2. The red border shall flash for 3 seconds at no more than 3 times per second and the banner shall remain visible for 5 seconds.<br>3. The banner and the label shall contain 0 words that state a legal or platform-policy violation.<br>4. Exactly 1 violation event with severity 3 and the matched phrase "shop đối thủ" shall be recorded. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules of the session contain the personal keyword 'shop đối thủ' at the level 3 chosen by the user; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_NFR_PERFORMANCE_001 (NFR-Timing) — partial result to alert display ≤ 300 ms (p95) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường cảnh báo như severity 3 (viền, rung, banner) trên mục lấy từ chỉ mục luật trong RAM; không cần mạng |
| Source reference | | FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms, banner giữ 5 giây<br>FR-LIVE-005: tra từng partial/final qua chỉ mục trong bộ nhớ; cảnh báo trong ≤300ms từ lúc nhận partial<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>PROP-01/C2: từ khóa riêng theo mức người dùng chọn 1/2/3, nhãn "từ do bạn thêm", không nói là vi phạm pháp lý (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-DICT-RULES, IF-UI-ALERT, IF-HAPTIC, IF-APP-SETTINGS, IF-LOCALDB |

⚠️ Not yet confirmed (Q23): xem Q23 tại LD_GuardianAlert_UC_001_SC_ALTERNATE_007 (ASSUMPTION A-F08-025, Q-spec-F08-12).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Mức 3 do người dùng chọn cho từ khóa riêng dùng cùng viền, rung theo cài đặt "Rung" và banner như severity 3, nhưng không có gợi ý thay thế và không nêu là vi phạm pháp lý (PD-05).

#### 3.2.1.3 Edge Scenario
None. Các ngưỡng biên của Guardian (cửa sổ chống lặp 10 giây, cụm 1 âm tiết) được mô tả ở LD_GuardianAlert_UC_002; các số thời lượng của UC này (3 giây, 5 giây, 200 ms, 300 ms) là Acceptance Criteria của từng scenario chứ không phải điều kiện biên riêng.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Pause Guardian When the Session Enters FALLBACK

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that the session state changes to FALLBACK |
| | Then | The SW shall pause the Guardian<br>The SW shall raise no alert and no reminder while the session is in FALLBACK state |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR no longer delivering partial/final text (the user chose the fixed-pace fallback, for example by accepting the suggestion shown after 3 or more ASR errors within 60 seconds) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Any |
| Output Data | State | Session state = FALLBACK<br>Guardian state = Paused |
| | Audio | ASR not delivering text to the Guardian |
| | UI | No new alert and no new reminder displayed |
| | Data | No violation event and no mandatory event recorded while paused |
| Acceptance Criteria | | 1. The Guardian shall raise 0 alerts and 0 reminders while the session state is FALLBACK.<br>2. The Guardian shall record 0 violation events and 0 mandatory events while it is paused. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — user chooses fixed-pace scroll without ASR |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Guardian chỉ xử lý khi ASR cấp văn bản; thay đổi trạng thái phiên do live-engine phát qua IF-GUARDIAN-SESSION-STATE |
| Source reference | | FR-LIVE-004: tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây<br>FR-LIVE-005: Guardian tra từng partial/final do ASR cấp (không có ASR thì không có đầu vào)<br>§5.2: LIVE → FALLBACK khi ASR lỗi ≥3/60s hoặc người dùng chọn |
| Interfaces | | IF-ASR-TEXT, IF-GUARDIAN-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Then — SRS nguồn không nêu hành vi của Guardian ở FALLBACK; Guardian dựa vào văn bản ASR nên tạm dừng khi không có ASR (kể cả nhắc câu bắt buộc) (ASSUMPTION A-F08-006, Q-beh-F08-01).

Business Rule: Việc chuyển sang FALLBACK (do người dùng chọn, kể cả chấp nhận đề xuất mà teleprompter hiện khi ASR lỗi ≥3 lần trong 60 giây; xem A-011 ở QA Log) thuộc LiveTeleprompter và LiveSessionLifecycle; scenario này chỉ mô tả phản ứng của Guardian và không đặt ngưỡng thời gian cho việc chuyển trạng thái.

##### 3.2.1.4.2 Pause Guardian While the Microphone Is Interrupted

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that the session state changes to PAUSED_INTERRUPTED |
| | Then | The SW shall pause the Guardian<br>The SW shall raise no alert and no reminder while the session is in PAUSED_INTERRUPTED state |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | Microphone or audio focus lost to an incoming call or another app; ASR not delivering text |
| | UI | Screen = S10 (Live Mode) |
| | Data | Any |
| Output Data | State | Session state = PAUSED_INTERRUPTED<br>Guardian state = Paused |
| | Audio | ASR not delivering text to the Guardian |
| | UI | No new alert and no new reminder displayed |
| | Data | No violation event and no mandatory event recorded while paused |
| Acceptance Criteria | | 1. The Guardian shall raise 0 alerts and 0 reminders while the session state is PAUSED_INTERRUPTED.<br>2. The Guardian shall record 0 violation events and 0 mandatory events while it is paused. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_LiveInterruption_UC_001_SC_MAIN_001 (State) — call or microphone loss pauses the session |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — gián đoạn do live-engine phát hiện (audio focus, cuộc gọi, micro bị chiếm); Guardian chỉ đổi cờ tạm dừng |
| Source reference | | FR-LIVE-014: cuộc gọi đến, mất audio focus, rút/cắm tai nghe hoặc micro bị app khác chiếm → PAUSED_INTERRUPTED<br>FR-LIVE-005: Guardian tra từng partial/final do ASR cấp<br>§5.2: LIVE → PAUSED_INTERRUPTED khi cuộc gọi hoặc mất micro |
| Interfaces | | IF-ASR-TEXT, IF-GUARDIAN-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Then — SRS nguồn không nêu hành vi của Guardian khi PAUSED_INTERRUPTED; không có micro thì không có văn bản ASR nên Guardian tạm dừng (ASSUMPTION A-F08-006, Q-beh-F08-01).

Business Rule: Banner "Mất micro", đồng hồ vẫn chạy và việc khởi động lại ASR trong ≤2 giây thuộc LiveSessionLifecycle (FR-LIVE-014, NFR-REL-002).

##### 3.2.1.4.3 Raise Alert When the Violation Event Cannot Be Stored

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" <br>AND the local database cannot be written |
| | When | The system receives an ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall raise the severity 3 alert (red border, vibration and banner) without waiting for the violation event to be stored<br>The SW shall not store the violation event<br>The SW shall write one entry to the technical log |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Local database = not writable |
| | Audio | ASR partial text contains "trị dứt điểm"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; the write of the violation event fails |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | No violation event stored; one technical log entry written |
| Acceptance Criteria | | 1. The red border, the vibration of 200 ms and the banner shall appear within 300 ms (p95) after the ASR partial result is received although the database write fails.<br>2. 0 violation events shall be stored for the match.<br>3. Exactly 1 technical log entry shall be written and retained for 30 days. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — việc ghi Room là thao tác tách khỏi đường hiển thị cảnh báo; lỗi ghi (ví dụ hết bộ nhớ trong) bắt được trên Android |
| Source reference | | FR-LIVE-005: cảnh báo trong ≤300ms từ lúc nhận partial<br>FR-LIVE-006: severity 3 — viền đỏ, rung 200ms, banner giữ 5 giây<br>NFR-PERF-001: ≤300ms (p95), không phụ thuộc đĩa |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

⚠️ Not yet confirmed (Q10): Then/Output Data — hành vi khi ghi sự kiện thất bại (cảnh báo vẫn hiện, không lưu sự kiện, ghi 1 dòng log kỹ thuật lưu 30 ngày theo §7.2) là giả định; SRS nguồn không nêu (ASSUMPTION A-F08-014, Q-beh-F08-07).

### 3.2.2 GuardianAlert – Suppress Repeated and Allowed Alerts
ID: LD_GuardianAlert_UC_002<br>
Description: The SW shall not raise an alert that is redundant or a false positive: a term already alerted less than 10 seconds ago, a term inside an allowlisted context, or a near-miss of a one-syllable term; the SW shall raise the alert again once the 10-second window has elapsed.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Suppress Repeated Alert Within 10 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" <br>AND an alert for the term "trị dứt điểm" was raised 5 seconds ago |
| | When | The system receives another ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall not raise a new alert for the term<br>The SW shall not record an additional violation event for the match |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "trị dứt điểm" |
| | UI | Screen = S10 (Live Mode) |
| | Data | Last alert for the term "trị dứt điểm" = 5 seconds ago; violation events for the term = 1 |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged — microphone remains active |
| | UI | No new border, banner or vibration |
| | Data | Violation events for the term "trị dứt điểm" = 1 (no additional event) |
| Acceptance Criteria | | 1. The Guardian shall raise no alert for a term when less than 10 seconds have passed since the previous alert for the same term.<br>2. The Guardian shall record 0 additional violation events for a match suppressed within the 10-second window. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thời điểm báo gần nhất của từng mục được giữ trong RAM; so sánh thời gian không cần truy cập đĩa |
| Source reference | | FR-LIVE-005: cùng một mục không báo lặp trong 10 giây |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q11): Given/Acceptance Criteria 1 — cửa sổ 10 giây tính từ lần BÁO gần nhất của cùng mục (không tính từ lần khớp gần nhất) (ASSUMPTION A-F08-010, Q-spec-F08-06).

⚠️ Not yet confirmed (Q12): Then/Output Data/Acceptance Criteria 2 — khớp bị chặn trong cửa sổ không ghi thêm sự kiện vi phạm; SRS nguồn chỉ nêu "không báo lặp" (ASSUMPTION A-F08-011, Q-beh-F08-05).

Business Rule: Chống lặp theo từng mục từ điển. Partial của ASR tăng dần trong cùng một câu nên cùng một cụm xuất hiện ở nhiều partial liên tiếp và ở bản final; quy tắc 10 giây ngăn báo trùng cho các trường hợp đó.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Alert for a Different Term Within 10 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" <br>AND the dictionary contains the severity 3 term "cam kết 100%" <br>AND an alert for the term "trị dứt điểm" was raised 5 seconds ago |
| | When | The system receives an ASR partial result containing "cam kết 100%" |
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall vibrate the device<br>The SW shall display the banner "Đã nói: cam kết 100% → Hãy nói: nhiều khách phản hồi tích cực" in place of any banner still displayed<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "cam kết 100%"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3; replacement = "nhiều khách phản hồi tích cực"; last alert for the term "trị dứt điểm" = 5 seconds ago; no alert for the term "cam kết 100%" in the previous 10 seconds |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner "Đã nói: cam kết 100% → Hãy nói: nhiều khách phản hồi tích cực" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | One violation event recorded for the term "cam kết 100%"; suppression of the term "trị dứt điểm" continues for the remaining 5 seconds |
| Acceptance Criteria | | 1. The alert for "cam kết 100%" shall appear within 300 ms (p95) after the ASR partial result is received although "trị dứt điểm" was alerted 5 seconds earlier.<br>2. The red border shall flash for 3 seconds at no more than 3 times per second and the new banner shall remain visible for 5 seconds.<br>3. Exactly 1 violation event with severity 3 and the matched phrase "cam kết 100%" shall be recorded.<br>4. The 10-second suppression of the term "trị dứt điểm" shall remain in force for its remaining 5 seconds. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ nhớ thời điểm báo được giữ riêng theo từng mục nên hai mục khác nhau không ảnh hưởng nhau |
| Source reference | | FR-LIVE-005: chỉ "cùng một mục" không báo lặp trong 10 giây<br>FR-LIVE-006: severity 3 — viền đỏ, rung 200ms, banner giữ 5 giây<br>NFR-PERF-001: từ partial result đến cảnh báo ≤300ms (p95) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

⚠️ Not yet confirmed (Q13): Then/Output UI — khi cảnh báo của mục khác chồng thời gian hiển thị, banner mới thay banner cũ và viền đỏ/rung chạy lại; SRS nguồn không nêu cách hiển thị chồng (ASSUMPTION A-F08-012, Q-beh-F08-06).

##### 3.2.2.2.2 Suppress Alert for Allowlisted Context

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "cam kết 100%" <br>AND the dictionary contains the allowlist context "không cam kết 100%" |
| | When | The system receives an ASR partial result containing "không cam kết 100%" |
| | Then | The SW shall not raise an alert<br>The SW shall not record a violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "không cam kết 100%"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Term "cam kết 100%" occurs only inside the allowlisted context "không cam kết 100%" |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged — microphone remains active |
| | UI | No alert border, no banner and no vibration |
| | Data | No violation event recorded |
| Acceptance Criteria | | 1. The Guardian shall display 0 alert components for a term inside an allowlisted context.<br>2. The Guardian shall record 0 violation events for a term inside an allowlisted context. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_PhraseMatch_UC_001_SC_ALTERNATE_005 (Service) — returns no match for allowlisted context |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — §7.1 `banned_terms` không có trường allowlist nên chưa rõ dữ liệu allowlist đến thiết bị bằng cách nào (Q14) |
| Source reference | | BR-007: có allowlist theo ngữ cảnh, ví dụ "không cam kết 100%" không tính là vi phạm |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-DICT-RULES |

⚠️ Not yet confirmed (Q14): Technical Feasibility — dữ liệu allowlist (BR-007) không có trường trong §7.1 `banned_terms`; giả định allowlist đi cùng luật hiệu lực và do TextMatcher dùng, Guardian chỉ nhận kết quả "không khớp" (ASSUMPTION A-F08-013, Q-spec-F08-07).

Business Rule: Việc nhận ra ngữ cảnh allowlist do TextMatcher quyết định (BR-007; DICTIONARY_RULES 5.7: chỉ thêm allowlist khi có cụm phủ định hoặc ngữ cảnh rõ ràng); Guardian chỉ trích kết quả "không khớp".

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Raise New Alert When the Same Term Repeats After 10 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the severity 3 term "trị dứt điểm" <br>AND an alert for the term "trị dứt điểm" was raised exactly 10 seconds ago |
| | When | The system receives another ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall flash the screen border in red for 3 seconds<br>The SW shall vibrate the device<br>The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện"<br>The SW shall record one violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains "trị dứt điểm"; microphone active |
| | UI | Screen = S10 (Live Mode) |
| | Data | Last alert for the term "trị dứt điểm" = exactly 10 seconds ago; violation events for the term = 1 |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | Audio | Unchanged — microphone remains active |
| | UI | Alert border = Red `#DC2626`, flashing for 3 seconds at no more than 3 times per second<br>Vibration = 200 ms<br>Alert banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" (white text `#FFFFFF` on `#000000`, framed by `#DC2626`) shown for 5 seconds |
| | Data | Violation events for the term "trị dứt điểm" = 2 (one new event recorded) |
| Acceptance Criteria | | 1. The red border, the vibration of 200 ms and the banner shall appear within 300 ms (p95) after the ASR partial result is received when 10 seconds or more have passed since the previous alert for the term.<br>2. Exactly 1 new violation event shall be recorded for the match. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh thời gian trên RAM; biên đúng 10 giây được kiểm bằng đồng hồ giả lập khi thử |
| Source reference | | FR-LIVE-005: không báo lặp trong 10 giây (từ 10 giây trở đi báo lại được)<br>FR-LIVE-006: severity 3 — viền đỏ, rung 200ms, banner giữ 5 giây<br>NFR-PERF-001: ≤300ms (p95) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-HAPTIC, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Given — đúng 10 giây sau lần báo trước thì báo lại (cửa sổ nửa mở: 0 ≤ t < 10 giây bị chặn); SRS nguồn không nêu biên (ASSUMPTION A-F08-010, Q-spec-F08-06).

##### 3.2.2.3.2 Single-Syllable Term Matches Exactly Only

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_002_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the dictionary contains the one-syllable term "fake" |
| | When | The system receives an ASR partial result containing a one-syllable word that differs from "fake" by one character |
| | Then | The SW shall not raise an alert<br>The SW shall not record a violation event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | Audio | ASR partial text contains a near-miss of the one-syllable term |
| | UI | Screen = S10 (Live Mode) |
| | Data | Term length = 1 syllable; match mode = exact_syllable; received word differs from the term by one character |
| Output Data | State | Guardian state = Listening |
| | Audio | Unchanged — microphone remains active |
| | UI | No alert border, no banner and no vibration |
| | Data | No violation event recorded |
| Acceptance Criteria | | 1. A one-syllable term shall match only when the received syllable is identical to the term.<br>2. A near-miss of a one-syllable term shall raise 0 alerts and 0 violation events. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_PhraseMatch_UC_001_SC_EDGE_001 (Service) — returns no match for one-syllable near-miss |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kết quả khớp do TextMatcher cung cấp; Guardian chỉ phản ứng khi có kết quả khớp |
| Source reference | | BR-007: cụm 1 âm tiết (vd "fake") chỉ khớp chính xác |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT |

Business Rule: Quy tắc khớp theo độ dài âm tiết (không dấu cho cụm ≥3 âm tiết, fuzzy cho cụm ≥4 âm tiết, cụm 1 âm tiết chỉ chính xác) do TextMatcher thực hiện (BR-006, BR-007); Guardian chỉ trích kết quả khớp.

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — việc chặn báo lặp/ngữ cảnh allowlist không có đầu vào người dùng nào có thể sai; (2) trạng thái phiên — khi ASR lỗi hoặc micro mất thì Guardian tạm dừng, xem LD_GuardianAlert_UC_001_SC_EXCEPTION_001 và LD_GuardianAlert_UC_001_SC_EXCEPTION_002; (3) dịch vụ ngoài — Guardian chỉ nhận văn bản ASR và kết quả khớp, không dùng mạng (LD_GuardianAlert_UC_001_SC_ALTERNATE_004); (4) phần cứng — không dùng trực tiếp micro, loa hay pin.

## 3.3 MandatoryPhrase
Description: Nhắc người dùng nói các câu bắt buộc theo ngành (mặc định TPBVSK theo BR-008) khi ASR chưa ghi nhận câu đó trong 15 phút gần nhất, đánh dấu ✓ khi nói đủ (khớp ≥80% âm tiết) và ghi trạng thái said/reminded/missed vào `mandatory_events`. Việc nhận ra câu đã nói do TextMatcher thực hiện; mốc lặp và mốc đổi sản phẩm do đồng hồ đạo diễn phát.

### 3.3.1 MandatoryPhrase – Remind and Acknowledge Mandatory Phrase
ID: LD_MandatoryPhrase_UC_001<br>
Description: The SW shall remind the user to say a mandatory phrase when a reminder trigger occurs and the phrase was not recognized in the last 15 minutes, shall mark the phrase as said when the user says it, and shall record the status of the phrase (said, reminded or missed) for the session.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show Blue Reminder Card at Repeat Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the TPBVSK mandatory phrase was not recognized in the last 15 minutes |
| | When | The system detects that the 15-minute repeat milestone of the TPBVSK mandatory phrase is reached |
| | Then | The SW shall display the blue card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>The SW shall record one mandatory event with status reminded |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Mandatory phrase status = not recognized in the last 15 minutes |
| | Audio | No ASR text matched the phrase at 80% of its syllables in the last 15 minutes |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables); repeat interval = 15 minutes |
| Output Data | State | Mandatory phrase status = reminded |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" = Blue `#60A5FA` with text `#000000`, displayed until the phrase is recognized or the session ends |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = reminded) |
| Acceptance Criteria | | 1. The reminder card shall appear within 1 second after the reminder trigger.<br>2. The card shall use the color `#60A5FA` and shall show the title "Nhắc: hãy nói" followed by the full 17-syllable mandatory phrase, verbatim from the dictionary.<br>3. Exactly 1 mandatory event with status reminded shall be recorded for the card. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_SessionManagement_UC_001_SC_MAIN_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_SessionManagement_UC_001_SC_ALTERNATE_002 (Data) — effective rules include the TPBVSK mandatory phrase; LD_ProductEntry_UC_001_SC_ALTERNATE_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_DirectorClock_UC_003_SC_MAIN_001 (Activation) — repeat milestone for mandatory phrase every 15 minutes |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mốc lặp do đồng hồ đạo diễn phát; thẻ là thành phần UI chuẩn; cửa sổ 15 phút giữ trong RAM |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-TML-003: mốc lặp dùng cho nhắc câu bắt buộc; mặc định TPBVSK mỗi 15 phút |
| Interfaces | | IF-DICT-RULES, IF-GUARDIAN-MILESTONE, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q15): Acceptance Criteria 1 — thẻ hiện trong ≤1 giây sau mốc kích hoạt và giữ tới khi nói đủ hoặc phiên kết thúc; SRS nguồn không nêu thời hạn hiện/giữ thẻ (ASSUMPTION A-F08-015, Q-beh-F08-08).

⚠️ Not yet confirmed (Q5): Output UI — màu chữ `#000000` trên thẻ `#60A5FA` (tương phản 8,26:1) là giả định; SRS nguồn chỉ nêu "thẻ xanh dương" (ASSUMPTION A-F08-002, Q-spec-F08-02).

⚠️ Not yet confirmed (Q16): Business Rule — quy tắc áp dụng cho mọi câu bắt buộc của luật hiệu lực; trigger `session_start` ở §7.1 không phải điều kiện của FR-LIVE-007 nên MVP không nhắc theo `session_start` (ASSUMPTION A-F08-016, Q-spec-F08-10).

Business Rule: Câu bắt buộc lấy nguyên văn từ từ điển, không diễn giải lại (BR-008 cho TPBVSK; DICTIONARY_RULES 5.8). Quy tắc áp dụng cho mọi câu bắt buộc trong luật hiệu lực của phiên (`mandatory_phrases`); chu kỳ của câu khác TPBVSK lấy từ `interval_min`; các câu Phụ lục B ngoài TPBVSK là mẫu đội ngũ đề xuất, chưa kiểm chứng. Mốc lặp do TimelinePlanner/LiveDirectorClock định nghĩa và phát (FR-TML-003); Guardian chỉ phản ứng khi nhận mốc. Thẻ chỉ nhắc, app không khẳng định phiên live tuân thủ (BR-005).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Show Blue Reminder Card When Switching to a TPBVSK Product

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the TPBVSK mandatory phrase was not recognized in the last 15 minutes |
| | When | The system detects that the director clock reaches the milestone that switches to a product of the TPBVSK category |
| | Then | The SW shall display the blue card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>The SW shall record one mandatory event with status reminded |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Mandatory phrase status = not recognized in the last 15 minutes |
| | Audio | No ASR text matched the phrase at 80% of its syllables in the last 15 minutes |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables); category of the product to be introduced = TPBVSK |
| Output Data | State | Mandatory phrase status = reminded |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" = Blue `#60A5FA` with text `#000000`, displayed until the phrase is recognized or the session ends |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = reminded) |
| Acceptance Criteria | | 1. The reminder card shall appear within 1 second after the reminder trigger.<br>2. The card shall use the color `#60A5FA` and shall show the title "Nhắc: hãy nói" followed by the full 17-syllable mandatory phrase, verbatim from the dictionary.<br>3. Exactly 1 mandatory event with status reminded shall be recorded for the card. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_SessionManagement_UC_001_SC_MAIN_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_SessionManagement_UC_001_SC_ALTERNATE_002 (Data) — effective rules include the TPBVSK mandatory phrase; LD_ProductEntry_UC_001_SC_ALTERNATE_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_DirectorClock_UC_003_SC_ALTERNATE_001 (Activation) — milestone switching to a TPBVSK product reached |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — nguồn không nêu cách nhận biết "đổi sang sản phẩm" (mốc timeline hay vị trí cuộn của teleprompter) (Q17) |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-TML-003: mặc định TPBVSK nhắc mỗi lần đổi sản phẩm TPBVSK |
| Interfaces | | IF-DICT-RULES, IF-GUARDIAN-MILESTONE, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q17): When/Technical Feasibility — "đổi sang sản phẩm" được hiểu là đồng hồ đạo diễn tới mốc timeline loại đổi sản phẩm (có sản phẩm liên quan, FR-TML-001), kể cả sản phẩm đầu tiên của phiên (ASSUMPTION A-F08-017, Q-beh-F08-09).

Business Rule: Hai điều kiện kích hoạt của FR-LIVE-007 tương ứng hai trigger `every_n_min` (mốc lặp) và `per_product` (đổi sản phẩm) của `mandatory_phrases` (§7.1). Một lần đổi sản phẩm kích hoạt nhắc theo cùng điều kiện "chưa ghi nhận trong 15 phút gần nhất" như mốc lặp; Then/Acceptance Criteria giống LD_MandatoryPhrase_UC_001_SC_MAIN_001 vì cùng kết quả cho hai trigger khác nhau.

##### 3.3.1.2.2 Mark Reminder Card as Said When the User Says the Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the blue reminder card is displayed |
| | When | The system receives an ASR partial result matching at least 80% of the syllables of the TPBVSK mandatory phrase |
| | Then | The SW shall mark the reminder card with ✓<br>The SW shall record one mandatory event with status said<br>The SW shall remove the reminder card 3 seconds after marking it |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = reminded |
| | Audio | ASR partial text matches at least 14 of the 17 syllables of the phrase |
| | UI | Screen = S10 (Live Mode); reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Mandatory phrase status = said |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card marked ✓, then removed 3 seconds later |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = said); recognition time stored for the 15-minute check |
| Acceptance Criteria | | 1. The ✓ shall appear on the reminder card within 1 second after the ASR result that reaches 80% of the syllables is received.<br>2. Exactly 1 mandatory event with status said shall be recorded.<br>3. The card shall be removed 3 seconds after the ✓ is shown. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_003_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tỷ lệ âm tiết khớp của từng partial do TextMatcher cung cấp; việc đổi thẻ sang ✓ là thao tác UI chuẩn |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q18): When/Input Audio — "khớp ≥80% âm tiết" xét trên toàn câu (17 âm tiết, cần ≥14), trên cả partial lẫn final; dấu ✓ đã hiện không bị thu hồi (ASSUMPTION A-F08-020, Q-beh-F08-10).

⚠️ Not yet confirmed (Q15): Acceptance Criteria 1 và 3 — ✓ hiện ≤1 giây sau kết quả đạt 80% và thẻ gỡ sau ✓ 3 giây là giả định; SRS nguồn chỉ nêu "nói đủ thì đánh dấu ✓" (ASSUMPTION A-F08-015, Q-beh-F08-08).

⚠️ Not yet confirmed (Q19): Then/Output Data — `said` được ghi ngay khi ghi nhận câu; §7.1 nêu status {said, reminded, missed} nhưng không định nghĩa thời điểm ghi (ASSUMPTION A-F08-019, Q-spec-F08-09).

##### 3.3.1.2.3 Record Phrase as Said Without a Reminder Card

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND no reminder card is displayed |
| | When | The system receives an ASR partial result matching at least 80% of the syllables of the TPBVSK mandatory phrase |
| | Then | The SW shall record one mandatory event with status said<br>The SW shall not display a reminder card |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Mandatory phrase status = not recognized in the last 15 minutes |
| | Audio | ASR partial text matches at least 14 of the 17 syllables of the phrase |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Mandatory phrase status = said |
| | Audio | Unchanged — microphone remains active |
| | UI | No reminder card and no ✓ displayed |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = said); recognition time stored for the 15-minute check |
| Acceptance Criteria | | 1. Exactly 1 mandatory event with status said shall be recorded for the recognition.<br>2. The Guardian shall display 0 reminder cards and 0 ✓ marks for the recognition.<br>3. The phrase shall count as recognized for the following 15 minutes (900 seconds). |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running; LD_SessionManagement_UC_001_SC_MAIN_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_SessionManagement_UC_001_SC_ALTERNATE_002 (Data) — effective rules include the TPBVSK mandatory phrase; LD_ProductEntry_UC_001_SC_ALTERNATE_001 (Data) — effective rules include the TPBVSK mandatory phrase; LD_PhraseMatch_UC_003_SC_MAIN_001 (Service) — returns syllable match ratio of mandatory phrase |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thời điểm ghi nhận cuối của từng câu bắt buộc được giữ trong RAM và ghi vào Room |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q19): Then/Output Data — ghi `said` cả khi người dùng tự nói trước khi có thẻ nhắc (để lần kích hoạt kế tiếp trong 15 phút không nhắc) (ASSUMPTION A-F08-019, Q-spec-F08-09).

⚠️ Not yet confirmed (Q18): Input Audio — "khớp ≥80% âm tiết" xét trên toàn câu (17 âm tiết, cần ≥14) (ASSUMPTION A-F08-020, Q-beh-F08-10).

##### 3.3.1.2.4 Skip Reminder When the Phrase Was Said Within the Last 15 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the TPBVSK mandatory phrase was recognized 10 minutes ago |
| | When | The system detects a reminder trigger of the TPBVSK mandatory phrase |
| | Then | The SW shall not display the reminder card<br>The SW shall not record a mandatory event |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Mandatory phrase status = said (recognized 10 minutes ago) |
| | Audio | ASR text matched the phrase at 80% of its syllables 10 minutes ago |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; reminder trigger = repeat milestone or switch to a TPBVSK product |
| Output Data | State | Mandatory phrase status = said (unchanged) |
| | Audio | Unchanged — microphone remains active |
| | UI | No reminder card displayed |
| | Data | No new mandatory event recorded |
| Acceptance Criteria | | 1. The Guardian shall display 0 reminder cards when the phrase was recognized less than 15 minutes before the reminder trigger.<br>2. The Guardian shall record 0 new mandatory events at that trigger. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003; LD_DirectorClock_UC_003_SC_MAIN_001; LD_DirectorClock_UC_003_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh thời gian ghi nhận cuối với thời điểm kích hoạt, hoàn toàn trên RAM |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-GUARDIAN-MILESTONE, IF-UI-ALERT |

Business Rule: "Chưa ghi nhận trong 15 phút gần nhất" là điều kiện để nhắc; đã ghi nhận trong 15 phút thì cả mốc lặp lẫn đổi sản phẩm đều không nhắc (FR-LIVE-007).

##### 3.3.1.2.5 Record Missed Status When the Session Ends

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the blue reminder card is displayed |
| | When | The system detects that the session state changes to ENDED |
| | Then | The SW shall record one mandatory event with status missed for the TPBVSK mandatory phrase |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = reminded |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; last event of the phrase = reminded |
| Output Data | State | Session state = ENDED<br>Mandatory phrase status = missed |
| | Audio | Any |
| | UI | No new Guardian element displayed |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = missed) |
| Acceptance Criteria | | 1. Exactly 1 mandatory event with status missed shall be recorded for each phrase whose latest status is reminded when the session ends.<br>2. 0 mandatory events with status missed shall be recorded for a phrase whose latest status is said. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái mới nhất của từng câu bắt buộc nằm trong RAM; ghi một dòng Room khi phiên kết thúc |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>§7.1 mandatory_events: status {said, reminded, missed} |
| Interfaces | | IF-GUARDIAN-SESSION-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q19): Then/Output Data — `missed` ghi một lần khi phiên kết thúc cho câu có trạng thái mới nhất là `reminded`; §7.1 nêu `missed` nhưng không định nghĩa thời điểm ghi (ASSUMPTION A-F08-019, Q-spec-F08-09).

Business Rule: Sự kiện `said`/`reminded`/`missed` là dữ liệu cho "Độ phủ câu bắt buộc" của báo cáo sau live (FR-RPT-001, thuộc PostLiveReport) và của Rehearsal (FR-LIVE-017 phần MVP, thuộc LiveSessionLifecycle).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Remind When the Phrase Was Last Recognized Exactly 15 Minutes Ago

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the TPBVSK mandatory phrase was last recognized exactly 15 minutes ago |
| | When | The system detects that the 15-minute repeat milestone of the TPBVSK mandatory phrase is reached |
| | Then | The SW shall display the blue card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>The SW shall record one mandatory event with status reminded |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening<br>Mandatory phrase status = said (recognized exactly 15 minutes ago) |
| | Audio | ASR text matched the phrase at 80% of its syllables exactly 15 minutes ago |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables); last recognition = 15 minutes 0 seconds before the milestone |
| Output Data | State | Mandatory phrase status = reminded |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" = Blue `#60A5FA` with text `#000000`, displayed until the phrase is recognized or the session ends |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = reminded) |
| Acceptance Criteria | | 1. The reminder card shall appear within 1 second after the milestone when the last recognition is 15 minutes 0 seconds or more before the milestone.<br>2. The reminder card shall not appear when the last recognition is 14 minutes 59 seconds or less before the milestone.<br>3. Exactly 1 mandatory event with status reminded shall be recorded for the card. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003; LD_LivePrecheck_UC_002_SC_MAIN_001; LD_DirectorClock_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mốc lặp do đồng hồ đạo diễn phát; thẻ là thành phần UI chuẩn; cửa sổ 15 phút giữ trong RAM |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-DICT-RULES, IF-GUARDIAN-MILESTONE, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q20): Given/Acceptance Criteria — "15 phút gần nhất" là cửa sổ nửa mở: ghi nhận cách đúng 15 phút 0 giây nằm ngoài cửa sổ nên vẫn nhắc; SRS nguồn không nêu biên (ASSUMPTION A-F08-018, Q-spec-F08-08).

##### 3.3.1.3.2 Mark Said When 14 of 17 Syllables Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the blue reminder card is displayed |
| | When | The system receives an ASR partial result matching 14 of the 17 syllables of the TPBVSK mandatory phrase |
| | Then | The SW shall mark the reminder card with ✓<br>The SW shall record one mandatory event with status said |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = reminded |
| | Audio | ASR partial text matches 14 of the 17 syllables of the phrase (82.4%) |
| | UI | Screen = S10 (Live Mode); reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Mandatory phrase status = said |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card marked ✓ |
| | Data | One mandatory event recorded (phrase id, elapsed seconds, status = said) |
| Acceptance Criteria | | 1. The ✓ shall appear when at least 80% of the syllables match; 14 of 17 syllables (82.4%) is the smallest matching count that reaches 80%.<br>2. Exactly 1 mandatory event with status said shall be recorded. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng 80% là phép so sánh số học trên tỷ lệ âm tiết khớp do TextMatcher cung cấp |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q18): Input Audio — 80% của 17 âm tiết là 13,6 nên cần ≥14 âm tiết khớp (ASSUMPTION A-F08-020, Q-beh-F08-10).

##### 3.3.1.3.3 Keep Reminder When Only 13 of 17 Syllables Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session contains a product of the TPBVSK category <br>AND the blue reminder card is displayed |
| | When | The system receives an ASR partial result matching 13 of the 17 syllables of the TPBVSK mandatory phrase |
| | Then | The SW shall not mark the reminder card with ✓<br>The SW shall keep the reminder card displayed<br>The SW shall not record a mandatory event with status said |
| Input Data | State | Session state = LIVE<br>Mandatory phrase status = reminded |
| | Audio | ASR partial text matches 13 of the 17 syllables of the phrase (76.5%) |
| | UI | Screen = S10 (Live Mode); reminder card "Nhắc: hãy nói Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Mandatory phrase status = reminded (unchanged) |
| | Audio | Unchanged — microphone remains active |
| | UI | Reminder card remains displayed without ✓ |
| | Data | No mandatory event with status said recorded |
| Acceptance Criteria | | 1. The ✓ shall not appear when fewer than 80% of the syllables match (13 of 17 syllables = 76.5%).<br>2. The reminder card shall remain displayed until at least 14 of the 17 syllables match or the session ends.<br>3. 0 mandatory events with status said shall be recorded for this result. |
| Verification | | Test |
| Dependency | | LD_MandatoryPhrase_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng 80% là phép so sánh số học trên tỷ lệ âm tiết khớp do TextMatcher cung cấp |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (khớp ≥80% âm tiết) trong 15 phút gần nhất; thẻ xanh dương "Nhắc: hãy nói …"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-RESULT, IF-UI-ALERT, IF-LOCALDB |

⚠️ Not yet confirmed (Q18): Input Audio — 13 của 17 âm tiết (76,5%) chưa đạt 80% (ASSUMPTION A-F08-020, Q-beh-F08-10).

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Withhold Reminder While the Guardian Is Paused

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Guardian is paused <br>AND the session contains a product of the TPBVSK category |
| | When | The system detects that the 15-minute repeat milestone of the TPBVSK mandatory phrase is reached |
| | Then | The SW shall not display the reminder card<br>The SW shall not record a mandatory event |
| Input Data | State | Session state = FALLBACK or PAUSED_INTERRUPTED<br>Guardian state = Paused |
| | Audio | ASR not delivering text to the Guardian |
| | UI | Screen = S10 (Live Mode); no reminder card displayed |
| | Data | Mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; repeat interval = 15 minutes |
| Output Data | State | Guardian state = Paused (unchanged) |
| | Audio | ASR not delivering text to the Guardian |
| | UI | No reminder card displayed |
| | Data | No mandatory event recorded; the withheld milestone is not repeated at resume |
| Acceptance Criteria | | 1. The Guardian shall display 0 reminder cards while it is paused.<br>2. The Guardian shall record 0 mandatory events while it is paused. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_EXCEPTION_001; LD_GuardianAlert_UC_001_SC_EXCEPTION_002; LD_DirectorClock_UC_003_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — không có văn bản ASR thì không xác định được "chưa ghi nhận"; Guardian bỏ qua mốc khi đang tạm dừng |
| Source reference | | FR-LIVE-007: nhắc khi ASR chưa ghi nhận câu (cần ASR để đánh giá)<br>BR-008: câu bắt buộc TPBVSK<br>FR-LIVE-004: FALLBACK = không có ASR |
| Interfaces | | IF-GUARDIAN-MILESTONE, IF-GUARDIAN-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Then — nhắc câu bắt buộc cũng tạm dừng khi không có ASR vì không xác định được "chưa ghi nhận" (ASSUMPTION A-F08-006, Q-beh-F08-01).

⚠️ Not yet confirmed (Q9): Output Data — mốc bị chặn lúc tạm dừng không được nhắc bù khi quay về LIVE; lần kích hoạt kế tiếp áp dụng bình thường (ASSUMPTION A-F08-009, Q-beh-F08-04).

Business Rule: Câu bắt buộc vẫn nằm trong kịch bản (FR-PRE-003, FR-AI-003) nên người dùng vẫn đọc được khi ở FALLBACK.

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Guardian Alert Latency

| ID | LD_NFR_PERFORMANCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall raise a Guardian alert (red border, vibration and banner for severity 3; banner for severity 2) within 300 ms (p95) after an ASR partial result containing a prohibited phrase is received, with the session in LIVE state, measured by timestamp logs on the 5 reference devices. |
| Acceptance Criteria | 1. The time from partial-result receipt to the first alert frame shall be 300 ms or less at the 95th percentile on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet), from at least 200 alert events per device.<br>2. The measurement shall use an effective rule index of at least 300 terms. |
| Verification | Test |
| Source reference | NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95), log thời điểm trên 5 thiết bị tham chiếu<br>AC-LIVE-006: trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung, banner gợi ý thay thế<br>FR-LIVE-005: cảnh báo trong ≤300ms từ lúc nhận partial |
| Priority | Critical |

⚠️ Not yet confirmed (Q21): Acceptance Criteria 1 và 2 — p95 tính riêng từng máy, ≥200 sự kiện cảnh báo mỗi máy và chỉ mục ≥300 mục luật là giả định của agent; nguồn chỉ nêu "log thời điểm trên 5 thiết bị tham chiếu" (ASSUMPTION A-F08-021, Q-beh-F08-11).

⚠️ Not yet confirmed (Q4): Description và Acceptance Criteria 1 — mốc bắt đầu đo là lúc Guardian nhận partial (FR-LIVE-005, NFR-PERF-001); AC-LIVE-006 viết "khi người nói" và không nêu mốc đầu ASR (ASSUMPTION A-F08-001, Q-spec-F08-01).

Business Rule: Ngân sách 300 ms chỉ đo đoạn từ lúc Guardian nhận partial đến lúc cảnh báo hiện; độ trễ của ASR không nằm trong ngân sách. Số lần nhấp nháy, thời lượng banner và cửa sổ không báo lặp là tham số hành vi nên nằm ở Acceptance Criteria của scenario (LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_002_SC_MAIN_001) chứ không thành NFR.

Ghi chú phạm vi: NFR-ACC-001 (độ chính xác của so khớp: recall ≥85%, precision ≥90% trên 200 câu ghi âm) thuộc TextMatcher theo registry, dù nguồn có chữ "Guardian"; NFR-PERF-002 (cuộn teleprompter) thuộc LiveTeleprompter.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Guardian chỉ phản ứng với trạng thái phiên: tạm dừng ở FALLBACK và PAUSED_INTERRUPTED, tiếp tục khi quay về LIVE (xem LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_002 và LD_GuardianAlert_UC_001_SC_ALTERNATE_005).

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): BR-004 (không lưu âm thanh và transcript; sự kiện vi phạm chỉ lưu cụm khớp) và NFR-PRIV-001, NFR-PRIV-002 thuộc AccountPrivacy theo registry; Guardian thực hiện BR-004 qua Acceptance Criteria của LD_GuardianAlert_UC_001_SC_MAIN_001 và bảng 5.4.3. NFR-SEC-001, NFR-SEC-002 và NFR-SEC-003 không liên quan vì Guardian không gọi mạng.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1, nhấp nháy ≤3 lần/giây) và NFR-USE-001 thuộc AppSettings theo registry. Giới hạn nhấp nháy ≤3 lần/giây và các màu của banner, thẻ nhắc được nêu ở Acceptance Criteria của LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001 và LD_MandatoryPhrase_UC_001_SC_MAIN_001 (nguồn FR-LIVE-006, FR-LIVE-007); Đã chốt (PROP-01/B0): banner severity 3 là chữ `#FFFFFF` (21,00:1) trên nền `#000000` có khung `#DC2626` (thành phần không phải chữ, 4,35:1, đạt ngưỡng 3:1), không có chữ nằm trên nền `#DC2626`; banner vàng `#000000` trên `#FBBF24` (12,58:1) và thẻ nhắc `#000000` trên `#60A5FA` (8,26:1) giữ nguyên.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Nguồn không nêu ngân sách RAM cho chỉ mục luật nên không viết NFR (PD-07, PD-08); xem bảng 5.4.1.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 Vibration Motor (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_003,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_004,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_008,<br>LD_GuardianAlert_UC_001_SC_EXCEPTION_003,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_002_SC_EDGE_001 |
| HW Element | Vibration Motor |
| Impact Type | Usage |
| Impact Description | The SW shall use the Vibration Motor to vibrate the device with a one-shot pulse of the chosen level (200 ms at the default level "Vừa") when a severity 3 alert is raised and the vibration setting is ON, and shall not use it when the setting is OFF. |
| Severity | Low |
| Risk | The vibration may be picked up by the built-in microphone and be recognized as speech - because the pulse is produced while the microphone is capturing the LIVE session. |

### 5.1.2 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_003,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_004,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_005,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_006,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_007,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_008,<br>LD_GuardianAlert_UC_001_SC_EXCEPTION_003,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_002_SC_EDGE_001 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to complete the prohibited-phrase lookup and the alert dispatch within 300 ms (p95) after each ASR partial result is received. |
| Severity | High |
| Risk | The alert may exceed 300 ms (p95) on a throttled device - because the lookup competes for the SoC with the ASR engine and the screen rendering while the session runs. |

## 5.2 Operating System Impact
No impact identified. The Guardian works on the text delivered by the ASR engine and draws only app UI; the foreground microphone service and audio focus belong to LiveSessionLifecycle (Out of Scope in section 2.2).

## 5.3 Communication Impact
No impact identified. The Guardian runs fully on the device and sends no network request (see LD_GuardianAlert_UC_001_SC_ALTERNATE_004).

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_005,<br>LD_GuardianAlert_UC_002_SC_MAIN_001,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_002,<br>LD_GuardianAlert_UC_002_SC_EDGE_001,<br>LD_GuardianAlert_UC_002_SC_EDGE_002,<hr>LD_MandatoryPhrase_UC_001_SC_MAIN_001,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004,<br>LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the effective rule index, the time of the last alert of each term and the time of the last recognition of each mandatory phrase for the whole LIVE session. |
| Severity | Low |
| Risk | None identified. The held data only serves the lookups described in these scenarios: the effective rules and two time values per term or phrase. |

### 5.4.2 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_002,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_003,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_004,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_006,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_007,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_008,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_002_SC_EDGE_001,<hr>LD_MandatoryPhrase_UC_001_SC_MAIN_001,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003,<br>LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005,<br>LD_MandatoryPhrase_UC_001_SC_EDGE_001,<br>LD_MandatoryPhrase_UC_001_SC_EDGE_002 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to persist each violation event and each mandatory event at the moment it is recorded. |
| Severity | Low |
| Risk | A recorded event may be lost - because the process can be killed before the write completes while the session is still running. |

### 5.4.3 Room (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_002,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_003,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_004,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_006,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_007,<br>LD_GuardianAlert_UC_001_SC_ALTERNATE_008,<br>LD_GuardianAlert_UC_002_SC_ALTERNATE_001,<br>LD_GuardianAlert_UC_002_SC_EDGE_001 |
| Resource Type | Room |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Room database to store in each violation event only the term id, the severity, the elapsed time in seconds and the matched phrase, with no audio and no transcript. |
| Severity | High |
| Risk | Spoken content beyond the matched phrase may remain on the device - because the event is written from ASR text that contains the whole utterance. |

### 5.4.4 Internal storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_EXCEPTION_003 |
| Resource Type | Internal storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the internal storage (app-private files) to keep for 30 days the technical log entry written when a violation event cannot be stored. |
| Severity | Low |
| Risk | None identified. The entry is written only on the failed-write path of the scenario. |

⚠️ Not yet confirmed (Q10): 5.4.4 — nội dung và thời hạn của dòng log kỹ thuật khi ghi sự kiện thất bại là giả định đã nêu ở scenario (ASSUMPTION A-F08-014, Q-beh-F08-07).

Note: Các scenario không có mục nào ở section 5 vì không dùng thêm tài nguyên (chỉ đổi cờ tạm dừng hoặc không có hành động): LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_002, LD_MandatoryPhrase_UC_001_SC_EDGE_003, LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 (lý do ghi ở Q&A part của function).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-005 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_003, LD_GuardianAlert_UC_001_SC_ALTERNATE_004, LD_GuardianAlert_UC_001_SC_ALTERNATE_005, LD_GuardianAlert_UC_001_SC_ALTERNATE_007, LD_GuardianAlert_UC_001_SC_ALTERNATE_008, LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_002, LD_GuardianAlert_UC_001_SC_EXCEPTION_003, LD_GuardianAlert_UC_002_SC_MAIN_001, LD_GuardianAlert_UC_002_SC_ALTERNATE_001, LD_GuardianAlert_UC_002_SC_EDGE_001 |
| FR-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_003, LD_GuardianAlert_UC_001_SC_ALTERNATE_004, LD_GuardianAlert_UC_001_SC_ALTERNATE_006, LD_GuardianAlert_UC_001_SC_ALTERNATE_007, LD_GuardianAlert_UC_001_SC_ALTERNATE_008, LD_GuardianAlert_UC_001_SC_EXCEPTION_003, LD_GuardianAlert_UC_002_SC_ALTERNATE_001, LD_GuardianAlert_UC_002_SC_EDGE_001 |
| FR-LIVE-007 | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005, LD_MandatoryPhrase_UC_001_SC_EDGE_001, LD_MandatoryPhrase_UC_001_SC_EDGE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_003, LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 |
| AC-LIVE-006 | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| BR-008 | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005, LD_MandatoryPhrase_UC_001_SC_EDGE_001, LD_MandatoryPhrase_UC_001_SC_EDGE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_003, LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 |
| NFR-PERF-001 | LD_NFR_PERFORMANCE_001, LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_003, LD_GuardianAlert_UC_001_SC_ALTERNATE_004, LD_GuardianAlert_UC_001_SC_ALTERNATE_005, LD_GuardianAlert_UC_001_SC_ALTERNATE_006, LD_GuardianAlert_UC_001_SC_ALTERNATE_007, LD_GuardianAlert_UC_001_SC_ALTERNATE_008, LD_GuardianAlert_UC_001_SC_EXCEPTION_003, LD_GuardianAlert_UC_002_SC_ALTERNATE_001, LD_GuardianAlert_UC_002_SC_EDGE_001 |
| RK-1 | Deferred-Risk (PD-08) — ASR tiếng Việt kém; giảm thiểu nằm ở yêu cầu khác (FR-LIVE-004, NFR-REL-002); phản ứng của Guardian khi mất ASR xem LD_GuardianAlert_UC_001_SC_EXCEPTION_001 và LD_GuardianAlert_UC_001_SC_EXCEPTION_002; không viết scenario riêng cho rủi ro |
| RK-3 | Deferred-Risk (PD-08) — báo động giả; đã có BR-007 (TextMatcher); Guardian chỉ trích kết quả khớp, xem LD_GuardianAlert_UC_002_SC_ALTERNATE_002 và LD_GuardianAlert_UC_002_SC_EDGE_002; không viết scenario riêng cho rủi ro |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; Guardian chỉ nhắc và gợi ý (xem 2.2); không viết scenario riêng cho rủi ro |
| PROP-01/B0 (Đổi nguồn: bảng màu §6; banner severity 3 giữ nguyên) | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| PROP-01/B5 (Release P2) | LD_GuardianAlert_UC_001_SC_ALTERNATE_006 |
| PROP-01/C2 (Release P2) | LD_GuardianAlert_UC_001_SC_ALTERNATE_007, LD_GuardianAlert_UC_001_SC_ALTERNATE_008 |
