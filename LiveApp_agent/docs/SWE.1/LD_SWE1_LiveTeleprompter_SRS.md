# LD
Software Requirement Specification — LiveTeleprompter

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (3 feature, 6 UC, 31 scenario, 1 NFR) | Viết đầy đủ function F07 LiveTeleprompter theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): B0 — dòng đã đọc `#9CA3AF` thay màu §6 nguồn (sửa 12 scenario, Condition 5, mục 1.2, 1.3, 2.3, 4.4); B3 — thêm LD_Teleprompter_UC_001_SC_ALTERNATE_002 (màu chữ chính và giãn dòng do người dùng chọn). Tổng: 6 UC, 32 scenario, 1 NFR | Áp dụng gói PROP-01 (B0, B3); không đổi hoặc đánh số lại ID có sẵn; ghi chú Q9 chuyển thành dòng Đã chốt | Claude | - | - |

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
  - [3.2 Teleprompter](#32-teleprompter)
    - [3.2.1 Teleprompter – Follow the Speaker's Voice](#321-teleprompter--follow-the-speakers-voice)
    - [3.2.2 Teleprompter – Pause and Resume Scrolling With Smart Pause](#322-teleprompter--pause-and-resume-scrolling-with-smart-pause)
    - [3.2.3 Teleprompter – Keep the Position Across a Panic Popup](#323-teleprompter--keep-the-position-across-a-panic-popup)
  - [3.3 ScrollFallback](#33-scrollfallback)
    - [3.3.1 ScrollFallback – Switch Between Voice Following and Fixed-Pace Scrolling](#331-scrollfallback--switch-between-voice-following-and-fixed-pace-scrolling)
    - [3.3.2 ScrollFallback – Control Reading by Touch](#332-scrollfallback--control-reading-by-touch)
  - [3.4 HandsFree](#34-handsfree)
    - [3.4.1 HandsFree – Control Reading With Headset or Remote Keys](#341-handsfree--control-reading-with-headset-or-remote-keys)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Teleprompter Scroll Latency](#411-teleprompter-scroll-latency)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 CPU (SoC compute) (Constraint)](#511-cpu-soc-compute-constraint)
    - [5.1.2 Touchscreen (Usage)](#512-touchscreen-usage)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Media button events (MediaSession) (Constraint)](#521-media-button-events-mediasession-constraint)
    - [5.2.2 Volume key events (Constraint)](#522-volume-key-events-constraint)
    - [5.2.3 Speech recognition engine (AsrEngine) (Usage)](#523-speech-recognition-engine-asrengine-usage)
  - [5.3 Communication Impact](#53-communication-impact)
    - [5.3.1 Bluetooth link (AVRCP/HID) (Usage)](#531-bluetooth-link-avrcphid-usage)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 RAM (Usage)](#541-ram-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveTeleprompter** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của teleprompter trong Live Mode (màn hình S10): cuộn kịch bản theo giọng nói với câu đang đọc ở vùng đọc (1/3 trên màn hình), Smart Pause khi người bán nói ngoài kịch bản, chế độ cuộn đều dự phòng (FALLBACK), điều khiển bằng chạm, phím media của tai nghe/remote Bluetooth và việc quay lại đúng câu khi đóng popup panic. Nội dung được viết dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-LIVE-002, FR-LIVE-003, FR-LIVE-004, FR-LIVE-011, FR-LIVE-012, AC-LIVE-002, AC-LIVE-012, NFR-PERF-002. Module đích: `live-engine` và `ui`.

Chỉ trích dẫn (thuộc function khác): BR-006 (thuộc TextMatcher; teleprompter chỉ nhận vị trí con trỏ, số âm tiết khớp liên tiếp và câu hoàn tất, không mô tả lại việc căn chỉnh), FR-SET-001 (cỡ chữ, lật gương, hướng màn hình thuộc AppSettings), FR-LIVE-014 (gián đoạn và khởi động lại ASR thuộc LiveSessionLifecycle), NFR-REL-002 (ASR tự phục hồi ≤2 giây, thuộc LiveSessionLifecycle), FR-LIVE-010 (panic buttons và popup, thuộc LiveDirectorClock), NFR-A11Y-001 (tương phản và nhấp nháy, thuộc AppSettings), việc chọn màu chữ chính và giãn dòng ở S12 (PROP-01/B3; việc chọn thuộc AppSettings, teleprompter chỉ hiển thị theo lựa chọn) và màu dòng đã đọc `#9CA3AF` (PROP-01/B0, Đổi nguồn: thay màu "Dòng đã đọc" của §6 nguồn). FR-LIVE-013 (lệnh giọng nói có từ đánh thức) là P2 nên chỉ nêu ở Section 6.

Mọi thứ trong Live Mode chạy trên thiết bị và không cần mạng. Teleprompter chỉ cuộn và nhắc vị trí; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| ASR | Nhận dạng giọng nói; partial = kết quả tạm thời của câu đang nói, final = kết quả chốt của câu |
| Teleprompter | Phần hiển thị kịch bản trên Live Mode (S10), cuộn theo giọng nói hoặc theo tốc độ đều |
| Vùng đọc | 1/3 trên của màn hình Live Mode, nơi câu hiện tại được đặt (FR-LIVE-002) |
| Câu hiện tại | Câu đang nằm ở vùng đọc; câu là một phần tử của mảng `sentences` của kịch bản (tối đa 200 ký tự) |
| Câu đã đọc | Câu đã hoàn tất, đứng trước câu hiện tại; hiển thị bằng màu `#9CA3AF`, mờ hơn màu chữ chính (PROP-01/B0) |
| Màu chữ chính | Màu của câu hiện tại và câu chưa đọc; mặc định "Trắng" `#FFFFFF`, người dùng chọn "Vàng nhạt" `#FFF59D` hoặc "Xanh lá nhạt" `#A5D6A7` ở S12 (PROP-01/B3, P2) |
| Giãn dòng | Hệ số nhân chiều cao dòng chữ của kịch bản: "Gọn" 1,0; "Vừa" 1,3; "Rộng" 1,6; người dùng chọn ở S12 (PROP-01/B3, P2) |
| Con trỏ đọc | Vị trí (câu, số âm tiết đã đọc) do TextMatcher tính và báo qua `IF-ALIGN-RESULT`; chỉ tiến, trừ khi người dùng lùi (BR-006) |
| Token khớp | Kết quả căn chỉnh được TextMatcher chấp nhận (≥3 âm tiết khớp liên tiếp); dùng cho bộ đếm 3 giây của Smart Pause |
| Smart Pause | Trạng thái con của teleprompter trong LIVE: dừng cuộn khi ≥3 giây không có token khớp, tự tiếp tục khi khớp ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp (FR-LIVE-003) |
| Fallback / cuộn đều | Chế độ cuộn theo WPM (80–200) không dùng ASR; phiên ở trạng thái FALLBACK (FR-LIVE-004) |
| Đề xuất fallback | Khối hiển thị trên S10 mời chuyển sang cuộn đều khi ASR lỗi ≥3 lần trong 60 giây; phiên vẫn ở LIVE tới khi người dùng chọn |
| WPM | Số từ mỗi phút của cuộn đều; "từ" là chuỗi ký tự cách nhau bởi khoảng trắng |
| Chạm giữ | Chạm và giữ ≥500 ms trên màn hình để tạm dừng hoặc tiếp tục |
| PAUSED_MANUAL | Trạng thái phiên khi người dùng tạm dừng bằng chạm giữ hoặc phím play/pause; teleprompter giữ câu hiện tại |
| Phím media | Phím play/pause, next, prev của tai nghe hoặc remote Bluetooth (AVRCP/HID) |
| p95 | Phân vị thứ 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | SRS TextMatcher (`LD_SWE1_TextMatcher_SRS.md`) | 0.1 | Hợp đồng `IF-ALIGN-REQUEST` và `IF-ALIGN-RESULT` mà teleprompter dùng |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/LiveTeleprompter_QA.md` |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 Teleprompter, 3.3 ScrollFallback, 3.4 HandsFree).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveTeleprompter: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveTeleprompter |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Đọc to kịch bản; chạm nửa trên/dưới, chạm giữ; chọn cuộn đều hoặc quay lại theo giọng; chấp nhận hoặc bỏ qua đề xuất; chỉnh tốc độ; đóng popup panic; bấm phím media |
| EXT-SCREEN | Màn hình cảm ứng của thiết bị | Hardware | Hiển thị S10 (vùng đọc, câu đã đọc, đề xuất fallback, thông báo); nhận chạm và chạm giữ |
| EXT-ASR | Engine ASR qua interface `AsrEngine` | Internal service | Cấp partial/final text (qua live-engine); báo lỗi `onError(code)`; bị dừng khi vào FALLBACK và khởi động lại khi quay về LIVE |
| EXT-LIVE-ENGINE | Live engine (điều phối ASR, matcher, đồng hồ, trạng thái) | Internal service | Chuyển văn bản ASR cho bộ căn chỉnh, nhận vị trí con trỏ và chuyển cho teleprompter; chuyển sự kiện chạm và phím media |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher) | Internal service | Trả vị trí con trỏ, số âm tiết khớp liên tiếp, câu hoàn tất; nhận yêu cầu lùi/tiến một câu (BR-006) |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát đổi trạng thái LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, RECOVERABLE; nhận yêu cầu chuyển PAUSED_MANUAL, FALLBACK, LIVE từ teleprompter |
| EXT-PANIC-POPUP | Popup panic (chức năng LiveDirectorClock/PanicButtons) | Internal service | Báo popup mở; teleprompter giữ vị trí và quay lại đúng câu khi người dùng đóng popup |
| EXT-BT-REMOTE | Tai nghe / remote Bluetooth (AVRCP/HID) | Hardware | Gửi phím play/pause, next, prev (và phím âm lượng của tai nghe) |
| EXT-OS | Hệ điều hành Android (phiên media, phím âm lượng) | Internal service | Chuyển phím media của tai nghe/remote tới ứng dụng; chuyển phím âm lượng của máy khi màn hình Live Mode ở foreground |
| EXT-APP-SETTINGS | Cài đặt (chức năng AppSettings) | Internal service | Cấp cỡ chữ, lật gương, hướng màn hình (FR-SET-001), tùy chọn phím âm lượng điều khiển teleprompter, và màu chữ chính, giãn dòng đã chọn (PROP-01/B3, P2) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → live-engine | partial/final text + timestamp | Kết quả nhận dạng liên tục, live-engine chuyển cho bộ căn chỉnh |
| IF-ASR-CONTROL | live-engine ↔ ASR | start / stop; lỗi qua `onError(code)` | Teleprompter yêu cầu dừng ASR khi vào FALLBACK và khởi động lại khi quay về LIVE; đếm lỗi để đề xuất fallback |
| IF-ALIGN-REQUEST | live-engine → matcher | văn bản ASR gần nhất + câu kịch bản + yêu cầu lùi/tiến một câu | Yêu cầu căn chỉnh hoặc dịch chuyển con trỏ (hợp đồng của TextMatcher) |
| IF-ALIGN-RESULT | matcher → live-engine | con trỏ (câu, số âm tiết), điểm, số âm tiết khớp liên tiếp, câu vừa hoàn tất, trạng thái "script finished" | Nguồn của quyết định cuộn và Smart Pause |
| IF-UI-GESTURE | Màn hình → teleprompter | chạm nửa trên/dưới, chạm giữ ≥500 ms, chạm điều khiển (chọn chế độ, chỉnh tốc độ, đề xuất, đóng popup) | Thao tác của người dùng trên S10 |
| IF-UI-TELEPROMPTER | teleprompter → UI | câu hiện tại ở vùng đọc, màu câu đã đọc, đề xuất fallback, thông báo, trạng thái điều khiển | Hiển thị teleprompter trên S10 |
| IF-TELEPROMPTER-SESSION-STATE | Trạng thái phiên ↔ teleprompter | LIVE / PAUSED_MANUAL / PAUSED_INTERRUPTED / FALLBACK / ENDED / RECOVERABLE | Teleprompter nhận đổi trạng thái và yêu cầu chuyển PAUSED_MANUAL, FALLBACK, LIVE |
| IF-MEDIA-KEYS | BT remote → live-engine | phím play/pause/next/prev, phím âm lượng | Điều khiển rảnh tay |
| IF-PANIC-POPUP | PanicButtons → teleprompter | popup panic mở/đóng | Teleprompter giữ vị trí câu khi popup mở và quay lại khi đóng (tên đã đặt ở LiveDirectorClock) |
| IF-APP-SETTINGS | AppSettings → teleprompter | tùy chọn phím âm lượng (mặc định TẮT); màu chữ chính và giãn dòng đã chọn (PROP-01/B3) | Quyết định phím âm lượng có điều khiển teleprompter không; quyết định màu chữ chính và giãn dòng của teleprompter (màu dòng đã đọc cố định `#9CA3AF`) |

## 2.2 SW Boundary
**In Scope**
- Cuộn theo giọng: câu kế tiếp lên vùng đọc (1/3 trên) khi câu hiện tại hoàn tất, ≥90% câu đúng trên kịch bản 20 câu trong phòng <45 dBA, cuộn xong ≤500 ms (p95) (FR-LIVE-002, AC-LIVE-002, NFR-PERF-002).
- Smart Pause: dừng cuộn khi ≥3 giây không có token khớp, tự tiếp tục khi khớp ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp (FR-LIVE-003).
- Fallback: cuộn đều theo WPM 80–200, chạm nửa trên/dưới để lùi/tiến một câu, chạm giữ để tạm dừng, đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây, chọn và quay lại giữa LIVE và FALLBACK (FR-LIVE-004).
- Đóng popup panic thì quay lại đúng câu đang đọc và tiếp tục từ vị trí đó (FR-LIVE-011).
- Phím media của tai nghe/remote Bluetooth và phím âm lượng khi bật tùy chọn, tiến/lùi một câu ≤200 ms (FR-LIVE-012, AC-LIVE-012).
- Hành vi của teleprompter theo trạng thái phiên: LIVE theo giọng, PAUSED_MANUAL và PAUSED_INTERRUPTED giữ câu, FALLBACK cuộn đều.
- Hiển thị câu hiện tại và câu chưa đọc theo màu chữ chính, và kịch bản theo giãn dòng, do người dùng chọn ở S12 (PROP-01/B3, P2); câu đã đọc luôn `#9CA3AF`, mờ hơn chữ chính (PROP-01/B0).

**Out of Scope**
- Chuẩn hóa văn bản, căn chỉnh âm tiết, cửa sổ căn chỉnh, tính con trỏ và điểm khớp (BR-006, BR-007) — chức năng TextMatcher; teleprompter chỉ nhận kết quả.
- Cỡ chữ 24–64 sp, lật gương, hướng màn hình, tương phản và nhấp nháy, giữ chữ nằm trong tài nguyên (FR-SET-001, NFR-A11Y-001, NFR-MAINT-001) — chức năng AppSettings; việc chọn màu chữ chính và giãn dòng (PROP-01/B3) cũng do AppSettings, teleprompter chỉ hiển thị.
- Lệnh giọng nói có từ đánh thức "Trợ lý ơi, tiếp" (FR-LIVE-013) — P2, hoãn; không có scenario.
- Gián đoạn micro/cuộc gọi, khởi động lại ASR tự động sau lỗi, checkpoint, khôi phục crash, kết thúc phiên, Foreground Service (FR-LIVE-014, FR-LIVE-015, FR-LIVE-016, NFR-REL-002) — chức năng LiveSessionLifecycle; teleprompter chỉ giữ vị trí và quay về LIVE.
- Mở popup panic và nội dung panic buttons (FR-LIVE-010) — chức năng LiveDirectorClock; teleprompter chỉ giữ vị trí khi popup mở và xử lý việc đóng.
- Cảnh báo từ cấm và nhắc câu bắt buộc (FR-LIVE-005, FR-LIVE-006, FR-LIVE-007) — chức năng LiveGuardian; Guardian tạm dừng ở FALLBACK và vẫn nghe ở PAUSED_MANUAL.
- Đồng hồ đạo diễn và mốc timeline (FR-LIVE-008, FR-LIVE-009) — chức năng LiveDirectorClock.
- Không có hành vi nào của teleprompter khẳng định phiên live "tuân thủ" (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). Ở LIVE teleprompter cuộn theo giọng; ở PAUSED_MANUAL và PAUSED_INTERRUPTED teleprompter giữ câu hiện tại; ở FALLBACK teleprompter cuộn đều không có ASR. Bảng thứ nhất là trạng thái phiên; bảng thứ hai là trạng thái con của teleprompter bên trong các trạng thái phiên đó.

#### State Machine: SM_LIVETELEPROMPTER_MODES — Trạng thái phiên liên quan
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Teleprompter theo giọng, câu 1 ở vùng đọc; ASR chạy | Xem Q1 |
| 2 | LIVE | chạm giữ hoặc phím play/pause | — | PAUSED_MANUAL | Teleprompter giữ câu hiện tại; ASR vẫn chạy | Xem Q2 |
| 3 | PAUSED_MANUAL | chạm giữ hoặc phím play/pause | — | LIVE | Theo giọng tiếp tục từ câu đang giữ, không áp hồi tố | Xem Q2 |
| 4 | LIVE | ASR lỗi lần thứ 3 | 3 lỗi trong 60 giây | LIVE | Hiện đề xuất fallback; ASR vẫn chạy | Xem Q3 |
| 5 | LIVE | người dùng chọn cuộn đều (điều khiển hoặc chấp nhận đề xuất) | — | FALLBACK | Dừng ASR; cuộn đều 120 WPM từ câu hiện tại | Xem Q3 |
| 6 | FALLBACK | người dùng chọn theo giọng | ASR chạy trong ≤2 giây | LIVE | Căn chỉnh tiếp từ câu đang ở vùng đọc | Xem Q4 |
| 7 | FALLBACK | người dùng chọn theo giọng | ASR không chạy trong 2 giây | FALLBACK | Giữ cuộn đều; hiện thông báo | Xem Q4 |
| 8 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Teleprompter giữ câu hiện tại | Xem Q5 |
| 9 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Căn chỉnh tiếp từ câu đã giữ | Xem Q5 |
| 10 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Teleprompter dừng | |
| 11 | LIVE | crash | — | RECOVERABLE | Vị trí trong bộ nhớ mất | |
| 12 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Câu hiện tại là câu trong checkpoint | Xem Q1 |

⚠️ Not yet confirmed (Q1): T-STM dòng 1 và 12 — vào LIVE thì câu 1 nằm ở vùng đọc; sau khi khôi phục từ crash câu hiện tại là câu trong checkpoint (FR-LIVE-015); ở cuối kịch bản teleprompter không cuộn thêm, câu cuối ở lại vùng đọc và hiển thị là đã đọc (`#9CA3AF`), phiên vẫn LIVE cho tới khi người dùng kết thúc (xem LD_Teleprompter_UC_001_SC_EDGE_002) (ASSUMPTION A-F07-019, Q-beh-F07-08).

⚠️ Not yet confirmed (Q2): T-STM dòng 2 và 3 — PAUSED_MANUAL (chạm giữ hoặc phím play/pause) chỉ giữ teleprompter đứng yên; micro và ASR vẫn chạy (khớp A-F08-007: Guardian vẫn nghe); kết quả căn chỉnh nhận lúc đang tạm dừng không đổi vị trí và không áp hồi tố khi tiếp tục. Ở FALLBACK, chạm giữ hoặc phím play/pause chỉ tạm dừng cuộn đều (trạng thái con của teleprompter), phiên vẫn là FALLBACK vì §5.2 không có chuyển FALLBACK ↔ PAUSED_MANUAL (ASSUMPTION A-F07-015, Q-beh-F07-06).

⚠️ Not yet confirmed (Q3): LIVE → FALLBACK: FR-LIVE-004 viết "Tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây" (đề xuất) còn §5.2 viết "LIVE → FALLBACK: ASR lỗi ≥3/60s hoặc người dùng chọn" (chuyển trạng thái). Giả định: lỗi lần thứ 3 chỉ làm hiện đề xuất, phiên vẫn ở LIVE (ASR vẫn chạy) cho tới khi người dùng chọn cuộn đều; việc "chọn" gồm cả chấp nhận đề xuất (ASSUMPTION A-F07-001, Q-beh-F07-01).

⚠️ Not yet confirmed (Q4): T-STM dòng 6 và 7 — §5.2 chỉ ghi "FALLBACK → LIVE" không nêu điều kiện. Giả định: quay lại LIVE chỉ do người dùng chọn (không tự quay lại khi ASR hồi phục); ASR khởi động lại ≤2 giây (giá trị của FR-LIVE-014 áp cho đường này) và căn chỉnh tiếp tục từ câu đang ở vùng đọc; nếu ASR không chạy trong 2 giây thì phiên ở lại FALLBACK, cuộn đều tiếp và hiện thông báo (ASSUMPTION A-F07-012, Q-beh-F07-05).

⚠️ Not yet confirmed (Q5): T-STM dòng 8 và 9 — SRS nguồn không nêu việc teleprompter làm gì khi phiên ở PAUSED_INTERRUPTED. Giả định: teleprompter giữ nguyên câu hiện tại, không cuộn; khi phiên quay về LIVE căn chỉnh tiếp tục từ vị trí đã giữ (việc gián đoạn và khởi động lại ASR thuộc LiveSessionLifecycle) (ASSUMPTION A-F07-007, Q-beh-F07-03).

#### State Machine: SM_LIVETELEPROMPTER_SCROLL — Trạng thái con của teleprompter
Initial: Following · Final: —
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Following | 3 giây không có token khớp | — | SmartPaused | Dừng cuộn; giữ câu hiện tại | Xem Q6 |
| 2 | SmartPaused | ≥3 âm tiết khớp liên tiếp trong cửa sổ 2 câu kế tiếp | — | Following | Tiếp tục; cuộn tới câu chứa con trỏ nếu khác câu hiện tại | |
| 3 | Following, SmartPaused | phiên vào PAUSED_MANUAL hoặc PAUSED_INTERRUPTED | — | Held | Giữ câu hiện tại | |
| 4 | Held | phiên về LIVE | — | Following | Theo giọng tiếp tục; bộ đếm 3 giây tính lại từ lúc về LIVE | |
| 5 | Following, SmartPaused | phiên vào FALLBACK | — | FixedPace | Cuộn đều từ câu hiện tại | |
| 6 | FixedPace | chạm giữ hoặc phím play/pause | — | FixedPacePaused | Dừng cuộn đều; phiên vẫn là FALLBACK | |
| 7 | FixedPacePaused | chạm giữ hoặc phím play/pause | — | FixedPace | Cuộn đều chạy tiếp cùng WPM | |
| 8 | FixedPace, FixedPacePaused | phiên về LIVE | — | Following | Theo giọng từ câu đang ở vùng đọc | |
| 9 | Following, SmartPaused, FixedPace | popup panic mở | — | PopupHold | Giữ vị trí; không áp kết quả căn chỉnh, không cuộn đều | Xem Q7 |
| 10 | PopupHold | đóng popup | popup mở lúc LIVE | Following | Quay lại đúng câu; căn chỉnh tiếp từ con trỏ đã giữ | Xem Q7 |
| 11 | PopupHold | đóng popup | popup mở lúc FALLBACK | FixedPace | Quay lại đúng câu; cuộn đều tiếp cùng WPM | Xem Q7 |

⚠️ Not yet confirmed (Q6): Smart Pause — nguồn không định nghĩa "token khớp". Giả định: token khớp là kết quả căn chỉnh được TextMatcher chấp nhận (≥3 âm tiết khớp liên tiếp, A-F05-010), kết quả dưới 3 âm tiết không đặt lại bộ đếm; bộ đếm 3 giây tính từ token khớp gần nhất (hoặc từ lúc vào/quay lại LIVE khi chưa có token) và đếm cả khi không có tiếng nói; Smart Pause là trạng thái con của LIVE, không đổi trạng thái phiên và không có chỉ báo hiển thị riêng (ASSUMPTION A-F07-008, Q-spec-F07-05).

⚠️ Not yet confirmed (Q7): Popup panic — trong lúc popup hiển thị teleprompter giữ nguyên vị trí câu ở cả LIVE và FALLBACK: không áp kết quả căn chỉnh, không cuộn đều; khi đóng popup quay về đúng câu và tiếp tục (LIVE: căn chỉnh từ con trỏ đã giữ; FALLBACK: cuộn đều tiếp cùng WPM). Đóng popup xong ≤200 ms là giả định (ASSUMPTION A-F07-010, Q-beh-F07-04).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | The session is in PAUSED_MANUAL state | 1. Session state = PAUSED_MANUAL. 2. The user paused the teleprompter by tap-and-hold or by the Play/Pause key. 3. The teleprompter holds the current sentence. 4. The microphone and the ASR keep running. |
| 3 | The session is in PAUSED_INTERRUPTED state | Session state = PAUSED_INTERRUPTED; the director clock keeps running. |
| 4 | The session is in FALLBACK state | Session state = FALLBACK; the teleprompter scrolls at a fixed words-per-minute pace without ASR. |
| 5 | the teleprompter shows a script with a current sentence | 1. S10 (Live Mode) displays the loaded script. 2. The current sentence is shown in the reading zone (top 1/3 of the screen) in `#FFFFFF`, the default main text color. 3. The sentences already read are shown in `#9CA3AF`. 4. The background is `#000000`. |
| 6 | the loaded script contains 20 sentences | The loaded script of the session has 20 sentences, each at most 200 characters. |
| 7 | the ambient noise level is below 45 dBA | The ambient noise level around the microphone is below 45 dBA (quiet room). |
| 8 | the teleprompter is paused by Smart Pause | 1. Teleprompter = SmartPaused: 3 seconds or more have passed without a matching token. 2. The scrolling is paused. 3. Session state = LIVE and the ASR keeps running. |
| 9 | a panic popup is displayed over the teleprompter | A panic popup is displayed over S10 (Live Mode) and the teleprompter holds the current sentence (the popup itself belongs to PanicButtons). |
| 10 | the fixed-pace scroll is running at 120 words per minute | In FALLBACK state the teleprompter scrolls sentence by sentence at 120 words per minute, the default pace. |
| 11 | the fixed pace is 190 words per minute | In FALLBACK state the fixed-pace scroll is running at 190 words per minute. |
| 12 | the fixed-pace scroll is paused by the user | In FALLBACK state the user paused the fixed-pace scroll by tap-and-hold; the teleprompter holds the current sentence. |
| 13 | two ASR errors were received within the last 60 seconds | Exactly 2 ASR errors (`onError(code)`) were received within the last 60 seconds and no fallback proposal is displayed. |
| 14 | the fallback proposal is displayed | S10 displays the fallback proposal with the choices to switch to the fixed-pace scroll or to dismiss it; the session state is LIVE. |
| 15 | a Bluetooth headset or remote is paired and connected | A Bluetooth headset or remote (AVRCP/HID) is paired with the device and connected; it sends media key events. |
| 16 | the volume-key option is ON | The user turned ON the option that lets the volume keys step the teleprompter (default OFF). |
| 17 | the volume-key option is OFF | The option that lets the volume keys step the teleprompter is OFF (default). |

## 3.2 Teleprompter
Description: Teleprompter trên Live Mode (S10) cuộn kịch bản theo giọng nói: câu đang đọc nằm ở vùng đọc (1/3 trên màn hình), dừng cuộn khi người bán nói ngoài kịch bản (Smart Pause) và quay về đúng câu đang đọc khi đóng popup panic. Vị trí đọc do TextMatcher tính (BR-006); teleprompter chỉ nhận vị trí con trỏ và quyết định cuộn, không mô tả lại việc căn chỉnh. Các scenario dùng cùng kịch bản minh họa trung tính của TextMatcher (không phải nội dung từ điển): câu 1 "Chào mọi người đã vào phòng live của mình" (9 âm tiết), câu 2 "Hôm nay mình giới thiệu sản phẩm mới" (8 âm tiết), câu 3 "Sản phẩm này có 3 điểm nổi bật" (8 âm tiết).

### 3.2.1 Teleprompter – Follow the Speaker's Voice
ID: LD_Teleprompter_UC_001<br>
Description: The SW shall scroll the script on the Live Mode screen so that the sentence the speaker is reading stays in the reading zone (top 1/3 of the screen), by following the reading position reported by the speech alignment, fully on the device.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Scroll the Next Sentence Into the Reading Zone When a Sentence Is Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives an alignment result that reports sentence 2 as completed |
| | Then | The SW shall scroll sentence 3 into the reading zone as the new current sentence<br>The SW shall display sentence 2 as already read in `#9CA3AF`<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | ASR partial text = "sản phẩm mới" (the last 3 unread syllables of sentence 2); microphone active |
| | UI | Screen = S10 (Live Mode); sentence 2 in the reading zone (top 1/3 of the screen) in `#FFFFFF`; sentence 1 in `#9CA3AF`; background `#000000` |
| | Data | Script = 3 sentences: sentence 1 "Chào mọi người đã vào phòng live của mình" (9 syllables), sentence 2 "Hôm nay mình giới thiệu sản phẩm mới" (8 syllables), sentence 3 "Sản phẩm này có 3 điểm nổi bật" (8 syllables); alignment result = [pointer sentence 3 / 0 syllables read, completed sentence 2] |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = sentence 3, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 in the reading zone (top 1/3 of the screen) in `#FFFFFF`; sentences 1 and 2 in `#9CA3AF`; background `#000000` |
| | Data | Sentences scrolled = 1 (sentence 2 to sentence 3) |
| Acceptance Criteria | | 1. The teleprompter shall finish scrolling sentence 3 into the reading zone within 500 ms (p95) after the alignment result is received.<br>2. The teleprompter shall scroll exactly 1 sentence, with 0 sentences scrolled beyond sentence 3.<br>3. Sentence 2 shall be displayed in `#9CA3AF` and sentence 3 in `#FFFFFF`, on the background `#000000`. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_EDGE_001 (State) — the alignment result completes a sentence and moves the pointer to the start of the next sentence; LD_NFR_PERFORMANCE_002 (NFR-Timing) — scroll within 500 ms (p95); LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cuộn tới một câu đã biết vị trí là phép dựng giao diện thông thường; ngân sách 500 ms (p95) được kiểm trên 5 máy tham chiếu (LD_NFR_PERFORMANCE_002); việc câu hoàn tất do TextMatcher báo (F05) |
| Source reference | | FR-LIVE-002: "Khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)"<br>NFR-PERF-002: "Từ khớp hết câu đến cuộn xong ≤500ms (p95)"<br>§6: chữ `#FFFFFF`, nền `#000000` (màu "Dòng đã đọc" do PROP-01/B0 đổi)<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q8): Then và Acceptance Criteria — FR-LIVE-002 không định nghĩa "câu" và "khớp vượt hết câu hiện tại". Giả định: "câu" là một phần tử của mảng `sentences` của kịch bản; "vượt hết câu" là khi TextMatcher báo câu hoàn tất (con trỏ đi qua âm tiết cuối, A-F05-011) hoặc con trỏ vào một câu phía sau; khi đó câu kế tiếp (hoặc câu chứa con trỏ) thành câu hiện tại và cuộn lên vùng đọc; mới đọc dở câu thì không cuộn (ASSUMPTION A-F07-003, Q-spec-F07-01).

Đã chốt (PROP-01/B0, PROP-01/B3): câu hiện tại và câu chưa đọc dùng màu chữ chính (mặc định "Trắng" `#FFFFFF`, 21,00:1 trên `#000000`); câu đã đọc (đã hoàn tất, đứng trước câu hiện tại) dùng `#9CA3AF` (8,27:1 trên `#000000`); cả hai đạt ≥7:1 của NFR-A11Y-001.

⚠️ Not yet confirmed (Q10): Acceptance Criteria — NFR-PERF-002 chỉ nêu "từ khớp hết câu đến cuộn xong ≤500ms (p95)" và cách đo "như trên" (log thời điểm trên 5 thiết bị tham chiếu). Giả định: mốc đầu là lúc teleprompter nhận kết quả căn chỉnh báo câu hoàn tất, mốc cuối là khung hình cuối của cuộn; p95 tính riêng từng máy với ≥200 lần chuyển câu mỗi máy; thời gian của ASR và của TextMatcher không tính (ASSUMPTION A-F07-005, Q-spec-F07-03).

Business Rule: Vị trí con trỏ do TextMatcher tính (BR-006); teleprompter chỉ nhận con trỏ và quyết định cuộn. Mỗi lần chuyển câu chỉ cuộn tới câu liền sau câu hoàn tất, và câu hoàn tất chuyển sang màu `#9CA3AF`.

Business Rule: Đổi nguồn (PROP-01/B0: bảng màu §6 — dòng đã đọc dùng `#9CA3AF` (8,27:1 trên `#000000`, đạt ≥7:1 của NFR-A11Y-001) thay `#6B7280` (4,34:1) của §6 nguồn; chủ dự án duyệt 2026-12-14). Chữ chính `#FFFFFF` (21,00:1) và nền `#000000` giữ nguyên. Tỷ lệ tính bằng công thức độ chói WCAG (kiến thức chung, chưa mở nguồn trong lần này) (ASSUMPTION A-F07-021).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Follow a 20-Sentence Script Read in Order in a Quiet Room

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the loaded script contains 20 sentences<br>AND the ambient noise level is below 45 dBA<br>AND the teleprompter shows a script with a current sentence<br>AND sentence 1 is the current sentence |
| | When | The user reads the 20 sentences of the script aloud, one after another in order |
| | Then | The SW shall scroll each sentence into the reading zone as the speaker completes the sentence before it<br>The SW shall scroll correctly at least 18 of the 20 sentences<br>The SW shall not scroll more than 1 sentence away from the sentence the speaker is reading |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 1; reading pointer = sentence 1, 0 syllables read |
| | Audio | Speaker reads the script in order at a natural pace; ambient noise below 45 dBA; ASR partial and final text delivered continuously |
| | UI | Screen = S10 (Live Mode); sentence 1 in the reading zone (top 1/3 of the screen) |
| | Data | Script = 20 sentences (each at most 200 characters); reference = the time at which each sentence is completed in the recorded audio, labeled by the tester |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 20; reading pointer = end of the script |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | After each completed sentence n (n = 1 to 19), sentence n+1 is in the reading zone; sentence 20 stays in the reading zone at the end |
| | Data | Sentences scrolled correctly = at least 18 of 20; largest offset = at most 1 sentence |
| Acceptance Criteria | | 1. At least 18 of the 20 sentences (90%) shall be scrolled correctly, that is, shown in the reading zone as the current sentence when the speaker completes the sentence before it (offset 0 sentences).<br>2. Each of the remaining sentences (at most 2) shall have an offset of at most 1 sentence.<br>3. The number of sentences scrolled more than 1 sentence away from the sentence being read shall be 0. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_001_SC_MAIN_001 (State) — each sentence advance follows the same scroll rule; LD_ScriptAlign_UC_001_SC_EDGE_001 (State) — sentence completion result; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — độ chính xác của engine ASR tiếng Việt ở phòng yên tĩnh trên thiết bị thật chưa đo (engine được chọn ở bước POC); cơ chế cuộn theo con trỏ căn chỉnh là khả thi |
| Source reference | | AC-LIVE-002: "Given kịch bản 20 câu, phòng yên tĩnh (<45 dBA); When đọc tuần tự; Then ≥90% câu được cuộn đúng và không cuộn vượt quá 1 câu"<br>FR-LIVE-002: "Teleprompter cuộn theo giọng nói" |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q11): Acceptance Criteria — AC-LIVE-002 không định nghĩa "cuộn đúng". Giả định: câu n+1 thành câu hiện tại đúng lúc người đọc vừa đọc xong câu n (độ lệch 0 câu) là đúng; 90% của 20 câu = 18 câu; "không cuộn vượt quá 1 câu" là mọi câu còn lại lệch ≤1 câu, không câu nào lệch >1 câu. Technical Feasibility là UNKNOWN cho tới khi đo độ chính xác ASR tiếng Việt trên thiết bị thật (POC) (ASSUMPTION A-F07-006, Q-spec-F07-04).

Business Rule: Phép thử dùng bản ghi âm kịch bản 20 câu trong phòng dưới 45 dBA; đạt khi ≥18/20 câu cuộn đúng (độ lệch 0 câu) và không câu nào lệch quá 1 câu. Độ chính xác nhận dạng là của engine ASR; chưa có số đo trên máy thật nên chưa khẳng định khả thi.

##### 3.2.1.2.2 Show the Chosen Main Text Color and Line Spacing While Following the Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND S10 (Live Mode) displays the loaded script with sentence 2 as the current sentence in the reading zone (top 1/3 of the screen)<br>AND the user chose the main text color "Vàng nhạt" and the line spacing "Rộng" in the display settings<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives an alignment result that reports sentence 2 as completed |
| | Then | The SW shall scroll sentence 3 into the reading zone as the new current sentence<br>The SW shall display sentence 3 in the chosen main text color `#FFF59D`<br>The SW shall display sentence 2 as already read in `#9CA3AF`, dimmer than the chosen main text color<br>The SW shall display the script with the chosen line spacing 1,6 |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read<br>Main text color = "Vàng nhạt" (`#FFF59D`); line spacing = "Rộng" (1,6) |
| | Audio | ASR partial text = "sản phẩm mới" (the last 3 unread syllables of sentence 2); microphone active |
| | UI | Screen = S10 (Live Mode); sentence 2 in the reading zone (top 1/3 of the screen) in `#FFF59D`; sentence 1 in `#9CA3AF`; background `#000000`; line spacing 1,6 |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 3 / 0 syllables read, completed sentence 2]; display settings saved before the session started = main text color "Vàng nhạt" (`#FFF59D`), line spacing "Rộng" (1,6) |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = sentence 3, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 in the reading zone (top 1/3 of the screen) in `#FFF59D`; sentences 1 and 2 in `#9CA3AF`; background `#000000`; line spacing 1,6 |
| | Data | Sentences scrolled = 1 (sentence 2 to sentence 3); main text color = `#FFF59D`; line spacing = 1,6 (both unchanged during the session) |
| Acceptance Criteria | | 1. The teleprompter shall display the current sentence (sentence 3) in `#FFF59D`, with 0 sentences of the main text displayed in `#FFFFFF`, on the background `#000000`.<br>2. The teleprompter shall display the sentences already read (sentences 1 and 2) in `#9CA3AF`, which is dimmer than the chosen main text color (8,27:1 against 18,80:1 on `#000000`).<br>3. The teleprompter shall display all 3 sentences of the script with the line spacing 1,6 of the choice "Rộng".<br>4. The teleprompter shall finish scrolling sentence 3 into the reading zone within 500 ms (p95) after the alignment result is received, the same budget as with the default color and line spacing. |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_004_SC_MAIN_001 (State) — the user chose the main text color 'Vàng nhạt' and the line spacing 'Rộng' in the display settings; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state; LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — the reading pointer is in sentence 2 after 5 syllables read; LD_Teleprompter_UC_001_SC_MAIN_001 (State) — S10 (Live Mode) displays the loaded script with sentence 2 as the current sentence in the reading zone (top 1/3 of the screen); LD_NFR_PERFORMANCE_002 (NFR-Timing) — scroll within 500 ms (p95) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — màu chữ và giãn dòng là thuộc tính dựng chữ của từng câu; việc cuộn tới câu đã biết vị trí không đổi; giãn dòng 1,6 làm khối chữ cao hơn nên ngân sách 500 ms (p95) vẫn phải đo trên 5 máy tham chiếu với cấu hình này |
| Source reference | | FR-LIVE-002: "Khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)"<br>NFR-PERF-002: "Từ khớp hết câu đến cuộn xong ≤500ms (p95)"<br>PROP-01/B3: màu chữ chính (Trắng, Vàng nhạt, Xanh lá nhạt) và giãn dòng (Gọn, Vừa, Rộng) do người dùng chọn; dòng đã đọc vẫn mờ hơn chữ chính (chủ dự án duyệt 2026-12-14)<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER, IF-APP-SETTINGS |

⚠️ Not yet confirmed (Q21): Then và Acceptance Criteria — PROP-01/B3 chốt tên và hệ số của ba mức giãn dòng ("Gọn" 1,0; "Vừa" 1,3; "Rộng" 1,6) nhưng không nêu giãn dòng là gì. Giả định: giãn dòng là hệ số nhân của chiều cao dòng chữ, áp dụng cho mọi dòng hiển thị của kịch bản (trong một câu và giữa các câu liên tiếp); màu chữ chính áp dụng cho câu hiện tại và câu chưa đọc; cả hai được đọc từ cài đặt lúc vào LIVE và không đổi trong phiên (ASSUMPTION A-F07-022, Q-spec-F07-13).

Business Rule: Phát hành P2 (PROP-01/B3) — không thuộc MVP; không chặn việc phát hành MVP. Màu chữ chính và giãn dòng do người dùng chọn ở S12 (AppSettings), không đổi giữa phiên Live; khi chưa chọn, màu chữ chính là "Trắng" `#FFFFFF` và giãn dòng theo mặc định của AppSettings. Dòng đã đọc luôn `#9CA3AF` (8,27:1 trên `#000000`), mờ hơn cả ba màu chọn được (`#FFFFFF` 21,00:1; `#FFF59D` 18,80:1; `#A5D6A7` 12,78:1); tỷ lệ tính bằng công thức độ chói WCAG.

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Keep the Current Sentence While It Is Only Partly Read

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 3 syllables read |
| | When | The system receives an alignment result with the pointer in sentence 2 after 7 syllables read |
| | Then | The SW shall keep sentence 2 as the current sentence in the reading zone<br>The SW shall not scroll sentence 3 into the reading zone |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 3 syllables read |
| | Audio | ASR partial text = "giới thiệu sản phẩm" (4 syllables; only the last syllable "mới" of sentence 2 remains unread) |
| | UI | Screen = S10 (Live Mode); sentence 2 in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 2 / 7 syllables read, no completed sentence] |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 7 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone in `#FFFFFF`; sentence 3 is not in the reading zone; sentence 1 in `#9CA3AF` |
| | Data | Sentences scrolled = 0 |
| Acceptance Criteria | | 1. The teleprompter shall scroll 0 sentences while the pointer is inside sentence 2 (7 of 8 syllables read).<br>2. Sentence 2 shall remain the current sentence in `#FFFFFF`.<br>3. Sentence 3 shall be scrolled into the reading zone only when the alignment result reports sentence 2 as completed, as in LD_Teleprompter_UC_001_SC_MAIN_001. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_001_SC_MAIN_001 (State) — the syllable "mới" completes the sentence; LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — the pointer advances inside a sentence; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — việc cuộn chỉ so sánh vị trí con trỏ với độ dài câu |
| Source reference | | FR-LIVE-002: "Khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)"<br>AC-LIVE-002: "không cuộn vượt quá 1 câu"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q8): xem Q8 tại LD_Teleprompter_UC_001_SC_MAIN_001 (ASSUMPTION A-F07-003, Q-spec-F07-01).

Business Rule: Mới đọc dở câu thì chưa cuộn: ranh giới của việc cuộn là lúc TextMatcher báo câu hoàn tất, không phải lúc con trỏ vào câu.

##### 3.2.1.3.2 Keep the Last Sentence in the Reading Zone When the Script Is Finished

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the current sentence is sentence 3, the last sentence of the script<br>AND the reading pointer is in sentence 3 after 5 syllables read |
| | When | The system receives an alignment result that reports sentence 3 as completed with the status "script finished" |
| | Then | The SW shall keep sentence 3 in the reading zone<br>The SW shall display sentence 3 as already read in `#9CA3AF`<br>The SW shall not scroll any further sentence<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3 (last); reading pointer = sentence 3, 5 syllables read |
| | Audio | ASR partial text = "điểm nổi bật" (the last 3 unread syllables of sentence 3); microphone active |
| | UI | Screen = S10 (Live Mode); sentence 3 in the reading zone in `#FFFFFF`; sentences 1 and 2 in `#9CA3AF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 3 / 8 syllables read, completed sentence 3, status "script finished"] |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = end of the script |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 stays in the reading zone in `#9CA3AF`; sentences 1 and 2 in `#9CA3AF`; no sentence below sentence 3 |
| | Data | Sentences scrolled = 0 |
| Acceptance Criteria | | 1. The teleprompter shall scroll 0 sentences after the status "script finished" (0 sentences follow sentence 3).<br>2. The session state shall remain LIVE, with 0 state changes.<br>3. Sentence 3 shall be displayed in `#9CA3AF` as already read. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_EDGE_006 (State) — the alignment status "script finished"; LD_Teleprompter_UC_001_SC_MAIN_001 (State) — the same scroll rule while a next sentence exists; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi không còn câu kế tiếp, teleprompter không có đích để cuộn tới |
| Source reference | | FR-LIVE-002: "câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)" (không còn câu kế tiếp thì không cuộn)<br>BR-006: "Con trỏ chỉ tiến, trừ khi người dùng lùi"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q1): xem Q1 tại §2.3 T-STM dòng 1, 12 (ASSUMPTION A-F07-019, Q-beh-F07-08).

Đã chốt (PROP-01/B0): dòng đã đọc `#9CA3AF`; xem dòng Đã chốt tại LD_Teleprompter_UC_001_SC_MAIN_001.

Business Rule: Hết kịch bản không tự kết thúc phiên: việc kết thúc là thao tác của người dùng (LiveSessionLifecycle).

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Hold the Current Sentence When the Session Is Interrupted

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system detects that the session state changes to PAUSED_INTERRUPTED |
| | Then | The SW shall hold sentence 2 as the current sentence in the reading zone<br>The SW shall not scroll while the session is in PAUSED_INTERRUPTED state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Incoming call or microphone taken by another app; the ASR delivers no text |
| | UI | Screen = S10 (Live Mode); sentence 2 in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2 |
| Output Data | State | Session state = PAUSED_INTERRUPTED<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | ASR not delivering text; no audio is stored |
| | UI | Sentence 2 stays in the reading zone; no scroll |
| | Data | Sentences scrolled = 0; held position = sentence 2 after 5 syllables read |
| Acceptance Criteria | | 1. The teleprompter shall scroll 0 sentences while the session is in PAUSED_INTERRUPTED state.<br>2. The current sentence shall remain sentence 2 for the whole interruption.<br>3. After the session returns to LIVE, the first accepted alignment shall start from sentence 2 after 5 syllables read, with 0 sentences lost. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_001_SC_MAIN_001 (State) — call or microphone loss pauses the session; LD_LiveInterruption_UC_002_SC_MAIN_001 (State) — ASR restart within 2 seconds when resources return |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — vị trí câu nằm trong bộ nhớ của phiên nên không mất khi ASR tạm ngưng |
| Source reference | | FR-LIVE-002: "Teleprompter cuộn theo giọng nói" (không có văn bản ASR thì không có cuộn)<br>FR-LIVE-014: "Chuyển trạng thái `PAUSED_INTERRUPTED`; đồng hồ vẫn chạy"; "Tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại"<br>BR-006: "Con trỏ chỉ tiến, trừ khi người dùng lùi"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q5): xem Q5 tại §2.3 T-STM dòng 8, 9 (ASSUMPTION A-F07-007, Q-beh-F07-03).

Business Rule: Gián đoạn (cuộc gọi, mất micro) và việc khởi động lại ASR thuộc LiveSessionLifecycle (FR-LIVE-014); teleprompter chỉ giữ vị trí câu.

### 3.2.2 Teleprompter – Pause and Resume Scrolling With Smart Pause
ID: LD_Teleprompter_UC_002<br>
Description: The SW shall pause the scrolling of the teleprompter when 3 seconds pass without a matching token while the speaker keeps talking off-script, and shall resume the scrolling when the speaker returns to the script with at least 3 consecutive matching syllables in the window of the next 2 sentences.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Pause the Teleprompter After 3 Seconds Without a Matching Token

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system detects that 3 seconds have passed since the last matching token while the ASR keeps delivering text |
| | Then | The SW shall pause the scrolling of the teleprompter<br>The SW shall keep sentence 1 as the current sentence in the reading zone<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read; last matching token received 3.0 seconds ago |
| | Audio | Speaker answers a viewer comment off-script ("cảm ơn bạn đã hỏi, mình trả lời liền nhé") for more than 3 seconds; ASR text contains 0 matching tokens |
| | UI | Screen = S10 (Live Mode); sentence 1 in the reading zone in `#FFFFFF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; Smart Pause threshold = 3 seconds without a matching token |
| Output Data | State | Session state = LIVE<br>Teleprompter = SmartPaused<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 1 stays in the reading zone; no scroll; no extra indicator |
| | Data | Sentences scrolled during the pause = 0 |
| Acceptance Criteria | | 1. The teleprompter shall enter SmartPaused when 3.0 seconds have passed since the last matching token, and shall not enter it earlier (0 pauses at 2.9 seconds).<br>2. The teleprompter shall scroll 0 sentences while SmartPaused, during at least 10 seconds of off-script speech.<br>3. The session state shall remain LIVE and the ASR shall keep running, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_ALTERNATE_003 (State) — off-script speech keeps the pointer where it is; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ đếm thời gian từ token khớp gần nhất là phép tính thông thường; số âm tiết khớp liên tiếp do TextMatcher báo (F05) |
| Source reference | | FR-LIVE-003: "Smart Pause: dừng cuộn khi ≥3 giây không có token khớp kịch bản, kể cả khi vẫn có tiếng nói (người bán đang trả lời bình luận)" |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q6): xem Q6 tại §2.3 SM_LIVETELEPROMPTER_SCROLL dòng 1, 2 (ASSUMPTION A-F07-008, Q-spec-F07-05).

Business Rule: Bộ đếm 3 giây tính từ token khớp gần nhất và đếm cả khi không có tiếng nói. Smart Pause không đổi trạng thái phiên và ASR vẫn chạy nên Guardian vẫn nghe (LiveGuardian).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Resume Scrolling When the Speaker Returns in the Next Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the teleprompter is paused by Smart Pause<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives an alignment result with 3 consecutive matched syllables in sentence 2 |
| | Then | The SW shall resume the scrolling of the teleprompter<br>The SW shall scroll sentence 2 into the reading zone as the current sentence<br>The SW shall display sentence 1 as already read in `#9CA3AF` |
| Input Data | State | Session state = LIVE<br>Teleprompter = SmartPaused<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read |
| | Audio | ASR partial text = "giới thiệu sản" (3 syllables of sentence 2, the second sentence of the window) |
| | UI | Screen = S10 (Live Mode); sentence 1 in the reading zone in `#FFFFFF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 2 / 6 syllables read, consecutive matched run 3, minimum run 3] |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 6 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF` |
| | Data | Sentences scrolled = 1 (sentence 1 to sentence 2) |
| Acceptance Criteria | | 1. The teleprompter shall leave SmartPaused when the alignment result reports 3 consecutive matched syllables, equal to the minimum of 3, inside the window of the next 2 sentences.<br>2. Sentence 2 shall be in the reading zone within 500 ms after the alignment result is received.<br>3. The teleprompter shall scroll exactly 1 sentence. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_002_SC_MAIN_001 (State) — the teleprompter is paused by Smart Pause; LD_ScriptAlign_UC_001_SC_EDGE_005 (Data) — an alignment with exactly 3 consecutive matched syllables is accepted; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — điều kiện tiếp tục là so sánh số âm tiết khớp liên tiếp do TextMatcher báo với ngưỡng 3 |
| Source reference | | FR-LIVE-003: "Khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục"<br>FR-LIVE-002: "câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q12): Then và Acceptance Criteria — "cửa sổ 2 câu kế tiếp" của FR-LIVE-003 được hiểu như TextMatcher (A-F05-009): phần chưa đọc của câu chứa con trỏ cộng câu liền sau. Khớp rơi vào câu sau thì câu đó thành câu hiện tại và cuộn lên vùng đọc trong ≤500 ms (cùng ngân sách của NFR-PERF-002 áp cho đường tiếp tục, là giả định); rơi trong câu hiện tại thì không cuộn (ASSUMPTION A-F07-009, Q-spec-F07-06).

Business Rule: Cửa sổ 2 câu kế tiếp do TextMatcher quản lý (BR-006); teleprompter chỉ đọc số âm tiết khớp liên tiếp và vị trí con trỏ.

##### 3.2.2.2.2 Resume Without Scrolling When the Speaker Returns Inside the Current Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the teleprompter is paused by Smart Pause<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives an alignment result with 3 consecutive matched syllables in the unread part of sentence 1 |
| | Then | The SW shall resume the scrolling of the teleprompter<br>The SW shall keep sentence 1 as the current sentence in the reading zone |
| Input Data | State | Session state = LIVE<br>Teleprompter = SmartPaused<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read |
| | Audio | ASR partial text = "phòng live của" (3 of the 4 unread syllables of sentence 1) |
| | UI | Screen = S10 (Live Mode); sentence 1 in the reading zone in `#FFFFFF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 1 / 8 syllables read, consecutive matched run 3, no completed sentence] |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 1; reading pointer = sentence 1, 8 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 1 stays in the reading zone in `#FFFFFF`; no scroll |
| | Data | Sentences scrolled = 0 |
| Acceptance Criteria | | 1. The teleprompter shall leave SmartPaused when the alignment result reports 3 consecutive matched syllables inside the unread part of the current sentence.<br>2. The teleprompter shall scroll 0 sentences and sentence 1 shall remain in the reading zone.<br>3. Sentence 2 shall be scrolled into the reading zone only after sentence 1 is reported as completed. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_002_SC_ALTERNATE_001 (State) — the same resume rule when the match lies in the next sentence; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cửa sổ căn chỉnh gồm phần chưa đọc của câu hiện tại nên khớp trong câu hiện tại cũng được báo |
| Source reference | | FR-LIVE-003: "Khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục" |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q12): xem Q12 tại LD_Teleprompter_UC_002_SC_ALTERNATE_001 (ASSUMPTION A-F07-009, Q-spec-F07-06).

Business Rule: Người bán thường quay lại kịch bản ngay trong câu đang dở; trường hợp này tiếp tục theo dõi mà không cuộn.

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Stay Paused When Only 2 Consecutive Syllables Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the teleprompter is paused by Smart Pause<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives an alignment result with only 2 consecutive matched syllables |
| | Then | The SW shall keep the teleprompter paused by Smart Pause<br>The SW shall keep sentence 1 as the current sentence in the reading zone |
| Input Data | State | Session state = LIVE<br>Teleprompter = SmartPaused<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read |
| | Audio | ASR partial text = "phòng live" (2 syllables of sentence 1, both matching the script) |
| | UI | Screen = S10 (Live Mode); sentence 1 in the reading zone in `#FFFFFF` |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [not aligned, consecutive matched run 2, minimum run 3] |
| Output Data | State | Session state = LIVE<br>Teleprompter = SmartPaused<br>Current sentence = sentence 1; reading pointer = sentence 1, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 1 stays in the reading zone; no scroll |
| | Data | Sentences scrolled = 0; matching tokens counted = 0 |
| Acceptance Criteria | | 1. The teleprompter shall stay SmartPaused because the run of 2 consecutive matched syllables is 1 below the minimum of 3.<br>2. The teleprompter shall scroll 0 sentences.<br>3. The 2 matched syllables shall not be counted as a matching token for the 3-second count. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_EDGE_003 (Data) — an alignment with only 2 consecutive matched syllables is rejected; LD_Teleprompter_UC_002_SC_ALTERNATE_001 (Data) — the run of 3 syllables that resumes the scrolling; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng là phép so sánh số nguyên với số âm tiết khớp liên tiếp do TextMatcher báo |
| Source reference | | FR-LIVE-003: "Khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục" |
| Interfaces | | IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q6): xem Q6 tại §2.3 SM_LIVETELEPROMPTER_SCROLL dòng 1, 2 (ASSUMPTION A-F07-008, Q-spec-F07-05).

Business Rule: Hai âm tiết trùng ngẫu nhiên (từ thông dụng như "mình") không đủ để coi người bán đã quay lại kịch bản.

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — kết quả căn chỉnh không hợp lệ hoặc kịch bản rỗng do TextMatcher xử lý (LD_ScriptAlign_UC_001_SC_EXCEPTION_001); (2) trạng thái phiên — gián đoạn đã xử lý ở LD_Teleprompter_UC_001_SC_EXCEPTION_001, tạm dừng thủ công ở LD_ScrollFallback_UC_002; (3) dịch vụ ngoài — Smart Pause chỉ dùng kết quả căn chỉnh nên không gọi mạng, Supabase hay Play Billing; (4) phần cứng — không dùng thêm micro, rung hay pin.

### 3.2.3 Teleprompter – Keep the Position Across a Panic Popup
ID: LD_Teleprompter_UC_003<br>
Description: The SW shall keep the current sentence while a panic popup is displayed over the teleprompter, and shall return to that sentence and continue from the same position when the user closes the popup.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Return to the Current Sentence When the Panic Popup Is Closed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read<br>AND a panic popup is displayed over the teleprompter |
| | When | The user closes the panic popup |
| | Then | The SW shall remove the panic popup from the screen<br>The SW shall show sentence 2 as the current sentence in the reading zone<br>The SW shall continue the alignment from sentence 2 after 5 syllables read |
| Input Data | State | Session state = LIVE<br>Panic popup = Displayed<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running |
| | UI | Screen = S10 (Live Mode) with the panic popup over the teleprompter |
| | Data | Script = the 3-sentence illustrative script of section 3.2; position at the moment the popup opened = sentence 2 after 5 syllables read |
| Output Data | State | Session state = LIVE<br>Panic popup = Not displayed<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF`; popup removed |
| | Data | Sentences scrolled between the popup opening and closing = 0; syllables lost = 0 |
| Acceptance Criteria | | 1. Sentence 2 shall be shown in the reading zone within 200 ms after the popup is closed.<br>2. The reading pointer shall be sentence 2 after 5 syllables read, with 0 syllables lost.<br>3. The next ASR partial result "sản phẩm mới" shall complete sentence 2 and scroll sentence 3 into the reading zone. |
| Verification | | Test |
| Dependency | | LD_PanicButtons_UC_002_SC_MAIN_001 (State) — the panic popup is displayed and the teleprompter keeps its position; LD_ScriptAlign_UC_001_SC_EDGE_001 (State) — the alignment continues and completes the sentence; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — vị trí câu nằm trong bộ nhớ của phiên; popup chỉ là lớp hiển thị phủ lên teleprompter |
| Source reference | | FR-LIVE-011: "Đóng popup panic thì quay lại đúng câu đang đọc; bộ căn chỉnh tiếp tục từ vị trí đó"<br>BR-006: "Con trỏ chỉ tiến, trừ khi người dùng lùi"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PANIC-POPUP, IF-UI-GESTURE, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q7): xem Q7 tại §2.3 SM_LIVETELEPROMPTER_SCROLL dòng 9, 10, 11 (ASSUMPTION A-F07-010, Q-beh-F07-04).

⚠️ Not yet confirmed (Q13): Acceptance Criteria — FR-LIVE-004 và FR-LIVE-011 không nêu thời hạn; AC-LIVE-012 chỉ nêu ≤200 ms cho phím Next. Giả định: mọi thao tác thủ công (chạm, chạm giữ, phím media, đóng popup) hoàn tất ≤200 ms; thay đổi chế độ hiển thị (hiện đề xuất, vào FALLBACK, thông báo) ≤500 ms (ASSUMPTION A-F07-013, Q-spec-F07-08).

Business Rule: Việc mở popup thuộc LiveDirectorClock/PanicButtons (FR-LIVE-010); việc đóng popup, quay lại đúng câu và tiếp tục căn chỉnh thuộc LiveTeleprompter (FR-LIVE-011).

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Return to the Current Sentence and the Fixed Pace in FALLBACK

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed-pace scroll is running at 120 words per minute<br>AND the current sentence is sentence 2<br>AND a panic popup is displayed over the teleprompter |
| | When | The user closes the panic popup |
| | Then | The SW shall remove the panic popup from the screen<br>The SW shall show sentence 2 as the current sentence in the reading zone<br>The SW shall continue the fixed-pace scroll at 120 words per minute from sentence 2 |
| Input Data | State | Session state = FALLBACK<br>Panic popup = Displayed<br>Teleprompter = Held<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | ASR stopped; no audio is stored |
| | UI | Screen = S10 (Live Mode) with the panic popup over the teleprompter |
| | Data | Script = the 3-sentence illustrative script of section 3.2; sentence 2 has 8 words |
| Output Data | State | Session state = FALLBACK<br>Panic popup = Not displayed<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | Unchanged — ASR stays stopped; no audio is stored |
| | UI | Sentence 2 in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF`; popup removed |
| | Data | Sentences scrolled while the popup was displayed = 0; sentences skipped or repeated after closing = 0 |
| Acceptance Criteria | | 1. Sentence 2 shall be shown in the reading zone within 200 ms after the popup is closed.<br>2. The fixed-pace scroll shall continue at 120 words per minute, with 0 sentences skipped and 0 sentences repeated.<br>3. The session state shall remain FALLBACK, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_003_SC_MAIN_001 (State) — the same return rule in LIVE; LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — the fixed-pace scroll is running in FALLBACK; LD_PanicButtons_UC_002_SC_MAIN_001 (State) — the panic popup is displayed |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — bộ đếm thời gian của cuộn đều chỉ cần dừng khi popup mở và chạy tiếp khi đóng |
| Source reference | | FR-LIVE-011: "Đóng popup panic thì quay lại đúng câu đang đọc; bộ căn chỉnh tiếp tục từ vị trí đó"<br>FR-LIVE-004: "Cuộn đều theo WPM (80–200)"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PANIC-POPUP, IF-UI-GESTURE, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q7): xem Q7 tại §2.3 SM_LIVETELEPROMPTER_SCROLL dòng 9, 10, 11 (ASSUMPTION A-F07-010, Q-beh-F07-04).

Business Rule: Ở FALLBACK không có ASR nên không có căn chỉnh để tiếp tục; "tiếp tục" nghĩa là cuộn đều chạy tiếp ở cùng tốc độ từ câu đang giữ.

##### 3.2.3.2.2 Hold the Position While the Panic Popup Is Displayed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Teleprompter_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read<br>AND a panic popup is displayed over the teleprompter |
| | When | The system receives an alignment result that reports sentence 2 as completed while the popup is displayed |
| | Then | The SW shall keep sentence 2 as the current sentence behind the popup<br>The SW shall not scroll sentence 3 into the reading zone |
| Input Data | State | Session state = LIVE<br>Panic popup = Displayed<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | ASR partial text = "sản phẩm mới" (spoken while the speaker handles the situation of the popup); microphone active |
| | UI | Screen = S10 (Live Mode) with the panic popup over the teleprompter |
| | Data | Script = the 3-sentence illustrative script of section 3.2; alignment result = [pointer sentence 3 / 0 syllables read, completed sentence 2] |
| Output Data | State | Session state = LIVE<br>Panic popup = Displayed<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone behind the popup; no scroll |
| | Data | Sentences scrolled = 0; held position = sentence 2 after 5 syllables read |
| Acceptance Criteria | | 1. The teleprompter shall scroll 0 sentences while the popup is displayed, for at least 10 seconds of speech that matches sentence 3.<br>2. The held position shall be sentence 2 after 5 syllables read when the popup is displayed and when it is closed.<br>3. The session state shall remain LIVE, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_003_SC_MAIN_001 (State) — the position held here is the one restored when the popup is closed; LD_PanicButtons_UC_002_SC_MAIN_001 (State) — the popup is displayed and the teleprompter is notified; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — việc không áp kết quả căn chỉnh trong lúc popup mở là một cờ giữ vị trí của teleprompter |
| Source reference | | FR-LIVE-011: "Đóng popup panic thì quay lại đúng câu đang đọc; bộ căn chỉnh tiếp tục từ vị trí đó" |
| Interfaces | | IF-PANIC-POPUP, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q7): xem Q7 tại §2.3 SM_LIVETELEPROMPTER_SCROLL dòng 9, 10, 11 (ASSUMPTION A-F07-010, Q-beh-F07-04).

Business Rule: Lời nói trong lúc popup mở là xử lý tình huống chứ không phải đọc kịch bản, nên vị trí đọc được giữ để quay lại đúng câu.

#### 3.2.3.3 Edge Scenario
None. Popup luôn giữ và trả đúng vị trí đang có; vị trí đầu hoặc cuối kịch bản không tạo hành vi khác (xử lý như LD_Teleprompter_UC_001_SC_EDGE_002 và LD_ScriptAlign_UC_002_SC_EDGE_001), và nguồn không nêu ngưỡng thời gian hay số lần mở popup.

#### 3.2.3.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — popup đóng không có đầu vào sai; (2) trạng thái phiên — gián đoạn trong lúc popup mở thuộc LiveSessionLifecycle và đã được giữ vị trí như LD_Teleprompter_UC_001_SC_EXCEPTION_001; (3) dịch vụ ngoài — không dùng ASR mới, mạng hay Play Billing; (4) phần cứng — không dùng thêm micro, rung hay pin.

## 3.3 ScrollFallback
Description: Chế độ dự phòng của teleprompter: cuộn đều theo WPM (80–200) không dùng ASR; đề xuất chuyển sang chế độ này khi ASR lỗi ≥3 lần trong 60 giây; điều khiển bằng chạm (nửa trên/dưới để lùi/tiến một câu, chạm giữ để tạm dừng). Trạng thái phiên LIVE, PAUSED_MANUAL và FALLBACK do LiveSessionLifecycle sở hữu; ở đây mô tả điều kiện kích hoạt và hành vi quan sát được của teleprompter. Các scenario dùng cùng kịch bản minh họa 3 câu của mục 3.2.

### 3.3.1 ScrollFallback – Switch Between Voice Following and Fixed-Pace Scrolling
ID: LD_ScrollFallback_UC_001<br>
Description: The SW shall let the user switch the teleprompter from following the voice (LIVE) to fixed-pace scrolling without ASR (FALLBACK) and back, shall propose the switch when the ASR reports 3 errors within 60 seconds, and shall scroll at a fixed pace of 80 to 200 words per minute in FALLBACK.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Switch to Fixed-Pace Scrolling When the User Chooses Fallback

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The user selects the fixed-pace scroll on the Live Mode screen |
| | Then | The SW shall change the session state from LIVE to FALLBACK<br>The SW shall stop the ASR<br>The SW shall scroll the script at the fixed pace of 120 words per minute starting from sentence 2<br>The SW shall remove the fallback proposal if it is displayed |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | ASR running; speaker reading the script; microphone active |
| | UI | Screen = S10 (Live Mode); control to select the fixed-pace scroll with a touch area of at least 64 dp x 64 dp; the fallback proposal may be displayed |
| | Data | Script = the 3-sentence illustrative script of section 3.2; default pace = 120 words per minute; sentence 2 has 8 words |
| Output Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | ASR stopped; no speech recognition runs; no audio is stored |
| | UI | Sentence 2 stays in the reading zone in `#FFFFFF`; sentence 3 scrolls into the reading zone 4.0 seconds after the switch; fallback proposal removed |
| | Data | Pace = 120 words per minute; ASR error count = 0 |
| Acceptance Criteria | | 1. The session state shall be FALLBACK and the ASR shall be stopped within 500 ms after the selection.<br>2. The teleprompter shall scroll 0 sentences at the moment of the switch, and sentence 2 shall stay in the reading zone.<br>3. At 120 words per minute, sentence 3 shall scroll into the reading zone 4.0 seconds (±10%) after the switch, because sentence 2 has 8 words (8 x 60 / 120 = 4.0). |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_001_SC_MAIN_001 (State) — the teleprompter follows the voice before the switch; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — dừng ASR qua giao diện AsrEngine và chạy bộ đếm thời gian theo số từ của câu là thao tác thông thường, không cần mạng |
| Source reference | | FR-LIVE-004: "Cuộn đều theo WPM (80–200)"<br>§5.2: LIVE → FALLBACK khi ASR lỗi ≥3/60s hoặc người dùng chọn |
| Interfaces | | IF-UI-GESTURE, IF-ASR-CONTROL, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q3): xem Q3 tại §2.3 T-STM dòng 4, 5 (ASSUMPTION A-F07-001, Q-beh-F07-01).

⚠️ Not yet confirmed (Q14): Given/When — nguồn chỉ nêu "người dùng chọn" (§5.2), "đề xuất" và khoảng WPM, không nêu phần tử giao diện hay nhãn. Giả định: màn hình Live Mode có điều khiển chọn cuộn đều và quay lại theo giọng, điều khiển tăng/giảm tốc độ (bước 10 WPM), khối đề xuất với hai lựa chọn (chấp nhận, bỏ qua) và thông báo khi ASR không khởi động; vùng chạm ≥64 dp; nhãn chữ nằm trong tài nguyên (NFR-MAINT-001) và không quy định ở đây (ASSUMPTION A-F07-020, Q-spec-F07-12).

⚠️ Not yet confirmed (Q15): Acceptance Criteria — FR-LIVE-004 chỉ nêu khoảng 80–200 WPM. Giả định: mặc định 120 WPM; bước chỉnh 10 WPM; "từ" là chuỗi ký tự cách nhau bởi khoảng trắng; mỗi câu ở lại vùng đọc (số từ × 60 / WPM) giây rồi câu kế cuộn lên, sai số ±10%; ở 200 WPM điều khiển tăng bị vô hiệu, ở 80 WPM điều khiển giảm bị vô hiệu (ASSUMPTION A-F07-011, Q-spec-F07-07).

⚠️ Not yet confirmed (Q13): xem Q13 tại LD_Teleprompter_UC_003_SC_MAIN_001 (ASSUMPTION A-F07-013, Q-spec-F07-08).

Business Rule: Chọn cuộn đều trực tiếp hoặc chấp nhận đề xuất cho cùng một kết quả nên gộp trong scenario này. Chuyển trạng thái phiên do LiveSessionLifecycle sở hữu; scenario mô tả điều kiện kích hoạt phía teleprompter. Vào FALLBACK thì Guardian tạm dừng vì không còn văn bản ASR (LD_GuardianAlert_UC_001_SC_EXCEPTION_001); câu kịch bản, kể cả câu bắt buộc, vẫn hiển thị để người dùng tự đọc.

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Propose Fixed-Pace Scrolling After the Third ASR Error in 60 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND two ASR errors were received within the last 60 seconds |
| | When | The system receives the third ASR error, 60 seconds after the first one |
| | Then | The SW shall display the fallback proposal on the Live Mode screen<br>The SW shall keep the session in LIVE state<br>The SW shall keep the current sentence in the reading zone |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read; ASR errors received at 0 s and 20 s |
| | Audio | ASR reports the third error at 60 s; the ASR may restart on its own |
| | UI | Screen = S10 (Live Mode); no fallback proposal displayed |
| | Data | ASR errors in the last 60 seconds = 3 when the third error arrives; threshold = 3 errors in 60 seconds |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Fallback proposal = Displayed<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — the proposal does not stop the ASR; no audio is stored |
| | UI | Fallback proposal with two choices (switch to the fixed-pace scroll, dismiss), each with a touch area of at least 64 dp x 64 dp; sentence 2 stays in the reading zone |
| | Data | ASR errors counted = 3 |
| Acceptance Criteria | | 1. The fallback proposal shall be displayed within 500 ms after the third ASR error is received.<br>2. A third error that arrives exactly 60 seconds after the first shall count as 3 errors in 60 seconds.<br>3. The session state shall remain LIVE until the user chooses, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_002_SC_ALTERNATE_001 (State) — ASR error events and automatic restart; LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — choosing the proposal switches to FALLBACK as there |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi ASR đến qua onError(code) của giao diện AsrEngine; đếm các mốc thời gian trong cửa sổ 60 giây là phép tính thông thường |
| Source reference | | FR-LIVE-004: "Tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây"<br>§5.2: LIVE → FALLBACK khi ASR lỗi ≥3/60s hoặc người dùng chọn |
| Interfaces | | IF-ASR-CONTROL, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q3): xem Q3 tại §2.3 T-STM dòng 4, 5 (ASSUMPTION A-F07-001, Q-beh-F07-01).

⚠️ Not yet confirmed (Q16): Acceptance Criteria — cửa sổ 60 giây là cửa sổ trượt tính cả biên (lỗi thứ ba đúng 60 giây sau lỗi thứ nhất vẫn tính, 61 giây thì không); mọi mã lỗi đều tính một lần; đề xuất ở lại tới khi người dùng chấp nhận hoặc bỏ qua; bỏ qua hoặc vào FALLBACK thì bộ đếm về 0 (nguồn không nêu biên, vòng đời đề xuất và cách đếm) (ASSUMPTION A-F07-002, Q-beh-F07-02).

Business Rule: Đề xuất không tự chuyển phiên: sang FALLBACK chỉ khi người dùng chọn. Việc ASR tự khởi động lại sau lỗi thuộc LiveSessionLifecycle (NFR-REL-002) và diễn ra song song với đề xuất.

##### 3.3.1.2.2 Dismiss the Fallback Proposal and Keep Following the Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the fallback proposal is displayed |
| | When | The user dismisses the fallback proposal |
| | Then | The SW shall remove the fallback proposal<br>The SW shall keep the session in LIVE state with the ASR running<br>The SW shall reset the count of ASR errors to 0 |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Fallback proposal = Displayed<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read; ASR errors counted = 3 |
| | Audio | ASR running; microphone active |
| | UI | Screen = S10 (Live Mode); fallback proposal displayed with two choices |
| | Data | ASR errors counted in the last 60 seconds = 3 |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Fallback proposal = Not displayed<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Fallback proposal removed; the current sentence stays in the reading zone |
| | Data | ASR errors counted = 0 |
| Acceptance Criteria | | 1. The fallback proposal shall be removed within 500 ms after the user dismisses it.<br>2. The session state shall remain LIVE and the ASR shall keep running, with 0 state changes.<br>3. The ASR error count shall be 0 after the dismissal, and a new proposal shall be displayed only after 3 new ASR errors within 60 seconds. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_ALTERNATE_001 (State) — the proposal is displayed after the third ASR error |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — đặt lại bộ đếm lỗi là thao tác trạng thái trong bộ nhớ của phiên |
| Source reference | | FR-LIVE-004: "Tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây" |
| Interfaces | | IF-UI-GESTURE, IF-ASR-CONTROL, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q16): xem Q16 tại LD_ScrollFallback_UC_001_SC_ALTERNATE_001 (ASSUMPTION A-F07-002, Q-beh-F07-02).

Business Rule: Bỏ qua đề xuất là quyền của người dùng; nếu ASR vẫn lỗi thì đề xuất mới chỉ hiện sau 3 lỗi mới trong 60 giây để không làm phiền liên tục.

##### 3.3.1.2.3 Return From Fixed-Pace Scrolling to Following the Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed-pace scroll is running at 120 words per minute<br>AND the current sentence is sentence 2 |
| | When | The user selects to follow the voice again |
| | Then | The SW shall start the ASR<br>The SW shall change the session state from FALLBACK to LIVE<br>The SW shall stop the fixed-pace scroll and follow the voice from sentence 2 |
| Input Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | ASR stopped; microphone available |
| | UI | Screen = S10 (Live Mode); control to follow the voice again with a touch area of at least 64 dp x 64 dp |
| | Data | Script = the 3-sentence illustrative script of section 3.2; ASR error count = 0 |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 0 syllables read |
| | Audio | ASR running and delivering text; no audio is stored |
| | UI | Sentence 2 stays in the reading zone in `#FFFFFF`; no scroll at the switch |
| | Data | Sentences scrolled at the switch = 0 |
| Acceptance Criteria | | 1. The ASR shall be running within 2 seconds after the user selects to follow the voice.<br>2. The session state shall be LIVE and sentence 2 shall stay in the reading zone, with 0 sentences scrolled at the switch.<br>3. The next accepted alignment shall move the pointer from the start of sentence 2. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — the session is in FALLBACK with the fixed-pace scroll running; LD_LiveInterruption_UC_002_SC_MAIN_001 (State) — ASR restart within 2 seconds when resources return |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — hạn 2 giây giả định engine ASR giữ model trong bộ nhớ khi dừng; NFR-PERF-003 cho phép tải model tới 5 giây nên chưa chắc đạt; chưa đo trên máy tham chiếu |
| Source reference | | FR-LIVE-004: "Cuộn đều theo WPM (80–200)"<br>FR-LIVE-014: "Tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại"<br>NFR-REL-002: "ASR tự phục hồi ≤2 giây sau lỗi/ngắt" |
| Interfaces | | IF-UI-GESTURE, IF-ASR-CONTROL, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q4): xem Q4 tại §2.3 T-STM dòng 6, 7 (ASSUMPTION A-F07-012, Q-beh-F07-05).

Business Rule: Quay lại LIVE chỉ do người dùng chọn, không tự quay lại khi ASR hồi phục, để cuộn không đổi chế độ bất ngờ lúc người bán đang đọc. Khi về LIVE Guardian tiếp tục (LD_GuardianAlert_UC_001_SC_ALTERNATE_005).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Do Not Propose Fallback When the Third Error Arrives After 60 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND two ASR errors were received within the last 60 seconds |
| | When | The system receives the third ASR error, 61 seconds after the first one |
| | Then | The SW shall not display the fallback proposal<br>The SW shall keep the session in LIVE state<br>The SW shall count 2 ASR errors in the last 60 seconds |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read; ASR errors received at 0 s and 30 s |
| | Audio | ASR reports the third error at 61 s |
| | UI | Screen = S10 (Live Mode); no fallback proposal displayed |
| | Data | ASR errors in the last 60 seconds when the third error arrives = 2 (at 30 s and 61 s); threshold = 3 errors in 60 seconds |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Fallback proposal = Not displayed<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | No fallback proposal; the current sentence stays in the reading zone |
| | Data | ASR errors counted = 2 |
| Acceptance Criteria | | 1. The SW shall display 0 fallback proposals for this sequence of 3 errors.<br>2. The number of ASR errors counted in the last 60 seconds shall be 2, because the error at 0 s is 61 seconds old and outside the window.<br>3. The session state shall remain LIVE, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_ALTERNATE_001 (Data) — a third error exactly 60 seconds after the first is counted; LD_LiveInterruption_UC_002_SC_ALTERNATE_001 (State) — ASR error events and automatic restart |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — so sánh tuổi của từng lỗi với 60 giây là phép tính thông thường |
| Source reference | | FR-LIVE-004: "Tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây" |
| Interfaces | | IF-ASR-CONTROL, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q16): xem Q16 tại LD_ScrollFallback_UC_001_SC_ALTERNATE_001 (ASSUMPTION A-F07-002, Q-beh-F07-02).

Business Rule: Ngưỡng là 3 lỗi trong 60 giây liên tiếp; lỗi cũ hơn 60 giây rơi khỏi cửa sổ trượt.

##### 3.3.1.3.2 Limit the Fixed Pace to 200 Words per Minute

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed pace is 190 words per minute<br>AND the current sentence is sentence 2 |
| | When | The user raises the fixed pace by one step of 10 words per minute |
| | Then | The SW shall set the fixed pace to 200 words per minute<br>The SW shall disable the control that raises the pace because 200 words per minute is the maximum<br>The SW shall keep scrolling at 200 words per minute |
| Input Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 190 words per minute |
| | Audio | ASR stopped; no audio is stored |
| | UI | Screen = S10 (Live Mode); pace controls (raise, lower) each with a touch area of at least 64 dp x 64 dp, both enabled |
| | Data | Pace range = 80 to 200 words per minute; step = 10 words per minute; sentence 2 has 8 words |
| Output Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 200 words per minute |
| | Audio | Unchanged — ASR stays stopped |
| | UI | Raise control = Disabled (cannot be pressed); lower control = Enabled; sentence 2 stays in the reading zone |
| | Data | Pace = 200 words per minute |
| Acceptance Criteria | | 1. The pace shall be 200 words per minute after the step, 10 words per minute above the previous pace.<br>2. The raise control shall be disabled at 200 words per minute, so that 0 further increases are possible.<br>3. A sentence of 8 words shall stay in the reading zone for 2.4 seconds (±10%) at 200 words per minute (8 x 60 / 200 = 2.4). |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — the fixed-pace scroll is running in FALLBACK |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — giới hạn khoảng 80–200 là kiểm tra số nguyên trên giá trị tốc độ |
| Source reference | | FR-LIVE-004: "Cuộn đều theo WPM (80–200)" |
| Interfaces | | IF-UI-GESTURE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q15): xem Q15 tại LD_ScrollFallback_UC_001_SC_MAIN_001 (ASSUMPTION A-F07-011, Q-spec-F07-07).

Business Rule: Giới hạn dưới đối xứng: ở 80 words per minute điều khiển giảm bị vô hiệu và một câu 8 từ ở lại vùng đọc 6,0 giây (8 x 60 / 80).

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Stay in Fixed-Pace Scrolling When the ASR Does Not Start on Return

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed-pace scroll is running at 120 words per minute<br>AND the user selected to follow the voice again and the ASR start was requested |
| | When | The system detects that the ASR has not started within 2 seconds after the request |
| | Then | The SW shall keep the session in FALLBACK state<br>The SW shall keep scrolling at 120 words per minute without interruption<br>The SW shall display a notice that following the voice could not start |
| Input Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute; ASR start requested 2 seconds ago |
| | Audio | ASR start requested; no text delivered |
| | UI | Screen = S10 (Live Mode); fixed-pace scroll running |
| | Data | Script = the 3-sentence illustrative script of section 3.2; ASR start limit = 2 seconds |
| Output Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | ASR not running; no audio is stored |
| | UI | Fixed-pace scroll continues; a notice states that following the voice could not start |
| | Data | Pace = 120 words per minute; sentences skipped = 0; notices displayed = 1 |
| Acceptance Criteria | | 1. The session state shall remain FALLBACK, with 0 changes to LIVE.<br>2. The fixed-pace scroll shall continue at 120 words per minute with 0 sentences skipped and 0 sentences repeated.<br>3. The notice shall be displayed within 500 ms after the 2-second limit. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_ALTERNATE_003 (State) — the user selected to follow the voice again; LD_LiveInterruption_UC_002_SC_ALTERNATE_001 (State) — ASR error events and automatic restart |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — giữ cuộn đều khi ASR không khởi động là hành vi cục bộ, không phụ thuộc engine |
| Source reference | | FR-LIVE-004: "Cuộn đều theo WPM (80–200)"<br>FR-LIVE-014: "Tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại" |
| Interfaces | | IF-ASR-CONTROL, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q4): xem Q4 tại §2.3 T-STM dòng 6, 7 (ASSUMPTION A-F07-012, Q-beh-F07-05).

⚠️ Not yet confirmed (Q13): xem Q13 tại LD_Teleprompter_UC_003_SC_MAIN_001 (ASSUMPTION A-F07-013, Q-spec-F07-08).

Business Rule: Chữ của thông báo nằm trong tài nguyên giao diện và không quy định ở đây; người dùng có thể thử chọn theo giọng lần nữa.

### 3.3.2 ScrollFallback – Control Reading by Touch
ID: LD_ScrollFallback_UC_002<br>
Description: The SW shall let the user step the teleprompter back or forward by one sentence by tapping the upper or lower half of the screen, and pause or resume it by tapping and holding, in LIVE, PAUSED_MANUAL and FALLBACK state.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Step Forward One Sentence by Tapping the Lower Half

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The user taps the lower half of the screen |
| | Then | The SW shall move the reading position forward by one sentence to the start of sentence 3<br>The SW shall scroll sentence 3 into the reading zone<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running |
| | UI | Screen = S10 (Live Mode); tap below the horizontal middle line of the screen, not on a panic button |
| | Data | Script = the 3-sentence illustrative script of section 3.2; reposition request = forward one sentence |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = sentence 3, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 in the reading zone in `#FFFFFF`; sentences 1 and 2 in `#9CA3AF` |
| | Data | Sentences scrolled = 1 |
| Acceptance Criteria | | 1. Sentence 3 shall be in the reading zone within 200 ms after the tap.<br>2. The reading position shall move exactly 1 sentence forward, with 0 sentences scrolled beyond sentence 3.<br>3. The next alignment shall start from the start of sentence 3. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_002_SC_ALTERNATE_001 (State) — the reposition request moves the pointer to the start of the next sentence; LD_Teleprompter_UC_001_SC_MAIN_001 (State) — the same scroll to the next sentence; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chạm là sự kiện chuẩn của hệ điều hành; dịch chuyển theo chỉ số câu là phép toán trên số nguyên |
| Source reference | | FR-LIVE-004: "Chạm nửa trên/dưới màn hình để lùi/tiến một câu"<br>BR-006: "Con trỏ chỉ tiến, trừ khi người dùng lùi"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-GESTURE, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q17): Given/When và Acceptance Criteria — FR-LIVE-004 không nêu cách chia nửa màn hình và ngưỡng chạm giữ. Giả định: nửa trên/dưới là hai nửa của màn hình đang hiển thị chia theo trục ngang giữa (theo hướng hiện tại); chạm giữ là giữ ≥500 ms và đảo qua lại tạm dừng/tiếp tục; chạm nửa trên/dưới lùi/tiến đúng 1 câu từ câu hiện tại, nhận ở LIVE, PAUSED_MANUAL và FALLBACK mà không đổi trạng thái phiên; panic button được ưu tiên hơn vùng cử chỉ (ASSUMPTION A-F07-014, Q-spec-F07-09).

Business Rule: Cử chỉ chạm do LiveTeleprompter dịch thành yêu cầu lùi/tiến một câu gửi cho TextMatcher (F05). Cử chỉ cũng áp dụng ở PAUSED_MANUAL và FALLBACK: vị trí câu đổi nhưng trạng thái phiên không đổi.

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Step Back One Sentence by Tapping the Upper Half

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The user taps the upper half of the screen |
| | Then | The SW shall move the reading position back by one sentence to the start of sentence 1<br>The SW shall scroll sentence 1 into the reading zone as the current sentence<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running |
| | UI | Screen = S10 (Live Mode); tap above the horizontal middle line of the screen, not on a panic button |
| | Data | Script = the 3-sentence illustrative script of section 3.2; reposition request = back one sentence |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 1; reading pointer = sentence 1, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 1 in the reading zone in `#FFFFFF`; no sentence is shown as read |
| | Data | Sentences scrolled = 1 (backward) |
| Acceptance Criteria | | 1. Sentence 1 shall be in the reading zone within 200 ms after the tap.<br>2. The reading position shall move exactly 1 sentence backward.<br>3. The pointer shall be at the start of sentence 1, so that the next alignment starts there. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_002_SC_MAIN_001 (State) — the reposition request moves the pointer to the start of the previous sentence; LD_ScrollFallback_UC_002_SC_MAIN_001 (State) — the same gesture on the lower half; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dịch chuyển theo chỉ số câu là phép toán trên số nguyên |
| Source reference | | FR-LIVE-004: "Chạm nửa trên/dưới màn hình để lùi/tiến một câu"<br>BR-006: "Con trỏ chỉ tiến, trừ khi người dùng lùi" |
| Interfaces | | IF-UI-GESTURE, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q17): xem Q17 tại LD_ScrollFallback_UC_002_SC_MAIN_001 (ASSUMPTION A-F07-014, Q-spec-F07-09).

Business Rule: Lùi một câu là thao tác duy nhất làm con trỏ lùi (BR-006); lời nói đọc lại không làm con trỏ lùi.

##### 3.3.2.2.2 Pause the Teleprompter by Tap-and-Hold in LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The user taps and holds the screen |
| | Then | The SW shall change the session state from LIVE to PAUSED_MANUAL<br>The SW shall hold sentence 2 as the current sentence in the reading zone<br>The SW shall keep the microphone and the ASR running |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Speaker reading the script; microphone and ASR running |
| | UI | Screen = S10 (Live Mode); touch held on the screen for at least 500 ms |
| | Data | Script = the 3-sentence illustrative script of section 3.2 |
| Output Data | State | Session state = PAUSED_MANUAL<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone; no scroll |
| | Data | Held position = sentence 2 after 5 syllables read |
| Acceptance Criteria | | 1. The session state shall be PAUSED_MANUAL within 200 ms after the hold reaches 500 ms.<br>2. The teleprompter shall scroll 0 sentences while the session is in PAUSED_MANUAL, even when the ASR text completes sentence 2.<br>3. The ASR shall keep delivering text, with 0 interruptions. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_001_SC_MAIN_001 (State) — the teleprompter follows the voice before the pause; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chạm giữ là cử chỉ chuẩn; việc giữ vị trí chỉ là một cờ của teleprompter |
| Source reference | | FR-LIVE-004: "Chạm giữ để tạm dừng"<br>§5.2: LIVE → PAUSED_MANUAL khi chạm/remote |
| Interfaces | | IF-UI-GESTURE, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q2): xem Q2 tại §2.3 T-STM dòng 2, 3 (ASSUMPTION A-F07-015, Q-beh-F07-06).

Business Rule: PAUSED_MANUAL chỉ giữ teleprompter đứng yên; ASR vẫn chạy nên Guardian vẫn nghe (A-F08-007 của LiveGuardian). Trạng thái phiên do LiveSessionLifecycle sở hữu; scenario mô tả cử chỉ kích hoạt.

##### 3.3.2.2.3 Resume the Teleprompter by Tap-and-Hold in PAUSED_MANUAL

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_MANUAL state<br>AND the teleprompter shows a script with a current sentence<br>AND sentence 2 is held as the current sentence |
| | When | The user taps and holds the screen |
| | Then | The SW shall change the session state from PAUSED_MANUAL to LIVE<br>The SW shall resume following the voice from sentence 2 |
| Input Data | State | Session state = PAUSED_MANUAL<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Microphone and ASR running; the speaker may have spoken while paused |
| | UI | Screen = S10 (Live Mode); touch held on the screen for at least 500 ms |
| | Data | Script = the 3-sentence illustrative script of section 3.2 |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF` |
| | Data | Sentences scrolled at the resume = 0 |
| Acceptance Criteria | | 1. The session state shall be LIVE within 200 ms after the hold reaches 500 ms.<br>2. The teleprompter shall scroll 0 sentences at the resume, and sentence 2 shall stay in the reading zone.<br>3. Speech received during the pause shall not be applied retroactively: the pointer shall stay at sentence 2 after 5 syllables read until the next accepted alignment after the resume. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_002_SC_ALTERNATE_002 (State) — the session is paused manually |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tiếp tục chỉ bỏ cờ giữ vị trí; ASR đã chạy sẵn nên không cần khởi động lại |
| Source reference | | FR-LIVE-004: "Chạm giữ để tạm dừng"<br>§5.2: PAUSED_MANUAL → LIVE<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-GESTURE, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q2): xem Q2 tại §2.3 T-STM dòng 2, 3 (ASSUMPTION A-F07-015, Q-beh-F07-06).

Business Rule: Chạm giữ là thao tác đảo: lần đầu tạm dừng, lần sau tiếp tục.

##### 3.3.2.2.4 Pause the Fixed-Pace Scroll by Tap-and-Hold in FALLBACK

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed-pace scroll is running at 120 words per minute<br>AND the current sentence is sentence 2 |
| | When | The user taps and holds the screen |
| | Then | The SW shall pause the fixed-pace scroll<br>The SW shall keep sentence 2 as the current sentence in the reading zone<br>The SW shall keep the session in FALLBACK state |
| Input Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | ASR stopped; no audio is stored |
| | UI | Screen = S10 (Live Mode); touch held on the screen for at least 500 ms |
| | Data | Script = the 3-sentence illustrative script of section 3.2; sentence 2 has 8 words |
| Output Data | State | Session state = FALLBACK<br>Teleprompter = FixedPacePaused<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | Unchanged — ASR stays stopped |
| | UI | Sentence 2 stays in the reading zone; no scroll |
| | Data | Held position = sentence 2 |
| Acceptance Criteria | | 1. The fixed-pace scroll shall stop within 200 ms after the hold reaches 500 ms.<br>2. The session state shall remain FALLBACK, with 0 transitions to PAUSED_MANUAL.<br>3. The teleprompter shall scroll 0 sentences during at least 10 seconds of pause. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_001_SC_MAIN_001 (State) — the fixed-pace scroll is running in FALLBACK |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — dừng bộ đếm thời gian của cuộn đều là thao tác cục bộ |
| Source reference | | FR-LIVE-004: "Chạm giữ để tạm dừng" |
| Interfaces | | IF-UI-GESTURE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q2): xem Q2 tại §2.3 T-STM dòng 2, 3 (ASSUMPTION A-F07-015, Q-beh-F07-06).

Business Rule: §5.2 không có chuyển FALLBACK ↔ PAUSED_MANUAL nên tạm dừng ở FALLBACK chỉ là trạng thái con của teleprompter; phiên vẫn là FALLBACK.

##### 3.3.2.2.5 Resume the Fixed-Pace Scroll by Tap-and-Hold in FALLBACK

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScrollFallback_UC_002_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in FALLBACK state<br>AND the teleprompter shows a script with a current sentence<br>AND the fixed-pace scroll is paused by the user<br>AND the current sentence is sentence 2 |
| | When | The user taps and holds the screen |
| | Then | The SW shall resume the fixed-pace scroll at the same pace<br>The SW shall keep the session in FALLBACK state |
| Input Data | State | Session state = FALLBACK<br>Teleprompter = FixedPacePaused<br>Current sentence = sentence 2; pace = 120 words per minute; time already shown for sentence 2 = 1.0 second |
| | Audio | ASR stopped; no audio is stored |
| | UI | Screen = S10 (Live Mode); touch held on the screen for at least 500 ms |
| | Data | Script = the 3-sentence illustrative script of section 3.2; sentence 2 has 8 words |
| Output Data | State | Session state = FALLBACK<br>Teleprompter = FixedPace<br>Current sentence = sentence 2; pace = 120 words per minute |
| | Audio | Unchanged — ASR stays stopped |
| | UI | Sentence 2 stays in the reading zone and sentence 3 scrolls in after the remaining 3.0 seconds |
| | Data | Pace = 120 words per minute; sentences skipped = 0 |
| Acceptance Criteria | | 1. The fixed-pace scroll shall resume within 200 ms after the hold reaches 500 ms, at 120 words per minute.<br>2. Sentence 2 shall be displayed for 4.0 seconds (±10%) in total, not counting the time paused.<br>3. The session state shall remain FALLBACK, with 0 transitions to LIVE. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_002_SC_ALTERNATE_004 (State) — the fixed-pace scroll is paused by the user |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — chạy tiếp bộ đếm thời gian từ phần còn lại của câu là thao tác cục bộ |
| Source reference | | FR-LIVE-004: "Chạm giữ để tạm dừng" |
| Interfaces | | IF-UI-GESTURE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q15): xem Q15 tại LD_ScrollFallback_UC_001_SC_MAIN_001 (ASSUMPTION A-F07-011, Q-spec-F07-07).

Business Rule: Thời gian đã tạm dừng không tính vào thời gian hiển thị của câu.

#### 3.3.2.3 Edge Scenario
None. Biên đầu và cuối kịch bản đã được TextMatcher cắt (LD_ScriptAlign_UC_002_SC_EDGE_001 và LD_ScriptAlign_UC_002_SC_EDGE_002): chạm nửa trên ở câu 1 hoặc nửa dưới ở câu cuối không cuộn thêm và hiển thị như LD_Teleprompter_UC_001_SC_EDGE_002; nguồn không nêu ngưỡng chạm nào khác.

#### 3.3.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — chạm ngoài vùng cử chỉ (ví dụ panic button) không phải hành vi của UC này; (2) trạng thái phiên — cử chỉ nhận ở LIVE, PAUSED_MANUAL và FALLBACK, còn ở PAUSED_INTERRUPTED teleprompter đã giữ vị trí (LD_Teleprompter_UC_001_SC_EXCEPTION_001); (3) dịch vụ ngoài — không dùng mạng hay Play Billing; (4) phần cứng — chỉ dùng màn hình cảm ứng.

## 3.4 HandsFree
Description: Điều khiển rảnh tay teleprompter bằng phím media của tai nghe/remote Bluetooth (AVRCP/HID): next/prev tiến/lùi một câu, play/pause tạm dừng/tiếp tục, và phím âm lượng khi bật tùy chọn. Hiệu ứng lên vị trí câu và trạng thái giống thao tác chạm của ScrollFallback. Lệnh giọng nói có từ đánh thức (FR-LIVE-013) là P2 và không thuộc MVP. Các scenario dùng cùng kịch bản minh họa 3 câu của mục 3.2.

### 3.4.1 HandsFree – Control Reading With Headset or Remote Keys
ID: LD_HandsFree_UC_001<br>
Description: The SW shall let the user step the teleprompter by one sentence, and pause or resume it, with the media keys of a paired Bluetooth headset or remote, and with the volume keys when the user has turned that option on.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Step Forward One Sentence With the Next Key of a Bluetooth Remote

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND a Bluetooth headset or remote is paired and connected<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the Next media key event from the remote |
| | Then | The SW shall move the reading position forward by one sentence to the start of sentence 3<br>The SW shall scroll sentence 3 into the reading zone<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running |
| | UI | Screen = S10 (Live Mode) in the foreground; the Next key is pressed on the remote |
| | Data | Script = the 3-sentence illustrative script of section 3.2; media key event = Next; reposition request = forward one sentence |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = sentence 3, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 in the reading zone in `#FFFFFF`; sentences 1 and 2 in `#9CA3AF` |
| | Data | Sentences scrolled = 1 |
| Acceptance Criteria | | 1. Sentence 3 shall be in the reading zone within 200 ms (p95) after the key event is received, from at least 100 key presses on each reference device.<br>2. The reading position shall move exactly 1 sentence forward.<br>3. The session state shall remain LIVE, with 0 state changes. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_002_SC_ALTERNATE_001 (State) — the reposition request moves the pointer to the start of the next sentence; LD_ScrollFallback_UC_002_SC_MAIN_001 (State) — the same step by touch; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android chuyển phím media của tai nghe/remote Bluetooth (AVRCP/HID) tới ứng dụng đang giữ phiên media; việc dịch phím thành bước một câu là phép toán trên chỉ số câu |
| Source reference | | AC-LIVE-012: "Given remote BT đã ghép; When bấm Next; Then cuộn tiến 1 câu trong ≤200ms"<br>FR-LIVE-012: "next/prev → tiến/lùi câu"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-MEDIA-KEYS, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q18): Acceptance Criteria — AC-LIVE-012 không nêu mốc đầu, phân vị và cỡ mẫu. Giả định: ≤200 ms đo từ lúc ứng dụng nhận sự kiện phím (không gồm độ trễ truyền Bluetooth), tính ở 95% lần bấm (p95) với ≥100 lần bấm mỗi máy tham chiếu; phím được nhận khi phiên ở LIVE, PAUSED_MANUAL hoặc FALLBACK và màn hình Live Mode đang hiển thị; phím Play/Pause đảo qua lại tạm dừng/tiếp tục (ASSUMPTION A-F07-016, Q-spec-F07-10).

Business Rule: Việc ghép và kết nối remote là điều kiện môi trường; chưa ghép thì không có sự kiện phím. Phím được dịch thành yêu cầu lùi/tiến một câu gửi TextMatcher (F05).

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Step Back One Sentence With the Previous Key

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND a Bluetooth headset or remote is paired and connected<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the Previous media key event from the remote |
| | Then | The SW shall move the reading position back by one sentence to the start of sentence 1<br>The SW shall scroll sentence 1 into the reading zone as the current sentence<br>The SW shall keep the session in LIVE state |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running |
| | UI | Screen = S10 (Live Mode) in the foreground; the Previous key is pressed on the remote |
| | Data | Script = the 3-sentence illustrative script of section 3.2; media key event = Previous; reposition request = back one sentence |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 1; reading pointer = sentence 1, 0 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 1 in the reading zone in `#FFFFFF`; no sentence is shown as read |
| | Data | Sentences scrolled = 1 (backward) |
| Acceptance Criteria | | 1. Sentence 1 shall be in the reading zone within 200 ms after the key event is received.<br>2. The reading position shall move exactly 1 sentence backward.<br>3. The pointer shall be at the start of sentence 1, so that the next alignment starts there. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_002_SC_MAIN_001 (State) — the reposition request moves the pointer to the start of the previous sentence; LD_HandsFree_UC_001_SC_MAIN_001 (State) — the same step with the Next key; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — như phím Next; dịch chuyển theo chỉ số câu là phép toán trên số nguyên |
| Source reference | | FR-LIVE-012: "next/prev → tiến/lùi câu" |
| Interfaces | | IF-MEDIA-KEYS, IF-ALIGN-REQUEST, IF-ALIGN-RESULT, IF-UI-TELEPROMPTER |

Business Rule: AC-LIVE-012 chỉ nêu phím Next; ngưỡng 200 ms cho phím Previous là giả định cùng ngân sách thao tác thủ công.

##### 3.4.1.2.2 Pause the Teleprompter With the Play/Pause Key

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND a Bluetooth headset or remote is paired and connected<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the Play/Pause media key event from the remote |
| | Then | The SW shall change the session state from LIVE to PAUSED_MANUAL<br>The SW shall hold sentence 2 as the current sentence in the reading zone<br>The SW shall keep the microphone and the ASR running |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Speaker reading the script; microphone and ASR running |
| | UI | Screen = S10 (Live Mode) in the foreground; the Play/Pause key is pressed on the remote |
| | Data | Script = the 3-sentence illustrative script of section 3.2; media key event = Play/Pause |
| Output Data | State | Session state = PAUSED_MANUAL<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone; no scroll |
| | Data | Held position = sentence 2 after 5 syllables read |
| Acceptance Criteria | | 1. The session state shall be PAUSED_MANUAL within 200 ms after the key event is received.<br>2. The teleprompter shall scroll 0 sentences while the session is in PAUSED_MANUAL.<br>3. The ASR shall keep delivering text, with 0 interruptions. |
| Verification | | Test |
| Dependency | | LD_ScrollFallback_UC_002_SC_ALTERNATE_002 (State) — the same pause by tap-and-hold; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — Start Live enters LIVE with ASR running |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phím play/pause của tai nghe/remote đến qua phiên media của hệ điều hành; việc giữ vị trí chỉ là một cờ của teleprompter |
| Source reference | | FR-LIVE-012: "play/pause → tạm dừng/tiếp tục"<br>§5.2: LIVE → PAUSED_MANUAL khi chạm/remote |
| Interfaces | | IF-MEDIA-KEYS, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q2): xem Q2 tại §2.3 T-STM dòng 2, 3 (ASSUMPTION A-F07-015, Q-beh-F07-06).

Business Rule: Ở FALLBACK phím Play/Pause chỉ tạm dừng hoặc tiếp tục cuộn đều (như chạm giữ, xem LD_ScrollFallback_UC_002), phiên vẫn là FALLBACK.

##### 3.4.1.2.3 Resume the Teleprompter With the Play/Pause Key

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_MANUAL state<br>AND a Bluetooth headset or remote is paired and connected<br>AND the teleprompter shows a script with a current sentence<br>AND sentence 2 is held as the current sentence |
| | When | The system receives the Play/Pause media key event from the remote |
| | Then | The SW shall change the session state from PAUSED_MANUAL to LIVE<br>The SW shall resume following the voice from sentence 2 |
| Input Data | State | Session state = PAUSED_MANUAL<br>Teleprompter = Held<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Microphone and ASR running; the speaker may have spoken while paused |
| | UI | Screen = S10 (Live Mode) in the foreground; the Play/Pause key is pressed on the remote |
| | Data | Script = the 3-sentence illustrative script of section 3.2; media key event = Play/Pause |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Unchanged — microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone in `#FFFFFF`; sentence 1 in `#9CA3AF` |
| | Data | Sentences scrolled at the resume = 0 |
| Acceptance Criteria | | 1. The session state shall be LIVE within 200 ms after the key event is received.<br>2. The teleprompter shall scroll 0 sentences at the resume, and sentence 2 shall stay in the reading zone.<br>3. Speech received during the pause shall not be applied retroactively. |
| Verification | | Test |
| Dependency | | LD_HandsFree_UC_001_SC_ALTERNATE_002 (State) — the session is paused manually |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tiếp tục chỉ bỏ cờ giữ vị trí; ASR đã chạy sẵn |
| Source reference | | FR-LIVE-012: "play/pause → tạm dừng/tiếp tục"<br>§5.2: PAUSED_MANUAL → LIVE<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-MEDIA-KEYS, IF-TELEPROMPTER-SESSION-STATE, IF-UI-TELEPROMPTER |

Business Rule: Play/Pause là một phím đảo: lần đầu tạm dừng, lần sau tiếp tục.

##### 3.4.1.2.4 Step Forward One Sentence With the Volume Down Key When the Option Is On

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the volume-key option is ON<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the Volume Down key event |
| | Then | The SW shall move the reading position forward by one sentence to the start of sentence 3<br>The SW shall scroll sentence 3 into the reading zone<br>The SW shall keep the media volume unchanged |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running; media volume at its current level |
| | UI | Screen = S10 (Live Mode) in the foreground; the Volume Down key is pressed |
| | Data | Script = the 3-sentence illustrative script of section 3.2; volume-key option = ON; key event = Volume Down |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 3; reading pointer = sentence 3, 0 syllables read |
| | Audio | Media volume unchanged; microphone and ASR keep running; no audio is stored |
| | UI | Sentence 3 in the reading zone in `#FFFFFF`; sentences 1 and 2 in `#9CA3AF` |
| | Data | Sentences scrolled = 1; media volume steps changed = 0 |
| Acceptance Criteria | | 1. Sentence 3 shall be in the reading zone within 200 ms after the key event is received.<br>2. The media volume shall change by 0 steps.<br>3. The reading position shall move exactly 1 sentence forward. |
| Verification | | Test |
| Dependency | | LD_HandsFree_UC_001_SC_MAIN_001 (State) — the same step with the Next key |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — phím âm lượng vật lý của máy chặn được khi màn hình ở foreground; phím âm lượng của tai nghe Bluetooth có thể do chồng Bluetooth xử lý và không tới ứng dụng; chưa thử trên máy tham chiếu |
| Source reference | | FR-LIVE-012: "phím âm lượng khi bật tùy chọn"<br>PROP-01/B0: dòng đã đọc `#9CA3AF` (8,27:1 trên `#000000`) thay màu §6 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-MEDIA-KEYS, IF-APP-SETTINGS, IF-ALIGN-REQUEST, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q19): Given và Then — FR-LIVE-012 chỉ nêu "phím âm lượng khi bật tùy chọn", không nêu mặc định, nơi đặt tùy chọn và ánh xạ phím. Giả định: tùy chọn mặc định TẮT, nằm trong cài đặt (AppSettings; FR-SET-001 không liệt kê mục này nên là yêu cầu bổ sung cho F14); khi BẬT: Volume Down = tiến 1 câu, Volume Up = lùi 1 câu và âm lượng media không đổi; khi TẮT: phím âm lượng giữ chức năng của hệ thống (ASSUMPTION A-F07-017, Q-spec-F07-11).

⚠️ Not yet confirmed (Q20): Technical Feasibility — phím âm lượng vật lý của máy chặn được khi màn hình Live Mode ở foreground; phím âm lượng của tai nghe Bluetooth thường do chồng Bluetooth xử lý (âm lượng tuyệt đối) và có thể không tới ứng dụng; không hứa hẹn cho tai nghe (UNKNOWN, cần thử trên thiết bị) (ASSUMPTION A-F07-018, Q-beh-F07-07).

Business Rule: Volume Up lùi một câu (cùng ánh xạ phím Previous). Teleprompter không đổi âm lượng nên không có gì để khôi phục khi rời phiên (FR-LIVE-014).

##### 3.4.1.2.5 Leave the Volume Keys to the System When the Option Is Off

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_HandsFree_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state<br>AND the volume-key option is OFF<br>AND the teleprompter shows a script with a current sentence<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the Volume Down key event |
| | Then | The SW shall leave the Volume Down key to the system<br>The SW shall not move the reading position |
| Input Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Any; microphone and ASR keep running; media volume at its current level |
| | UI | Screen = S10 (Live Mode) in the foreground; the Volume Down key is pressed |
| | Data | Script = the 3-sentence illustrative script of section 3.2; volume-key option = OFF; key event = Volume Down |
| Output Data | State | Session state = LIVE<br>Teleprompter = Following<br>Current sentence = sentence 2; reading pointer = sentence 2, 5 syllables read |
| | Audio | Media volume lowered by 1 step by the system; microphone and ASR keep running; no audio is stored |
| | UI | Sentence 2 stays in the reading zone; no scroll |
| | Data | Sentences scrolled = 0 |
| Acceptance Criteria | | 1. The teleprompter shall scroll 0 sentences.<br>2. The key event shall not be consumed: the media volume shall change by 1 step as it does without the app.<br>3. The reading position shall remain sentence 2 after 5 syllables read. |
| Verification | | Test |
| Dependency | | LD_HandsFree_UC_001_SC_ALTERNATE_004 (State) — the same key with the option ON |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — không chặn phím thì hệ điều hành xử lý như bình thường |
| Source reference | | FR-LIVE-012: "phím âm lượng khi bật tùy chọn" |
| Interfaces | | IF-MEDIA-KEYS, IF-APP-SETTINGS, IF-UI-TELEPROMPTER |

⚠️ Not yet confirmed (Q19): xem Q19 tại LD_HandsFree_UC_001_SC_ALTERNATE_004 (ASSUMPTION A-F07-017, Q-spec-F07-11).

Business Rule: Tùy chọn mặc định TẮT để phím âm lượng không đổi chức năng khi người dùng chưa chủ động bật.

#### 3.4.1.3 Edge Scenario
None. Biên đầu và cuối kịch bản xử lý giống cử chỉ chạm (LD_ScriptAlign_UC_002_SC_EDGE_001 và LD_ScriptAlign_UC_002_SC_EDGE_002, hiển thị như LD_Teleprompter_UC_001_SC_EDGE_002); ngưỡng ≤200 ms đã nằm ở Acceptance Criteria của LD_HandsFree_UC_001_SC_MAIN_001.

#### 3.4.1.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — phím ngoài danh sách (play/pause, next, prev, âm lượng khi bật tùy chọn) không có hành vi nguồn quy định; (2) trạng thái phiên — ở PAUSED_INTERRUPTED teleprompter đã giữ vị trí nên phím không được áp (LD_Teleprompter_UC_001_SC_EXCEPTION_001); (3) dịch vụ ngoài — mất kết nối Bluetooth do hệ điều hành xử lý và các điều khiển chạm vẫn dùng được (LD_ScrollFallback_UC_002_SC_MAIN_001); (4) phần cứng — không dùng thêm micro hay rung.

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Teleprompter Scroll Latency

| ID | LD_NFR_PERFORMANCE_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall finish scrolling the next sentence into the reading zone within 500 ms (p95) after the alignment result that completes the current sentence is received, with the session in LIVE state, measured by timestamp logs on the 5 reference devices. |
| Acceptance Criteria | 1. The time from the receipt of the alignment result that completes a sentence to the last frame of the scroll shall be 500 ms or less at the 95th percentile on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet), from at least 200 sentence advances per device.<br>2. The measurement shall use sentences of up to 200 characters, the maximum length of a sentence. |
| Verification | Test |
| Source reference | NFR-PERF-002: Từ khớp hết câu đến cuộn xong ≤500ms (p95); cách đo "như trên" = log thời điểm trên 5 thiết bị tham chiếu<br>FR-LIVE-002: khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)<br>AC-LIVE-002: Then ≥90% câu được cuộn đúng và không cuộn vượt quá 1 câu |
| Priority | High |

⚠️ Not yet confirmed (Q10): xem Q10 tại LD_Teleprompter_UC_001_SC_MAIN_001 (ASSUMPTION A-F07-005, Q-spec-F07-03).

Business Rule: Ngân sách 500 ms chỉ đo đoạn từ lúc teleprompter nhận kết quả căn chỉnh tới lúc cuộn xong; độ trễ của ASR và thời gian xử lý của TextMatcher (LD_NFR_PERFORMANCE_151, ngân sách riêng của F05) không nằm trong ngân sách này. Ngân sách thao tác thủ công ≤200 ms (AC-LIVE-012) và các hạn hiển thị ≤500 ms là tham số hành vi nên nằm ở Acceptance Criteria của scenario (LD_HandsFree_UC_001_SC_MAIN_001, LD_ScrollFallback_UC_001_SC_MAIN_001), không thành NFR.

Ghi chú phạm vi: NFR-PERF-001 (cảnh báo từ cấm ≤300 ms) thuộc LiveGuardian; NFR-PERF-003 (khởi động nguội ≤3 giây, tải model ASR ≤5 giây) thuộc LiveSessionLifecycle theo registry.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Teleprompter chỉ phản ứng với trạng thái phiên: giữ câu khi gián đoạn (LD_Teleprompter_UC_001_SC_EXCEPTION_001) và áp hạn 2 giây của FR-LIVE-014 cho việc quay lại LIVE từ FALLBACK (LD_ScrollFallback_UC_001_SC_ALTERNATE_003, LD_ScrollFallback_UC_001_SC_EXCEPTION_001).

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-SEC-001, NFR-SEC-002, NFR-SEC-003, NFR-PRIV-001 và NFR-PRIV-002 thuộc các function khác theo registry. Teleprompter chạy hoàn toàn trên thiết bị, không gọi mạng, không lưu âm thanh và không lưu văn bản nhận dạng (BR-004).

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1, nhấp nháy ≤3 lần/giây) và NFR-USE-001 thuộc AppSettings theo registry. Vùng chạm ≥64 dp (§6) và các màu `#FFFFFF`, `#9CA3AF`, `#000000` nằm ở Acceptance Criteria của scenario. Đã chốt (PROP-01/B0): dòng đã đọc `#9CA3AF` đạt 8,27:1 trên `#000000` (≥7:1 của NFR-A11Y-001); màu chữ chính chọn được `#FFFFFF`, `#FFF59D`, `#A5D6A7` đều ≥7:1 (PROP-01/B3).

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry; teleprompter không quy định nhãn chữ của đề xuất fallback và thông báo (xem LD_ScrollFallback_UC_001_SC_MAIN_001).

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_Teleprompter_UC_001_SC_MAIN_001,<br>LD_Teleprompter_UC_001_SC_ALTERNATE_001,<br>LD_Teleprompter_UC_001_SC_ALTERNATE_002,<br>LD_Teleprompter_UC_002_SC_ALTERNATE_001,<hr>LD_ScrollFallback_UC_002_SC_MAIN_001,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_001,<hr>LD_HandsFree_UC_001_SC_MAIN_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_004 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to finish scrolling the next sentence into the reading zone within 500 ms (p95) after the alignment result is received, and to complete each manual step of one sentence within 200 ms. |
| Severity | High |
| Risk | The scroll may exceed 500 ms (p95) on a throttled device - because the scroll animation competes for the SoC with the ASR engine, the alignment and the Guardian lookup while the session runs. |

### 5.1.2 Touchscreen (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_Teleprompter_UC_003_SC_MAIN_001,<br>LD_Teleprompter_UC_003_SC_ALTERNATE_001,<hr>LD_ScrollFallback_UC_001_SC_MAIN_001,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_002,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_003,<br>LD_ScrollFallback_UC_001_SC_EDGE_002,<br>LD_ScrollFallback_UC_002_SC_MAIN_001,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_001,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_002,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_003,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_004,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_005 |
| HW Element | Touchscreen |
| Impact Type | Usage |
| Impact Description | The SW shall use the Touchscreen to detect a tap on the upper or lower half of the Live Mode screen, a tap-and-hold of at least 500 ms and the touches on the fallback, pace and popup controls, each with a touch area of at least 64 dp. |
| Severity | Low |
| Risk | A tap meant for a panic button may step the script by one sentence - because the panic buttons sit at the screen edge inside the area of the lower half or the upper half. |

## 5.2 Operating System Impact

### 5.2.1 Media button events (MediaSession) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_HandsFree_UC_001_SC_MAIN_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_002,<br>LD_HandsFree_UC_001_SC_ALTERNATE_003 |
| Resource Type | Media button events (MediaSession) |
| Impact Type | Constraint |
| Impact Description | The SW shall use an active MediaSession to receive the Play/Pause, Next and Previous key events of the paired Bluetooth headset or remote while the Live Mode screen is displayed. |
| Severity | Medium |
| Risk | The key events may be delivered to another media app - because Android routes the media button events to the media session that was active most recently. |

### 5.2.2 Volume key events (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_HandsFree_UC_001_SC_ALTERNATE_004,<br>LD_HandsFree_UC_001_SC_ALTERNATE_005 |
| Resource Type | Volume key events |
| Impact Type | Constraint |
| Impact Description | The SW shall use the key event dispatch of the foreground Live Mode screen to consume the Volume Up and Volume Down key events only while the volume-key option is ON, so that the media volume does not change. |
| Severity | Medium |
| Risk | The volume keys of a Bluetooth headset may not reach the app - because the Bluetooth stack may handle the headset volume itself (UNKNOWN until tested on the reference devices). |

⚠️ Not yet confirmed (Q20): xem Q20 tại LD_HandsFree_UC_001_SC_ALTERNATE_004 (ASSUMPTION A-F07-018, Q-beh-F07-07).

### 5.2.3 Speech recognition engine (AsrEngine) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ScrollFallback_UC_001_SC_MAIN_001,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_003,<br>LD_ScrollFallback_UC_001_SC_EXCEPTION_001 |
| Resource Type | On-device speech recognition engine (AsrEngine) |
| Impact Type | Usage |
| Impact Description | The SW shall use the ASR engine interface to stop the engine when the session enters FALLBACK and to start it again within 2 seconds when the user returns to following the voice. |
| Severity | Low |
| Risk | The restart may take longer than 2 seconds - because the on-device model may have to be loaded into memory again after the engine was stopped (NFR-PERF-003 allows up to 5 seconds for the model load). |

## 5.3 Communication Impact

### 5.3.1 Bluetooth link (AVRCP/HID) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_HandsFree_UC_001_SC_MAIN_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_002,<br>LD_HandsFree_UC_001_SC_ALTERNATE_003 |
| Resource Type | Bluetooth link (AVRCP/HID) |
| Impact Type | Usage |
| Impact Description | The SW shall use the Bluetooth link of the paired headset or remote (AVRCP/HID) to receive its Play/Pause, Next and Previous key events. |
| Severity | Low |
| Risk | A key event may be lost or delayed - because the Bluetooth link can drop or be delayed when the remote moves out of range or competes with other Bluetooth devices. |

Mạng (HTTPS/Supabase): không có tác động; Live Mode không cần mạng và teleprompter không gửi yêu cầu mạng nào.

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_Teleprompter_UC_001_SC_MAIN_001,<br>LD_Teleprompter_UC_001_SC_ALTERNATE_001,<br>LD_Teleprompter_UC_001_SC_ALTERNATE_002,<br>LD_Teleprompter_UC_001_SC_EDGE_001,<br>LD_Teleprompter_UC_001_SC_EDGE_002,<br>LD_Teleprompter_UC_001_SC_EXCEPTION_001,<br>LD_Teleprompter_UC_002_SC_MAIN_001,<br>LD_Teleprompter_UC_002_SC_ALTERNATE_001,<br>LD_Teleprompter_UC_002_SC_ALTERNATE_002,<br>LD_Teleprompter_UC_002_SC_EDGE_001,<br>LD_Teleprompter_UC_003_SC_MAIN_001,<br>LD_Teleprompter_UC_003_SC_ALTERNATE_001,<br>LD_Teleprompter_UC_003_SC_ALTERNATE_002,<hr>LD_ScrollFallback_UC_001_SC_MAIN_001,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_001,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_002,<br>LD_ScrollFallback_UC_001_SC_ALTERNATE_003,<br>LD_ScrollFallback_UC_001_SC_EDGE_001,<br>LD_ScrollFallback_UC_001_SC_EDGE_002,<br>LD_ScrollFallback_UC_001_SC_EXCEPTION_001,<br>LD_ScrollFallback_UC_002_SC_MAIN_001,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_001,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_002,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_003,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_004,<br>LD_ScrollFallback_UC_002_SC_ALTERNATE_005,<hr>LD_HandsFree_UC_001_SC_MAIN_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_001,<br>LD_HandsFree_UC_001_SC_ALTERNATE_002,<br>LD_HandsFree_UC_001_SC_ALTERNATE_003,<br>LD_HandsFree_UC_001_SC_ALTERNATE_004,<br>LD_HandsFree_UC_001_SC_ALTERNATE_005 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the script sentences, the current sentence and the reading pointer, the time of the last matching token, the times of the ASR errors of the last 60 seconds, the fixed pace, and the chosen main text color and line spacing for the whole LIVE session. |
| Severity | Low |
| Risk | None identified. The held data are the sentences of the script (at most 200 characters each), one pointer, one pace value and a few time values. |

Note: mọi scenario được trích ở ít nhất một bảng 5.1–5.4; bảng RAM liệt kê toàn bộ vì mọi scenario đọc hoặc ghi vị trí câu, bộ đếm hoặc tốc độ trong bộ nhớ của phiên. Teleprompter không ghi Room và không lưu tệp: checkpoint vị trí câu thuộc LiveSessionLifecycle (FR-LIVE-015).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-002 | LD_Teleprompter_UC_001_SC_MAIN_001, LD_Teleprompter_UC_001_SC_ALTERNATE_001, LD_Teleprompter_UC_001_SC_ALTERNATE_002, LD_Teleprompter_UC_001_SC_EDGE_001, LD_Teleprompter_UC_001_SC_EDGE_002, LD_Teleprompter_UC_001_SC_EXCEPTION_001, LD_Teleprompter_UC_002_SC_ALTERNATE_001 |
| FR-LIVE-003 | LD_Teleprompter_UC_002_SC_MAIN_001, LD_Teleprompter_UC_002_SC_ALTERNATE_001, LD_Teleprompter_UC_002_SC_ALTERNATE_002, LD_Teleprompter_UC_002_SC_EDGE_001 |
| FR-LIVE-004 | LD_Teleprompter_UC_003_SC_ALTERNATE_001, LD_ScrollFallback_UC_001_SC_MAIN_001, LD_ScrollFallback_UC_001_SC_ALTERNATE_001, LD_ScrollFallback_UC_001_SC_ALTERNATE_002, LD_ScrollFallback_UC_001_SC_ALTERNATE_003, LD_ScrollFallback_UC_001_SC_EDGE_001, LD_ScrollFallback_UC_001_SC_EDGE_002, LD_ScrollFallback_UC_001_SC_EXCEPTION_001, LD_ScrollFallback_UC_002_SC_MAIN_001, LD_ScrollFallback_UC_002_SC_ALTERNATE_001, LD_ScrollFallback_UC_002_SC_ALTERNATE_002, LD_ScrollFallback_UC_002_SC_ALTERNATE_003, LD_ScrollFallback_UC_002_SC_ALTERNATE_004, LD_ScrollFallback_UC_002_SC_ALTERNATE_005 |
| FR-LIVE-011 | LD_Teleprompter_UC_003_SC_MAIN_001, LD_Teleprompter_UC_003_SC_ALTERNATE_001, LD_Teleprompter_UC_003_SC_ALTERNATE_002 |
| FR-LIVE-012 | LD_HandsFree_UC_001_SC_MAIN_001, LD_HandsFree_UC_001_SC_ALTERNATE_001, LD_HandsFree_UC_001_SC_ALTERNATE_002, LD_HandsFree_UC_001_SC_ALTERNATE_003, LD_HandsFree_UC_001_SC_ALTERNATE_004, LD_HandsFree_UC_001_SC_ALTERNATE_005 |
| AC-LIVE-002 | LD_Teleprompter_UC_001_SC_ALTERNATE_001, LD_Teleprompter_UC_001_SC_EDGE_001 |
| AC-LIVE-012 | LD_HandsFree_UC_001_SC_MAIN_001 |
| NFR-PERF-002 | LD_NFR_PERFORMANCE_002, LD_Teleprompter_UC_001_SC_MAIN_001, LD_Teleprompter_UC_001_SC_ALTERNATE_002 |
| FR-LIVE-013 | Deferred (P2) — lệnh giọng nói có từ đánh thức ("Trợ lý ơi, tiếp"), chỉ với engine offline; không viết scenario (xem 2.2 Out of Scope) |
| RK-1 | Deferred-Risk (PD-08) — ASR tiếng Việt kém trong phòng ồn hoặc với giọng địa phương; giảm thiểu đã nằm trong FR-LIVE-004 (fallback WPM) và NFR-REL-002; xem LD_ScrollFallback_UC_001_SC_ALTERNATE_001 và LD_ScrollFallback_UC_001_SC_MAIN_001; không viết scenario riêng cho rủi ro |
| PROP-01/B0 (Đổi nguồn: bảng màu §6, dòng đã đọc `#9CA3AF`) | LD_Teleprompter_UC_001_SC_MAIN_001, LD_Teleprompter_UC_001_SC_EDGE_001, LD_Teleprompter_UC_001_SC_EDGE_002, LD_Teleprompter_UC_001_SC_EXCEPTION_001, LD_Teleprompter_UC_002_SC_ALTERNATE_001, LD_Teleprompter_UC_003_SC_MAIN_001, LD_Teleprompter_UC_003_SC_ALTERNATE_001, LD_ScrollFallback_UC_002_SC_MAIN_001, LD_ScrollFallback_UC_002_SC_ALTERNATE_003, LD_HandsFree_UC_001_SC_MAIN_001, LD_HandsFree_UC_001_SC_ALTERNATE_003, LD_HandsFree_UC_001_SC_ALTERNATE_004 |
| PROP-01/B3 (Release P2) | LD_Teleprompter_UC_001_SC_ALTERNATE_002 |
