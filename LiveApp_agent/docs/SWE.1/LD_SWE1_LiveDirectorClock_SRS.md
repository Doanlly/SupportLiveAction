# LD
Software Requirement Specification — LiveDirectorClock

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (6 UC: 3 DirectorClock, 3 PanicButtons) | Viết đầy đủ function F09 LiveDirectorClock theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): B0 — phần màu chữ của ghi chú Q7 và ghi chú mục 4.4 thành quy tắc màu đã chốt, màu banner mốc giữ nguyên; B5 — âm Ting và rung tại mốc theo cài đặt (sửa LD_DirectorClock_UC_002_SC_MAIN_001, thêm LD_DirectorClock_UC_002_SC_ALTERNATE_003 và LD_DirectorClock_UC_002_SC_ALTERNATE_004). Tổng: 6 UC, 26 scenario | Áp dụng gói PROP-01 (B0, B5); không đổi hoặc đánh số lại ID có sẵn; phần màu chữ của ghi chú Q7 thành quy tắc màu đã chốt (Q7 vẫn dùng cho nội dung, khung và thời điểm tắt của banner) | Claude | - | - |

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
  - [3.2 DirectorClock](#32-directorclock)
    - [3.2.1 DirectorClock – Display Director Clock](#321-directorclock--display-director-clock)
    - [3.2.2 DirectorClock – Announce Timeline Milestone and Record Result](#322-directorclock--announce-timeline-milestone-and-record-result)
    - [3.2.3 DirectorClock – Signal Mandatory-Phrase Milestones to the Guardian](#323-directorclock--signal-mandatory-phrase-milestones-to-the-guardian)
  - [3.3 PanicButtons](#33-panicbuttons)
    - [3.3.1 PanicButtons – Show Panic Buttons for the Session Type](#331-panicbuttons--show-panic-buttons-for-the-session-type)
    - [3.3.2 PanicButtons – Use a Panic Button](#332-panicbuttons--use-a-panic-button)
    - [3.3.3 PanicButtons – Compose Custom Panic Text](#333-panicbuttons--compose-custom-panic-text)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 Vibration Motor (Usage)](#511-vibration-motor-usage)
    - [5.1.2 Speaker / Bluetooth headset output (Usage)](#512-speaker--bluetooth-headset-output-usage)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Audio routing and volume (Constraint)](#521-audio-routing-and-volume-constraint)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 RAM (Usage)](#541-ram-usage)
    - [5.4.2 Room (Usage)](#542-room-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveDirectorClock** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của đồng hồ đạo diễn và bộ panic buttons trong Live Mode (màn hình S10): hiển thị thời gian đã trôi qua, thời gian còn lại và mốc kế tiếp; thông báo khi đến mốc timeline (banner lớn, âm "Ting" tùy chọn, rung) và ghi kết quả "Xong"/"Bỏ qua"; phát tín hiệu mốc lặp và mốc đổi sản phẩm cho Guardian; hiển thị 3 nút panic theo loại phiên và mở popup nội dung panic. Nội dung viết dưới dạng Use Case và Scenario có truy vết về SRS nguồn để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-LIVE-008, FR-LIVE-009, FR-LIVE-010. Module đích: `live-engine` và `ui`; màn hình S10 (Live Mode), riêng việc tự soạn nội dung panic cho gói Pro đặt trên màn hình biên tập (xem LD_PanicButtons_UC_003).

Chỉ trích dẫn (thuộc function khác): BR-002 và FR-SES-002 (bộ panic theo loại phiên; SessionSetup), BR-003 (panic tự soạn là Pro; BillingEntitlement), FR-LIVE-011 (đóng popup panic quay lại đúng câu; LiveTeleprompter), FR-TML-001 và FR-TML-003 (định nghĩa mốc và mốc lặp; TimelinePlanner), FR-LIVE-007 và BR-008 (nhắc câu bắt buộc; LiveGuardian), FR-LIVE-014 (gián đoạn, khôi phục âm lượng; LiveSessionLifecycle), FR-PRE-001 và FR-PRE-002 (tiền kiểm; PreCheck), FR-RPT-001 (Execution Rate; PostLiveReport), FR-SES-001 (thời lượng phiên). Theo PROP-01 còn trích: cài đặt "Rung" và "Âm Ting" của mục "Phản hồi cảnh báo" (B5, thuộc AppSettings) và bảng màu Live (B0, thuộc AppSettings). Dữ liệu dùng: §7.1 `timeline_items`, `panic_templates`, `live_sessions`; Phụ lục G2 và Phụ lục E.4 (âm "Ting" không dùng `STREAM_SYSTEM`).

Đồng hồ đạo diễn và panic chỉ nhắc và hỗ trợ; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005); việc "đã qua tiền kiểm" của nội dung panic không phải là bảo đảm tuân thủ.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Đồng hồ đạo diễn | Thành phần trên S10 hiển thị thời gian đã trôi qua, thời gian còn lại và mốc kế tiếp của phiên (FR-LIVE-008) |
| Thời gian đã trôi qua (elapsed) | Số giây từ lúc phiên vào LIVE; hiển thị dạng mm:ss, phần phút không bị cắt ở 59 (ví dụ 125:30) |
| Thời gian còn lại (remaining) | Thời lượng dự kiến của phiên (`planned_minutes`) trừ thời gian đã trôi qua; không âm |
| Mốc (milestone) | Dòng `timeline_items` gồm thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt (FR-TML-001); do TimelinePlanner định nghĩa |
| Mốc lặp | Mốc có `repeat_every_sec` khác rỗng, dùng cho nhắc câu bắt buộc (FR-TML-003); ở Live chỉ phát tín hiệu cho Guardian, không có banner |
| Banner mốc | Banner lớn hiện khi đến mốc, kèm nút "Xong" và "Bỏ qua" |
| Âm "Ting" | Âm báo ngắn phát một lần khi đến mốc có âm báo bật và cài đặt "Âm Ting" đang bật, qua luồng alarm/notification (FR-LIVE-009, PROP-01/B5) |
| Cài đặt phản hồi cảnh báo | Mục "Phản hồi cảnh báo" ở S12: "Rung" bật/tắt và mức "Nhẹ", "Vừa", "Mạnh"; "Âm Ting" bật/tắt. Mặc định: Rung BẬT mức "Vừa" (200 ms), Âm Ting BẬT. Banner mốc luôn hiện (PROP-01/B5, P2) |
| Kết quả mốc | Bản ghi "done" (bấm "Xong") hoặc "skipped" (bấm "Bỏ qua") kèm thời gian đã trôi qua lúc bấm |
| Execution Rate | Tỷ lệ mốc "Xong" đúng hạn (±2 phút) trên tổng mốc, do PostLiveReport tính (FR-RPT-001) |
| Panic button | Một trong 3 nút cố định cạnh màn hình S10; bấm để mở popup nội dung xử lý tình huống (FR-LIVE-010) |
| Popup panic | Hộp nội dung hiện khi bấm panic button, chứa văn bản mẫu hệ thống hoặc văn bản tự soạn của Pro |
| Mẫu hệ thống / văn bản tự soạn | Bản ghi `panic_templates` có `owner` rỗng (hệ thống) / có `owner` là người dùng (Pro) |
| Tiền kiểm | Quét từ cấm trên thiết bị (FR-PRE-001); "đã qua tiền kiểm" của văn bản panic được định nghĩa ở Condition 18 (mục 3.1) |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| UC / SC | Use Case / Scenario |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/LiveDirectorClock_QA.md` |
| 4 | SRS LiveGuardian (`LD_SWE1_LiveGuardian_SRS.md`) | 0.1 | Bên nhận tín hiệu mốc (IF-GUARDIAN-MILESTONE) |
| 5 | SRS TimelinePlanner (`LD_SWE1_TimelinePlanner_SRS.md`) | 0.1 | Nơi định nghĩa mốc và mốc lặp mà DirectorClock đọc và phát |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 DirectorClock, 3.3 PanicButtons).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveDirectorClock: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveDirectorClock |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Xem đồng hồ và banner mốc; bấm "Xong"/"Bỏ qua"; bấm panic button; (Pro) soạn văn bản panic |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị đồng hồ, banner mốc, 3 panic button và popup panic trên S10 |
| EXT-HAPTIC | Bộ rung | Hardware | Rung khi đến mốc nếu cài đặt "Rung" bật; thời lượng theo mức đã chọn, mặc định 200 ms (PROP-01/B5) |
| EXT-AUDIO-OUT | Đầu ra âm thanh: loa thiết bị, tai nghe có dây hoặc Bluetooth đang kết nối | Hardware | Phát âm "Ting" khi cờ âm báo của mốc và cài đặt "Âm Ting" đều bật (PROP-01/B5) |
| EXT-OS | Hệ điều hành Android (luồng âm alarm/notification, Không làm phiền, định tuyến âm thanh, hướng màn hình) | Internal service | Cấp luồng alarm/notification cho âm "Ting"; báo hướng màn hình ngang/dọc |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Cấp `timeline_items`, `panic_templates`, `live_sessions` (giờ bắt đầu, thời lượng dự kiến); nhận kết quả mốc và văn bản panic tự soạn |
| EXT-DICT | Từ điển cục bộ | Data store | Cấp luật hiệu lực của phiên: ngành nào có câu bắt buộc (BR-001, BR-008) |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát PRECHECK → LIVE, PAUSED_*, FALLBACK, ENDED, RECOVERABLE; cấp giờ bắt đầu và thời lượng dự kiến |
| EXT-GUARDIAN | Guardian (chức năng LiveGuardian) | Internal service | Nhận tín hiệu mốc lặp và mốc đổi sản phẩm; tự quyết nhắc hay không (FR-LIVE-007) |
| EXT-TELEPROMPTER | Teleprompter (chức năng LiveTeleprompter) | Internal service | Nhận thông báo popup panic mở/đóng; giữ vị trí câu và tiếp tục căn chỉnh khi đóng (FR-LIVE-011) |
| EXT-PRECHECK | Tiền kiểm (chức năng PreCheck) | Internal service | Quét văn bản panic tự soạn và trả mức severity |
| EXT-ENTITLEMENT | Quyền lợi Free/Pro (chức năng BillingEntitlement) | Internal service | Cấp Free/Pro (cache offline tối đa 7 ngày) cho việc tự soạn panic (BR-003) |
| EXT-APP-SETTINGS | Cài đặt (chức năng AppSettings) | Internal service | Cấp cài đặt "Rung" (bật/tắt, mức) và "Âm Ting" (bật/tắt) của mục "Phản hồi cảnh báo" (PROP-01/B5, P2); DirectorClock chỉ đọc |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-DIRECTOR-SESSION-STATE | Trạng thái phiên → DirectorClock/PanicButtons | PRECHECK → LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, RECOVERABLE; giờ bắt đầu; thời lượng dự kiến | Đồng hồ bắt đầu, chạy, dừng; panic button hiện theo trạng thái |
| IF-LOCALDB | DirectorClock/PanicButtons ↔ Room | đọc `timeline_items`, `panic_templates`; ghi kết quả mốc và văn bản panic tự soạn | Offline-first |
| IF-UI-CLOCK | DirectorClock ↔ UI | thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp, banner mốc; thao tác "Xong"/"Bỏ qua" | Đồng hồ và banner trên S10 |
| IF-AUDIO-CUE | DirectorClock → OS/đầu ra âm thanh | yêu cầu phát âm "Ting" trên luồng alarm/notification; chỉ gửi khi cờ âm báo của mốc và cài đặt "Âm Ting" đều bật | Âm báo mốc; không dùng `STREAM_SYSTEM` (G2) |
| IF-HAPTIC | DirectorClock → Rung | xung rung theo mức người dùng chọn (mặc định 200 ms); không có xung khi "Rung" TẮT | Rung khi đến mốc |
| IF-GUARDIAN-MILESTONE | DirectorClock → Guardian | mốc lặp câu bắt buộc; mốc đổi sang sản phẩm có câu bắt buộc (kèm sản phẩm và ngành) | Kích hoạt nhắc câu bắt buộc (đã đặt tên ở LiveGuardian) |
| IF-DICT-RULES | Dict → DirectorClock | ngành nào có câu bắt buộc trong luật hiệu lực của phiên | Quyết định mốc đổi sản phẩm nào cần phát tín hiệu |
| IF-UI-PANIC | PanicButtons ↔ UI | 3 panic button, popup panic, trình soạn văn bản panic | Panic trên S10; trình soạn ở Pre-Live |
| IF-OS-ORIENTATION | OS → PanicButtons | hướng màn hình ngang/dọc | Vị trí panic button |
| IF-PANIC-POPUP | PanicButtons → Teleprompter | popup panic mở | Teleprompter giữ vị trí câu; việc đóng và tiếp tục do LiveTeleprompter |
| IF-PRECHECK-SCAN | PanicButtons ↔ PreCheck | văn bản panic → mức severity của cụm khớp và gợi ý thay thế | Tiền kiểm văn bản tự soạn (FR-PRE-001) |
| IF-ENTITLEMENT-STATE | Entitlement → PanicButtons | Free / Pro | Chỉ Pro được tự soạn (BR-003) |
| IF-APP-SETTINGS | AppSettings → DirectorClock | cài đặt "Rung" (bật/tắt, mức "Nhẹ", "Vừa", "Mạnh") và "Âm Ting" (bật/tắt); mặc định: Rung BẬT mức "Vừa", Âm Ting BẬT | Quyết định thông báo mốc có rung và có phát Ting không; banner và nút "Xong"/"Bỏ qua" không phụ thuộc |

## 2.2 SW Boundary
**In Scope**
- Hiển thị thời gian đã trôi qua, thời gian còn lại và mốc kế tiếp; đồng hồ vẫn chạy khi bị gián đoạn (FR-LIVE-008, FR-LIVE-014 trích).
- Thông báo khi đến mốc: banner lớn, âm "Ting" tùy chọn qua luồng alarm/notification (qua tai nghe Bluetooth nếu có), rung; nút "Xong"/"Bỏ qua" và ghi kết quả cho Execution Rate (FR-LIVE-009, FR-TML-001, G2).
- Âm "Ting" và rung tại mốc theo cài đặt "Âm Ting" và "Rung": TẮT thì không phát hoặc 0 rung nhưng banner và nút "Xong"/"Bỏ qua" vẫn hiện; mặc định giữ hành vi hiện có (PROP-01/B5, P2).
- Phát tín hiệu mốc lặp câu bắt buộc và mốc đổi sang sản phẩm có câu bắt buộc cho Guardian (FR-TML-003, FR-LIVE-007 trích; interface IF-GUARDIAN-MILESTONE).
- 3 panic button theo loại phiên, cố định cạnh phải (ngang) hoặc cạnh dưới (dọc), vùng chạm ≥64 dp; popup nội dung panic (FR-LIVE-010, BR-002, §6).
- Panic tự soạn chỉ cho Pro, chỉ dùng khi đã qua tiền kiểm (FR-LIVE-010, BR-003, FR-PRE-001).

**Out of Scope**
- Định nghĩa, tạo, sửa mốc, mốc lặp và khung timeline mẫu (FR-TML-001, FR-TML-002, FR-TML-003, BR-002) — chức năng TimelinePlanner; DirectorClock chỉ phát khi đồng hồ chạy.
- Thẻ nhắc xanh dương, đánh dấu ✓, ghi `mandatory_events`, điều kiện "chưa ghi nhận trong 15 phút" (FR-LIVE-007, BR-008) — chức năng LiveGuardian.
- Đóng popup panic, quay lại đúng câu, tiếp tục căn chỉnh; phím media Bluetooth (FR-LIVE-011, FR-LIVE-012, BR-006) — chức năng LiveTeleprompter.
- Gián đoạn micro/cuộc gọi, checkpoint, khôi phục crash, khôi phục âm lượng, Foreground Service, chuyển trạng thái phiên (FR-LIVE-014, FR-LIVE-015, FR-LIVE-016, C-3) — chức năng LiveSessionLifecycle.
- Quét tiền kiểm, popover thay thế (FR-PRE-001, FR-PRE-002) — chức năng PreCheck; PanicButtons chỉ dùng kết quả.
- Tính Execution Rate và báo cáo (FR-RPT-001) — chức năng PostLiveReport; DirectorClock chỉ ghi kết quả mốc.
- Quyền Free/Pro, cache offline 7 ngày (BR-003, FR-PAY-002) — chức năng BillingEntitlement.
- Nội dung văn bản mẫu hệ thống của panic, bộ phiên và loại phiên (FR-SES-002, BR-002) — chức năng SessionSetup; nội dung seed ngoài phạm vi SWE.1 này.
- Tương phản, cỡ chữ, hướng màn hình, giới hạn nhấp nháy toàn app (NFR-A11Y-001, FR-SET-001) — chức năng AppSettings.
- Cài đặt phản hồi cảnh báo (bật/tắt rung, mức rung, bật/tắt âm "Ting"; PROP-01/B5) — chức năng AppSettings; DirectorClock chỉ đọc cài đặt khi đến mốc.
- Không có hành vi nào khẳng định phiên live "tuân thủ": đồng hồ và panic chỉ hỗ trợ (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). Đồng hồ bắt đầu khi phiên vào `LIVE` và chạy ở mọi trạng thái còn sống của phiên; FR-LIVE-014 nêu rõ "đồng hồ vẫn chạy" ở `PAUSED_INTERRUPTED`. Panic button là điều khiển thủ công, không phụ thuộc ASR.

#### State Machine: SM_LIVEDIRECTORCLOCK_MODES — Chế độ vận hành liên quan
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Đồng hồ bắt đầu ở 00:00; 3 panic button hiện | |
| 2 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | Đồng hồ vẫn chạy; mốc vẫn thông báo; panic button vẫn dùng được | Xem Q1 |
| 3 | PAUSED_MANUAL | tiếp tục | — | LIVE | Đồng hồ vẫn chạy | |
| 4 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Đồng hồ vẫn chạy (FR-LIVE-014); mốc vẫn thông báo; tín hiệu mốc vẫn phát (Guardian tự tạm dừng) | |
| 5 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Đồng hồ vẫn chạy | |
| 6 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | Đồng hồ vẫn chạy; mốc vẫn thông báo; panic button vẫn dùng được | Xem Q1 |
| 7 | FALLBACK | quay lại | — | LIVE | Đồng hồ vẫn chạy | |
| 8 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Đồng hồ dừng; không thông báo mốc, không phát tín hiệu, không hiện panic button nữa | |
| 9 | LIVE | crash | — | RECOVERABLE | Bộ nhớ của đồng hồ (thời gian, lịch mốc) mất | |
| 10 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Đồng hồ dựng lại từ giờ bắt đầu của phiên; mốc đã qua trong lúc crash không thông báo | Xem Q2 |

⚠️ Not yet confirmed (Q1): T-STM dòng 2 và 6 — ở PAUSED_MANUAL và FALLBACK đồng hồ vẫn chạy, mốc vẫn thông báo và panic button vẫn dùng được, vì "tạm dừng" chỉ áp cho cuộn teleprompter còn buổi phát trên sàn vẫn tiếp diễn; không có scenario riêng (ASSUMPTION A-F09-001, Q-beh-F09-01).

⚠️ Not yet confirmed (Q2): T-STM dòng 10 — sau crash thời gian đã trôi qua tính lại từ giờ bắt đầu thật của phiên (`live_sessions.started_at`), tức gồm cả thời gian ứng dụng bị tắt vì buổi phát vẫn tiếp diễn; mốc có giờ nằm trong khoảng tắt không thông báo bù, không phát tín hiệu và không có kết quả (ASSUMPTION A-F09-002, Q-beh-F09-02).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | The session is in PRECHECK state | Session state = PRECHECK; the pre-live checklist is displayed. |
| 3 | the session has a planned duration of 60 minutes | `live_sessions.planned_minutes` = 60 (FR-SES-001), i.e. 3,600 seconds. |
| 4 | the timeline contains a milestone at 10:00 with the sound enabled | The `timeline_items` of the session contain a milestone with `at_seconds` = 600, `sound` = on, an action type, a content text and an empty `repeat_every_sec` (FR-TML-001). |
| 5 | the timeline contains a milestone at 10:00 with the sound disabled | As condition 4 but `sound` = off. |
| 6 | the timeline contains milestones at 10:00 and 20:00 with the sound enabled | Two milestones with `at_seconds` = 600 and 1200, `sound` = on, an empty `repeat_every_sec`, and no other milestone. |
| 7 | the timeline contains a single milestone at 10:00 with the sound enabled | As condition 4 and the timeline contains no other milestone. |
| 8 | the milestone banner for the milestone at 10:00 is displayed | The large banner of the milestone at 10:00 is displayed on S10 with the buttons "Xong" and "Bỏ qua"; no result is recorded for the milestone. |
| 9 | a Bluetooth headset is connected | A Bluetooth audio headset is connected to the device and is an audio output chosen by Android. |
| 10 | the alarm and notification volume is muted | The Android alarm and notification stream volume is 0, or Do Not Disturb blocks alarm and notification sounds. |
| 11 | the timeline contains a repeat milestone every 15 minutes for the TPBVSK mandatory phrase | A milestone with `at_seconds` = 900 and `repeat_every_sec` = 900 exists as the repeat milestone of the TPBVSK mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (FR-TML-003, BR-008). |
| 12 | the timeline contains a milestone at 20:00 that introduces a product of the TPBVSK category | A milestone with `at_seconds` = 1200 and a related product of the TPBVSK category exists; the effective rules contain the TPBVSK mandatory phrase (BR-008). |
| 13 | the timeline contains a milestone at 20:00 that introduces a product of a category without a mandatory phrase | A milestone with `at_seconds` = 1200 and a related product exists; the effective rules contain no mandatory phrase for the category of the product. |
| 14 | the session type is sales | `live_sessions.session_type` = sales (BR-002); the panic set of sales applies. |
| 15 | the session type is a sharing type (knowledge or review) | `live_sessions.session_type` = knowledge or review (BR-002); both belong to the sharing types of A-3, and the panic set of sharing applies. |
| 16 | the device is in landscape orientation | The screen orientation of the device is landscape. |
| 17 | no custom panic text is stored for the button "Phòng vắng" | No `panic_templates` record with an owner exists for the session type and the button "Phòng vắng"; the system template (owner empty) exists. |
| 18 | a custom panic text with precheck status passed is stored for the button "Phòng vắng" | A `panic_templates` record of the user exists for the session type and the button "Phòng vắng"; its precheck status = passed, i.e. the last precheck scan of the text found no severity 3 term. |
| 19 | a custom panic text with precheck status not passed is stored for the button "Phòng vắng" | As condition 18 but the precheck status = not passed, i.e. the last precheck scan of the text found a severity 3 term. |
| 20 | the user has the Free plan | Entitlement = Free (BR-003). |
| 21 | the user has the Pro plan | Entitlement = Pro (BR-003), valid or within the 7-day offline cache. |
| 22 | the panic editor is displayed for the session type sales | The editor of the panic texts of the session type sales is displayed in Pre-Live. |
| 23 | the typed panic text contains no severity 3 term | The text typed in the panic editor contains no term of severity 3 of the effective rules. |
| 24 | the typed panic text contains the severity 3 term "trị dứt điểm" | The text typed in the panic editor contains the phrase "trị dứt điểm". |
| 25 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with severity 3 and the replacement "hỗ trợ cải thiện". |

## 3.2 DirectorClock
Description: Đồng hồ đạo diễn trên Live Mode: hiển thị thời gian đã trôi qua, thời gian còn lại và mốc kế tiếp; khi đến mốc timeline thì thông báo bằng banner lớn, âm "Ting" tùy chọn và rung, ghi kết quả "Xong"/"Bỏ qua" cho Execution Rate; và phát tín hiệu mốc lặp câu bắt buộc, mốc đổi sang sản phẩm có câu bắt buộc cho Guardian. Mốc do TimelinePlanner định nghĩa; hoàn toàn trên thiết bị, không cần mạng.

### 3.2.1 DirectorClock – Display Director Clock
ID: LD_DirectorClock_UC_001<br>
Description: The SW shall display the elapsed time, the remaining time and the next milestone of the session on the Live Mode screen, and shall keep the clock running while the session is in LIVE state or paused by an interruption.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Start the Clock When the Session Enters LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the session has a planned duration of 60 minutes <br>AND the timeline contains a milestone at 10:00 with the sound enabled |
| | When | The system detects that the session changes from PRECHECK state to LIVE state |
| | Then | The SW shall start the elapsed time at 00:00<br>The SW shall display the remaining time 60:00<br>The SW shall display the next milestone 10:00 with the content of the milestone |
| Input Data | State | Session state = PRECHECK<br>Clock = Not started |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Planned duration = 60 minutes (3,600 seconds); milestone `at_seconds` = 600, `sound` = on |
| Output Data | State | Session state = LIVE<br>Clock = Running |
| | Audio | Unchanged — no sound is played when the clock starts |
| | UI | Screen = S10 (Live Mode); elapsed time "00:00"; remaining time "60:00"; next milestone "10:00" with the content of the milestone |
| | Data | Elapsed = 0 seconds; remaining = 3,600 seconds; next milestone `at_seconds` = 600 |
| Acceptance Criteria | | 1. The clock shall display the elapsed time 00:00 and the remaining time 60:00 within 1 second after the session enters LIVE state.<br>2. The elapsed time shall increase by 1 second and the remaining time shall decrease by 1 second at least once every 1 second while the session is in LIVE state.<br>3. The next-milestone display shall show the time 10:00 and the content of the milestone within 1 second after the session enters LIVE state.<br>4. The displayed elapsed time shall deviate from the device clock by no more than 1 second after 60 minutes of running. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thời gian đã trôi qua suy ra từ giờ bắt đầu phiên lưu trên thiết bị; không dùng mạng |
| Source reference | | FR-LIVE-008: "Đồng hồ đạo diễn: thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}"<br>FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}" |
| Interfaces | | IF-DIRECTOR-SESSION-STATE, IF-LOCALDB, IF-UI-CLOCK |

⚠️ Not yet confirmed (Q3): Acceptance Criteria 1, 2 và 4 — dạng mm:ss với phần phút không cắt ở 59, nhịp cập nhật 1 giây và độ lệch ≤1 giây sau 60 phút là giả định; FR-LIVE-008 không nêu định dạng hay độ chính xác (ASSUMPTION A-F09-003, Q-spec-F09-01).

⚠️ Not yet confirmed (Q4): Output UI — "mốc kế tiếp" chỉ gồm mốc có thông báo (thời điểm và nội dung); mốc lặp (`repeat_every_sec` khác rỗng) là mốc chỉ phát tín hiệu cho Guardian nên không hiện làm mốc kế tiếp, không có banner và không tính vào Execution Rate (ASSUMPTION A-F09-004, Q-spec-F09-02).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Advance the Next Milestone When a Milestone Is Reached

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains milestones at 10:00 and 20:00 with the sound enabled |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the next milestone 20:00 with the content of the milestone |
| Input Data | State | Session state = LIVE<br>Clock = Running |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); next milestone "10:00" displayed |
| | Data | Milestones `at_seconds` = 600 and 1200; elapsed time = 09:59 before the trigger |
| Output Data | State | Clock = Running<br>Session state = LIVE |
| | Audio | Unchanged — the announcement of the milestone at 10:00 is LD_DirectorClock_UC_002_SC_MAIN_001 |
| | UI | Next milestone "20:00" with the content of the milestone |
| | Data | Next milestone `at_seconds` = 1200 |
| Acceptance Criteria | | 1. The next-milestone display shall change from 10:00 to 20:00 within 1 second after the elapsed time reaches 10:00. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — lịch mốc nằm sẵn trong bộ nhớ trong suốt phiên |
| Source reference | | FR-LIVE-008: "Đồng hồ đạo diễn: … mốc kế tiếp"<br>FR-TML-001: "Mốc gồm: {thời điểm mm:ss, …, nội dung, …}" |
| Interfaces | | IF-UI-CLOCK |

##### 3.2.1.2.2 Keep the Clock Running While the Microphone Is Interrupted

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session has a planned duration of 60 minutes |
| | When | The system detects that the session changes from LIVE state to PAUSED_INTERRUPTED state |
| | Then | The SW shall keep the elapsed time running<br>The SW shall keep the remaining time running |
| Input Data | State | Session state = LIVE<br>Clock = Running |
| | Audio | Microphone lost to a call or another app |
| | UI | Screen = S10 (Live Mode) |
| | Data | Planned duration = 3,600 seconds; elapsed time = 12:00 before the trigger |
| Output Data | State | Session state = PAUSED_INTERRUPTED<br>Clock = Running |
| | Audio | Unchanged — no sound is played by the clock |
| | UI | Elapsed time and remaining time keep changing every second; the banner "Mất micro" is shown by LiveSessionLifecycle |
| | Data | Elapsed time = 12:00 plus the seconds spent in PAUSED_INTERRUPTED |
| Acceptance Criteria | | 1. The elapsed time shall increase by 1 second and the remaining time shall decrease by 1 second at least once every 1 second while the session is in PAUSED_INTERRUPTED state.<br>2. After the session returns to LIVE state the displayed elapsed time shall equal the time since the clock start within 1 second. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001; LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — đồng hồ dựa trên giờ bắt đầu phiên, không dựa vào ASR hay micro |
| Source reference | | FR-LIVE-014: "Chuyển trạng thái PAUSED_INTERRUPTED; đồng hồ vẫn chạy; hiện banner 'Mất micro'"<br>FR-LIVE-008: "Đồng hồ đạo diễn: thời gian đã trôi qua, thời gian còn lại" |
| Interfaces | | IF-DIRECTOR-SESSION-STATE, IF-UI-CLOCK |

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Keep Remaining Time at 00:00 After the Planned Duration

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session has a planned duration of 60 minutes |
| | When | The system detects that the elapsed time reaches 60:00 |
| | Then | The SW shall display the remaining time 00:00<br>The SW shall keep the elapsed time running<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Clock = Running |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Planned duration = 3,600 seconds; elapsed time = 59:59 before the trigger |
| Output Data | State | Session state = LIVE<br>Clock = Running (past the planned duration) |
| | Audio | Unchanged — no sound is played by the clock |
| | UI | Remaining time "00:00"; elapsed time "60:00", then "60:01" |
| | Data | Remaining = 0 seconds (never negative); elapsed = 3,600 seconds and increasing |
| Acceptance Criteria | | 1. The remaining time shall be 00:00 at the elapsed time 60:00 and shall still be 00:00 at the elapsed time 61:00.<br>2. The elapsed time shall keep increasing by 1 second every 1 second after 60:00.<br>3. The clock shall cause 0 changes of the session state. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thời gian còn lại là phép trừ chặn dưới ở 0 |
| Source reference | | FR-LIVE-008: "thời gian đã trôi qua, thời gian còn lại"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}"<br>BR-003: "Thời lượng/phiên: Free 30 phút, Pro không giới hạn" |
| Interfaces | | IF-UI-CLOCK, IF-DIRECTOR-SESSION-STATE |

⚠️ Not yet confirmed (Q5): Description/Output — quá thời lượng dự kiến thì thời gian còn lại dừng ở 00:00, thời gian đã trôi qua vẫn chạy và đồng hồ không tự kết thúc phiên; Product Variant = Pro vì Free kết thúc ở 30 phút do LiveSessionLifecycle (BR-003, T-STM dòng 8); thời lượng dự kiến của Free do SessionSetup giới hạn tối đa 30 phút (ASSUMPTION A-F09-005, Q-beh-F09-03).

##### 3.2.1.3.2 Show No Next Milestone After the Last Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a single milestone at 10:00 with the sound enabled |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the placeholder "Không có mốc kế tiếp" in place of the next milestone<br>The SW shall keep the elapsed time and the remaining time displayed |
| Input Data | State | Session state = LIVE<br>Clock = Running |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); next milestone "10:00" displayed |
| | Data | One milestone `at_seconds` = 600; no later milestone; elapsed time = 09:59 before the trigger |
| Output Data | State | Clock = Running<br>Session state = LIVE |
| | Audio | Unchanged — the announcement of the milestone at 10:00 is LD_DirectorClock_UC_002_SC_MAIN_001 |
| | UI | Next milestone = placeholder "Không có mốc kế tiếp"; elapsed time and remaining time still displayed |
| | Data | Next milestone = none |
| Acceptance Criteria | | 1. The placeholder "Không có mốc kế tiếp" shall replace the next-milestone display within 1 second after the elapsed time reaches 10:00.<br>2. The elapsed time and the remaining time, 2 values, shall remain displayed and keep changing every second. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — không còn mốc có giờ lớn hơn thời gian đã trôi qua |
| Source reference | | FR-LIVE-008: "Đồng hồ đạo diễn: … mốc kế tiếp"<br>FR-TML-001: "Mốc gồm: {thời điểm mm:ss, …}" |
| Interfaces | | IF-UI-CLOCK |

⚠️ Not yet confirmed (Q6): Then/Output UI — chuỗi "Không có mốc kế tiếp" là giả định (nguồn không nêu chuỗi); cùng chuỗi hiện từ lúc vào LIVE khi timeline không có mốc nào (ASSUMPTION A-F09-006, Q-spec-F09-03).

#### 3.2.1.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — đồng hồ không có đầu vào người dùng nào có thể sai; (2) trạng thái phiên — gián đoạn micro xem LD_DirectorClock_UC_001_SC_ALTERNATE_002, các trạng thái tạm dừng khác xem T-STM dòng 2 và 6 (Q1); (3) dịch vụ ngoài — đồng hồ không dùng mạng, ASR hay Supabase; (4) phần cứng — không dùng trực tiếp micro, loa hay pin.

### 3.2.2 DirectorClock – Announce Timeline Milestone and Record Result
ID: LD_DirectorClock_UC_002<br>
Description: The SW shall announce a timeline milestone with a large banner, an optional Ting sound and a vibration (the Ting sound and the vibration according to the alert feedback settings) when the elapsed time reaches the milestone, and shall record the result "Xong" or "Bỏ qua" chosen by the user for the Execution Rate.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Announce Milestone with Ting

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound enabled |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the large milestone banner with the content of the milestone<br>The SW shall play the Ting once on the alarm/notification audio stream according to the Ting sound setting (ON by default)<br>The SW shall vibrate the device according to the vibration setting (200 ms at the default level "Vừa")<br>The SW shall display the buttons "Xong" and "Bỏ qua" on the banner |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced)<br>Alert feedback settings = default (vibration ON, level "Vừa"; Ting sound ON) |
| | Audio | Alarm/notification stream volume above 0; the media stream may be muted by the session |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = on; action type, content and related product as defined in the timeline |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua")<br>Session state = LIVE |
| | Audio | One Ting played on the alarm/notification stream; no use of `STREAM_SYSTEM`; no stream volume changed |
| | UI | Large banner with the content of the milestone (white `#FFFFFF` text on `#000000`, framed by `#FBBF24`); vibration = 200 ms (default setting: vibration ON, level "Vừa"); buttons "Xong" and "Bỏ qua" each with a touch area of at least 64 dp |
| | Data | No milestone result recorded yet |
| Acceptance Criteria | | 1. The banner shall be displayed within 1 second after the elapsed time reaches 10:00.<br>2. The Ting shall be played once, for at most 2 seconds, on the alarm/notification stream when the Ting sound setting is ON (default) and shall be audible while the media stream is muted.<br>3. The device shall vibrate for 200 ms (the duration of the default level "Vừa") within 1 second after the elapsed time reaches 10:00 when the vibration setting is ON, and 0 times when it is OFF.<br>4. The buttons "Xong" and "Bỏ qua" shall each have a touch area of at least 64 dp x 64 dp.<br>5. The Ting shall use 0 times the system stream `STREAM_SYSTEM` and the SW shall change 0 stream volumes. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — luồng alarm/notification tách khỏi luồng media nên âm "Ting" vẫn nghe được khi tắt tiếng media của phiên (G2) |
| Source reference | | FR-LIVE-009: "Đến mốc timeline: banner lớn, âm 'Ting' tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung. Người dùng bấm 'Xong'/'Bỏ qua'"<br>FR-TML-001: "âm báo bật/tắt"<br>G2: tắt `STREAM_MUSIC` thì cũng tắt luôn âm "Ting" của app; cảnh báo bằng rung hoặc `STREAM_ALARM`<br>§6: "Vùng chạm tối thiểu 64dp trong Live"<br>PROP-01/B5: âm "Ting" và rung tại mốc theo cài đặt "Âm Ting" và "Rung"; banner luôn bật (chủ dự án duyệt 2026-12-14)<br>PROP-01/B0: màu chữ banner theo quy tắc màu đã chốt, chữ `#FFFFFF` trên nền `#000000` (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC, IF-APP-SETTINGS |

⚠️ Not yet confirmed (Q7): Then/Output UI — nội dung banner gồm nội dung mốc, màu chữ `#FFFFFF` trên nền `#000000`, khung `#FBBF24` và banner giữ tới khi bấm "Xong"/"Bỏ qua" hoặc bị banner mốc kế thay; nguồn chỉ nêu "banner lớn". Màu chữ tuân theo quy tắc màu đã chốt (PROP-01/B0: chữ `#FFFFFF` 21,00:1 trên nền `#000000`; không đặt chữ trên nền `#DC2626`); banner không che 3 panic button (ASSUMPTION A-F09-007, Q-spec-F09-04).

⚠️ Not yet confirmed (Q8): Acceptance Criteria 2 và 3 — âm "Ting" dài tối đa 2 giây, phát một lần; rung một xung, mặc định 200 ms của mức "Vừa" (cùng độ dài với FR-LIVE-006, mức chốt bởi PROP-01/B5) và vẫn rung khi mốc tắt âm báo; nguồn không nêu độ dài của Ting (ASSUMPTION A-F09-008, Q-spec-F09-05).

Business Rule: Âm "Ting" tùy chọn theo cờ âm báo của từng mốc (FR-TML-001) và theo cài đặt "Âm Ting" ở S12 (PROP-01/B5, P2: mặc định BẬT; Ting chỉ phát khi cả hai đều BẬT); banner và nút "Xong"/"Bỏ qua" luôn có khi đến mốc; rung theo cài đặt "Rung" ở S12 (mặc định BẬT, mức "Vừa" = 200 ms; TẮT thì 0 rung, xem LD_DirectorClock_UC_002_SC_ALTERNATE_003). Các scenario khác của UC này mô tả cài đặt mặc định (rung BẬT mức "Vừa", "Âm Ting" BẬT) (ASSUMPTION A-F09-021, A-F09-022). Nguồn xác định luồng alarm/notification vì `STREAM_SYSTEM` không triệt tiêu được beep và tắt `STREAM_MUSIC` làm mất âm "Ting" (G2, Phụ lục E.4). DirectorClock không đổi âm lượng nào; việc khôi phục âm lượng khi rời phiên thuộc LiveSessionLifecycle (FR-LIVE-014).

##### 3.2.2.1.2 Record Milestone as Done

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the milestone banner for the milestone at 10:00 is displayed |
| | When | The user taps the button "Xong" |
| | Then | The SW shall close the milestone banner<br>The SW shall record the result done for the milestone with the elapsed time of the tap |
| Input Data | State | Session state = LIVE<br>Milestone state = Announced |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); banner of the milestone at 10:00 displayed |
| | Data | Milestone `at_seconds` = 600; elapsed time at the tap = 10:20 (620 seconds) |
| Output Data | State | Milestone state = Done |
| | Audio | Unchanged — no sound is played |
| | UI | Banner closed; the next milestone is displayed |
| | Data | One milestone result recorded (milestone id, result = done, elapsed seconds at the tap = 620) |
| Acceptance Criteria | | 1. The banner shall be closed within 1 second after the tap.<br>2. Exactly 1 result record with the result done shall be stored for the milestone, with the elapsed seconds of the tap accurate to 1 second. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi một dòng vào cơ sở dữ liệu cục bộ, không dùng mạng |
| Source reference | | FR-LIVE-009: "Người dùng bấm 'Xong'/'Bỏ qua'; kết quả được ghi lại cho Execution Rate"<br>FR-RPT-001: "Execution Rate = mốc 'Xong' đúng hạn (±2 phút) / tổng mốc" |
| Interfaces | | IF-UI-CLOCK, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Output Data — §7.1 `timeline_items` không có trường kết quả; kết quả mốc được ghi thành bản ghi gồm mã mốc, kết quả (done/skipped) và số giây đã trôi qua lúc bấm; việc phân loại "đúng hạn ±2 phút" và tính Execution Rate do PostLiveReport làm từ bản ghi này (ASSUMPTION A-F09-009, Q-spec-F09-06).

Business Rule: DirectorClock chỉ ghi kết quả; "đúng hạn (±2 phút)" so sánh thời điểm bấm với giờ của mốc và là phép tính của báo cáo (FR-RPT-001).

##### 3.2.2.1.3 Record Milestone as Skipped

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_MAIN_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the milestone banner for the milestone at 10:00 is displayed |
| | When | The user taps the button "Bỏ qua" |
| | Then | The SW shall close the milestone banner<br>The SW shall record the result skipped for the milestone with the elapsed time of the tap |
| Input Data | State | Session state = LIVE<br>Milestone state = Announced |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); banner of the milestone at 10:00 displayed |
| | Data | Milestone `at_seconds` = 600; elapsed time at the tap = 10:20 (620 seconds) |
| Output Data | State | Milestone state = Skipped |
| | Audio | Unchanged — no sound is played |
| | UI | Banner closed; the next milestone is displayed |
| | Data | One milestone result recorded (milestone id, result = skipped, elapsed seconds at the tap = 620) |
| Acceptance Criteria | | 1. The banner shall be closed within 1 second after the tap.<br>2. Exactly 1 result record with the result skipped shall be stored for the milestone, with the elapsed seconds of the tap accurate to 1 second. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi một dòng vào cơ sở dữ liệu cục bộ, không dùng mạng |
| Source reference | | FR-LIVE-009: "Người dùng bấm 'Xong'/'Bỏ qua'; kết quả được ghi lại cho Execution Rate"<br>FR-RPT-001: "Execution Rate = mốc 'Xong' đúng hạn (±2 phút) / tổng mốc" |
| Interfaces | | IF-UI-CLOCK, IF-LOCALDB |

Business Rule: Mốc "Bỏ qua" không được tính là "Xong" đúng hạn trong Execution Rate (FR-RPT-001).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Announce Milestone Without Ting

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound disabled |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the large milestone banner with the content of the milestone<br>The SW shall vibrate the device<br>The SW shall not play the Ting |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced) |
| | Audio | Alarm/notification stream volume above 0 |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = off |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua") |
| | Audio | No Ting played; no sound |
| | UI | Large banner with buttons "Xong" and "Bỏ qua"; vibration = 200 ms |
| | Data | No milestone result recorded yet |
| Acceptance Criteria | | 1. The banner shall be displayed within 1 second after the elapsed time reaches 10:00.<br>2. The device shall vibrate for 200 ms within 1 second after the elapsed time reaches 10:00.<br>3. The SW shall play the Ting 0 times. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cờ âm báo của mốc quyết định có phát âm hay không |
| Source reference | | FR-LIVE-009: "âm 'Ting' tùy chọn"<br>FR-TML-001: "âm báo bật/tắt" |
| Interfaces | | IF-UI-CLOCK, IF-HAPTIC |

##### 3.2.2.2.2 Play Ting Through a Bluetooth Headset

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound enabled <br>AND a Bluetooth headset is connected |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall play the Ting once through the Bluetooth headset<br>The SW shall display the large milestone banner with the content of the milestone<br>The SW shall vibrate the device |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced) |
| | Audio | Bluetooth headset connected; alarm/notification stream volume above 0 |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = on |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua") |
| | Audio | One Ting played through the Bluetooth headset on the alarm/notification stream |
| | UI | Large banner with buttons "Xong" and "Bỏ qua"; vibration = 200 ms |
| | Data | No milestone result recorded yet |
| Acceptance Criteria | | 1. The Ting shall be heard once in the Bluetooth headset within 1 second after the elapsed time reaches 10:00.<br>2. The banner shall be displayed within 1 second after the elapsed time reaches 10:00.<br>3. The device shall vibrate for 200 ms within 1 second after the elapsed time reaches 10:00. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — luồng alarm/notification có đi qua tai nghe Bluetooth hay không phụ thuộc phiên bản Android và OEM; nguồn yêu cầu POC trên từng OEM (Q10) |
| Source reference | | FR-LIVE-009: "âm 'Ting' tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có)"<br>G2: "Cần POC trên từng OEM" |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC |

⚠️ Not yet confirmed (Q10): Technical Feasibility/Acceptance Criteria 1 — định tuyến luồng alarm/notification sang tai nghe Bluetooth chưa xác minh; nếu một OEM chỉ phát qua loa thì phải ghi nhận ở POC (ASSUMPTION A-F09-010, Q-beh-F09-04).

##### 3.2.2.2.3 Announce Milestone Without Vibration When the User Turned Vibration Off

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound enabled <br>AND the user turned off the vibration in the alert feedback settings |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the large milestone banner with the content of the milestone<br>The SW shall play the Ting once on the alarm/notification audio stream<br>The SW shall not vibrate the device<br>The SW shall display the buttons "Xong" and "Bỏ qua" on the banner |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced)<br>Vibration setting = OFF<br>Ting sound setting = ON (default) |
| | Audio | Alarm/notification stream volume above 0; the media stream may be muted by the session |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = on; action type, content and related product as defined in the timeline |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua")<br>Session state = LIVE |
| | Audio | One Ting played on the alarm/notification stream; no use of `STREAM_SYSTEM`; no stream volume changed |
| | UI | Large banner with the content of the milestone (white `#FFFFFF` text on `#000000`, framed by `#FBBF24`); vibration = none; buttons "Xong" and "Bỏ qua" each with a touch area of at least 64 dp |
| | Data | No milestone result recorded yet |
| Acceptance Criteria | | 1. The banner shall be displayed within 1 second after the elapsed time reaches 10:00, with the same timing as when the vibration is ON.<br>2. The Ting shall be played once, for at most 2 seconds, on the alarm/notification stream.<br>3. The device shall vibrate 0 times for the milestone.<br>4. The buttons "Xong" and "Bỏ qua" shall each have a touch area of at least 64 dp x 64 dp. |
| Verification | | Test |
| Dependency | | LD_AlertFeedback_UC_001_SC_MAIN_001 (State) — the user turned off the vibration in the alert feedback settings; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_TimelinePlan_UC_001_SC_MAIN_001 (Data) — the timeline contains a milestone at 10:00 with the sound enabled |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — rung là một lệnh riêng của thông báo mốc; bỏ lệnh rung không đổi việc hiện banner và phát Ting |
| Source reference | | FR-LIVE-009: "Đến mốc timeline: banner lớn, âm 'Ting' tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung. Người dùng bấm 'Xong'/'Bỏ qua'"<br>PROP-01/B5: âm "Ting" và rung tại mốc theo cài đặt; banner luôn bật, không tắt được (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC, IF-APP-SETTINGS |

⚠️ Not yet confirmed (Q20): Then và Acceptance Criteria — FR-LIVE-009 nêu rung là một phần của thông báo mốc; PROP-01/B5 cho người dùng tắt rung hoặc đổi mức. Giả định: "Rung" TẮT thì 0 rung và mọi thành phần khác của thông báo giữ nguyên (banner, Ting, nút); thời lượng của mức "Nhẹ" và "Mạnh" do AppSettings quy định (ASSUMPTION A-F09-021, Q-spec-F09-12).

Business Rule: Phát hành P2 (PROP-01/B5) — không thuộc MVP; không chặn việc phát hành MVP. Cài đặt "Rung" chỉ ảnh hưởng việc rung; banner và nút "Xong"/"Bỏ qua" luôn có khi đến mốc.

##### 3.2.2.2.4 Announce Milestone Without Ting When the User Turned the Ting Sound Off

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound enabled <br>AND the user turned off the Ting sound in the alert feedback settings |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the large milestone banner with the content of the milestone<br>The SW shall vibrate the device according to the vibration setting (200 ms at the default level "Vừa")<br>The SW shall not play the Ting<br>The SW shall display the buttons "Xong" and "Bỏ qua" on the banner |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced)<br>Ting sound setting = OFF<br>Vibration setting = ON, level "Vừa" (default) |
| | Audio | Alarm/notification stream volume above 0 |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = on |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua") |
| | Audio | No Ting played; no sound |
| | UI | Large banner with buttons "Xong" and "Bỏ qua"; vibration = 200 ms (default setting: vibration ON, level "Vừa") |
| | Data | No milestone result recorded yet |
| Acceptance Criteria | | 1. The banner shall be displayed within 1 second after the elapsed time reaches 10:00.<br>2. The device shall vibrate for 200 ms (the duration of the default level "Vừa") within 1 second after the elapsed time reaches 10:00.<br>3. The SW shall play the Ting 0 times although the sound of the milestone is enabled. |
| Verification | | Test |
| Dependency | | LD_AlertFeedback_UC_001_SC_MAIN_001 (State) — the user turned off the Ting sound in the alert feedback settings; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_TimelinePlan_UC_001_SC_MAIN_001 (Data) — the timeline contains a milestone at 10:00 with the sound enabled |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cài đặt "Âm Ting" chỉ quyết định có gửi yêu cầu phát âm hay không; banner và rung không phụ thuộc luồng âm thanh |
| Source reference | | FR-LIVE-009: "Đến mốc timeline: banner lớn, âm 'Ting' tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung. Người dùng bấm 'Xong'/'Bỏ qua'"<br>FR-TML-001: "âm báo bật/tắt"<br>PROP-01/B5: bật/tắt âm "Ting" theo cài đặt; banner luôn bật, không tắt được (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC, IF-APP-SETTINGS |

⚠️ Not yet confirmed (Q21): Then và Acceptance Criteria — PROP-01/B5 cho bật/tắt "Âm Ting" nhưng không nêu quan hệ với cờ âm báo của từng mốc (FR-TML-001). Giả định: cài đặt "Âm Ting" là công tắc chung nằm trên cờ của mốc: Ting chỉ phát khi cả hai đều BẬT; cài đặt TẮT thì không mốc nào phát Ting, banner và rung (theo cài đặt "Rung") giữ nguyên (ASSUMPTION A-F09-022, Q-spec-F09-13).

Business Rule: Phát hành P2 (PROP-01/B5) — không thuộc MVP; không chặn việc phát hành MVP. Cài đặt "Âm Ting" chỉ ảnh hưởng việc phát Ting; âm lượng các luồng không đổi (FR-LIVE-014) và banner luôn có khi đến mốc.

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Replace an Unanswered Banner at the Next Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains milestones at 10:00 and 20:00 with the sound enabled <br>AND the milestone banner for the milestone at 10:00 is displayed |
| | When | The system detects that the elapsed time reaches 20:00 |
| | Then | The SW shall replace the banner of the milestone at 10:00 with the banner of the milestone at 20:00<br>The SW shall record no result for the milestone at 10:00<br>The SW shall play the Ting once on the alarm/notification audio stream<br>The SW shall vibrate the device |
| Input Data | State | Session state = LIVE<br>Milestone state at 10:00 = Announced (unanswered) |
| | Audio | Alarm/notification stream volume above 0 |
| | UI | Screen = S10 (Live Mode); banner of the milestone at 10:00 displayed |
| | Data | Milestones `at_seconds` = 600 and 1200; `sound` = on; no result for the milestone at 10:00 |
| Output Data | State | Milestone state at 10:00 = Unanswered (no result)<br>Milestone state at 20:00 = Announced |
| | Audio | One Ting played on the alarm/notification stream |
| | UI | Exactly one banner displayed, the banner of the milestone at 20:00, with buttons "Xong" and "Bỏ qua"; vibration = 200 ms |
| | Data | 0 result records for the milestone at 10:00 |
| Acceptance Criteria | | 1. Exactly 1 banner shall be displayed, the banner of the milestone at 20:00, within 1 second after the elapsed time reaches 20:00.<br>2. 0 result records shall exist for the milestone at 10:00.<br>3. The Ting shall be played once, for at most 2 seconds.<br>4. The device shall vibrate for 200 ms within 1 second after the elapsed time reaches 20:00. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mỗi mốc có trạng thái riêng trong bộ nhớ |
| Source reference | | FR-LIVE-009: "Đến mốc timeline: banner lớn, âm 'Ting' tùy chọn … và rung"<br>FR-RPT-001: "Execution Rate = mốc 'Xong' đúng hạn (±2 phút) / tổng mốc" |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC |

⚠️ Not yet confirmed (Q11): Then/Output — mốc chưa trả lời không có kết quả (không tính "Xong") và banner mốc mới thay banner cũ; nguồn không nêu việc hết hạn của banner (ASSUMPTION A-F09-011, Q-beh-F09-05).

#### 3.2.2.4 Exception Scenario
##### 3.2.2.4.1 Announce Milestone When the Ting Cannot Be Heard

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 10:00 with the sound enabled <br>AND the alarm and notification volume is muted |
| | When | The system detects that the elapsed time reaches 10:00 |
| | Then | The SW shall display the large milestone banner with the content of the milestone<br>The SW shall vibrate the device<br>The SW shall leave every stream volume unchanged |
| Input Data | State | Session state = LIVE<br>Milestone state = Pending (not announced) |
| | Audio | Alarm/notification stream volume = 0 or blocked by Do Not Disturb |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Milestone `at_seconds` = 600; `sound` = on |
| Output Data | State | Milestone state = Announced (waiting for "Xong" or "Bỏ qua")<br>Session state = LIVE |
| | Audio | No audible Ting; alarm/notification stream volume still 0 |
| | UI | Large banner with buttons "Xong" and "Bỏ qua"; vibration = 200 ms; no error message |
| | Data | Stream volumes unchanged |
| Acceptance Criteria | | 1. The banner shall be displayed within 1 second after the elapsed time reaches 10:00.<br>2. The device shall vibrate for 200 ms within 1 second after the elapsed time reaches 10:00.<br>3. The SW shall change 0 stream volumes to make the Ting audible. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — banner và rung không phụ thuộc luồng âm thanh |
| Source reference | | FR-LIVE-009: "Đến mốc timeline: banner lớn, âm 'Ting' tùy chọn … và rung"<br>FR-LIVE-014: "Khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi"<br>G2: "PHẢI khôi phục âm lượng khi thoát" |
| Interfaces | | IF-UI-CLOCK, IF-AUDIO-CUE, IF-HAPTIC |

⚠️ Not yet confirmed (Q12): Then/Output — khi âm lượng alarm/notification bằng 0 hoặc Không làm phiền chặn âm, app không tự bật âm lượng và chỉ còn banner và rung; không hiện thông báo lỗi giữa phiên (ASSUMPTION A-F09-012, Q-beh-F09-06).

### 3.2.3 DirectorClock – Signal Mandatory-Phrase Milestones to the Guardian
ID: LD_DirectorClock_UC_003<br>
Description: The SW shall signal to the Guardian each occurrence of a repeat milestone of a mandatory phrase and each milestone that switches to a product whose category has a mandatory phrase, so that the Guardian can remind the user to say the mandatory phrase.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Signal the Repeat Milestone of the Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a repeat milestone every 15 minutes for the TPBVSK mandatory phrase |
| | When | The system detects that the elapsed time reaches 15:00 |
| | Then | The SW shall signal the repeat milestone of the TPBVSK mandatory phrase to the Guardian<br>The SW shall not display the large milestone banner<br>The SW shall schedule the next occurrence of the repeat milestone at 30:00 |
| Input Data | State | Session state = LIVE<br>Repeat milestone occurrence = Pending |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); no milestone banner displayed |
| | Data | Repeat milestone `at_seconds` = 900; `repeat_every_sec` = 900; mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Output Data | State | Repeat milestone occurrence = Signaled |
| | Audio | Unchanged — no sound is played by the clock |
| | UI | No milestone banner; next-milestone display unchanged |
| | Data | One signal sent to the Guardian (milestone type = repeat, phrase = TPBVSK, elapsed seconds = 900); next occurrence at 1,800 seconds |
| Acceptance Criteria | | 1. Exactly 1 signal shall be sent to the Guardian within 1 second after the elapsed time reaches 15:00.<br>2. The SW shall display 0 milestone banners for the repeat milestone.<br>3. The next signal shall be sent when the elapsed time reaches 30:00, 900 seconds after the previous signal, accurate to 1 second. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_003_SC_MAIN_001; LD_TimelinePlan_UC_002_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mốc lặp là phép cộng chu kỳ trên giờ đã trôi qua; tín hiệu đi nội bộ trong ứng dụng |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút và mỗi lần đổi sản phẩm TPBVSK"<br>FR-LIVE-007: "Điều kiện kích hoạt: đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-GUARDIAN-MILESTONE, IF-UI-CLOCK |

⚠️ Not yet confirmed (Q13): Then/Acceptance Criteria 3 — lần phát đầu ở `at_seconds` của mốc lặp, các lần sau cách nhau `repeat_every_sec` đến hết phiên; mỗi lần đều phát tín hiệu và Guardian quyết nhắc hay không theo điều kiện "chưa ghi nhận trong 15 phút gần nhất"; tín hiệu phát ở mọi trạng thái đồng hồ đang chạy, Guardian tự bỏ qua khi tạm dừng (ASSUMPTION A-F09-013, Q-beh-F09-07).

Business Rule: Phản ứng của Guardian (thẻ xanh dương "Nhắc: hãy nói …", ghi `mandatory_events`) thuộc LiveGuardian: LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_EDGE_001 và LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 (Guardian tạm dừng khi mất micro). Chu kỳ của câu bắt buộc khác TPBVSK lấy từ `repeat_every_sec` của mốc do TimelinePlanner định nghĩa.

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Signal the Switch to a TPBVSK Product

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 20:00 that introduces a product of the TPBVSK category |
| | When | The system detects that the elapsed time reaches 20:00 |
| | Then | The SW shall signal the milestone switching to a TPBVSK product to the Guardian |
| Input Data | State | Session state = LIVE<br>Product-switch signal = Pending |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Milestone `at_seconds` = 1200; related product category = TPBVSK; the effective rules contain the TPBVSK mandatory phrase |
| Output Data | State | Product-switch signal = Sent |
| | Audio | Unchanged — the announcement of the milestone is LD_DirectorClock_UC_002_SC_MAIN_001 |
| | UI | Unchanged — the Guardian shows its own card |
| | Data | One signal sent to the Guardian (milestone type = product switch, product, category = TPBVSK, elapsed seconds = 1,200) |
| Acceptance Criteria | | 1. Exactly 1 signal shall be sent to the Guardian within 1 second after the elapsed time reaches 20:00.<br>2. The signal shall identify the related product and its category TPBVSK. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_002_SC_ALTERNATE_001; LD_DictSync_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — nguồn không nêu cách nhận biết "đổi sang sản phẩm"; được hiểu là mốc timeline có sản phẩm liên quan (Q14) |
| Source reference | | FR-TML-003: "mỗi lần đổi sản phẩm TPBVSK"<br>FR-LIVE-007: "khi đổi sang sản phẩm thuộc ngành có câu bắt buộc"<br>FR-TML-001: "sản phẩm liên quan"<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-GUARDIAN-MILESTONE, IF-DICT-RULES |

⚠️ Not yet confirmed (Q14): When/Technical Feasibility — "đổi sang sản phẩm" là mốc timeline có sản phẩm liên quan thuộc ngành có câu bắt buộc, kể cả sản phẩm đầu tiên của phiên; thống nhất với LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 (ASSUMPTION A-F09-014, Q-beh-F09-08).

Business Rule: Mốc đổi sản phẩm vẫn được thông báo như mọi mốc (LD_DirectorClock_UC_002_SC_MAIN_001); tín hiệu cho Guardian là hành vi thêm, không thay thế banner.

##### 3.2.3.2.2 Withhold the Signal for a Product Without Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DirectorClock_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the timeline contains a milestone at 20:00 that introduces a product of a category without a mandatory phrase |
| | When | The system detects that the elapsed time reaches 20:00 |
| | Then | The SW shall send no signal to the Guardian for the milestone |
| Input Data | State | Session state = LIVE<br>Product-switch signal = Pending |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Milestone `at_seconds` = 1200; the category of the related product has no mandatory phrase in the effective rules |
| Output Data | State | Product-switch signal = Not sent |
| | Audio | Unchanged — the announcement of the milestone is LD_DirectorClock_UC_002_SC_MAIN_001 |
| | UI | Unchanged — no card from the Guardian |
| | Data | 0 signals sent to the Guardian for the milestone |
| Acceptance Criteria | | 1. The SW shall send 0 signals to the Guardian when the elapsed time reaches 20:00. |
| Verification | | Test |
| Dependency | | LD_DirectorClock_UC_001_SC_MAIN_001; LD_DictSync_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — danh sách câu bắt buộc theo ngành nằm trong luật hiệu lực đã nạp |
| Source reference | | FR-LIVE-007: "khi đổi sang sản phẩm thuộc ngành có câu bắt buộc"<br>FR-TML-003: "mỗi lần đổi sản phẩm TPBVSK" |
| Interfaces | | IF-GUARDIAN-MILESTONE, IF-DICT-RULES |

#### 3.2.3.3 Edge Scenario
None. Ngưỡng 15 phút "chưa ghi nhận" nằm ở Guardian (LD_MandatoryPhrase_UC_001_SC_EDGE_001); chu kỳ của mốc lặp được kiểm ở LD_DirectorClock_UC_003_SC_MAIN_001 (AC 3).

#### 3.2.3.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — tín hiệu đi nội bộ, không có đầu vào người dùng; (2) trạng thái phiên — khi Guardian tạm dừng (FALLBACK, PAUSED_INTERRUPTED) nó bỏ qua tín hiệu, xem LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001, còn DirectorClock vẫn phát (Q13); (3) dịch vụ ngoài — không dùng mạng, ASR hay Supabase; (4) phần cứng — không dùng micro, loa, rung hay pin.

## 3.3 PanicButtons
Description: Ba panic button cố định cạnh màn hình Live Mode, nội dung theo loại phiên (Bán hàng, Chia sẻ), bấm để mở popup nội dung xử lý tình huống; gói Pro được tự soạn văn bản, và văn bản panic chỉ được dùng khi đã qua tiền kiểm. Đóng popup và quay lại đúng câu thuộc LiveTeleprompter.

### 3.3.1 PanicButtons – Show Panic Buttons for the Session Type
ID: LD_PanicButtons_UC_001<br>
Description: The SW shall display three panic buttons fixed at the edge of the Live Mode screen, with the labels of the session type, at the right edge in landscape and at the bottom edge in portrait.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show Sales Panic Buttons at the Right Edge

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the session type is sales <br>AND the device is in landscape orientation |
| | When | The system detects that the session changes from PRECHECK state to LIVE state |
| | Then | The SW shall display three panic buttons "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới" fixed at the right edge of the screen |
| Input Data | State | Session state = PRECHECK<br>Panic buttons = Not displayed |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Session type = sales; panic set = sales; 3 buttons |
| Output Data | State | Session state = LIVE<br>Panic buttons = Displayed |
| | Audio | Unchanged — no sound is played |
| | UI | Screen = S10 (Live Mode); 3 buttons stacked at the right edge in the order "Phòng vắng", "Khách chê đắt", "Giữ chân người mới"; each button with a touch area of at least 64 dp on the `#000000` background |
| | Data | Panic set = sales (3 buttons) |
| Acceptance Criteria | | 1. Exactly 3 panic buttons with the labels "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới" shall be displayed within 1 second after the session enters LIVE state.<br>2. Each panic button shall have a touch area of at least 64 dp x 64 dp.<br>3. The panic buttons shall remain at the right edge, with a displacement of 0 px, while the teleprompter scrolls. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_SessionManagement_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ nút theo loại phiên là dữ liệu đã nạp lúc vào LIVE; bố cục cố định cạnh phải là thành phần UI chuẩn |
| Source reference | | FR-LIVE-010: "Panic buttons: 3 nút cạnh màn hình, nội dung theo loại phiên … Bán hàng: [Phòng vắng] [Khách chê đắt] [Giữ chân người mới]"<br>BR-002: bộ panic theo loại phiên (sales)<br>FR-SES-002: "Mỗi loại phiên PHẢI quy định … bộ panic buttons"<br>§6: "Panic buttons cố định cạnh phải (ngang)"; "Vùng chạm tối thiểu 64dp trong Live" |
| Interfaces | | IF-DIRECTOR-SESSION-STATE, IF-LOCALDB, IF-UI-PANIC |

⚠️ Not yet confirmed (Q15): Output UI — 3 nút xếp dọc ở cạnh phải theo đúng thứ tự nguồn liệt kê; nguồn chỉ nêu "cố định cạnh phải" và vùng chạm ≥64 dp (ASSUMPTION A-F09-015, Q-spec-F09-07).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Show Sharing Panic Buttons

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the session type is a sharing type (knowledge or review) <br>AND the device is in landscape orientation |
| | When | The system detects that the session changes from PRECHECK state to LIVE state |
| | Then | The SW shall display three panic buttons "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề" fixed at the right edge of the screen |
| Input Data | State | Session state = PRECHECK<br>Panic buttons = Not displayed |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Session type = knowledge or review; panic set = sharing; 3 buttons |
| Output Data | State | Session state = LIVE<br>Panic buttons = Displayed |
| | Audio | Unchanged — no sound is played |
| | UI | Screen = S10 (Live Mode); 3 buttons stacked at the right edge in the order "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề"; each button with a touch area of at least 64 dp |
| | Data | Panic set = sharing (3 buttons) |
| Acceptance Criteria | | 1. Exactly 3 panic buttons with the labels "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề" shall be displayed within 1 second after the session enters LIVE state.<br>2. Each panic button shall have a touch area of at least 64 dp x 64 dp. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cơ chế với bộ nút bán hàng, chỉ khác dữ liệu bộ nút |
| Source reference | | FR-LIVE-010: "Chia sẻ: [Phòng vắng] [Câu hỏi khó] [Chuyển chủ đề]"<br>A-3: "Các dạng live chia sẻ gồm: chia sẻ kiến thức, review, talkshow/tư vấn, …"<br>BR-002: bộ panic theo loại phiên (knowledge, review) |
| Interfaces | | IF-DIRECTOR-SESSION-STATE, IF-LOCALDB, IF-UI-PANIC |

⚠️ Not yet confirmed (Q16): Given/Data — FR-LIVE-010 chỉ nêu hai bộ "Bán hàng" và "Chia sẻ"; loại phiên review (MVP) được xếp vào "Chia sẻ" theo A-3 của nguồn, còn BR-002 không nêu bộ panic cho review; talkshow/đấu giá/co-host là P2 (ASSUMPTION A-F09-016, Q-spec-F09-08).

##### 3.3.1.2.2 Move Panic Buttons to the Bottom Edge in Portrait

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session type is sales <br>AND the device is in landscape orientation |
| | When | The system detects that the screen orientation changes to portrait |
| | Then | The SW shall move the three panic buttons to the bottom edge of the screen |
| Input Data | State | Session state = LIVE<br>Panic buttons = Displayed at the right edge |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) in landscape |
| | Data | Session type = sales; panic set = sales; 3 buttons |
| Output Data | State | Session state = LIVE<br>Panic buttons = Displayed at the bottom edge |
| | Audio | Unchanged — no sound is played |
| | UI | Screen = S10 (Live Mode) in portrait; 3 buttons in a row at the bottom edge in the order "Phòng vắng", "Khách chê đắt", "Giữ chân người mới"; each button with a touch area of at least 64 dp |
| | Data | Panic set = sales (3 buttons) |
| Acceptance Criteria | | 1. The 3 panic buttons shall be displayed at the bottom edge within 1 second after the orientation changes to portrait.<br>2. Each panic button shall keep a touch area of at least 64 dp x 64 dp.<br>3. The labels and the order of the 3 buttons shall be the same as in landscape. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_001_SC_MAIN_001; LD_DisplaySettings_UC_002_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hướng màn hình là sự kiện chuẩn của hệ điều hành; bố cục đổi theo hướng |
| Source reference | | FR-LIVE-010: "3 nút cạnh màn hình"<br>§6: "Panic buttons cố định cạnh phải (ngang) hoặc cạnh dưới (dọc)"; "Vùng chạm tối thiểu 64dp trong Live" |
| Interfaces | | IF-OS-ORIENTATION, IF-UI-PANIC |

#### 3.3.1.3 Edge Scenario
None. Số nút cố định là 3 và vùng chạm ≥64 dp được kiểm ở AC của LD_PanicButtons_UC_001_SC_MAIN_001; nguồn không nêu ngưỡng biên khác.

#### 3.3.1.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — việc hiển thị nút không có đầu vào người dùng nào có thể sai; (2) trạng thái phiên — nút chỉ hiện khi phiên vào LIVE và ẩn khi ENDED (T-STM dòng 8), các trạng thái tạm dừng xem Q1; (3) dịch vụ ngoài — không dùng mạng; (4) phần cứng — không dùng micro, loa, rung hay pin.

### 3.3.2 PanicButtons – Use a Panic Button
ID: LD_PanicButtons_UC_002<br>
Description: The SW shall open a popup with the text of the pressed panic button, using the system template or, for the Pro plan, the custom text that has passed the precheck, without moving the teleprompter position.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Open Panic Popup with the System Template

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session type is sales <br>AND no custom panic text is stored for the button "Phòng vắng" |
| | When | The user taps the button "Phòng vắng" |
| | Then | The SW shall display the panic popup with the text of the system template of the button "Phòng vắng"<br>The SW shall notify the teleprompter that the panic popup is open<br>The SW shall keep the director clock running |
| Input Data | State | Session state = LIVE<br>Panic popup = Not displayed |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); 3 panic buttons displayed |
| | Data | System template (owner empty) for the session type sales and the button "Phòng vắng"; teleprompter at sentence 5 |
| Output Data | State | Panic popup = Displayed<br>Clock = Running |
| | Audio | Unchanged — no sound is played |
| | UI | Panic popup with the text of the system template |
| | Data | Teleprompter position = sentence 5 (unchanged) |
| Acceptance Criteria | | 1. The popup shall be displayed within 300 ms after the tap.<br>2. The popup text shall be identical to the stored system template text, with 0 characters different.<br>3. The teleprompter position shall remain at the same sentence, with 0 sentences scrolled, while the popup is displayed.<br>4. The elapsed time shall keep increasing by 1 second every 1 second while the popup is displayed. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — văn bản mẫu đã nạp trong bộ nhớ lúc vào LIVE nên không cần truy cập mạng hay đĩa khi bấm |
| Source reference | | FR-LIVE-010: "Panic buttons: 3 nút cạnh màn hình, nội dung theo loại phiên"<br>FR-LIVE-011: "Đóng popup panic thì quay lại đúng câu đang đọc"<br>BR-003: "Panic: Free —, Pro: Tự soạn" (Free dùng mẫu hệ thống) |
| Interfaces | | IF-UI-PANIC, IF-PANIC-POPUP |

⚠️ Not yet confirmed (Q17): Acceptance Criteria 1 — popup hiện trong ≤300 ms; văn bản mẫu hệ thống đi kèm ứng dụng và coi là đã qua tiền kiểm; nguồn không nêu độ trễ hay nội dung mẫu (ASSUMPTION A-F09-017, Q-spec-F09-09).

Business Rule: Việc đóng popup, quay lại đúng câu và tiếp tục căn chỉnh thuộc LiveTeleprompter (FR-LIVE-011); DirectorClock chỉ mở popup và báo popup mở. Gói Free chỉ có mẫu hệ thống (BR-003).

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Open Panic Popup with the Pro Custom Text

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session type is sales <br>AND the user has the Pro plan <br>AND a custom panic text with precheck status passed is stored for the button "Phòng vắng" |
| | When | The user taps the button "Phòng vắng" |
| | Then | The SW shall display the panic popup with the custom text of the button "Phòng vắng"<br>The SW shall notify the teleprompter that the panic popup is open |
| Input Data | State | Session state = LIVE<br>Panic popup = Not displayed |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); 3 panic buttons displayed |
| | Data | Custom text (owner = the user) with precheck status = passed; teleprompter at sentence 5 |
| Output Data | State | Panic popup = Displayed |
| | Audio | Unchanged — no sound is played |
| | UI | Panic popup with the custom text; the system template is not displayed |
| | Data | Teleprompter position = sentence 5 (unchanged) |
| Acceptance Criteria | | 1. The popup shall be displayed within 300 ms after the tap.<br>2. The popup text shall be identical to the stored custom text, with 0 characters different.<br>3. The SW shall display the system template text 0 times for the button.<br>4. The teleprompter position shall remain at the same sentence, with 0 sentences scrolled, while the popup is displayed. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_003_SC_MAIN_001; LD_Quota_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — văn bản tự soạn đã qua tiền kiểm được nạp cùng bộ nút lúc vào LIVE |
| Source reference | | FR-LIVE-010: "Pro được tự soạn; nội dung panic PHẢI đã qua tiền kiểm"<br>BR-003: "Panic: Free —, Pro: Tự soạn"<br>FR-PRE-001: "Quét trên thiết bị mỗi khi … người dùng sửa văn bản" |
| Interfaces | | IF-UI-PANIC, IF-PANIC-POPUP, IF-ENTITLEMENT-STATE |

⚠️ Not yet confirmed (Q18): Given/Data — "đã qua tiền kiểm" nghĩa là lần quét gần nhất của văn bản không còn cụm severity 3 (severity 1–2 không chặn, như FR-PRE-004 chỉ chặn severity 3); trạng thái lưu cùng bản ghi; văn bản tự soạn thay nội dung của nút nhưng không đổi nhãn nút và không đổi số nút (ASSUMPTION A-F09-018, Q-spec-F09-10).

#### 3.3.2.3 Edge Scenario
None. Nguồn không nêu giới hạn độ dài văn bản panic hay số lần bấm; các ngưỡng của popup chỉ là độ trễ ở AC của LD_PanicButtons_UC_002_SC_MAIN_001.

#### 3.3.2.4 Exception Scenario
##### 3.3.2.4.1 Use the System Template When the Custom Text Has Not Passed the Precheck

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session type is sales <br>AND the user has the Pro plan <br>AND a custom panic text with precheck status not passed is stored for the button "Phòng vắng" |
| | When | The user taps the button "Phòng vắng" |
| | Then | The SW shall display the panic popup with the text of the system template of the button "Phòng vắng"<br>The SW shall not display the custom text<br>The SW shall notify the teleprompter that the panic popup is open |
| Input Data | State | Session state = LIVE<br>Panic popup = Not displayed |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); 3 panic buttons displayed |
| | Data | Custom text (owner = the user) with precheck status = not passed; system template available; teleprompter at sentence 5 |
| Output Data | State | Panic popup = Displayed<br>Custom text status = not passed (unchanged) |
| | Audio | Unchanged — no sound is played |
| | UI | Panic popup with the text of the system template; no message about the custom text |
| | Data | Teleprompter position = sentence 5 (unchanged) |
| Acceptance Criteria | | 1. The popup text shall be identical to the stored system template text, with 0 characters different.<br>2. The SW shall display the custom text 0 times while its precheck status is not passed.<br>3. The popup shall be displayed within 300 ms after the tap. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_003_SC_EXCEPTION_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái tiền kiểm lưu cùng bản ghi nên quyết định mẫu nào dùng không cần quét lại lúc live |
| Source reference | | FR-LIVE-010: "nội dung panic PHẢI đã qua tiền kiểm"<br>FR-PRE-001: "Quét trên thiết bị mỗi khi … người dùng sửa văn bản" |
| Interfaces | | IF-UI-PANIC, IF-PANIC-POPUP, IF-ENTITLEMENT-STATE |

Business Rule: Văn bản chưa qua tiền kiểm không bao giờ hiện trong Live; không có thông báo giữa phiên để tránh gây phân tâm (Q18).

### 3.3.3 PanicButtons – Compose Custom Panic Text
ID: LD_PanicButtons_UC_003<br>
Description: The SW shall let a Pro user compose a custom text for each panic button, shall run the precheck on the text and shall store its precheck status, and shall not allow the Free plan to compose custom text.

#### 3.3.3.1 Main Scenario
##### 3.3.3.1.1 Save Custom Panic Text That Passes the Precheck

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user has the Pro plan <br>AND the panic editor is displayed for the session type sales <br>AND the typed panic text contains no severity 3 term |
| | When | The user saves the typed panic text for the button "Phòng vắng" |
| | Then | The SW shall scan the typed text with the precheck<br>The SW shall store the typed text as the custom panic text of the user for the button "Phòng vắng" with precheck status passed |
| Input Data | State | Session state = DRAFT<br>Custom text for the button = none |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm), panic editor of the session type sales |
| | Data | Typed text with 0 severity 3 terms; entitlement = Pro |
| Output Data | State | Custom text status = passed |
| | Audio | Unchanged — no sound is played |
| | UI | The editor shows the saved text with the status passed |
| | Data | One `panic_templates` record (owner = the user, session type = sales, button = "Phòng vắng", text = the typed text, precheck status = passed) |
| Acceptance Criteria | | 1. The precheck scan shall report 0 severity 3 terms before the text is stored with the status passed.<br>2. Exactly 1 custom record shall exist for the pair session type and button "Phòng vắng" after the save.<br>3. The stored status shall be passed. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002; LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_SessionManagement_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tiền kiểm chạy trên thiết bị với từ điển cục bộ; lưu vào cơ sở dữ liệu cục bộ |
| Source reference | | FR-LIVE-010: "Pro được tự soạn; nội dung panic PHẢI đã qua tiền kiểm"<br>BR-003: "Panic: Free —, Pro: Tự soạn"<br>FR-PRE-001: "Quét trên thiết bị mỗi khi … người dùng sửa văn bản (debounce 300ms)" |
| Interfaces | | IF-UI-PANIC, IF-PRECHECK-SCAN, IF-LOCALDB, IF-ENTITLEMENT-STATE |

⚠️ Not yet confirmed (Q19): Input UI/Output UI — FR-LIVE-010 không nêu nơi tự soạn; trình soạn đặt ở S07 (Biên tập kịch bản + tiền kiểm) theo từng loại phiên, mỗi nút một văn bản; gói Free thấy trình soạn bị khóa với nhãn "Pro" (ASSUMPTION A-F09-019, Q-spec-F09-11).

Business Rule: Chỉ văn bản tự soạn có trạng thái passed mới được dùng ở Live (LD_PanicButtons_UC_002_SC_ALTERNATE_001). Tiền kiểm chỉ là kiểm gợi ý, không phải bảo đảm tuân thủ (BR-005).

#### 3.3.3.2 Alternate Scenario
##### 3.3.3.2.1 Lock Custom Panic Text for the Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user has the Free plan <br>AND the session type is sales |
| | When | The user opens the panic editor |
| | Then | The SW shall display the system templates of the session type sales as read-only text<br>The SW shall disable the custom text fields<br>The SW shall display the label "Pro" on the editor |
| Input Data | State | Session state = DRAFT<br>Editor = Not displayed |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) |
| | Data | Entitlement = Free; 3 system templates of the session type sales |
| Output Data | State | Editor = Read-only |
| | Audio | Unchanged — no sound is played |
| | UI | System templates shown as read-only text; custom text fields = Disabled; label "Pro" displayed |
| | Data | 0 custom records created |
| Acceptance Criteria | | 1. The 3 custom text fields shall be disabled and shall accept 0 characters.<br>2. The 3 system templates shall be displayed as read-only text.<br>3. 0 custom `panic_templates` records shall exist for the user after the editor is opened. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_ALTERNATE_001; LD_Quota_UC_001_SC_EXCEPTION_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — quyền Free/Pro đọc từ cache cục bộ nên không cần mạng |
| Source reference | | BR-003: "Panic: Free —, Pro: Tự soạn"<br>FR-LIVE-010: "Pro được tự soạn" |
| Interfaces | | IF-UI-PANIC, IF-ENTITLEMENT-STATE |

#### 3.3.3.3 Edge Scenario
None. Nguồn không nêu giới hạn độ dài hay số văn bản tự soạn; số nút cố định là 3 nên mỗi nút có đúng một văn bản tự soạn.

#### 3.3.3.4 Exception Scenario
##### 3.3.3.4.1 Flag Custom Panic Text That Contains a Severity 3 Term

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PanicButtons_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user has the Pro plan <br>AND the panic editor is displayed for the session type sales <br>AND the typed panic text contains the severity 3 term "trị dứt điểm" <br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The user saves the typed panic text for the button "Phòng vắng" |
| | Then | The SW shall mark the phrase "trị dứt điểm" as a severity 3 term with the replacement "hỗ trợ cải thiện"<br>The SW shall store the typed text with precheck status not passed<br>The SW shall keep the system template as the text used in Live for the button "Phòng vắng" |
| Input Data | State | Session state = DRAFT<br>Custom text for the button = none |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm), panic editor of the session type sales |
| | Data | Typed text contains "trị dứt điểm" (severity 3, replacement "hỗ trợ cải thiện"); entitlement = Pro |
| Output Data | State | Custom text status = not passed |
| | Audio | Unchanged — no sound is played |
| | UI | The phrase "trị dứt điểm" is marked as severity 3 with the replacement "hỗ trợ cải thiện" |
| | Data | One `panic_templates` record (owner = the user, session type = sales, button = "Phòng vắng", precheck status = not passed); text used in Live = system template |
| Acceptance Criteria | | 1. The phrase "trị dứt điểm" shall be marked as severity 3 and the replacement "hỗ trợ cải thiện" shall be shown within 300 ms after the save.<br>2. The stored record shall have the precheck status not passed.<br>3. The custom text shall be used in Live 0 times while its status is not passed. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002; LD_PreLiveCheck_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tiền kiểm cục bộ đánh dấu cụm severity 3 như với kịch bản |
| Source reference | | FR-LIVE-010: "nội dung panic PHẢI đã qua tiền kiểm"<br>FR-PRE-001: "Quét trên thiết bị mỗi khi … người dùng sửa văn bản"<br>FR-PRE-002: "Severity 3: nền đỏ `#DC2626`" kèm gợi ý thay thế<br>AC-PRE-002: "cam kết khỏi 100%" severity 3 và thay 1 chạm |
| Interfaces | | IF-UI-PANIC, IF-PRECHECK-SCAN, IF-LOCALDB, IF-ENTITLEMENT-STATE |

Business Rule: Bản ghi vẫn được lưu để người dùng sửa tiếp; trạng thái not passed chuyển thành passed khi quét lại không còn severity 3 (Q18). Mức severity và gợi ý thay thế do từ điển và PreCheck quyết định.

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001 thuộc LiveGuardian và NFR-PERF-002 thuộc LiveTeleprompter theo registry. Nguồn không nêu ngân sách thời gian cho thông báo mốc hay popup panic; các độ trễ 1 giây và 300 ms là tham số hành vi ở Acceptance Criteria của scenario (Q3, Q17), không thành NFR.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Đồng hồ vẫn chạy khi gián đoạn được nêu ở LD_DirectorClock_UC_001_SC_ALTERNATE_002; khôi phục sau crash xem T-STM dòng 10 (Q2).

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): BR-004, NFR-PRIV-001 và NFR-PRIV-002 thuộc AccountPrivacy theo registry; DirectorClock và PanicButtons không thu âm thanh hay transcript, kết quả mốc chỉ gồm mã mốc, kết quả và số giây (Q9). NFR-SEC-001, NFR-SEC-002 và NFR-SEC-003 không liên quan vì chức năng không gọi mạng.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1, nhấp nháy ≤3 lần/giây) và NFR-USE-001 thuộc AppSettings theo registry. Vùng chạm ≥64 dp và vị trí panic button được nêu ở Acceptance Criteria của LD_DirectorClock_UC_002_SC_MAIN_001 và LD_PanicButtons_UC_001_SC_MAIN_001 (nguồn §6). Đã chốt (PROP-01/B0): chữ của banner mốc dùng `#FFFFFF` trên `#000000` (tương phản 21,00:1), khung `#FBBF24`; không có chữ nằm trên nền `#DC2626`.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Nguồn không nêu ngân sách RAM cho lịch mốc và văn bản panic nên không viết NFR (PD-07, PD-08); xem bảng 5.4.1.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry; các chuỗi "Xong", "Bỏ qua", nhãn panic và "Không có mốc kế tiếp" thuộc phạm vi đó.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 Vibration Motor (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DirectorClock_UC_002_SC_MAIN_001,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_001,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_002,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_004,<br>LD_DirectorClock_UC_002_SC_EDGE_001,<br>LD_DirectorClock_UC_002_SC_EXCEPTION_001 |
| HW Element | Vibration Motor |
| Impact Type | Usage |
| Impact Description | The SW shall use the Vibration Motor to vibrate the device with a one-shot pulse of the chosen level (200 ms at the default level "Vừa") each time the elapsed time reaches a milestone with a banner and the vibration setting is ON, and shall not use it when the setting is OFF. |
| Severity | Low |
| Risk | The vibration may be picked up by the built-in microphone and be recognized as speech - because the pulse is produced while the microphone is capturing the LIVE session. |

### 5.1.2 Speaker / Bluetooth headset output (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DirectorClock_UC_002_SC_MAIN_001,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_002,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_003,<br>LD_DirectorClock_UC_002_SC_EDGE_001,<br>LD_DirectorClock_UC_002_SC_EXCEPTION_001 |
| HW Element | Speaker / Bluetooth headset output |
| Impact Type | Usage |
| Impact Description | The SW shall use the Speaker / Bluetooth headset output to play the Ting once for at most 2 seconds each time the elapsed time reaches a milestone whose sound is enabled and the Ting sound setting is ON. |
| Severity | Low |
| Risk | The Ting may be picked up by the built-in microphone and be recognized as speech - because it plays while the microphone is capturing the LIVE session. |

⚠️ Not yet confirmed (Q10): 5.1.2 — việc Ting đi qua tai nghe Bluetooth chưa xác minh trên từng OEM (xem LD_DirectorClock_UC_002_SC_ALTERNATE_002; ASSUMPTION A-F09-010, Q-beh-F09-04).

## 5.2 Operating System Impact

### 5.2.1 Audio routing and volume (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DirectorClock_UC_002_SC_MAIN_001,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_002,<br>LD_DirectorClock_UC_002_SC_ALTERNATE_003,<br>LD_DirectorClock_UC_002_SC_EDGE_001,<br>LD_DirectorClock_UC_002_SC_EXCEPTION_001 |
| Resource Type | Audio routing and volume |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Android audio routing to play the Ting only on the alarm/notification stream, shall not use the system stream `STREAM_SYSTEM` and shall not change any stream volume. |
| Severity | Medium |
| Risk | The Ting may not be audible - because the alarm and notification volume can be 0 or restricted by Do Not Disturb at the time the milestone is reached. |

⚠️ Not yet confirmed (Q12): 5.2.1 — Constraint theo lệnh cấm của nguồn (Phụ lục E.4 và G2: không mặc định `STREAM_SYSTEM` triệt tiêu được beep; tắt `STREAM_MUSIC` làm mất âm "Ting"); chi tiết ở LD_DirectorClock_UC_002_SC_EXCEPTION_001 (ASSUMPTION A-F09-012, Q-beh-F09-06).

## 5.3 Communication Impact
No impact identified. DirectorClock và PanicButtons chạy hoàn toàn trên thiết bị và không gửi yêu cầu mạng; việc phát âm qua tai nghe Bluetooth là định tuyến âm thanh của hệ điều hành (5.2.1), không phải truyền thông IP.

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DirectorClock_UC_001_SC_MAIN_001,<br>LD_DirectorClock_UC_001_SC_ALTERNATE_001,<br>LD_DirectorClock_UC_001_SC_ALTERNATE_002,<br>LD_DirectorClock_UC_001_SC_EDGE_001,<br>LD_DirectorClock_UC_001_SC_EDGE_002,<br>LD_DirectorClock_UC_002_SC_MAIN_001,<br>LD_DirectorClock_UC_002_SC_EDGE_001,<br>LD_DirectorClock_UC_003_SC_MAIN_001,<br>LD_DirectorClock_UC_003_SC_ALTERNATE_001,<br>LD_DirectorClock_UC_003_SC_ALTERNATE_002,<hr>LD_PanicButtons_UC_001_SC_MAIN_001,<br>LD_PanicButtons_UC_001_SC_ALTERNATE_001,<br>LD_PanicButtons_UC_001_SC_ALTERNATE_002,<br>LD_PanicButtons_UC_002_SC_MAIN_001,<br>LD_PanicButtons_UC_002_SC_ALTERNATE_001,<br>LD_PanicButtons_UC_002_SC_EXCEPTION_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the milestones of the session timeline, the state of each milestone, the elapsed time and the texts of the 3 panic buttons for the whole LIVE session. |
| Severity | Low |
| Risk | None identified. The held data only serves the lookups described in these scenarios: the milestones with their times and states, one elapsed value and 3 panic texts. |

### 5.4.2 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DirectorClock_UC_001_SC_MAIN_001,<br>LD_DirectorClock_UC_002_SC_MAIN_002,<br>LD_DirectorClock_UC_002_SC_MAIN_003,<hr>LD_PanicButtons_UC_001_SC_MAIN_001,<br>LD_PanicButtons_UC_003_SC_MAIN_001,<br>LD_PanicButtons_UC_003_SC_EXCEPTION_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to read the milestones and the panic texts when the LIVE session starts and to persist each milestone result and each custom panic text at the moment it is recorded. |
| Severity | Low |
| Risk | A recorded milestone result or custom panic text may be lost - because the process can be killed before the write completes while the session is still running. |

⚠️ Not yet confirmed (Q9): 5.4.2 — bản ghi kết quả mốc không có trong schema §7.1 nên bảng Room chưa có tên cột chính thức (ASSUMPTION A-F09-009, Q-spec-F09-06).

Note: Scenario không có mục nào ở section 5 vì không dùng thêm tài nguyên (chỉ đổi giao diện chỉ đọc, không ghi dữ liệu): LD_PanicButtons_UC_003_SC_ALTERNATE_001 (lý do ghi ở Q&A part của function).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-008 | LD_DirectorClock_UC_001_SC_MAIN_001, LD_DirectorClock_UC_001_SC_ALTERNATE_001, LD_DirectorClock_UC_001_SC_ALTERNATE_002, LD_DirectorClock_UC_001_SC_EDGE_001, LD_DirectorClock_UC_001_SC_EDGE_002 |
| FR-LIVE-009 | LD_DirectorClock_UC_002_SC_MAIN_001, LD_DirectorClock_UC_002_SC_MAIN_002, LD_DirectorClock_UC_002_SC_MAIN_003, LD_DirectorClock_UC_002_SC_ALTERNATE_001, LD_DirectorClock_UC_002_SC_ALTERNATE_002, LD_DirectorClock_UC_002_SC_ALTERNATE_003, LD_DirectorClock_UC_002_SC_ALTERNATE_004, LD_DirectorClock_UC_002_SC_EDGE_001, LD_DirectorClock_UC_002_SC_EXCEPTION_001 |
| FR-LIVE-010 | LD_PanicButtons_UC_001_SC_MAIN_001, LD_PanicButtons_UC_001_SC_ALTERNATE_001, LD_PanicButtons_UC_001_SC_ALTERNATE_002, LD_PanicButtons_UC_002_SC_MAIN_001, LD_PanicButtons_UC_002_SC_ALTERNATE_001, LD_PanicButtons_UC_002_SC_EXCEPTION_001, LD_PanicButtons_UC_003_SC_MAIN_001, LD_PanicButtons_UC_003_SC_ALTERNATE_001, LD_PanicButtons_UC_003_SC_EXCEPTION_001 |
| BR-002 (cite) | Bộ panic theo loại phiên: LD_PanicButtons_UC_001_SC_MAIN_001, LD_PanicButtons_UC_001_SC_ALTERNATE_001; khung timeline mặc định thuộc TimelinePlanner |
| BR-003 (cite) | Panic tự soạn là Pro: LD_PanicButtons_UC_002_SC_MAIN_001, LD_PanicButtons_UC_002_SC_ALTERNATE_001, LD_PanicButtons_UC_003_SC_MAIN_001, LD_PanicButtons_UC_003_SC_ALTERNATE_001, LD_DirectorClock_UC_001_SC_EDGE_001 |
| FR-LIVE-011 | Out of scope — LiveTeleprompter (đóng popup panic, quay lại đúng câu); chỉ trích ở LD_PanicButtons_UC_002_SC_MAIN_001 |
| FR-TML-001 | Out of scope — TimelinePlanner (định nghĩa mốc); DirectorClock dùng ở LD_DirectorClock_UC_001_SC_MAIN_001, LD_DirectorClock_UC_002_SC_MAIN_001, LD_DirectorClock_UC_003_SC_ALTERNATE_001 |
| FR-TML-003 | Out of scope — TimelinePlanner (định nghĩa mốc lặp); DirectorClock phát tín hiệu ở LD_DirectorClock_UC_003_SC_MAIN_001, LD_DirectorClock_UC_003_SC_ALTERNATE_001, LD_DirectorClock_UC_003_SC_ALTERNATE_002 |
| FR-PRE-001 | Out of scope — PreCheck (quét tiền kiểm); PanicButtons dùng kết quả ở LD_PanicButtons_UC_002_SC_ALTERNATE_001, LD_PanicButtons_UC_003_SC_MAIN_001, LD_PanicButtons_UC_003_SC_EXCEPTION_001 |
| RK-4 | Deferred-Risk (PD-08) — OEM diệt tiến trình; khôi phục sau crash chỉ nêu ở T-STM dòng 9–10 (Q2), không viết scenario riêng cho rủi ro |
| PROP-01/B0 (Đổi nguồn: bảng màu §6; banner mốc giữ chữ trắng trên nền đen) | LD_DirectorClock_UC_002_SC_MAIN_001 |
| PROP-01/B5 (Release P2) | LD_DirectorClock_UC_002_SC_ALTERNATE_003, LD_DirectorClock_UC_002_SC_ALTERNATE_004 |
