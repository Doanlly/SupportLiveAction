# LD
Software Requirement Specification — PostLiveReport

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (3 UC, 23 scenario, 2 NFR phụ) | Viết đầy đủ function F11 PostLiveReport theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): C2 (phát hành P2) thêm LD_ReportSummary_UC_001_SC_ALTERNATE_004 và LD_ReportSummary_UC_001_SC_ALTERNATE_005, sự kiện của từ khóa riêng trong báo cáo (tính vào số vi phạm theo mức người dùng chọn, hiện trong top 3 kèm nhãn "từ do bạn thêm" và không có gợi ý thay thế, không nói đây là vi phạm pháp lý, chỉ ở máy). A1 (chế độ khách) chỉ kiểm: F11 không nhắc đăng nhập và chạy hoàn toàn cục bộ nên không sửa. 3 UC giữ nguyên, 25 scenario (2 mới), 2 NFR phụ giữ nguyên. Cập nhật 1.2, 1.3, 1.4, 2.2, 3.1 (thêm Condition 21, làm rõ Condition 7), ghi chú Q6, 5.4.1 và 6. UC và scenario có sẵn không đổi ID và không đổi hành vi. Giả định mới: A-F11-019 và A-F11-020. | Áp dụng gói đề xuất PROP-01 đã được chủ dự án duyệt | Claude | - | - |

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
  - [3.2 ReportSummary](#32-reportsummary)
    - [3.2.1 ReportSummary – Generate Post-Live Report](#321-reportsummary--generate-post-live-report)
    - [3.2.2 ReportSummary – Show Execution Rate and Delivery Coverage](#322-reportsummary--show-execution-rate-and-delivery-coverage)
  - [3.3 ReportHistory](#33-reporthistory)
    - [3.3.1 ReportHistory – Review Session History and Violation Trend](#331-reporthistory--review-session-history-and-violation-trend)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Post-Live Report Creation Latency](#411-post-live-report-creation-latency)
    - [4.1.2 History and Trend Display Latency](#412-history-and-trend-display-latency)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 CPU (SoC compute) (Constraint)](#511-cpu-soc-compute-constraint)
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Room (Usage)](#541-room-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **PostLiveReport** (báo cáo sau live) của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của báo cáo sau live trên màn hình S11 (Báo cáo): khi phiên live đã kết thúc (ENDED) ứng dụng tạo báo cáo từ các bản ghi lưu trên thiết bị và chuyển phiên sang REPORTED; báo cáo cho biết thời lượng thực tế so với mục tiêu, tổng vi phạm theo mức, top 3 từ vi phạm kèm gợi ý thay thế, Execution Rate, số block được trình bày và độ phủ câu bắt buộc, kèm tuyên bố miễn trừ; người dùng xem lại lịch sử phiên và xu hướng vi phạm qua các phiên. Nội dung được trình bày dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-RPT-001, FR-RPT-003 và BR-005 (tuyên bố miễn trừ trong báo cáo). Module đích: `ui` và `core`. Màn hình: S11. Feature: `ReportSummary`, `ReportHistory`.

Chỉ trích dẫn (thuộc function khác hoặc thông tin tham chiếu): FR-RPT-002 (gợi ý cải thiện bằng AI, P2 — hoãn, xem Section 6), BG-1 và BG-2 (KPI tham chiếu: giảm ≥40% số lần vi phạm/giờ giữa phiên thứ 1 và phiên thứ 5; ≥60% phiên có tỷ lệ hoàn thành mốc ≥70% — đo bằng telemetry ẩn danh, không phải hành vi của báo cáo), BR-004 và FR-SET-002 (không lưu âm thanh và transcript; chỉ lưu sự kiện vi phạm; thuộc AccountPrivacy), FR-LIVE-006 và FR-LIVE-005 (ghi sự kiện vi phạm; thuộc LiveGuardian), FR-LIVE-007 (ghi sự kiện câu bắt buộc; thuộc LiveGuardian), FR-LIVE-009 (ghi kết quả "Xong"/"Bỏ qua"; thuộc LiveDirectorClock), BR-003 (phân tầng Free/Pro; thuộc BillingEntitlement), §5.2 (trạng thái phiên; thuộc LiveSessionLifecycle), §7.1 (`violation_events`, `mandatory_events`, `live_sessions.execution_rate`) và §7.2 (sự kiện vi phạm giữ 12 tháng). Phụ lục A và B chỉ là dữ liệu minh họa (không tạo nội dung từ điển, theo `DICTIONARY_RULES.md`).

Báo cáo cơ bản có ở cả gói Free và Pro (§10.1 chỉ đặt "báo cáo AI" ở Pro, P2). Báo cáo chỉ thống kê và gợi ý; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005, quy tắc trung thực PD-05).

Mở rộng đã duyệt (PROP-01, chủ dự án duyệt 2026-12-14; phát hành P2, không thuộc MVP): (C2) sự kiện của từ khóa riêng do người dùng thêm (do LiveGuardian ghi cục bộ) có mặt trong báo cáo: tính vào số vi phạm theo mức người dùng chọn, hiện trong top 3 kèm nhãn "từ do bạn thêm", không có gợi ý thay thế và không nói đây là vi phạm pháp lý; chỉ ở máy, báo cáo không gửi gì lên máy chủ (LD_ReportSummary_UC_001_SC_ALTERNATE_004, LD_ReportSummary_UC_001_SC_ALTERNATE_005).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Báo cáo | Màn hình S11 tổng hợp kết quả một phiên live đã kết thúc, tính từ các bản ghi lưu trên thiết bị |
| ENDED / REPORTED | Trạng thái phiên (§5.2): ENDED = live đã kết thúc, chưa tạo báo cáo; REPORTED = đã tạo báo cáo |
| Sự kiện vi phạm | Bản ghi `violation_events` của một lần báo: mã mục, severity, thời điểm (giây), cụm khớp; không có âm thanh hay transcript |
| Sự kiện câu bắt buộc | Bản ghi `mandatory_events` với trạng thái `said`, `reminded` hoặc `missed` |
| Mốc (milestone) | Dòng `timeline_items` không lặp (`repeat_every_sec` rỗng) được đồng hồ đạo diễn thông báo bằng banner trong live |
| Kết quả mốc | Bản ghi do DirectorClock lưu khi người dùng bấm "Xong" hoặc "Bỏ qua", kèm số giây đã trôi qua lúc bấm; mốc không trả lời không có bản ghi |
| Mốc chưa trả lời | Mốc đã thông báo nhưng người dùng không bấm "Xong" hay "Bỏ qua" (banner bị mốc kế thay) |
| Đúng hạn | Bấm "Xong" trong khoảng ±2 phút (±120 giây) quanh giờ của mốc (FR-RPT-001) |
| Execution Rate | Số mốc "Xong" đúng hạn chia tổng số mốc; lưu ở `live_sessions.execution_rate` dạng tỷ lệ 0 đến 1, hiển thị dạng phần trăm |
| Block được trình bày | Block có ít nhất 80% số câu đã được trình bày (con trỏ đọc đã đi qua) trong live |
| Độ phủ câu bắt buộc | Số câu bắt buộc có ít nhất một sự kiện `said` chia số câu bắt buộc có sự kiện của phiên |
| Top 3 từ vi phạm | 3 mục có nhiều sự kiện vi phạm nhất trong phiên: mục từ điển kèm gợi ý thay thế; từ phát hành P2, mục từ khóa riêng của người dùng kèm nhãn "từ do bạn thêm" và không có gợi ý thay thế (PROP-01/C2) |
| Từ khóa riêng (personal keyword) | Cụm do người dùng tự thêm để tránh nói (PROP-01/C2, P2), kèm mức 1–3 (mặc định 2); lưu cục bộ theo chủ và không rời máy; không phải mục từ điển nên không có gợi ý thay thế. Sự kiện của nó trong `violation_events` có `term_id` là mã cục bộ và severity bằng mức đã chọn |
| Xu hướng vi phạm | Chuỗi số lần vi phạm mỗi giờ của các phiên theo thứ tự thời gian (số lần vi phạm chia số giờ thực tế) |
| Tuyên bố miễn trừ | Câu của BR-005 phải hiện trong báo cáo, nguyên văn |
| p95 | Phân vị thứ 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/PostLiveReport_QA.md` |
| 4 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Chủ dự án duyệt 2026-12-14; mục C2 (từ khóa riêng) làm thêm 2 scenario cho PostLiveReport |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario: 3.2 ReportSummary (2 UC: tạo báo cáo; Execution Rate, block và độ phủ) và 3.3 ReportHistory (1 UC: lịch sử và xu hướng).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của PostLiveReport: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. Báo cáo chạy hoàn toàn trên thiết bị từ các bản ghi cục bộ, không cần mạng. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with PostLiveReport |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Mở báo cáo sau live, mở lịch sử, chạm một phiên trong lịch sử, bấm thử lại khi đọc lỗi |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S11: báo cáo, tuyên bố miễn trừ, lịch sử và xu hướng, thông báo lỗi |
| EXT-DICT | Từ điển cục bộ có phiên bản (SQLite/Room + chỉ mục trong bộ nhớ) | Data store | Cấp cụm từ và gợi ý thay thế của một mục theo mã mục (§7.1 `banned_terms`) |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) của phiên, kịch bản, sản phẩm, sự kiện | Data store | Cấp `live_sessions`, `violation_events`, `mandatory_events`, `timeline_items`, kết quả mốc và tiến độ trình bày kịch bản; nhận `execution_rate` và trạng thái REPORTED |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle; phát LIVE/FALLBACK/PAUSED_*/ENDED/RECOVERABLE) | Internal service | Phát trạng thái ENDED khi live kết thúc; nhận chuyển ENDED → REPORTED |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock; phát mốc timeline, mốc lặp, mốc đổi sản phẩm) | Internal service | Đã ghi kết quả mốc "Xong"/"Bỏ qua" trong live; báo cáo chỉ đọc |
| EXT-LIVE-ENGINE | Live engine (điều phối phiên Live: ASR, matcher, đồng hồ, trạng thái) | Internal service | Đã ghi sự kiện vi phạm, sự kiện câu bắt buộc và tiến độ trình bày kịch bản trong live; báo cáo chỉ đọc |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-REPORT-INPUT | Người dùng → S11 | mở S11 sau live, mở lịch sử, chạm một phiên, bấm thử lại | Hành động của người dùng trên S11 |
| IF-REPORT-UI | Báo cáo → S11 | các phần của báo cáo, tuyên bố miễn trừ, danh sách lịch sử, xu hướng, thông báo lỗi | Hiển thị trên S11 |
| IF-REPORT-SESSION | Báo cáo ↔ trạng thái phiên | đọc ENDED; yêu cầu chuyển ENDED → REPORTED | Chuyển trạng thái phiên khi tạo báo cáo |
| IF-DICT-RULES | Dict → matcher/UI | danh sách luật hiệu lực của phiên (BR-001); ở đây báo cáo đọc cụm từ và gợi ý thay thế theo mã mục | Tra gợi ý thay thế |
| IF-LOCALDB | core ↔ Room | đọc/ghi thực thể §7.1 | Offline-first; đọc bản ghi của phiên, ghi `execution_rate` và trạng thái |

## 2.2 SW Boundary
**In Scope**
- Tạo báo cáo khi phiên ENDED và chuyển ENDED → REPORTED; hiển thị thời lượng thực tế so với mục tiêu, tổng vi phạm theo mức, top 3 từ vi phạm kèm gợi ý thay thế (FR-RPT-001).
- Tính và hiển thị Execution Rate, số block được trình bày ≥80% số câu và độ phủ câu bắt buộc; lưu `live_sessions.execution_rate` (FR-RPT-001, FR-LIVE-009 chỉ trích).
- Hiển thị tuyên bố miễn trừ nguyên văn trong báo cáo (BR-005).
- Lịch sử phiên và xu hướng vi phạm qua các phiên; mở lại báo cáo của một phiên đã qua (FR-RPT-003).
- Chạy hoàn toàn trên thiết bị, không cần mạng; chỉ đọc sự kiện vi phạm (cụm khớp), không đọc transcript hay âm thanh (BR-004 chỉ trích).
- (Phát hành P2, PROP-01/C2) Đưa sự kiện của từ khóa riêng của người dùng vào báo cáo: tính vào số vi phạm theo mức đã chọn, hiện trong top 3 kèm nhãn "từ do bạn thêm", không có gợi ý thay thế, không nói đây là vi phạm pháp lý; chỉ ở máy (LD_ReportSummary_UC_001_SC_ALTERNATE_004, LD_ReportSummary_UC_001_SC_ALTERNATE_005).

**Out of Scope**
- Gợi ý cải thiện bằng AI (FR-RPT-002) — P2, `Deferred (P2)`; không viết scenario (xem Section 6).
- Ghi sự kiện vi phạm, sự kiện câu bắt buộc, kết quả mốc và tiến độ trình bày kịch bản trong live — chức năng LiveGuardian, LiveDirectorClock, LiveTeleprompter và LiveSessionLifecycle; báo cáo chỉ đọc.
- Thêm, sửa, xóa từ khóa riêng (S12) — chức năng AppSettings; hợp nhất từ khóa riêng vào luật hiệu lực — chức năng TextMatcher; ghi sự kiện của từ khóa riêng trong live — chức năng LiveGuardian (PROP-01/C2); báo cáo chỉ đọc.
- Chuyển LIVE → ENDED, đóng phiên, khôi phục sau crash, checkpoint (FR-LIVE-015) — chức năng LiveSessionLifecycle.
- Tuyên bố miễn trừ trong onboarding (BR-005) — chức năng AccountPrivacy; xóa dữ liệu hết hạn giữ 12 tháng, đồng bộ offline-first và telemetry KPI BG-1/BG-2 (§7.2, §12) — chức năng AccountPrivacy.
- Danh sách phiên S03, tạo/nhân bản/xóa phiên (FR-SES-001..003) — chức năng SessionSetup.
- Rehearsal mode và chấm điểm (FR-LIVE-017) — chức năng LiveSessionLifecycle.
- Xuất, chia sẻ, in báo cáo và biểu đồ thiết kế chi tiết: nguồn không nêu; không có trong phạm vi.
- Cỡ chữ, tương phản, TalkBack (FR-SET-001, NFR-A11Y-001) — chức năng AppSettings.

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). PostLiveReport hoạt động khi phiên ở `ENDED` (tạo báo cáo) và `REPORTED` (xem lại). Nguồn chỉ ghi "ENDED → REPORTED: tạo báo cáo" nên SRS này hiểu là báo cáo tự được tạo khi S11 mở cho một phiên ENDED (xem Q1).

#### State Machine: SM_REPORT_MODES — Chế độ vận hành liên quan
Initial: ENDED · Final: REPORTED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ENDED | S11 được mở cho phiên (sau khi live kết thúc, hoặc từ lịch sử) | đọc được bản ghi của phiên | REPORTED | Tạo báo cáo, lưu `execution_rate`, hiển thị báo cáo | §5.2 "tạo báo cáo"; xem Q1 |
| 2 | ENDED | S11 được mở cho phiên | không đọc được bản ghi của phiên | ENDED | Hiện thông báo lỗi và nút thử lại; không tạo báo cáo | Xem LD_ReportSummary_UC_001_SC_EXCEPTION_002 |
| 3 | ENDED | người dùng bấm thử lại | đọc được bản ghi của phiên | REPORTED | Tạo báo cáo như dòng 1 | |
| 4 | REPORTED | người dùng mở báo cáo của phiên từ lịch sử | — | REPORTED | Hiển thị lại báo cáo từ bản ghi đã lưu; không đổi trạng thái | FR-RPT-003 |

⚠️ Not yet confirmed (Q1): T-STM dòng 1 — nguồn chỉ ghi "ENDED → REPORTED: tạo báo cáo", không nói ai kích hoạt và khi nào; giả định báo cáo tự tạo khi S11 mở cho phiên ENDED (luồng S10 → S11, hoặc từ lịch sử cho phiên chưa có báo cáo) và phiên sang REPORTED khi báo cáo đã dựng xong (ASSUMPTION A-F11-001, Q-spec-F11-01).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in ENDED state | Session state = ENDED; the live session has finished (by the user or by the 30-minute Free limit) and the report of the session is not created yet. |
| 2 | The session is in REPORTED state | Session state = REPORTED; the report of the session was created. |
| 3 | The device is offline | No network connectivity is available. |
| 4 | the session has recorded violation events | The session has at least one `violation_events` row (term id, severity, `at_seconds`, matched text). |
| 5 | the session has recorded violation events of severity 1, 2 and 3 | The session has `violation_events` rows of each severity 1, 2 and 3 (Pro dictionary, BR-003). |
| 6 | the session has recorded no violation event | The session has 0 `violation_events` rows. |
| 7 | the term of a violation event is not in the local dictionary | The `term_id` of at least one `violation_events` row has no entry in the local dictionary (`banned_terms`), so only the matched text is known. A row whose `term_id` is the local code of a personal keyword (Condition 21) is not covered by this condition. |
| 8 | the local database cannot be read | A read of the stored records of the session fails, for example because the storage is corrupted or unavailable. |
| 9 | the session has results for its milestones | The timeline of the session contains non-repeating milestones announced during the live session; each has a recorded result ("Xong" or "Bỏ qua" with the elapsed seconds of the tap), or no result when it stayed unanswered (FR-LIVE-009). |
| 10 | the session ended before some milestones were reached | The timeline of the session contains non-repeating milestones whose time is later than the actual duration of the session; they were never announced. |
| 11 | the session has no milestone | The timeline of the session contains no non-repeating milestone. |
| 12 | the session has a script with recorded progress | The session has a script of at least one block and the number of sentences presented during the live session is recorded. |
| 13 | the session has mandatory phrase events | The session has at least one `mandatory_events` row (status said, reminded or missed). |
| 14 | the session has no mandatory phrase event | The session has 0 `mandatory_events` rows. |
| 15 | The user has the Free plan | Entitlement = Free (BR-003). |
| 16 | The user has several reported sessions | The user has at least 2 sessions in REPORTED state on the device. |
| 17 | The user has one reported session | The user has exactly 1 session that has ended on the device, in REPORTED state. |
| 18 | the history view is displayed | The history view of the sessions that have ended is displayed on S11. |
| 19 | a reported session ended more than 12 months ago | The user has a session in REPORTED state whose `ended_at` is more than 12 months before the current date, so its violation events are past the 12-month retention (§7.2). |
| 20 | a reported session has an actual duration of 0 seconds | The user has a session in REPORTED state whose `actual_seconds` = 0. |
| 21 | the session has recorded violation events of a personal keyword | The session has at least one `violation_events` row whose `term_id` is the local code of a personal keyword of the user (PROP-01/C2, release P2), not a dictionary term code; the row holds the level chosen by the user as its severity (1, 2 or 3; default 2) and the matched text, and no dictionary entry or suggested replacement exists for it. |

## 3.2 ReportSummary
Description: Tạo báo cáo sau live từ các bản ghi lưu trên thiết bị khi phiên đã kết thúc: thời lượng thực tế so với mục tiêu, tổng vi phạm theo mức, top 3 từ vi phạm kèm gợi ý thay thế và tuyên bố miễn trừ (UC_001); Execution Rate, số block được trình bày và độ phủ câu bắt buộc (UC_002). Các cụm "cam kết 100%", "trị dứt điểm", "thay thuốc", "chuyển khoản", "tốt nhất" và các câu bắt buộc dưới đây là dữ liệu minh họa theo Phụ lục A và B, không phải nội dung từ điển.

### 3.2.1 ReportSummary – Generate Post-Live Report
ID: LD_ReportSummary_UC_001<br>
Description: The SW shall create the post-live report of a session that has ended from the records stored on the device, showing the actual duration against the target duration, the number of violations by severity, the 3 most frequent violated terms with their suggested replacements and the disclaimer of BR-005, and shall set the session state to REPORTED.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Create the Report When the Live Session Has Ended

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall read the stored records of the session on the device<br>The SW shall display the actual duration 64:30 against the target duration 60:00<br>The SW shall display the number of violation events of severity 1, severity 2 and severity 3 and their total<br>The SW shall display the 3 violated terms with the most events, each with its number of events and its suggested replacement<br>The SW shall display the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `planned_minutes` = 60 (3,600 seconds); `actual_seconds` = 3,870; 10 violation events of severity 3: "cam kết 100%" 4 events, "trị dứt điểm" 3 events, "thay thuốc" 2 events, "chuyển khoản" 1 event; replacements "nhiều khách phản hồi tích cực", "hỗ trợ cải thiện", "hỗ trợ sức khỏe", "bấm giỏ hàng để đặt" |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): actual duration "64:30", target duration "60:00", difference "+04:30"; severity 1 = 0, severity 2 = 0, severity 3 = 10, total 10; top 3 terms "cam kết 100%" (4) → "nhiều khách phản hồi tích cực", "trị dứt điểm" (3) → "hỗ trợ cải thiện", "thay thuốc" (2) → "hỗ trợ sức khỏe"; the disclaimer text |
| | Data | `live_sessions.status` = REPORTED; the `violation_events` rows are unchanged (read only); no network request sent |
| Acceptance Criteria | | 1. The report shall display the actual duration 64:30 and the target duration 60:00, accurate to 1 second.<br>2. The report shall display the counts severity 1 = 0, severity 2 = 0 and severity 3 = 10, and the total 10 equal to the sum of the 3 counts.<br>3. The report shall list exactly 3 terms in the order "cam kết 100%" (4), "trị dứt điểm" (3), "thay thuốc" (2), each with its suggested replacement; the term "chuyển khoản" (1) shall not be listed.<br>4. The report shall display the disclaimer verbatim: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>5. The session state shall be REPORTED after the report is displayed.<br>6. The report shall be displayed within 2,000 ms (p95) after S11 opens, with 0 network requests and 0 transcript or audio records read. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_GuardianAlert_UC_002_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_211 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tất cả số liệu là phép đếm trên bản ghi cục bộ của một phiên; không cần mạng |
| Source reference | | FR-RPT-001: Báo cáo gồm: thời lượng thực tế so với mục tiêu; tổng vi phạm theo mức; top 3 từ vi phạm kèm gợi ý thay thế<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>BR-004: Không lưu âm thanh dưới mọi hình thức<br>FR-SET-002: Chế độ riêng tư: chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ)<br>Phụ lục A: "cam kết 100%", "trị dứt điểm" severity 3 và gợi ý thay thế<br>§5.2: ENDED → REPORTED: tạo báo cáo |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q1): When/Output State — báo cáo tự tạo khi S11 mở cho phiên ENDED và phiên sang REPORTED khi báo cáo dựng xong (ASSUMPTION A-F11-001, Q-spec-F11-01).

⚠️ Not yet confirmed (Q2): Then/Output UI — "thời lượng thực tế so với mục tiêu" được hiển thị là hai giá trị `actual_seconds` và `planned_minutes` × 60 dạng mm:ss (số phút có thể vượt 59, giống đồng hồ đạo diễn) cùng chênh lệch có dấu; nguồn không nêu định dạng (ASSUMPTION A-F11-002, Q-spec-F11-02).

⚠️ Not yet confirmed (Q3): Then/Acceptance Criteria 2–3 — số lượng đếm theo số sự kiện đã lưu (một lần báo = một sự kiện); "top 3 từ vi phạm" là 3 mục từ điển (theo mã mục) có nhiều sự kiện nhất, nhãn là cụm của mục từ điển và gợi ý thay thế lấy từ mục đó (ASSUMPTION A-F11-003, Q-spec-F11-03).

⚠️ Not yet confirmed (Q4): Then/Acceptance Criteria 4 — tuyên bố miễn trừ BR-005 hiện ở mọi lần hiển thị báo cáo (kể cả xem lại từ lịch sử); báo cáo không có câu nào khẳng định phiên tuân thủ (ASSUMPTION A-F11-004, Q-spec-F11-04).

⚠️ Not yet confirmed (Q5): Acceptance Criteria 6 — ngân sách 2,000 ms (p95) là số của agent; nguồn không nêu (ASSUMPTION A-F11-015, Q-beh-F11-04).

Business Rule: Báo cáo chỉ đọc các bản ghi cục bộ do live engine ghi (violation_events lưu cụm khớp, không có transcript). Một lần báo là một sự kiện: lần khớp bị chặn trong 10 giây không được ghi (xem LD_GuardianAlert_UC_002_SC_MAIN_001), nên số trong báo cáo là số lần báo. Sự kiện không ghi được (xem LD_GuardianAlert_UC_001_SC_EXCEPTION_003) không có trong báo cáo. Báo cáo chỉ nhắc và gợi ý, không khẳng định tuân thủ (BR-005, PD-05).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Count Violations of Severity 1, 2 and 3 Separately

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events of severity 1, 2 and 3 |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall display the number of violation events of severity 1, severity 2 and severity 3 separately<br>The SW shall display the total as the sum of the 3 numbers<br>The SW shall display the 3 violated terms with the most events across all severities, each with its suggested replacement<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `planned_minutes` = 90; `actual_seconds` = 5,400; 2 events of one severity 1 term of the dictionary; 3 events of the severity 2 term "tốt nhất" (replacement "được nhiều khách yêu thích"); 4 events of the severity 3 term "cam kết 100%" (replacement "nhiều khách phản hồi tích cực") |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): severity 1 = 2, severity 2 = 3, severity 3 = 4, total 9; actual duration "90:00" against target "90:00", difference "+00:00"; top 3 terms "cam kết 100%" (4), "tốt nhất" (3) and the severity 1 term (2), each with its replacement |
| | Data | `live_sessions.status` = REPORTED; the `violation_events` rows are unchanged |
| Acceptance Criteria | | 1. The report shall display the counts severity 1 = 2, severity 2 = 3 and severity 3 = 4, and the total 9.<br>2. The report shall list exactly 3 terms in the order "cam kết 100%" (4), "tốt nhất" (3), the severity 1 term (2).<br>3. Each listed term shall show 1 suggested replacement taken from its dictionary entry.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_GuardianAlert_UC_001_SC_ALTERNATE_001; LD_GuardianAlert_UC_001_SC_ALTERNATE_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đếm nhóm theo severity trên `violation_events` |
| Source reference | | FR-RPT-001: Tổng vi phạm theo mức; top 3 từ vi phạm kèm gợi ý thay thế<br>FR-LIVE-006: Severity 1: chỉ ghi vào báo cáo<br>BR-003: Pro có thêm bộ chuyên sâu theo ngành, severity 1–2 (§10.1) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q6): Product Variant/Given — mục severity 1–2 chỉ có trong bộ luật Pro, nên scenario này mang Product Variant = Pro; người dùng Free chỉ có sự kiện severity 3 của từ điển (từ phát hành P2, từ khóa riêng có thể tạo sự kiện severity 1–2 ở cả hai gói: xem LD_ReportSummary_UC_001_SC_ALTERNATE_005) (ASSUMPTION A-F08-004, Q-spec-F08-04).

##### 3.2.1.2.2 Show Zero Violations Without a Compliance Claim

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded no violation event |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall display the number of violation events 0 for severity 1, severity 2 and severity 3 and the total 0<br>The SW shall display no violated term<br>The SW shall display the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>The SW shall not display any statement that the session complies with the platform policies or the law<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `planned_minutes` = 45 (2,700 seconds); `actual_seconds` = 2,400; 0 violation events |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): severity 1 = 0, severity 2 = 0, severity 3 = 0, total 0; 0 term entries; actual duration "40:00" against target "45:00", difference "-05:00"; the disclaimer text |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The report shall display the counts 0, 0 and 0 and the total 0.<br>2. The report shall list 0 violated terms.<br>3. The report shall display the disclaimer verbatim: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>4. The report shall contain 0 statements that claim compliance or safety of the session.<br>5. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — danh sách rỗng là kết quả hợp lệ của phép đếm; việc không hiển thị câu khẳng định tuân thủ là ràng buộc nội dung giao diện |
| Source reference | | FR-RPT-001: Tổng vi phạm theo mức<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q4): Then/Acceptance Criteria 4 — 0 vi phạm không được trình bày như bằng chứng tuân thủ; chỉ hiện số 0 và tuyên bố miễn trừ (ASSUMPTION A-F11-004, Q-spec-F11-04).

##### 3.2.1.2.3 Create the Report While the Device Is Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the device is offline <br>AND the session has recorded violation events |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall create the report from the records stored on the device in the same way as with a network connection<br>The SW shall send no network request<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED<br>Network = offline |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `planned_minutes` = 60; `actual_seconds` = 3,600; 4 violation events of severity 3: "cam kết 100%" 2 events, "trị dứt điểm" 1 event, "thay thuốc" 1 event |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): actual duration "60:00" against target "60:00"; total 4; top 3 terms "cam kết 100%" (2), "trị dứt điểm" (1), "thay thuốc" (1) with their replacements; the disclaimer text |
| | Data | `live_sessions.status` = REPORTED; 0 network requests |
| Acceptance Criteria | | 1. The report shall be displayed within 2,000 ms (p95) after S11 opens with the device offline.<br>2. The report shall send 0 network requests.<br>3. The total shall be 4 and the 3 listed terms shall be "cam kết 100%" (2), "trị dứt điểm" (1) and "thay thuốc" (1).<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_211 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — báo cáo chỉ đọc cơ sở dữ liệu cục bộ, không có lời gọi mạng |
| Source reference | | FR-RPT-001: Báo cáo gồm … (số liệu của một phiên)<br>BR-004: Không gửi transcript lên server khi chưa có đồng ý<br>§7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

##### 3.2.1.2.4 Count and List a Personal Keyword With Its Label and Without a Replacement

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events of a personal keyword |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count the violation events of the personal keywords in the severity chosen by the user, in the same way as the events of a dictionary term<br>The SW shall rank the personal keywords with the dictionary terms by the same rule and list the first 3 terms<br>The SW shall display each listed personal keyword with its matched text, its number of events and the label "từ do bạn thêm"<br>The SW shall display no suggested replacement for a personal keyword<br>The SW shall display no text stating that a personal keyword violates a law or a platform policy<br>The SW shall send no network request<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 10 violation events: 4 events of the severity 3 dictionary term "cam kết 100%" (replacement "nhiều khách phản hồi tích cực"), 3 events of the personal keyword "shop đối thủ" (level 2, the default), 2 events of the personal keyword "shop hoa mai" (level 3 chosen by the user), 1 event of the severity 3 dictionary term "trị dứt điểm" (replacement "hỗ trợ cải thiện"); the `term_id` of a personal keyword is a local code with no dictionary entry; the personal keywords are examples written by the user, not dictionary content |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): severity 1 = 0, severity 2 = 3, severity 3 = 7, total 10; top 3 terms "cam kết 100%" (4) → "nhiều khách phản hồi tích cực", "shop đối thủ" (3) with the label "từ do bạn thêm" and without a replacement, "shop hoa mai" (2) with the label "từ do bạn thêm" and without a replacement; "trị dứt điểm" (1) not listed; the disclaimer text |
| | Data | `live_sessions.status` = REPORTED; the `violation_events` rows are unchanged (read only); no network request sent |
| Acceptance Criteria | | 1. The report shall display the counts severity 1 = 0, severity 2 = 3 and severity 3 = 7, and the total 10, counting the 3 events of "shop đối thủ" in severity 2 and the 2 events of "shop hoa mai" in severity 3.<br>2. The report shall list exactly 3 terms in the order "cam kết 100%" (4), "shop đối thủ" (3), "shop hoa mai" (2); the term "trị dứt điểm" (1) shall not be listed.<br>3. Each of the 2 listed personal keywords shall display the label "từ do bạn thêm" and 0 suggested replacements; the listed dictionary term shall display 1 suggested replacement and 0 labels.<br>4. The report shall contain 0 words that state that a personal keyword violates a law or a platform policy.<br>5. The report shall send 0 network requests and the session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 (Data) — the session has recorded violation events of a personal keyword |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — sự kiện của từ khóa riêng nằm cùng bảng `violation_events` với sự kiện của mục từ điển nên dùng cùng phép đếm theo severity và cùng phép xếp hạng; không cần mạng |
| Source reference | | FR-RPT-001: Tổng vi phạm theo mức; top 3 từ vi phạm kèm gợi ý thay thế<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>§7.1: violation_events: term_id, severity, matched_text (chỉ lưu cụm khớp)<br>PROP-01/C2: từ khóa riêng trong báo cáo theo mức người dùng chọn, nhãn "từ do bạn thêm", không có gợi ý thay thế, không nói đây là vi phạm pháp lý (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q21): Then/Output UI — PROP-01/C2 nêu từ khóa riêng (mức mặc định 2, nhãn "từ do bạn thêm", không nói là vi phạm pháp lý) nhưng không nêu cách báo cáo hiện sự kiện của chúng. Giả định: sự kiện của từ khóa riêng được đếm vào số vi phạm theo severity đã ghi (mức người dùng chọn, mặc định 2) và vào tổng như mọi sự kiện, được gom theo mã cục bộ và xếp trong top 3 cùng quy tắc với mục từ điển; mục riêng hiện cụm khớp đã lưu kèm nhãn, không có gợi ý thay thế; chưa rõ có nên tách chúng khỏi tổng vi phạm và xu hướng hay không (ASSUMPTION A-F11-019, Q-beh-F11-07).

⚠️ Not yet confirmed (Q22): Given/Acceptance Criteria 3 — §7.1 của `violation_events` không có cột nhãn; giả định báo cáo nhận ra sự kiện của từ khóa riêng nhờ loại của mã cục bộ trong `term_id` (không tra danh sách từ khóa hiện hành), nên xóa hoặc sửa từ khóa ở S12 sau phiên không đổi báo cáo cũ, và sự kiện này không thuộc Condition 7 (ASSUMPTION A-F11-020, Q-spec-F11-13).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Từ khóa riêng là cụm do người dùng chọn tránh nói, không phải mục từ điển và không phải kết luận pháp lý: báo cáo chỉ hiện cụm khớp, số lần và nhãn "từ do bạn thêm", không có gợi ý thay thế và không dùng chữ nêu vi phạm pháp luật hay chính sách sàn (PD-05, BR-005). Số trong báo cáo là số lần báo đã lưu. Sự kiện của từ khóa riêng chỉ nằm trên máy: báo cáo không gửi gì lên máy chủ.

##### 3.2.1.2.5 Count Personal Keyword Events of Level 1 and 2 in a Report of the Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND The user has the Free plan <br>AND the session has recorded violation events of a personal keyword |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count the violation events of the personal keywords of level 1 and level 2 in severity 1 and severity 2, although the Free plan has dictionary rules of severity 3 only<br>The SW shall rank the personal keywords with the dictionary term by the same rule and list the first 3 terms<br>The SW shall display each listed personal keyword with its matched text, its number of events and the label "từ do bạn thêm"<br>The SW shall display no suggested replacement for a personal keyword<br>The SW shall display no text stating that a personal keyword violates a law or a platform policy<br>The SW shall send no network request<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED<br>Entitlement = Free |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 7 violation events: 3 events of the severity 3 dictionary term "cam kết 100%" (replacement "nhiều khách phản hồi tích cực"), 2 events of the personal keyword "shop đối thủ" (level 2, the default), 2 events of the personal keyword "nói thật là" (level 1, recorded only: it showed nothing on S10); the `term_id` of a personal keyword is a local code with no dictionary entry; the personal keywords are examples written by the user, not dictionary content |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): severity 1 = 2, severity 2 = 2, severity 3 = 3, total 7; top 3 terms "cam kết 100%" (3) → "nhiều khách phản hồi tích cực", "shop đối thủ" (2) with the label "từ do bạn thêm" and without a replacement, "nói thật là" (2) with the label "từ do bạn thêm" and without a replacement; the disclaimer text |
| | Data | `live_sessions.status` = REPORTED; the `violation_events` rows are unchanged (read only); no network request sent |
| Acceptance Criteria | | 1. The report shall display the counts severity 1 = 2, severity 2 = 2 and severity 3 = 3, and the total 7, for a session of the Free plan.<br>2. The report shall list exactly 3 terms in the order "cam kết 100%" (3), "shop đối thủ" (2, severity 2), "nói thật là" (2, severity 1).<br>3. Each of the 2 listed personal keywords shall display the label "từ do bạn thêm" and 0 suggested replacements.<br>4. The report shall contain 0 words that state that a personal keyword violates a law or a platform policy.<br>5. The report shall send 0 network requests and the session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 (Data) — the session has recorded violation events of a personal keyword |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép đếm theo severity không phụ thuộc gói; mức 1–2 của từ khóa riêng chỉ cần có trong `violation_events`, như LD_ReportSummary_UC_001_SC_ALTERNATE_004 |
| Source reference | | FR-RPT-001: Tổng vi phạm theo mức; top 3 từ vi phạm kèm gợi ý thay thế<br>FR-LIVE-006: Severity 1: chỉ ghi vào báo cáo<br>BR-003: Luật Free: toàn bộ severity 3 + câu bắt buộc<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>PROP-01/C2: từ khóa riêng có mức 1–3 do người dùng chọn (mặc định 2) và hiện trong báo cáo kèm nhãn "từ do bạn thêm" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q21): Product Variant/Then — giả định từ khóa riêng có ở cả gói Free và Pro (A-F04-023 và A-F08-025 giả định như vậy; BR-003 chỉ nêu luật từ điển của Free là severity 3), nên báo cáo Free có thể có số severity 1–2; điều này không đổi Product Variant = Pro của LD_ReportSummary_UC_001_SC_ALTERNATE_001 (mục từ điển severity 1–2) (ASSUMPTION A-F11-019, Q-beh-F11-07).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Luật từ điển của gói Free chỉ có severity 3 (BR-003) nên số severity 1–2 trong báo cáo Free chỉ đến từ từ khóa riêng; mức 1 chỉ ghi nhận khi live (FR-LIVE-006) nên báo cáo là nơi duy nhất người dùng thấy các lần khớp đó. Cùng quy tắc xếp hạng và cùng nhãn như LD_ReportSummary_UC_001_SC_ALTERNATE_004; không dùng chữ nêu vi phạm pháp luật hay chính sách sàn (PD-05, BR-005).

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 List Only 2 Terms When Only 2 Distinct Terms Were Violated

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall list the 2 violated terms of the session<br>The SW shall display no empty entry for the missing third term<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 3 violation events of severity 3: "cam kết 100%" 2 events, "trị dứt điểm" 1 event |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): total 3; 2 term entries "cam kết 100%" (2) → "nhiều khách phản hồi tích cực" and "trị dứt điểm" (1) → "hỗ trợ cải thiện" |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The report shall list exactly 2 terms and 0 empty entries.<br>2. The terms shall be in the order "cam kết 100%" (2), "trị dứt điểm" (1).<br>3. The total shall be 3.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — danh sách có độ dài tối đa 3 |
| Source reference | | FR-RPT-001: Top 3 từ vi phạm kèm gợi ý thay thế<br>Phụ lục A: "cam kết 100%", "trị dứt điểm" severity 3 và gợi ý thay thế |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

##### 3.2.1.3.2 Rank Terms With Equal Counts by Severity and Then by Earliest Occurrence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events of severity 1, 2 and 3 |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall rank the terms with equal numbers of events by higher severity first<br>The SW shall rank the terms with equal numbers of events and equal severity by the earlier first event<br>The SW shall list only the first 3 terms of the ranking |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | "tốt nhất" (severity 2) 2 events at 100 and 700 seconds; "cam kết 100%" (severity 3) 2 events at 500 and 900 seconds; "trị dứt điểm" (severity 3) 2 events at 300 and 1,100 seconds; "chuyển khoản" (severity 3) 1 event at 1,500 seconds; severity 1 events = 1 event of one severity 1 term at 50 seconds |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): top 3 terms in the order 1 "trị dứt điểm" (2), 2 "cam kết 100%" (2), 3 "tốt nhất" (2); "chuyển khoản" (1) and the severity 1 term (1) not listed |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The order of the 3 listed terms shall be "trị dứt điểm", "cam kết 100%", "tốt nhất".<br>2. "trị dứt điểm" shall rank before "cam kết 100%" because its first event is at 300 seconds, earlier than 500 seconds.<br>3. "tốt nhất" (severity 2) shall rank after the 2 severity 3 terms with the same 2 events.<br>4. The 2 terms with 1 event each shall not be listed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — sắp xếp ổn định theo ba khóa trên tập mục đã gom nhóm |
| Source reference | | FR-RPT-001: Top 3 từ vi phạm kèm gợi ý thay thế<br>Phụ lục A: "trị dứt điểm", "cam kết 100%" severity 3; "tốt nhất" severity 2 |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q7): Then/Acceptance Criteria — nguồn chỉ nêu "Top 3 từ vi phạm", không nêu thứ tự khi bằng nhau; giả định xếp theo số sự kiện giảm dần, rồi severity cao trước, rồi sự kiện đầu tiên sớm hơn (ASSUMPTION A-F11-005, Q-beh-F11-01).

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Show the Matched Text When the Term Is Not in the Local Dictionary

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has recorded violation events <br>AND the term of a violation event is not in the local dictionary |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall list the term that is not in the local dictionary with its matched text and its number of events<br>The SW shall display no suggested replacement for that term<br>The SW shall display the suggested replacement of the other terms from the local dictionary<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 6 violation events of severity 3: "cam kết 100%" 3 events, a term with matched text "chữa khỏi" 2 events whose `term_id` has no dictionary entry, "trị dứt điểm" 1 event |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): total 6; 3 term entries "cam kết 100%" (3) → "nhiều khách phản hồi tích cực", "chữa khỏi" (2) without a replacement, "trị dứt điểm" (1) → "hỗ trợ cải thiện" |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The report shall list 3 terms; the entry of the missing term shall show the matched text "chữa khỏi" and 0 suggested replacements.<br>2. The 2 other entries shall each show 1 suggested replacement.<br>3. The total shall be 6, counting the 2 events of the missing term.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_DictSync_UC_001_SC_ALTERNATE_003 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — chưa rõ bản từ điển cục bộ có giữ mục đã gỡ ở phiên bản sau (`version_removed`) hay xóa hẳn; scenario chỉ nêu cách báo cáo xử lý khi không tra được mục (Q-beh-F11-03) |
| Source reference | | FR-RPT-001: Top 3 từ vi phạm kèm gợi ý thay thế<br>§7.1: violation_events: term_id, matched_text (chỉ lưu cụm khớp); banned_terms: version_removed, replacement |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q8): Given/Then — khi không tra được mục từ điển theo `term_id`, báo cáo hiện cụm khớp đã lưu và không có gợi ý thay thế; số sự kiện vẫn tính vào tổng (ASSUMPTION A-F11-014, Q-beh-F11-03).

##### 3.2.1.4.2 Keep the Session in ENDED State When the Stored Records Cannot Be Read

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the local database cannot be read |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall display an error message and a retry button<br>The SW shall display no part of the report<br>The SW shall keep the session state ENDED |
| Input Data | State | Session state = ENDED<br>Local database = cannot be read |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | The read of the `violation_events` rows of the session fails |
| Output Data | State | Session state = ENDED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): 1 error message and 1 retry button; no figure and no disclaimer-only partial report |
| | Data | `live_sessions.status` = ENDED; no `execution_rate` written |
| Acceptance Criteria | | 1. The error message and the retry button, 2 components, shall be displayed within 2,000 ms after S11 opens.<br>2. The report shall display 0 figures.<br>3. The session state shall stay ENDED: 0 state changes.<br>4. A tap on the retry button shall repeat the creation of the report. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi đọc Room được bắt ở lớp truy cập dữ liệu và trả về trạng thái lỗi |
| Source reference | | §5.2: ENDED → REPORTED: tạo báo cáo<br>FR-RPT-001: Báo cáo gồm … (cần đọc bản ghi của phiên) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Then/Output State — nguồn không nêu lỗi đọc dữ liệu; giả định hiện thông báo lỗi kèm nút thử lại, không dựng báo cáo một phần, phiên giữ ENDED để tạo lại sau (ASSUMPTION A-F11-013, Q-beh-F11-02).

### 3.2.2 ReportSummary – Show Execution Rate and Delivery Coverage
ID: LD_ReportSummary_UC_002<br>
Description: The SW shall compute and display in the report the Execution Rate, the number of blocks presented to at least 80% of their sentences and the mandatory phrase coverage of the session from the recorded milestone results, the recorded script progress and the recorded mandatory phrase events, and shall store the Execution Rate of the session.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Compute the Execution Rate From the Milestone Results

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has results for its milestones |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count the non-repeating milestones announced during the live session as the total number of milestones<br>The SW shall count a milestone as on time when the user tapped "Xong" within 120 seconds before or after the time of the milestone<br>The SW shall not count a "Bỏ qua" result, a "Xong" result outside 120 seconds or an unanswered milestone as on time<br>The SW shall display the Execution Rate as the number of on-time milestones divided by the total number of milestones<br>The SW shall store the Execution Rate in the `execution_rate` of the session<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `actual_seconds` = 3,870; 10 non-repeating milestones at 300, 600, 1,200, 1,500, 1,800, 2,100, 2,400, 2,700, 3,000 and 3,300 seconds, plus 1 repeating milestone every 900 seconds; results: 6 "Xong" taps at 20, 45, 60, 90, 110 and 100 seconds after the time of the milestone, 1 "Xong" tap 300 seconds after, 1 "Bỏ qua", 2 unanswered |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): Execution Rate = 60% (6 on-time milestones of 10) |
| | Data | `live_sessions.execution_rate` = 0.6; `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The total number of milestones shall be 10; the repeating milestone shall not be counted.<br>2. The number of on-time milestones shall be 6.<br>3. The report shall display 60% and the session shall store `execution_rate` 0.6.<br>4. The 4 milestones with a late "Xong", a "Bỏ qua" or no result shall count as not on time.<br>5. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_DirectorClock_UC_002_SC_MAIN_002; LD_DirectorClock_UC_002_SC_MAIN_003; LD_DirectorClock_UC_002_SC_EDGE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép so sánh số giây lúc bấm với giờ của mốc và phép chia trên bản ghi cục bộ |
| Source reference | | FR-RPT-001: Execution Rate = mốc "Xong" đúng hạn (±2 phút) / tổng mốc<br>FR-LIVE-009: Người dùng bấm "Xong"/"Bỏ qua"; kết quả được ghi lại cho Execution Rate<br>BG-2: ≥60% phiên có tỷ lệ hoàn thành mốc Timeline ≥70%<br>§7.1: live_sessions: execution_rate |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q10): Then/Acceptance Criteria 1–4 — "tổng mốc" được hiểu là các mốc không lặp đã được thông báo trong live (mốc lặp của Guardian không có banner nên không tính); "đúng hạn" là bấm "Xong" trong khoảng ±120 giây quanh giờ của mốc, gồm cả biên 120 giây; "Bỏ qua", "Xong" trễ và mốc chưa trả lời đều không tính đúng hạn (ASSUMPTION A-F11-006, Q-spec-F11-05).

⚠️ Not yet confirmed (Q11): Input Data — §7.1 không có bảng kết quả mốc; báo cáo đọc bản ghi kết quả mốc (mã mốc, "done"/"skipped", số giây lúc bấm) do DirectorClock lưu; mốc chưa trả lời không có bản ghi (ASSUMPTION A-F09-009, Q-spec-F09-06).

⚠️ Not yet confirmed (Q12): Then/Output Data — `execution_rate` lưu dạng tỷ lệ 0 đến 1 (ví dụ 0.6), hiển thị dạng phần trăm làm tròn đến số nguyên (nửa lên); lưu khi phiên sang REPORTED (ASSUMPTION A-F11-007, Q-spec-F11-06).

⚠️ Not yet confirmed (Q13): Source reference BG-2 — "tỷ lệ hoàn thành mốc" của BG-2 được đọc là Execution Rate; việc đo "≥60% phiên có tỷ lệ ≥70%" là KPI qua telemetry ẩn danh (§12), không phải hành vi của báo cáo (ASSUMPTION A-F11-016, Q-spec-F11-07).

Business Rule: Mốc "Bỏ qua" không được tính là "Xong" đúng hạn (FR-RPT-001). DirectorClock chỉ ghi kết quả; phép phân loại "đúng hạn" và Execution Rate là của báo cáo. Hiển thị Execution Rate không chặn hay khuyến cáo người dùng theo ngưỡng 70% (ngưỡng đó thuộc KPI BG-2).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Count the Blocks Presented to at Least 80% of Their Sentences

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has a script with recorded progress |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count, for each block of the script, the sentences presented during the live session<br>The SW shall count a block as presented when at least 80% of its sentences were presented<br>The SW shall display the number of presented blocks and the total number of blocks<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | Script of 5 blocks with 4, 5, 6, 3 and 2 sentences (20 sentences); 14 sentences presented (sentences 1 to 14) |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): blocks presented = 3 of 5 (block 1: 4 of 4; block 2: 5 of 5; block 3: 5 of 6 = 83%; blocks 4 and 5: 0 presented) |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The report shall display 3 presented blocks of 5 blocks.<br>2. Block 3, with 5 of 6 sentences presented (83%), shall count as presented.<br>3. Blocks 4 and 5, with 0 sentences presented, shall not count.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_Teleprompter_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — nguồn không nêu nơi lưu tiến độ trình bày kịch bản sau khi live kết thúc; checkpoint FR-LIVE-015 có "vị trí câu" nhưng việc giữ lại sau ENDED chưa được xác nhận (Q-spec-F11-09) |
| Source reference | | FR-RPT-001: Số block được trình bày ≥80% số câu<br>FR-LIVE-015: Checkpoint mỗi 5 giây (vị trí câu, thời gian, bộ đếm vi phạm) vào SQLite<br>§7.1: script_blocks: order_idx, block_type, text |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q14): Then/Acceptance Criteria — "Số block được trình bày ≥80% số câu" được hiểu là số block có ít nhất 80% số câu đã được trình bày, hiển thị dạng "N trên M block"; nguồn có thể hiểu khác (ví dụ số block đạt ≥80% tổng số câu của kịch bản) (ASSUMPTION A-F11-008, Q-spec-F11-08).

⚠️ Not yet confirmed (Q15): Input Data/Technical Feasibility — "câu đã trình bày" là các câu mà con trỏ đọc của teleprompter đã đi qua (vị trí câu xa nhất đạt được); live engine giữ vị trí này sau khi phiên ENDED để báo cáo đọc; teleprompter dừng ở ENDED và LiveSessionLifecycle xóa checkpoint khi kết thúc nên chưa có function nào nhận việc giữ vị trí (ASSUMPTION A-F11-009, Q-spec-F11-09).

##### 3.2.2.2.2 Compute the Mandatory Phrase Coverage

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has mandatory phrase events |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count the mandatory phrases that have at least one event of any status as the required phrases<br>The SW shall count a required phrase as covered when it has at least one `said` event<br>The SW shall display the number of covered phrases, the number of required phrases and the percentage<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 3 mandatory phrases with events: the TPBVSK phrase (1 `reminded`, 1 `said`); the cosmetics phrase (1 `reminded`, 1 `missed`); the phrase for every sales session (1 `said`) |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): mandatory phrase coverage = 2 of 3 phrases (67%) |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The report shall display 2 covered phrases of 3 required phrases.<br>2. The report shall display 67% (2 of 3, rounded to a whole percent).<br>3. The phrase with the events `reminded` and `missed` shall not count as covered.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002; LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đếm theo `phrase_id` trên `mandatory_events` |
| Source reference | | FR-RPT-001: Độ phủ câu bắt buộc<br>§7.1: mandatory_events: status {said, reminded, missed}<br>Phụ lục B: câu bắt buộc mẫu theo ngành và loại phiên |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then/Acceptance Criteria — "độ phủ câu bắt buộc" được hiểu là số câu bắt buộc có ít nhất một sự kiện `said` chia số câu bắt buộc có sự kiện của phiên (câu chưa từng được nhắc và chưa từng nói không có sự kiện nên không nằm trong mẫu số, theo cách ghi `missed` của LiveGuardian); báo cáo không liệt kê từng câu (ASSUMPTION A-F11-010, Q-spec-F11-10).

##### 3.2.2.2.3 Count Only the Milestones Reached Before a Free Session Ended

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND The user has the Free plan <br>AND the session has results for its milestones <br>AND the session ended before some milestones were reached |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count only the milestones announced before the session ended as the total number of milestones<br>The SW shall exclude the milestones whose time is later than the actual duration of the session<br>The SW shall display and store the Execution Rate computed on the milestones announced<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `planned_minutes` = 60; `actual_seconds` = 1,800 (Free limit of 30 minutes); 6 non-repeating milestones: 4 announced at 300, 600, 1,200 and 1,500 seconds and 2 not reached at 2,400 and 3,000 seconds; results: 3 "Xong" taps within 120 seconds, 1 unanswered |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): Execution Rate = 75% (3 on-time milestones of 4); actual duration "30:00" against target "60:00" |
| | Data | `live_sessions.execution_rate` = 0.75; `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The total number of milestones shall be 4; the 2 milestones at 2,400 and 3,000 seconds shall not be counted.<br>2. The report shall display 75% and the session shall store `execution_rate` 0.75.<br>3. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_002_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh giờ của mốc với `actual_seconds` |
| Source reference | | FR-RPT-001: Execution Rate = mốc "Xong" đúng hạn (±2 phút) / tổng mốc<br>BR-003: Free: thời lượng/phiên 30 phút (§10.1) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q10): Then/Acceptance Criteria 1 — mốc chưa tới giờ khi phiên kết thúc (ví dụ hết hạn mức Free 30 phút) không tính vào "tổng mốc"; nếu tính theo toàn bộ timeline thì tỷ lệ là 3 trên 6 (ASSUMPTION A-F11-006, Q-spec-F11-05).

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Treat a Done Result at Exactly 120 Seconds as On Time

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has results for its milestones |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count the milestone whose "Xong" tap is exactly 120 seconds after its time as on time<br>The SW shall not count the milestone whose "Xong" tap is 121 seconds after its time as on time<br>The SW shall display the Execution Rate 50% |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `actual_seconds` = 1,800; 2 milestones at 600 and 1,200 seconds; results: "Xong" at elapsed 720 seconds (120 seconds after) and "Xong" at elapsed 1,321 seconds (121 seconds after) |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): Execution Rate = 50% (1 on-time milestone of 2) |
| | Data | `live_sessions.execution_rate` = 0.5; `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The milestone at 600 seconds with the tap at 720 seconds shall count as on time.<br>2. The milestone at 1,200 seconds with the tap at 1,321 seconds shall not count as on time.<br>3. The report shall display 50% and the session shall store `execution_rate` 0.5. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh số nguyên giây với ngưỡng 120 |
| Source reference | | FR-RPT-001: Execution Rate = mốc "Xong" đúng hạn (±2 phút) / tổng mốc |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

##### 3.2.2.3.2 Count a Block Presented at Exactly 80% of Its Sentences

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has a script with recorded progress |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall count a block with exactly 80% of its sentences presented as presented<br>The SW shall not count a block with 0 sentences presented<br>The SW shall display the number of presented blocks and the total number of blocks |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | Script of 3 blocks with 5 sentences each; 9 sentences presented (sentences 1 to 9) |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): blocks presented = 2 of 3 (block 1: 5 of 5; block 2: 4 of 5 = 80%; block 3: 0 of 5) |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. Block 2, with 4 of 5 sentences presented (80%), shall count as presented.<br>2. Block 3, with 0 of 5 sentences presented, shall not count.<br>3. The report shall display 2 presented blocks of 3 blocks. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_002_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — như LD_ReportSummary_UC_002_SC_ALTERNATE_001: nơi lưu tiến độ trình bày kịch bản chưa được xác nhận (Q-spec-F11-09) |
| Source reference | | FR-RPT-001: Số block được trình bày ≥80% số câu |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

##### 3.2.2.3.3 Show Not Applicable When the Timeline Has No Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has no milestone |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall display the Execution Rate as not applicable<br>The SW shall not display 0% as the Execution Rate<br>The SW shall store no value in the `execution_rate` of the session<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | `actual_seconds` = 1,500; 0 non-repeating milestones; 1 repeating milestone every 900 seconds |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): Execution Rate shown as not applicable; the other report elements displayed |
| | Data | `live_sessions.execution_rate` = empty (no value); `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The total number of milestones shall be 0 and the report shall perform 0 divisions by zero.<br>2. The Execution Rate shall not be displayed as a percentage: 0 percentage values, 0% included.<br>3. The `execution_rate` of the session shall be empty: 0 stored values.<br>4. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra mẫu số bằng 0 trước khi chia |
| Source reference | | FR-RPT-001: Execution Rate = mốc "Xong" đúng hạn (±2 phút) / tổng mốc<br>§7.1: live_sessions: execution_rate |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q12): Then/Output Data — khi không có mốc thì Execution Rate là "không áp dụng" và `execution_rate` để trống (không phải 0%), để KPI BG-2 không tính nhầm phiên này là hoàn thành 0% (ASSUMPTION A-F11-007, Q-spec-F11-06).

##### 3.2.2.3.4 Show Not Applicable When the Session Has No Mandatory Phrase Event

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportSummary_UC_002_SC_EDGE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the session has no mandatory phrase event |
| | When | The system opens S11 for the session that has ended |
| | Then | The SW shall display the mandatory phrase coverage as not applicable<br>The SW shall not display 0% or 100% as the coverage<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) before S11 opens |
| | Data | 0 `mandatory_events` rows (for example a session of 5 minutes without any reminder) |
| Output Data | State | Session state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo): mandatory phrase coverage shown as not applicable; the other report elements displayed |
| | Data | `live_sessions.status` = REPORTED |
| Acceptance Criteria | | 1. The number of required phrases shall be 0 and the report shall perform 0 divisions by zero.<br>2. The coverage shall not be displayed as a percentage: 0 percentage values, 0% and 100% included.<br>3. The session state shall be REPORTED after the report is displayed. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_002_SC_ALTERNATE_002 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra mẫu số bằng 0 trước khi chia |
| Source reference | | FR-RPT-001: Độ phủ câu bắt buộc<br>§7.1: mandatory_events: status {said, reminded, missed} |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then/Acceptance Criteria — không có sự kiện câu bắt buộc thì độ phủ là "không áp dụng"; không suy ra "0%" (chưa nói) hay "100%" (không yêu cầu) vì nguồn không phân biệt hai trường hợp (ASSUMPTION A-F11-010, Q-spec-F11-10).

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) phần mềm — mọi phép tính là phép đếm và chia trên bản ghi cục bộ; mẫu số bằng 0 đã xử lý ở LD_ReportSummary_UC_002_SC_EDGE_003 và LD_ReportSummary_UC_002_SC_EDGE_004, lỗi đọc bản ghi làm cả báo cáo không dựng được thuộc LD_ReportSummary_UC_001_SC_EXCEPTION_002; (2) trạng thái phiên — chỉ chạy ở ENDED, không trạng thái nào khác từ chối tính; (3) dịch vụ ngoài — không gọi mạng, ASR hay Supabase; (4) phần cứng — không dùng micro, loa, rung, pin. Bản ghi kết quả mốc hoặc tiến độ bị mất do crash giữa live là chưa rõ trong nguồn, ghi ở Q-spec-F11-09 và Q-spec-F09-06 thay vì suy ra một scenario.

## 3.3 ReportHistory
Description: Lịch sử các phiên đã kết thúc trên S11 và xu hướng số lần vi phạm mỗi giờ qua các phiên theo thứ tự thời gian; mở lại báo cáo của một phiên đã qua từ bản ghi trên thiết bị. Số liệu lấy từ cùng bản ghi như báo cáo; xu hướng cho người dùng thấy vi phạm đang giảm hay tăng, còn KPI BG-1 (giảm ≥40% giữa phiên thứ 1 và thứ 5) được đo bằng telemetry ngoài báo cáo.

### 3.3.1 ReportHistory – Review Session History and Violation Trend
ID: LD_ReportHistory_UC_001<br>
Description: The SW shall list the sessions of the user that have ended with their key report figures, shall display the number of violations per hour of those sessions in chronological order as the violation trend, and shall open the report of a session chosen from the list from the records stored on the device.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show the Session List and the Violation Trend

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has several reported sessions |
| | When | The user opens the history view on S11 |
| | Then | The SW shall list the sessions that have ended from the newest to the oldest, each with its date, its actual duration, its total of violations and its Execution Rate<br>The SW shall display the number of violations per hour of each reported session in chronological order, from the oldest to the newest session<br>The SW shall compute the number of violations per hour as the total of violation events divided by the actual duration in hours<br>The SW shall send no network request |
| Input Data | State | 5 sessions in REPORTED state, named A (oldest) to E (newest) |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) showing the report of the last session |
| | Data | Actual duration and violation events: A 3,600 seconds and 10 events; B 1,800 seconds and 4 events; C 5,400 seconds and 9 events; D 3,600 seconds and 5 events; E 7,200 seconds and 8 events; `execution_rate`: A 0.4, B 0.6, C 0.7, D 0.8, E 0.9 |
| Output Data | State | The 5 sessions stay in REPORTED state |
| | Audio | Not applicable — the history does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) history view: list in the order E, D, C, B, A with Execution Rate 90%, 80%, 70%, 60%, 40%; trend values from the oldest to the newest 10.0, 8.0, 6.0, 5.0, 4.0 violations per hour |
| | Data | No record written; no network request sent |
| Acceptance Criteria | | 1. The list shall contain 5 entries in the order E, D, C, B, A.<br>2. The trend shall contain 5 values in the order A, B, C, D, E: 10.0, 8.0, 6.0, 5.0 and 4.0 violations per hour, with 1 decimal.<br>3. The history view shall be displayed within 1,000 ms (p95) after the user opens it, with 0 network requests.<br>4. The Execution Rate of each entry shall equal the `execution_rate` stored for the session, as a whole percent. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_ReportSummary_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_212 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — truy vấn tổng hợp trên `live_sessions` và đếm `violation_events` theo phiên, tất cả cục bộ |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>BG-1: Mỗi người dùng giảm ≥40% số lần vi phạm/giờ giữa phiên thứ 1 và phiên thứ 5<br>§7.1: live_sessions: actual_seconds, execution_rate; violation_events |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q17): When/Then — nguồn chỉ nêu "Lịch sử phiên và xu hướng vi phạm qua các phiên", không nêu màn hình; giả định lịch sử và xu hướng nằm trên S11, danh sách gồm các phiên đã kết thúc (ENDED và REPORTED) mới nhất trước, mỗi mục có ngày, thời lượng thực tế, tổng vi phạm và Execution Rate; danh sách phiên S03 thuộc SessionSetup (ASSUMPTION A-F11-011, Q-spec-F11-11).

⚠️ Not yet confirmed (Q18): Then/Acceptance Criteria 2 — "xu hướng vi phạm" là số lần vi phạm mỗi giờ (cùng đơn vị với KPI BG-1), làm tròn 1 chữ số thập phân, xếp từ phiên cũ đến mới; cách vẽ (biểu đồ hay danh sách) do SWE.3 chọn; ứng dụng không tính chỉ số BG-1 (ASSUMPTION A-F11-012, Q-spec-F11-12).

⚠️ Not yet confirmed (Q5): Acceptance Criteria 3 — ngân sách 1,000 ms (p95) là số của agent; nguồn không nêu (ASSUMPTION A-F11-015, Q-beh-F11-04).

Business Rule: Xu hướng chỉ là số đếm vi phạm đã lưu mỗi giờ live, không phải đánh giá tuân thủ (BR-005). Giảm số vi phạm mỗi giờ giữa phiên 1 và phiên 5 là KPI BG-1, đo qua telemetry ẩn danh (§12); báo cáo không so sánh với ngưỡng 40%.

##### 3.3.1.1.2 Open the Report of a Past Session

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has several reported sessions <br>AND the history view is displayed |
| | When | The user taps the session C in the list |
| | Then | The SW shall display the report of the session C from the records stored on the device<br>The SW shall display the Execution Rate stored in the session<br>The SW shall display the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>The SW shall keep the session state REPORTED |
| Input Data | State | Session C state = REPORTED |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) history view |
| | Data | Session C: `planned_minutes` = 90; `actual_seconds` = 5,400; 9 violation events of severity 3: "cam kết 100%" 5 events, "trị dứt điểm" 4 events; `execution_rate` = 0.7 |
| Output Data | State | Session C state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) report of C: actual duration "90:00" against target "90:00"; total 9; top terms "cam kết 100%" (5) → "nhiều khách phản hồi tích cực" and "trị dứt điểm" (4) → "hỗ trợ cải thiện"; Execution Rate 70%; the disclaimer text |
| | Data | No record written; `live_sessions.execution_rate` stays 0.7 |
| Acceptance Criteria | | 1. The report shall be displayed within 2,000 ms (p95) after the tap.<br>2. The total shall be 9 and the Execution Rate shall be 70%, equal to the values shown when the report was first created.<br>3. The report shall display the disclaimer verbatim: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>4. The session state shall stay REPORTED: 0 state changes and 0 writes to `execution_rate`. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_ReportHistory_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_211 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dựng lại báo cáo từ bản ghi đã lưu của phiên, cùng đường tính với lúc tạo |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>FR-RPT-001: Báo cáo gồm … (số liệu của một phiên) |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q4): Then/Acceptance Criteria 3 — báo cáo của phiên đã qua cũng hiện tuyên bố miễn trừ nguyên văn (ASSUMPTION A-F11-004, Q-spec-F11-04).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Create the Report of a Session Still in ENDED State From the History

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state <br>AND the history view is displayed |
| | When | The user taps the session in ENDED state in the list |
| | Then | The SW shall create the report of that session in the same way as when the live session ends<br>The SW shall display the report on S11<br>The SW shall set the session state to REPORTED |
| Input Data | State | Session F state = ENDED (the report was not created after the live session)<br>History view = displayed |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) history view with session F listed |
| | Data | Session F: `planned_minutes` = 60; `actual_seconds` = 3,600; 6 violation events of severity 3 |
| Output Data | State | Session F state = REPORTED |
| | Audio | Not applicable — the report does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) report of F: actual duration "60:00" against target "60:00"; total 6; the disclaimer text; the entry of F in the list shows the total 6 |
| | Data | `live_sessions.status` of F = REPORTED |
| Acceptance Criteria | | 1. The report of F shall be displayed within 2,000 ms (p95) after the tap.<br>2. The session state of F shall be REPORTED after the report is displayed.<br>3. The list entry of F shall show the total 6 after the report is created. |
| Verification | | Test |
| Dependency | | LD_ReportSummary_UC_001_SC_MAIN_001; LD_ReportSummary_UC_001_SC_EXCEPTION_002; LD_NFR_PERFORMANCE_211 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường tạo báo cáo như khi live kết thúc, chỉ khác lệnh kích hoạt |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>§5.2: ENDED → REPORTED: tạo báo cáo |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-REPORT-SESSION, IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q1): When/Then — phiên còn ở ENDED (báo cáo chưa tạo được, ví dụ do lỗi đọc) được tạo báo cáo khi người dùng chạm vào phiên trong lịch sử (ASSUMPTION A-F11-001, Q-spec-F11-01).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Show a Single Session Without a Trend

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has one reported session |
| | When | The user opens the history view on S11 |
| | Then | The SW shall list the one session with its figures<br>The SW shall display its number of violations per hour as the only trend value<br>The SW shall display no comparison between sessions |
| Input Data | State | 1 session A in REPORTED state; no other ended session |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) showing the report of A |
| | Data | Session A: `actual_seconds` = 3,600; 10 violation events; `execution_rate` = 0.4 |
| Output Data | State | Session A stays in REPORTED state |
| | Audio | Not applicable — the history does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) history view: 1 list entry; 1 trend value 10.0 violations per hour; no change indicator |
| | Data | No record written |
| Acceptance Criteria | | 1. The list shall contain 1 entry.<br>2. The trend shall contain 1 value: 10.0 violations per hour.<br>3. The view shall display 0 indicators of increase or decrease between sessions. |
| Verification | | Test |
| Dependency | | LD_ReportHistory_UC_001_SC_MAIN_001 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xu hướng cần ít nhất 2 giá trị để so sánh |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-LOCALDB |

##### 3.3.1.3.2 Show Violation Data as Unavailable for a Session Older Than 12 Months

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has several reported sessions <br>AND a reported session ended more than 12 months ago |
| | When | The user opens the history view on S11 |
| | Then | The SW shall display the date, the actual duration and the Execution Rate of the old session<br>The SW shall display the violation data of the old session as unavailable instead of 0<br>The SW shall leave the old session out of the violation trend |
| Input Data | State | 3 sessions in REPORTED state: X ended 13 months ago, Y ended 2 months ago, Z ended 1 month ago |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) showing the report of the last session |
| | Data | X: `actual_seconds` = 3,600, `execution_rate` = 0.5, violation events deleted after the 12-month retention; Y: 3,600 seconds, 6 events, `execution_rate` = 0.6; Z: 1,800 seconds, 2 events, `execution_rate` = 0.7 |
| Output Data | State | The 3 sessions stay in REPORTED state |
| | Audio | Not applicable — the history does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) history view: list in the order Z, Y, X; entry X shows its date, "60:00" and 50% with the violation data unavailable; trend values Y 6.0 and Z 4.0 violations per hour |
| | Data | No record written |
| Acceptance Criteria | | 1. The entry X shall display 0 numeric values for its total of violations: the violation data shall be shown as unavailable, not as 0.<br>2. The trend shall contain 2 values, 6.0 and 4.0 violations per hour, and shall not contain a value for X.<br>3. The entry X shall still display its actual duration and its Execution Rate 50%. |
| Verification | | Test |
| Dependency | | LD_ReportHistory_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh `ended_at` của phiên với ngày hiện tại |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>§7.2: Sự kiện vi phạm — lưu giữ 12 tháng |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q19): Then/Acceptance Criteria — sau 12 tháng sự kiện vi phạm bị xóa nhưng dòng phiên còn; app dựa vào tuổi của phiên để hiện "không có dữ liệu" thay vì 0; thời hạn lưu của `mandatory_events` và dòng phiên không nêu trong §7.2 (giả định cùng 12 tháng cho sự kiện) (ASSUMPTION A-F11-017, Q-beh-F11-05).

##### 3.3.1.3.3 Skip the Rate for a Session With Zero Actual Duration

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has several reported sessions <br>AND a reported session has an actual duration of 0 seconds |
| | When | The user opens the history view on S11 |
| | Then | The SW shall display the number of violations per hour of the session with 0 seconds as not applicable<br>The SW shall leave that session out of the violation trend<br>The SW shall display the number of violations per hour of the other sessions |
| Input Data | State | 3 sessions in REPORTED state: P with 0 seconds, Q and R |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) showing the report of the last session |
| | Data | P: `actual_seconds` = 0, 0 violation events; Q: 3,600 seconds, 6 events; R: 1,800 seconds, 4 events |
| Output Data | State | The 3 sessions stay in REPORTED state |
| | Audio | Not applicable — the history does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) history view: entry P with the rate not applicable; trend values Q 6.0 and R 8.0 violations per hour |
| | Data | No record written |
| Acceptance Criteria | | 1. The report shall perform 0 divisions by zero for the session P.<br>2. The trend shall contain 2 values, 6.0 and 8.0 violations per hour, and shall not contain a value for P.<br>3. The list shall contain 3 entries. |
| Verification | | Test |
| Dependency | | LD_ReportHistory_UC_001_SC_MAIN_001 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra thời lượng bằng 0 trước khi chia |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>§7.1: live_sessions: actual_seconds |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q20): Then/Acceptance Criteria — phiên có `actual_seconds` = 0 (kết thúc ngay sau khi bắt đầu) không tính được số lần vi phạm mỗi giờ nên hiện "không áp dụng" và không vào xu hướng (ASSUMPTION A-F11-018, Q-beh-F11-06).

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Show an Error When the Session Records Cannot Be Read

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ReportHistory_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has several reported sessions <br>AND the local database cannot be read |
| | When | The user opens the history view on S11 |
| | Then | The SW shall display an error message and a retry button<br>The SW shall display no list and no trend<br>The SW shall keep the state of every session unchanged |
| Input Data | State | 5 sessions in REPORTED state<br>Local database = cannot be read |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) showing the report of the last session |
| | Data | The read of the `live_sessions` rows fails |
| Output Data | State | The 5 sessions stay in REPORTED state |
| | Audio | Not applicable — the history does not use the microphone or any audio |
| | UI | Screen = S11 (Báo cáo) history view: 1 error message and 1 retry button; 0 list entries |
| | Data | No record written |
| Acceptance Criteria | | 1. The error message and the retry button, 2 components, shall be displayed within 1,000 ms after the user opens the history view.<br>2. The view shall display 0 list entries and 0 trend values.<br>3. A tap on the retry button shall repeat the read of the history. |
| Verification | | Test |
| Dependency | | LD_ReportHistory_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi đọc Room được bắt ở lớp truy cập dữ liệu và trả về trạng thái lỗi |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên |
| Interfaces | | IF-REPORT-INPUT, IF-REPORT-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Then/Acceptance Criteria — lỗi đọc dữ liệu cục bộ hiện thông báo lỗi và nút thử lại, không hiện danh sách một phần (ASSUMPTION A-F11-013, Q-beh-F11-02).

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Post-Live Report Creation Latency

| ID | LD_NFR_PERFORMANCE_211 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall create and display the post-live report (actual and target duration, violations by severity, top 3 terms, Execution Rate, blocks presented and mandatory phrase coverage) within 2,000 ms (p95) after S11 opens, for a session of 120 minutes with up to 200 violation events, on the 5 reference devices. |
| Acceptance Criteria | 1. The time from S11 opening to the first frame that shows all the report elements shall be 2,000 ms or less at the 95th percentile on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet), from at least 100 report creations per device.<br>2. The measurement shall use a session of 120 minutes with 200 violation events, 30 milestones with results, 300 sentences in 30 blocks and 30 mandatory phrase events.<br>3. The measurement shall run with the device offline: 0 network requests. |
| Verification | Test |
| Source reference | FR-RPT-001: Báo cáo gồm thời lượng thực tế so với mục tiêu, tổng vi phạm theo mức, top 3 từ vi phạm, Execution Rate, số block được trình bày, độ phủ câu bắt buộc |
| Priority | Medium |

⚠️ Not yet confirmed (Q5): Description và Acceptance Criteria 1–3 — 2,000 ms (p95), phiên 120 phút, 200 sự kiện vi phạm, 30 mốc, 300 câu, ≥100 lần tạo mỗi máy là số của agent; nguồn không nêu thời gian tạo báo cáo (ASSUMPTION A-F11-015, Q-beh-F11-04).

### 4.1.2 History and Trend Display Latency

| ID | LD_NFR_PERFORMANCE_212 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall display the session list and the violation trend of up to 200 sessions within 1,000 ms (p95) after the user opens the history view, on the 5 reference devices. |
| Acceptance Criteria | 1. The time from opening the history view to the first frame that shows the list and the trend shall be 1,000 ms or less at the 95th percentile on each of the 5 reference devices, from at least 100 openings per device.<br>2. The measurement shall use 200 sessions in REPORTED state, each with up to 200 violation events.<br>3. The measurement shall run with the device offline: 0 network requests. |
| Verification | Test |
| Source reference | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên |
| Priority | Low |

⚠️ Not yet confirmed (Q5): Description và Acceptance Criteria 1–2 — 1,000 ms (p95) và cỡ 200 phiên là số của agent; nguồn không nêu (ASSUMPTION A-F11-015, Q-beh-F11-04).

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry; báo cáo chạy sau live. Hành vi khi không đọc được bản ghi nằm ở scenario (xem LD_ReportSummary_UC_001_SC_EXCEPTION_002 và LD_ReportHistory_UC_001_SC_EXCEPTION_001).

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PRIV-001, NFR-PRIV-002 và NFR-SEC-002 thuộc AccountPrivacy. Báo cáo không gọi mạng và chỉ đọc cụm khớp trong sự kiện vi phạm, không đọc transcript hay âm thanh (xem LD_ReportSummary_UC_001_SC_MAIN_001 và LD_ReportSummary_UC_001_SC_ALTERNATE_003); BR-004 chỉ trích.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1 trong Live, TalkBack ở Pre-Live) và NFR-USE-001 thuộc AppSettings. S11 là màn hình Post-Live; SRS này không đặt màu chữ hay cỡ chữ cho S11, nên không tạo thêm mâu thuẫn với Q-spec-01.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle; báo cáo là phép tính ngắn sau live, ngân sách thời gian nằm ở LD_NFR_PERFORMANCE_211 và LD_NFR_PERFORMANCE_212.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện trong tài nguyên, 100% chuỗi) thuộc AppSettings; chuỗi của S11 (nhãn các phần của báo cáo, thông báo lỗi, "không áp dụng", "không có dữ liệu") do SWE.3 đặt trong tài nguyên, chỉ tuyên bố miễn trừ của BR-005 là nguyên văn nguồn.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ReportSummary_UC_001_SC_MAIN_001,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_001,<br>LD_ReportSummary_UC_001_SC_EDGE_002,<br>LD_ReportSummary_UC_002_SC_MAIN_001,<br>LD_ReportSummary_UC_002_SC_ALTERNATE_001,<br>LD_ReportSummary_UC_002_SC_ALTERNATE_002,<br>LD_ReportHistory_UC_001_SC_MAIN_001 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to group the stored events of a session and compute the figures of the report within 2,000 ms (p95) after S11 opens, and to compute the history list and the trend within 1,000 ms (p95). |
| Severity | Medium |
| Risk | The report or the history may appear later than the budget on a throttled low-end device - because the grouping of up to 200 violation events and the trend over up to 200 sessions run on the same SoC as the screen rendering. |

## 5.2 Operating System Impact
No impact identified. The report works on the local records and draws only app UI; it uses no foreground service, audio focus, microphone, permission or notification, and the foreground microphone service ended with the live session (Out of Scope in section 2.2).

## 5.3 Communication Impact
No impact identified. The report and the history run fully on the device and send no network request (see LD_ReportSummary_UC_001_SC_ALTERNATE_003).

## 5.4 Memory / Storage Impact

### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ReportSummary_UC_001_SC_MAIN_001,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_001,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_002,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_003,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_004,<br>LD_ReportSummary_UC_001_SC_ALTERNATE_005,<br>LD_ReportSummary_UC_001_SC_EDGE_001,<br>LD_ReportSummary_UC_001_SC_EDGE_002,<br>LD_ReportSummary_UC_001_SC_EXCEPTION_001,<br>LD_ReportSummary_UC_001_SC_EXCEPTION_002,<br>LD_ReportSummary_UC_002_SC_MAIN_001,<br>LD_ReportSummary_UC_002_SC_ALTERNATE_001,<br>LD_ReportSummary_UC_002_SC_ALTERNATE_002,<br>LD_ReportSummary_UC_002_SC_ALTERNATE_003,<br>LD_ReportSummary_UC_002_SC_EDGE_001,<br>LD_ReportSummary_UC_002_SC_EDGE_002,<br>LD_ReportSummary_UC_002_SC_EDGE_003,<br>LD_ReportSummary_UC_002_SC_EDGE_004,<br>LD_ReportHistory_UC_001_SC_MAIN_001,<br>LD_ReportHistory_UC_001_SC_MAIN_002,<br>LD_ReportHistory_UC_001_SC_ALTERNATE_001,<br>LD_ReportHistory_UC_001_SC_EDGE_001,<br>LD_ReportHistory_UC_001_SC_EDGE_002,<br>LD_ReportHistory_UC_001_SC_EDGE_003,<br>LD_ReportHistory_UC_001_SC_EXCEPTION_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to read the session record, the violation events, the mandatory phrase events, the milestone results and the script progress, and to persist the Execution Rate and the REPORTED state of the session. |
| Severity | Low |
| Risk | The REPORTED state and the Execution Rate of a session may be lost - because the process can be killed before the write completes right after S11 opens; the session then stays ENDED and the report is created again from the same records. |

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-RPT-001 | LD_ReportSummary_UC_001_SC_MAIN_001, LD_ReportSummary_UC_001_SC_ALTERNATE_001, LD_ReportSummary_UC_001_SC_ALTERNATE_002, LD_ReportSummary_UC_001_SC_ALTERNATE_003, LD_ReportSummary_UC_001_SC_ALTERNATE_004, LD_ReportSummary_UC_001_SC_ALTERNATE_005, LD_ReportSummary_UC_001_SC_EDGE_001, LD_ReportSummary_UC_001_SC_EDGE_002, LD_ReportSummary_UC_001_SC_EXCEPTION_001, LD_ReportSummary_UC_001_SC_EXCEPTION_002, LD_ReportSummary_UC_002_SC_MAIN_001, LD_ReportSummary_UC_002_SC_ALTERNATE_001, LD_ReportSummary_UC_002_SC_ALTERNATE_002, LD_ReportSummary_UC_002_SC_ALTERNATE_003, LD_ReportSummary_UC_002_SC_EDGE_001, LD_ReportSummary_UC_002_SC_EDGE_002, LD_ReportSummary_UC_002_SC_EDGE_003, LD_ReportSummary_UC_002_SC_EDGE_004, LD_ReportHistory_UC_001_SC_MAIN_002, LD_NFR_PERFORMANCE_211 |
| FR-RPT-003 | LD_ReportHistory_UC_001_SC_MAIN_001, LD_ReportHistory_UC_001_SC_MAIN_002, LD_ReportHistory_UC_001_SC_ALTERNATE_001, LD_ReportHistory_UC_001_SC_EDGE_001, LD_ReportHistory_UC_001_SC_EDGE_002, LD_ReportHistory_UC_001_SC_EDGE_003, LD_ReportHistory_UC_001_SC_EXCEPTION_001, LD_NFR_PERFORMANCE_212 |
| BR-005 | LD_ReportSummary_UC_001_SC_MAIN_001, LD_ReportSummary_UC_001_SC_ALTERNATE_002, LD_ReportSummary_UC_001_SC_ALTERNATE_004, LD_ReportSummary_UC_001_SC_ALTERNATE_005, LD_ReportHistory_UC_001_SC_MAIN_002 |
| FR-RPT-002 | Deferred (P2) — gợi ý cải thiện bằng AI (chỉ gửi thống kê ẩn danh); không viết scenario trong MVP |
| BR-004 (cite) | Chỉ trích: báo cáo chỉ đọc sự kiện vi phạm (cụm khớp), không đọc transcript hay âm thanh: LD_ReportSummary_UC_001_SC_MAIN_001 |
| FR-SET-002 (cite) | Chỉ trích: chế độ riêng tư chỉ lưu sự kiện vi phạm; AccountPrivacy sở hữu: LD_ReportSummary_UC_001_SC_MAIN_001 |
| FR-LIVE-009 (cite) | Out of scope — LiveDirectorClock (ghi kết quả "Xong"/"Bỏ qua"); báo cáo đọc ở LD_ReportSummary_UC_002_SC_MAIN_001 |
| FR-LIVE-006 (cite) | Out of scope — LiveGuardian (ghi sự kiện vi phạm, severity 1 chỉ ghi vào báo cáo); báo cáo đọc ở LD_ReportSummary_UC_001_SC_ALTERNATE_001; mức 1 của từ khóa riêng (P2) ở LD_ReportSummary_UC_001_SC_ALTERNATE_005 |
| BG-1 | KPI tham chiếu, đo bằng telemetry ngoài báo cáo; xu hướng cùng đơn vị số lần vi phạm/giờ ở LD_ReportHistory_UC_001_SC_MAIN_001 |
| BG-2 | KPI tham chiếu, đo bằng telemetry ngoài báo cáo; Execution Rate đã lưu ở LD_ReportSummary_UC_002_SC_MAIN_001 |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; xem LD_ReportSummary_UC_001_SC_ALTERNATE_002; không viết scenario riêng cho rủi ro |
| PROP-01/C2 (Release P2) | LD_ReportSummary_UC_001_SC_ALTERNATE_004, LD_ReportSummary_UC_001_SC_ALTERNATE_005 |
