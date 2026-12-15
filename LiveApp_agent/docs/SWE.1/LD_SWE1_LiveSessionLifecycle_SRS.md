# LD
Software Requirement Specification — LiveSessionLifecycle

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (10 UC trong 5 Feature: LivePrecheck, LiveInterruption, LiveCheckpoint, LiveSessionEnd, Rehearsal) | Viết đầy đủ function F10 LiveSessionLifecycle theo registry chốt 2026-12-13; không có Retired ID; quyết định chia UC ghi ở QA part (A-F10-030) | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): B0 — ghi chú mục 4.4 bỏ nhắc mâu thuẫn màu (F10 không có giá trị màu nào cần đổi); B1 — ghi chú S10 và S14 luôn Pure Black (mục 2.2, mục 4.4, LD_Rehearsal_UC_001_SC_MAIN_001); C3 — thêm UC LD_Rehearsal_UC_002 (nghe thử bằng giọng đọc của máy, P3, 5 scenario). Tổng: 11 UC trong 5 Feature, 47 scenario | Áp dụng gói PROP-01 (B0, B1, C3); không đổi hoặc đánh số lại ID có sẵn | Claude | - | - |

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
    - [3.2.1 LivePrecheck – Evaluate Pre-Live Checklist](#321-liveprecheck--evaluate-pre-live-checklist)
    - [3.2.2 LivePrecheck – Start LIVE Session](#322-liveprecheck--start-live-session)
  - [3.3 LiveInterruption](#33-liveinterruption)
    - [3.3.1 LiveInterruption – Pause on Audio Interruption](#331-liveinterruption--pause-on-audio-interruption)
    - [3.3.2 LiveInterruption – Recover ASR After Interruption or ASR Error](#332-liveinterruption--recover-asr-after-interruption-or-asr-error)
    - [3.3.3 LiveInterruption – Restore Audio Settings When Leaving the Session](#333-liveinterruption--restore-audio-settings-when-leaving-the-session)
  - [3.4 LiveCheckpoint](#34-livecheckpoint)
    - [3.4.1 LiveCheckpoint – Save Session Checkpoint](#341-livecheckpoint--save-session-checkpoint)
    - [3.4.2 LiveCheckpoint – Recover Session After a Crash](#342-livecheckpoint--recover-session-after-a-crash)
  - [3.5 LiveSessionEnd](#35-livesessionend)
    - [3.5.1 LiveSessionEnd – End the LIVE Session](#351-livesessionend--end-the-live-session)
    - [3.5.2 LiveSessionEnd – Hand Over the Ended Session to the Report](#352-livesessionend--hand-over-the-ended-session-to-the-report)
  - [3.6 Rehearsal](#36-rehearsal)
    - [3.6.1 Rehearsal – Run Rehearsal Without Scoring](#361-rehearsal--run-rehearsal-without-scoring)
    - [3.6.2 Rehearsal – Listen to the Script with the Device Voice](#362-rehearsal--listen-to-the-script-with-the-device-voice)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Cold Start and ASR Model Load Time](#411-cold-start-and-asr-model-load-time)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
    - [4.2.1 120-Minute Session Stability](#421-120-minute-session-stability)
    - [4.2.2 ASR Self-Recovery Time](#422-asr-self-recovery-time)
    - [4.2.3 Battery-Optimization Guidance for OEM Devices](#423-battery-optimization-guidance-for-oem-devices)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
    - [4.5.1 Battery Drain During a Live Session](#451-battery-drain-during-a-live-session)
    - [4.5.2 Thermal Response During a Live Session](#452-thermal-response-during-a-live-session)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 Microphone (Usage)](#511-microphone-usage)
    - [5.1.2 Microphone (Constraint)](#512-microphone-constraint)
    - [5.1.3 Screen (Usage)](#513-screen-usage)
    - [5.1.4 Battery (Usage)](#514-battery-usage)
    - [5.1.5 Battery (Constraint)](#515-battery-constraint)
    - [5.1.6 CPU (SoC compute) (Constraint)](#516-cpu-soc-compute-constraint)
    - [5.1.7 Speaker / Bluetooth headset output (Usage)](#517-speaker--bluetooth-headset-output-usage)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Foreground Service (microphone) (Constraint)](#521-foreground-service-microphone-constraint)
    - [5.2.2 Audio Focus (Usage)](#522-audio-focus-usage)
    - [5.2.3 Audio routing and volume (Constraint)](#523-audio-routing-and-volume-constraint)
    - [5.2.4 Platform speech recognition (Constraint)](#524-platform-speech-recognition-constraint)
    - [5.2.5 Power management (Doze, battery optimization, OEM kill) (Constraint)](#525-power-management-doze-battery-optimization-oem-kill-constraint)
    - [5.2.6 Permission manager (Usage)](#526-permission-manager-usage)
    - [5.2.7 Notification manager (Usage)](#527-notification-manager-usage)
    - [5.2.8 Process lifecycle (Constraint)](#528-process-lifecycle-constraint)
    - [5.2.9 Text-to-speech service (Constraint)](#529-text-to-speech-service-constraint)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 RAM (Usage)](#541-ram-usage)
    - [5.4.2 Room (Usage)](#542-room-usage)
    - [5.4.3 Room (Constraint)](#543-room-constraint)
    - [5.4.4 Internal storage (Usage)](#544-internal-storage-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **LiveSessionLifecycle** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của vòng đời phiên Live: checklist trước khi lên sóng (S09), vào LIVE (S10) với dịch vụ micro nền và engine ASR, gián đoạn và tự phục hồi ASR, checkpoint và khôi phục sau crash, kết thúc phiên (kể cả hết hạn mức Free) và bàn giao báo cáo, và bản Rehearsal rút gọn không chấm điểm (S14), kèm việc nghe thử kịch bản bằng giọng đọc của máy (PROP-01/C3, P3), dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán. Function này cũng sở hữu bảng trạng thái phiên (SRS nguồn §5.2).

## 1.2 Scope
Phạm vi (function sở hữu): FR-LIVE-001, FR-LIVE-014, FR-LIVE-015, FR-LIVE-016, FR-LIVE-017 (chỉ phần MVP rút gọn không chấm điểm), C-3, C-4, NFR-PERF-003, NFR-REL-001, NFR-REL-002, NFR-OEM-001, NFR-BAT-001, NFR-THERM-001 và bảng trạng thái phiên §5.2; theo PROP-01 còn có C3 (nghe thử bằng giọng đọc của máy, P3). Module đích: `live-engine` và `asr`; màn hình S09 (Checklist), S10 (Live Mode), S14 (Rehearsal).

Chỉ trích dẫn (thuộc function khác): BR-003 (thuộc BillingEntitlement; ở đây chỉ dùng Free 30 phút/phiên và chấm điểm Rehearsal là Pro), FR-PRE-004 (thuộc PreCheck; ở đây chỉ nhận kết quả override), FR-LIVE-004 (thuộc LiveTeleprompter; việc vào FALLBACK), FR-LIVE-005..007 (thuộc LiveGuardian; Guardian tạm dừng/tiếp tục theo trạng thái phiên), FR-ACC-001 (thuộc AccountPrivacy; Live dùng offline), BR-004 (thuộc AccountPrivacy), FR-DICT-001/002 (thuộc DictionarySync), FR-RPT-001 (thuộc PostLiveReport). Dữ liệu dùng: §7.1 `live_sessions`, `violation_events`, `mandatory_events`; §7.2 lưu giữ (âm thanh không bao giờ lưu; log kỹ thuật 30 ngày).

Phần Deferred: FR-LIVE-017 chấm điểm Rehearsal (bám kịch bản %, số vi phạm, tốc độ nói, độ phủ câu bắt buộc) là P2. Ứng dụng chỉ hỗ trợ nhắc, không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Trạng thái phiên | DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE (SRS nguồn §5.2) |
| Checklist | Danh sách kiểm trước khi lên sóng trên S09: quyền micro, test micro 5 giây, pin ≥30% hoặc đang sạc, gợi ý Không làm phiền, từ điển đã đồng bộ kèm phiên bản (FR-LIVE-001); bổ sung hướng dẫn tắt tối ưu pin (NFR-OEM-001) |
| Override | Người dùng chọn vào LIVE dù checklist còn mục không đạt (trừ quyền micro) hoặc sau khi PreCheck đã nhận override (FR-PRE-004) |
| FGS microphone | Foreground Service loại `microphone`; chỉ được khởi chạy khi app ở tiền cảnh (C-3) |
| AsrEngine | Interface ASR (`start()`, `stop()`, `onPartial(text, ts)`, `onFinal`, `onError(code)`) với hai adapter: `SpeechRecognizerAdapter` và `SherpaOnnxAdapter` |
| Engine mô hình offline | Adapter `SherpaOnnxAdapter` đọc `AudioRecord` trực tiếp và nạp mô hình ASR trên máy (≥500 MB trống); không phát beep |
| Gián đoạn | Cuộc gọi đến, mất audio focus, rút/cắm tai nghe, hoặc micro bị app khác chiếm (FR-LIVE-014) |
| Checkpoint | Bản ghi trạng thái phiên mỗi 5 giây vào SQLite: vị trí câu, thời gian, bộ đếm vi phạm (FR-LIVE-015) |
| RECOVERABLE | Trạng thái của phiên LIVE bị crash, còn checkpoint, chờ người dùng chọn "Tiếp tục phiên" |
| Rehearsal | Chế độ diễn tập trên S14; bản MVP không chấm điểm (FR-LIVE-017) |
| Nghe thử | Chế độ trên S14 đọc kịch bản thành tiếng bằng giọng đọc của máy: nút "Nghe thử" và "Dừng", đánh dấu câu đang đọc, hiện ước lượng thời lượng; không dùng micro, không lưu âm thanh (PROP-01/C3, P3) |
| Giọng đọc của máy (TTS) | Dịch vụ đọc văn bản thành tiếng của Android và giọng tiếng Việt đã cài trên máy; chỉ giọng chạy được không cần mạng được dùng |
| OEM | Hãng sản xuất thiết bị (Xiaomi, Samsung, Oppo, Vivo) có cơ chế tối ưu pin/tự khởi chạy riêng (NFR-OEM-001) |
| dBFS | Decibel so với toàn thang của tín hiệu số; dùng để đo mức tín hiệu của test micro |
| p95 | Phân vị thứ 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/LiveSessionLifecycle_QA.md` |
| 4 | LD_SWE1_LiveGuardian_SRS.md | 0.1 | Function F08: Guardian tạm dừng ở FALLBACK/PAUSED_INTERRUPTED và dựng lại lịch sử câu bắt buộc từ sự kiện `said` sau crash |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, bảng trạng thái phiên).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 LivePrecheck, 3.3 LiveInterruption, 3.4 LiveCheckpoint, 3.5 LiveSessionEnd, 3.6 Rehearsal).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của LiveSessionLifecycle: thực thể bên ngoài, giao diện, ranh giới phần mềm và bảng trạng thái phiên. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with LiveSessionLifecycle |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Bấm "Bắt đầu", test micro, xác nhận override, kết thúc phiên, chọn "Tiếp tục phiên"; nhìn checklist S09 và banner "Mất micro" |
| EXT-MIC | Micro thiết bị / micro cài áo có dây hoặc BT | Hardware | Cấp âm thanh cho test micro và ASR; âm thanh chỉ nằm tạm trong RAM, không lưu (BR-004) |
| EXT-HEADSET | Tai nghe có dây hoặc BT (rút/cắm, đổi nguồn vào âm thanh) | Hardware | Sự kiện rút/cắm làm đổi nguồn vào và gây gián đoạn |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S09, S10, S14; được giữ sáng suốt phiên (FLAG_KEEP_SCREEN_ON) |
| EXT-BATTERY | Pin và trạng thái sạc | Hardware | Cấp mức pin và trạng thái sạc cho checklist; mức tiêu hao theo NFR-BAT-001 |
| EXT-OS | Hệ điều hành Android (foreground service, audio focus, cuộc gọi, quyền, nhiệt, tối ưu pin) | Internal service | Cấp quyền micro, FGS microphone, audio focus, sự kiện cuộc gọi, trạng thái tối ưu pin, trạng thái nhiệt, âm lượng |
| EXT-ASR | Engine ASR qua interface `AsrEngine` | Internal service | Được live-engine khởi động, dừng, chọn engine và khởi động lại; báo lỗi qua `onError(code)` |
| EXT-DICT | Từ điển cục bộ có phiên bản | Data store | Cấp phiên bản từ điển hiển thị trên checklist (không đồng bộ khi LIVE, FR-DICT-002) |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Lưu checkpoint, trạng thái phiên, `actual_seconds`, `ended_at`, log kỹ thuật; cấp lại dữ liệu khi khôi phục |
| EXT-PLATFORM-APPS | App TikTok / Shopee / Facebook trên cùng thiết bị | External service | Có thể chiếm micro; ứng dụng KHÔNG được đọc dữ liệu của chúng (C-4) |
| EXT-LIVE-ENGINE | Live engine (điều phối ASR, matcher, đồng hồ, trạng thái; chạy trong FGS microphone) | Internal service | Thực thi vòng đời phiên mô tả trong tài liệu này |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chính chức năng này) | Internal service | Phát đổi trạng thái cho Guardian, Teleprompter và đồng hồ đạo diễn |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock) | Internal service | Đếm thời gian đã trôi qua; tiếp tục chạy khi PAUSED_INTERRUPTED |
| EXT-TELEPROMPTER | Teleprompter (chức năng LiveTeleprompter) | Internal service | Cấp vị trí câu hiện tại cho checkpoint; nhận vị trí khi khôi phục |
| EXT-PRECHECK | Bộ tiền kiểm kịch bản (chức năng PreCheck) | Internal service | Cấp kết quả override FR-PRE-004 trước khi vào PRECHECK |
| EXT-REPORT | Báo cáo sau live (chức năng PostLiveReport) | Internal service | Nhận phiên ENDED; tạo báo cáo để phiên sang REPORTED |
| EXT-TTS | Bộ đọc văn bản của Android (TextToSpeech) và giọng tiếng Việt đã cài trên máy | Internal service | Đọc từng câu kịch bản thành tiếng ở chế độ nghe thử và báo câu bắt đầu/kết thúc đọc; app chỉ dùng giọng chạy được không cần mạng (PROP-01/C3, P3) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-CONTROL | live-engine → ASR | start / stop / chọn engine / khởi động lại | Điều khiển engine; lỗi qua `onError(code)` |
| IF-ASR-TEXT | ASR → live-engine | partial/final text + timestamp | Kết quả nhận dạng liên tục; mất luồng này là dấu hiệu ASR không hoạt động |
| IF-MIC-AUDIO | Micro → live-engine | mức tín hiệu / bộ đệm âm thanh | Dùng cho test micro 5 giây và ASR; chỉ trong RAM (BR-004) |
| IF-AUDIO-FOCUS | OS ↔ live-engine | sự kiện audio focus / cuộc gọi / rút-cắm tai nghe / micro bị chiếm; thay đổi âm lượng và chế độ âm thanh | Gián đoạn và khôi phục âm lượng |
| IF-OS-PERMISSION | OS ↔ live-engine | trạng thái quyền micro | Checklist mục quyền micro |
| IF-OS-FGS | live-engine ↔ OS | khởi chạy/dừng FGS microphone; trạng thái tiền cảnh; giữ sáng màn hình | C-3, FR-LIVE-016 |
| IF-BATTERY-STATE | Pin → live-engine | mức pin, đang sạc | Checklist mục pin; trạng thái tối ưu pin và nhiệt |
| IF-DICT-RULES | Dict → live-engine | phiên bản từ điển hiện hành | Hiển thị phiên bản ở checklist |
| IF-LOCALDB | live-engine ↔ Room | ghi/đọc checkpoint, trạng thái phiên, kết quả kết thúc, log kỹ thuật | Offline-first |
| IF-SESSION-STATE | Trạng thái phiên → Guardian / Teleprompter / Đồng hồ | trạng thái phiên mới | Guardian tạm dừng, tiếp tục hoặc dừng; đồng hồ tiếp tục chạy |
| IF-PRECHECK-RESULT | PreCheck → live-engine | kết quả override FR-PRE-004 đã ghi log | Điều kiện để vào PRECHECK/LIVE khi kịch bản còn mục severity 3 hoặc thiếu câu bắt buộc |
| IF-REPORT-HANDOVER | live-engine → PostLiveReport | phiên ENDED (thời lượng thực tế, bộ đếm vi phạm) và dấu hiệu đã tạo báo cáo | Chuyển ENDED → REPORTED |
| IF-TTS | Rehearsal ↔ TTS | văn bản từng câu → âm thanh ra loa hoặc tai nghe; sự kiện bắt đầu/kết thúc đọc từng câu; danh sách giọng tiếng Việt chạy được không cần mạng | Nghe thử ở S14; không lưu âm thanh (BR-004) |

## 2.2 SW Boundary
**In Scope**
- Checklist S09 trước khi lên sóng: quyền micro, test micro 5 giây đo mức tín hiệu, pin ≥30% hoặc đang sạc, gợi ý bật Không làm phiền, từ điển đã đồng bộ kèm phiên bản; chuyển PRECHECK → LIVE khi checklist OK hoặc override (FR-LIVE-001).
- Hướng dẫn tắt tối ưu pin/tự khởi chạy cho Xiaomi, Samsung, Oppo, Vivo và kiểm tra việc app đã được miễn tối ưu pin (NFR-OEM-001).
- Vào LIVE: khởi chạy FGS microphone lúc người dùng bấm bắt đầu và chỉ khi app ở tiền cảnh, giữ màn hình sáng, chọn và khởi động engine ASR, kiểm tra khả năng on-device lúc chạy và chuyển engine, tải mô hình ASR ≤5 giây (FR-LIVE-016, C-3, NFR-PERF-003).
- Gián đoạn (cuộc gọi, mất audio focus, rút/cắm tai nghe, micro bị chiếm) → PAUSED_INTERRUPTED, đồng hồ vẫn chạy, banner "Mất micro", tự khởi động lại ASR ≤2 giây khi tài nguyên trở lại, và khôi phục mọi âm lượng/chế độ âm thanh đã đổi khi rời phiên (FR-LIVE-014, NFR-REL-002).
- Checkpoint mỗi 5 giây vào SQLite, trạng thái RECOVERABLE sau crash, đề nghị "Tiếp tục phiên" khi mở lại (FR-LIVE-015).
- Kết thúc phiên (người dùng hoặc hết hạn mức Free 30 phút) → ENDED và bàn giao để tạo báo cáo → REPORTED (§5.2, BR-003).
- Rehearsal MVP rút gọn không chấm điểm trên S14 (FR-LIVE-017 phần MVP).
- Nghe thử kịch bản bằng giọng đọc của máy trên S14: nút "Nghe thử" và "Dừng", đánh dấu câu đang đọc, hiện ước lượng thời lượng, không lưu âm thanh, không dùng micro, dừng khi mất audio focus, ẩn nút khi máy không có giọng tiếng Việt chạy được (PROP-01/C3, P3).
- Độ tin cậy, hiệu năng khởi động, pin và nhiệt của phiên Live (NFR-PERF-003, NFR-REL-001, NFR-REL-002, NFR-OEM-001, NFR-BAT-001, NFR-THERM-001).
- Bảng trạng thái phiên §5.2 (mục 2.3).

**Out of Scope**
- Chấm điểm Rehearsal: bám kịch bản (%), số vi phạm, tốc độ nói, độ phủ câu bắt buộc — Deferred (P2) (FR-LIVE-017); chấm điểm là quyền lợi Pro (BR-003).
- Hộp xác nhận và ghi log override khi còn mục severity 3 hoặc thiếu câu bắt buộc — chức năng PreCheck (FR-PRE-004); ở đây chỉ nhận kết quả override.
- Việc vào FALLBACK, cuộn theo WPM, Smart Pause, tạm dừng thủ công, phím media (FR-LIVE-004, FR-LIVE-012) — chức năng LiveTeleprompter.
- Cảnh báo từ cấm, nhắc câu bắt buộc, ghi `violation_events`/`mandatory_events` (FR-LIVE-005, FR-LIVE-006, FR-LIVE-007) — chức năng LiveGuardian; Guardian chỉ phản ứng với trạng thái phiên do chức năng này phát.
- Đồng hồ đạo diễn, mốc timeline, panic (FR-LIVE-008, FR-LIVE-009, FR-LIVE-010) — chức năng LiveDirectorClock.
- Nội dung báo cáo và lịch sử (FR-RPT-001, FR-RPT-003) — chức năng PostLiveReport; chức năng này chỉ chuyển ENDED → REPORTED khi báo cáo được tạo.
- Đồng bộ từ điển (FR-DICT-001, FR-DICT-002), hạn mức và quyền lợi gói (BR-003 phần bảng quyền lợi), đồng ý xử lý giọng nói (FR-ACC-003) — DictionarySync, BillingEntitlement, AccountPrivacy.
- Ngưỡng cuộn, độ chính xác so khớp và tương phản màu (NFR-PERF-002, NFR-ACC-001, NFR-A11Y-001) — LiveTeleprompter, TextMatcher, AppSettings. Chủ đề và bảng màu do AppSettings sở hữu; S10 và S14 luôn Pure Black, không đổi theo chủ đề (PROP-01/B1).
- Cài đặt tốc độ đọc và chọn giọng đọc, cài giọng tiếng Việt cho máy, chấm điểm bản nghe thử — không có ở bản nghe thử (PROP-01/C3); chất lượng và việc có giọng đọc phụ thuộc hệ điều hành và nhà sản xuất.
- Prohibition: ứng dụng KHÔNG đọc dữ liệu từ app TikTok/Shopee/Facebook trên cùng thiết bị (C-4); khi micro bị app khác chiếm, chỉ dùng tín hiệu của hệ điều hành (audio focus, trạng thái micro), không đọc nội dung hay trạng thái nội bộ của app đó. Kiểm bằng Inspection (xem LD_LiveInterruption_UC_001_SC_MAIN_001 và mục 6).
- Không có hành vi nào của chức năng này khẳng định phiên live "tuân thủ": checklist và banner chỉ là gợi ý (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chức năng này sở hữu bảng trạng thái phiên Live (SRS nguồn §5.2; chuyển từ sơ đồ nguồn thành bảng). Các dòng 14–16 là bổ sung của agent cho đường thoát mà nguồn không vẽ (xem Q1 và Q2).

#### State Machine: SM_LIVESESSIONLIFECYCLE_MODES — Trạng thái phiên
Initial: DRAFT · Final: REPORTED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | kịch bản + tiền kiểm xong | — | READY | Phiên sẵn sàng bắt đầu | Do SessionSetup/PreCheck phát; chỉ trích |
| 2 | READY | người dùng bấm "Bắt đầu" | — | PRECHECK | Mở S09 và đánh giá checklist | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| 3 | PRECHECK | checklist OK hoặc override | — | LIVE | Khởi chạy FGS microphone, giữ sáng màn hình, khởi động ASR | LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_002 |
| 4 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | Teleprompter tạm dừng | Do LiveTeleprompter sở hữu; chỉ trích |
| 5 | PAUSED_MANUAL | tiếp tục | — | LIVE | Teleprompter tiếp tục | Do LiveTeleprompter sở hữu |
| 6 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Banner "Mất micro"; đồng hồ vẫn chạy | LD_LiveInterruption_UC_001_SC_MAIN_001, LD_LiveInterruption_UC_001_SC_ALTERNATE_001 |
| 7 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Gỡ banner; ASR chạy lại ≤2 giây | LD_LiveInterruption_UC_002_SC_MAIN_001 |
| 8 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | Cuộn theo WPM không cần ASR | Do LiveTeleprompter sở hữu việc vào FALLBACK |
| 9 | FALLBACK | quay lại | — | LIVE | Teleprompter theo giọng nói trở lại | Do LiveTeleprompter sở hữu |
| 10 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Dừng ASR, dừng FGS, thả giữ sáng, khôi phục âm lượng | LD_LiveSessionEnd_UC_001_SC_MAIN_001, LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001 |
| 11 | ENDED | tạo báo cáo | — | REPORTED | Bàn giao phiên cho báo cáo | LD_LiveSessionEnd_UC_002_SC_MAIN_001 |
| 12 | LIVE | crash | — | RECOVERABLE | Checkpoint cuối còn trong SQLite | LD_LiveCheckpoint_UC_001_SC_MAIN_001, LD_LiveCheckpoint_UC_002_SC_MAIN_001 |
| 13 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Khôi phục vị trí câu, thời gian, bộ đếm vi phạm | LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001 |
| 14 | PAUSED_MANUAL, PAUSED_INTERRUPTED hoặc FALLBACK | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Như dòng 10 | Bổ sung (Q1); LD_LiveSessionEnd_UC_001_SC_EDGE_001 |
| 15 | RECOVERABLE | người dùng từ chối tiếp tục | — | ENDED | Phiên kết thúc với dữ liệu checkpoint cuối | Bổ sung (Q2); LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002 |
| 16 | LIVE | crash rồi mở lại app khi chưa có checkpoint nào | — | READY | Không vào RECOVERABLE, không đề nghị "Tiếp tục phiên" | Bổ sung (Q2); LD_LiveCheckpoint_UC_002_SC_EDGE_001 |

⚠️ Not yet confirmed (Q1): T-STM dòng 14 — §5.2 chỉ vẽ LIVE → ENDED, nhưng đồng hồ vẫn chạy khi PAUSED_INTERRUPTED nên hạn mức Free 30 phút có thể hết ở trạng thái đó, và người dùng phải kết thúc được từ mọi trạng thái đang chạy (ASSUMPTION A-F10-001, Q-spec-F10-01).

⚠️ Not yet confirmed (Q2): T-STM dòng 15 và 16 — nguồn không nêu cách thoát RECOVERABLE ngoài "Tiếp tục phiên"; người dùng từ chối thì phiên → ENDED; crash khi chưa có checkpoint nào thì phiên → READY (không qua RECOVERABLE) (ASSUMPTION A-F10-002, Q-spec-F10-02).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in READY state | 1. Session state = READY. 2. The ASR engine is stopped and the microphone is not used by the SW. 3. No foreground service of type microphone is running. |
| 2 | The microphone permission is granted | The runtime microphone permission is granted to the app. |
| 3 | the battery level is 55% and the device is not charging | 1. Battery level = 55%. 2. The device is not connected to a charger. |
| 4 | the dictionary version 12 is stored on the device | The effective dictionary rules stored on the device carry dict_version = 12. |
| 5 | The session is in PRECHECK state | 1. Session state = PRECHECK. 2. S09 (Checklist trước khi live) is displayed. 3. No foreground service of type microphone is running. |
| 6 | the battery level is 20% and the device is charging | 1. Battery level = 20%. 2. The device is connected to a charger. |
| 7 | the app is not exempt from battery optimization | isIgnoringBatteryOptimizations returns false for the app. |
| 8 | the battery level is 30% and the device is not charging | 1. Battery level = 30%. 2. The device is not connected to a charger. |
| 9 | The microphone permission is not granted | The runtime microphone permission is denied or not yet requested for the app. |
| 10 | the battery level is 29% and the device is not charging | 1. Battery level = 29%. 2. The device is not connected to a charger. |
| 11 | The pre-live checklist has no failed item | 1. The items "Quyền micro", "Test micro 5 giây" and "Pin ≥30% hoặc đang sạc" on S09 are passed. 2. The item "Từ điển đã đồng bộ" displays the stored dictionary version. 3. The suggestion to turn on Do Not Disturb is displayed and is not a pass/fail item. |
| 12 | The app is in the foreground | 1. The app has a visible activity with the focus. 2. The system allows the app to start a foreground service of type microphone. |
| 13 | The pre-live checklist has a failed item that can be overridden | 1. At least 1 pass/fail item other than "Quyền micro" is not passed. 2. The item "Quyền micro" is passed, because the microphone permission cannot be overridden. |
| 14 | The override confirmation is displayed | 1. The confirmation is displayed over S09. 2. It lists every item that is not passed. 3. It offers the options to confirm and to cancel. |
| 15 | The offline model engine is the default engine with its model files present | 1. The default ASR engine chosen from the POC is the offline model engine. 2. Its model files are present in the internal storage of the app and can be read. |
| 16 | The device is offline | No network connectivity is available. |
| 17 | The on-device recognizer is unavailable | isOnDeviceRecognitionAvailable returns false for the app on the device at run time. |
| 18 | The offline model engine has its model files present | The model files of the offline model engine are present in the internal storage of the app and can be read. |
| 19 | The on-device recognizer is available | isOnDeviceRecognitionAvailable returns true for the app on the device at run time. |
| 20 | The app is not in the foreground | 1. The app has no visible activity with the focus. 2. The system refuses to create a foreground service of type microphone for the app (C-3). |
| 21 | No ASR engine is available | 1. The on-device recognizer is unavailable. 2. The model files of the offline model engine are absent. |
| 22 | The session is in LIVE state | 1. Session state = LIVE. 2. The foreground service of type microphone is running. 3. The ASR engine is running and delivering partial/final text. 4. The screen is kept awake. |
| 23 | The session is in PAUSED_INTERRUPTED state | 1. Session state = PAUSED_INTERRUPTED. 2. The ASR engine is not delivering partial/final text. 3. The session clock keeps running. 4. The banner "Mất micro" is displayed on S10. |
| 24 | Two interruptions are active at the same time | At least 2 of the resources (incoming call, audio focus, headset route, microphone held by another app) are lost at the same time. |
| 25 | The microphone is available to the app again | The lost microphone resource has returned (the call ended, the audio focus was regained, the microphone was released or the new audio input is ready). |
| 26 | The SW changed the audio settings | 1. At least 1 volume or audio mode of the device was changed by the SW (for example the media stream was muted for the platform recognizer). 2. The original value of each changed setting is recorded in the local database. |
| 27 | The session is in RECOVERABLE state | 1. Session state = RECOVERABLE. 2. The app was opened again after its process ended. 3. At least 1 checkpoint of the session is stored. 4. S03 offers the action "Tiếp tục phiên". |
| 28 | The audio settings changed by the SW were not restored | 1. The process of the app ended before the SW restored the changed volume and audio mode. 2. The original values are recorded in the local database. |
| 29 | the local database cannot be written | A write to the local database fails with an error. |
| 30 | The process of the app ended while the session state was LIVE and at least 1 checkpoint is stored | 1. The process of the app ended while the user had not ended the session. 2. At least 1 checkpoint of the session is stored in the local database. |
| 31 | The process of the app ended while the session state was LIVE and no checkpoint is stored | 1. The process of the app ended while the user had not ended the session. 2. No checkpoint of the session is stored in the local database. |
| 32 | The user has the Free plan | 1. The effective plan of the user is Free. 2. The limit of 30 minutes per session applies (BR-003). |
| 33 | The user has the Pro plan | 1. The effective plan of the user is Pro. 2. No time limit per session applies. |
| 34 | The session is in ENDED state | 1. Session state = ENDED. 2. The actual duration and the violation counters of the session are stored. 3. The ASR engine and the foreground service of type microphone are stopped. |
| 35 | The session has a loaded script | The script of the session is loaded in memory with at least 1 sentence. |
| 36 | The rehearsal is running | 1. S14 displays the teleprompter in the rehearsal. 2. The ASR engine is running. 3. Session state = READY. 4. No foreground service of type microphone is running. |
| 37 | A Vietnamese voice of the text-to-speech service is available on the device | 1. The text-to-speech service of the device has at least 1 Vietnamese voice installed. 2. The voice runs on the device without a network connection. |
| 38 | The reading of the script by the device voice is running | 1. S14 displays the script with the sentence being read marked. 2. The text-to-speech voice of the device is reading the script. 3. Session state = READY. 4. The ASR engine is stopped and the microphone is not used. |

## 3.2 LivePrecheck
Description: Checklist trước khi lên sóng (S09) và việc vào LIVE (S10): đánh giá quyền micro, test micro 5 giây, pin, gợi ý Không làm phiền, phiên bản từ điển và tối ưu pin; vào LIVE khi checklist OK hoặc override, khởi chạy FGS microphone lúc người dùng bấm bắt đầu (chỉ ở tiền cảnh), giữ sáng màn hình, chọn và khởi động engine ASR. Hộp xác nhận override của PreCheck (FR-PRE-004) thuộc chức năng PreCheck; ở đây chỉ nhận kết quả override.

### 3.2.1 LivePrecheck – Evaluate Pre-Live Checklist
ID: LD_LivePrecheck_UC_001<br>
Description: The SW shall evaluate and display the pre-live checklist on S09 (microphone permission, 5-second microphone test, battery, Do Not Disturb suggestion, dictionary version and battery-optimization guidance) before the session enters LIVE.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Show Checklist and Evaluate Items on Entering PRECHECK

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The microphone permission is granted <br>AND the battery level is 55% and the device is not charging <br>AND the dictionary version 12 is stored on the device |
| | When | The user taps "Bắt đầu" on S08 |
| | Then | The SW shall set the session state to PRECHECK<br>The SW shall display the checklist on S09 with the items "Quyền micro", "Test micro 5 giây", "Pin ≥30% hoặc đang sạc", "Gợi ý bật Không làm phiền" and "Từ điển đã đồng bộ"<br>The SW shall mark the items "Quyền micro" and "Pin ≥30% hoặc đang sạc" as passed<br>The SW shall display the dictionary version 12 on the item "Từ điển đã đồng bộ"<br>The SW shall display the suggestion to turn on Do Not Disturb without changing the Do Not Disturb setting<br>The SW shall mark the item "Test micro 5 giây" as not yet tested |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted; no audio captured |
| | UI | Screen = S08 (Timeline) |
| | Data | Battery level = 55%; charging = no; dict_version = 12 |
| Output Data | State | Session state = PRECHECK |
| | Audio | No audio captured; the microphone is not used yet |
| | UI | Screen = S09 (Checklist trước khi live); 5 checklist items displayed; "Quyền micro" = passed; "Pin ≥30% hoặc đang sạc" = passed; "Test micro 5 giây" = not yet tested; "Từ điển đã đồng bộ" = version 12; Do Not Disturb suggestion displayed |
| | Data | Do Not Disturb setting of the device unchanged; no checklist result stored |
| Acceptance Criteria | | 1. The SW shall display exactly 5 checklist items on S09 after the user taps "Bắt đầu".<br>2. The SW shall display the stored dict_version (12) on the item "Từ điển đã đồng bộ".<br>3. The SW shall make 0 changes to the Do Not Disturb setting while it displays the suggestion.<br>4. The session state shall be PRECHECK while S09 is displayed. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — session READY with script and timeline; LD_PreLiveCheck_UC_004_SC_MAIN_002 (State) — override confirmed and logged before start; LD_DictSync_UC_001_SC_MAIN_001 (Data) — dictionary version available on device; LD_DictSync_UC_001_SC_ALTERNATE_004 (Data) — dictionary version available on device |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — quyền micro, mức pin/trạng thái sạc và phiên bản từ điển đều đọc được cục bộ; app không đổi chế độ Không làm phiền (chỉ gợi ý) nên không cần quyền truy cập chính sách thông báo |
| Source reference | | FR-LIVE-001: checklist trước khi lên sóng — quyền micro, test micro 5 giây, pin ≥30% hoặc đang sạc, gợi ý bật Không làm phiền, từ điển đã đồng bộ (hiển thị phiên bản)<br>S09: Checklist trước khi live<br>§5.2: READY → PRECHECK khi "Bắt đầu" |
| Interfaces | | IF-OS-PERMISSION, IF-BATTERY-STATE, IF-DICT-RULES, IF-SESSION-STATE, IF-PRECHECK-RESULT |

⚠️ Not yet confirmed (Q3): Then và Output UI — nguồn nêu "Bắt đầu" ở READY → PRECHECK và FR-LIVE-016 nói FGS khởi chạy "lúc người dùng bấm Bắt đầu"; agent giả định hai thao tác: "Bắt đầu" (S08) mở S09, còn nút bắt đầu trên S09 ("Bắt đầu Live", cùng chuỗi với FR-PRE-004) mới vào LIVE và khởi chạy FGS. Tên mục checklist lấy từ danh sách FR-LIVE-001, chuỗi nhãn UI chính xác chưa có trong nguồn (ASSUMPTION A-F10-003, Q-spec-F10-03).

⚠️ Not yet confirmed (Q4): Then — "Gợi ý bật Không làm phiền" chỉ là gợi ý; app không tự bật chế độ Không làm phiền (nên không có thay đổi âm thanh cần khôi phục do mục này) (ASSUMPTION A-F10-004, Q-beh-F10-01).

Business Rule: Nếu kịch bản còn mục severity 3 hoặc thiếu câu bắt buộc, hộp xác nhận override và log do PreCheck xử lý trước khi phiên vào PRECHECK (FR-PRE-004); chức năng này chỉ nhận kết quả. Test micro 5 giây không chạy tự động khi mở S09 vì cần người dùng nói; xem LD_LivePrecheck_UC_001_SC_ALTERNATE_001.

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Pass the 5-Second Microphone Test

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted |
| | When | The user starts the 5-second microphone test on S09 |
| | Then | The SW shall capture the microphone input for 5 seconds<br>The SW shall display the measured signal level during the test<br>The SW shall mark the item "Test micro 5 giây" as passed when the peak signal level is at least -40 dBFS<br>The SW shall discard the captured audio at the end of the test |
| Input Data | State | Session state = PRECHECK; item "Test micro 5 giây" = not yet tested |
| | Audio | The user speaks at normal volume during the test; measured peak level = -18 dBFS |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Test duration = 5 seconds; pass threshold = -40 dBFS peak |
| Output Data | State | Session state = PRECHECK |
| | Audio | Microphone released at the end of the test; 0 bytes of audio stored |
| | UI | Item "Test micro 5 giây" = passed; measured level displayed |
| | Data | Test result = passed; peak level = -18 dBFS; no audio stored |
| Acceptance Criteria | | 1. The test shall capture the microphone input for 5 seconds (tolerance ±0.5 seconds).<br>2. The item shall be marked passed when the peak level is -40 dBFS or higher.<br>3. The SW shall store 0 bytes of the captured audio on disk or send 0 bytes over the network. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đo mức tín hiệu từ bộ đệm micro trong RAM trong 5 giây là khả năng chuẩn của Android; ngưỡng -40 dBFS là giả định cần kiểm trên 5 máy tham chiếu |
| Source reference | | FR-LIVE-001: test micro 5 giây (đo mức tín hiệu)<br>BR-004: không lưu âm thanh dưới mọi hình thức<br>§7.2: âm thanh không bao giờ lưu |
| Interfaces | | IF-MIC-AUDIO, IF-OS-PERMISSION |

⚠️ Not yet confirmed (Q5): Then và Acceptance Criteria 1–2 — nguồn chỉ nêu "Test micro 5 giây (đo mức tín hiệu)", không có ngưỡng đạt; agent giả định đạt khi mức đỉnh ≥ -40 dBFS và dung sai thời lượng ±0,5 giây (ASSUMPTION A-F10-005, Q-spec-F10-04).

##### 3.2.1.2.2 Pass the Battery Item While Charging Below 30%

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The microphone permission is granted <br>AND the battery level is 20% and the device is charging |
| | When | The user taps "Bắt đầu" on S08 |
| | Then | The SW shall set the session state to PRECHECK<br>The SW shall display the checklist on S09<br>The SW shall mark the item "Pin ≥30% hoặc đang sạc" as passed |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted |
| | UI | Screen = S08 (Timeline) |
| | Data | Battery level = 20%; charging = yes |
| Output Data | State | Session state = PRECHECK |
| | Audio | No audio captured |
| | UI | Screen = S09 (Checklist trước khi live); item "Pin ≥30% hoặc đang sạc" = passed |
| | Data | Battery item result = passed (charging) |
| Acceptance Criteria | | 1. The SW shall mark the battery item as passed when the device is charging, at a battery level of 20%.<br>2. The session state shall be PRECHECK after the tap. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái sạc đọc được từ hệ điều hành |
| Source reference | | FR-LIVE-001: pin ≥30% hoặc đang sạc |
| Interfaces | | IF-BATTERY-STATE, IF-SESSION-STATE |

##### 3.2.1.2.3 Show Battery-Optimization Guidance for the Device Manufacturer

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the app is not exempt from battery optimization |
| | When | The user taps the battery-optimization item on S09 |
| | Then | The SW shall display the guidance to turn off battery optimization and automatic start restriction for the manufacturer of the device<br>The SW shall offer to open the battery settings of the system<br>The SW shall mark the battery-optimization item as passed when the app is exempt from battery optimization after the user returns to S09 |
| Input Data | State | Session state = PRECHECK |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live); battery-optimization item displayed as not passed |
| | Data | isIgnoringBatteryOptimizations = false; manufacturer = Xiaomi (one of Xiaomi, Samsung, Oppo, Vivo) |
| Output Data | State | Session state = PRECHECK |
| | Audio | Unchanged — no audio used |
| | UI | Guidance for Xiaomi displayed; item = passed after the app becomes exempt |
| | Data | isIgnoringBatteryOptimizations = true after the user returns |
| Acceptance Criteria | | 1. The SW shall provide guidance for each of the 4 manufacturers Xiaomi, Samsung, Oppo and Vivo.<br>2. The SW shall check isIgnoringBatteryOptimizations each time S09 is displayed again and mark the item passed only when it is true. |
| Verification | | Inspection |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001; LD_NFR_RELIABILITY_003 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — isIgnoringBatteryOptimizations đọc được trên Android, nhưng cài đặt "tự khởi chạy" riêng của hãng không có API chuẩn để đọc nên chỉ hướng dẫn, không kiểm tra được (Q6) |
| Source reference | | NFR-OEM-001: hướng dẫn tắt tối ưu pin/tự khởi chạy cho Xiaomi, Samsung, Oppo, Vivo; kiểm tra isIgnoringBatteryOptimizations; đo bằng Checklist S09<br>RK-4: OEM diệt tiến trình (chỉ thông tin) |
| Interfaces | | IF-BATTERY-STATE |

⚠️ Not yet confirmed (Q6): Then và Technical Feasibility — nội dung hướng dẫn từng hãng và việc nhận diện hãng là giả định; trạng thái "tự khởi chạy" của hãng không kiểm tra được bằng API chuẩn nên chỉ có hướng dẫn (ASSUMPTION A-F10-007, Q-beh-F10-02).

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Pass the Battery Item at Exactly 30%

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The microphone permission is granted <br>AND the battery level is 30% and the device is not charging |
| | When | The user taps "Bắt đầu" on S08 |
| | Then | The SW shall set the session state to PRECHECK<br>The SW shall mark the item "Pin ≥30% hoặc đang sạc" as passed |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted |
| | UI | Screen = S08 (Timeline) |
| | Data | Battery level = 30%; charging = no |
| Output Data | State | Session state = PRECHECK |
| | Audio | No audio captured |
| | UI | Screen = S09 (Checklist trước khi live); item "Pin ≥30% hoặc đang sạc" = passed |
| | Data | Battery item result = passed at the boundary value 30% |
| Acceptance Criteria | | 1. The SW shall mark the battery item as passed at a battery level of exactly 30% without charging.<br>2. The SW shall mark the battery item as not passed at a battery level of 29% without charging (see LD_LivePrecheck_UC_001_SC_EXCEPTION_003). |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mức pin là số nguyên phần trăm đọc được từ hệ điều hành |
| Source reference | | FR-LIVE-001: pin ≥30% hoặc đang sạc (đúng 30% thỏa ≥30%) |
| Interfaces | | IF-BATTERY-STATE, IF-SESSION-STATE |

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Disable Start When the Microphone Permission Is Denied

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is not granted |
| | When | The user denies the microphone permission request on S09 |
| | Then | The SW shall mark the item "Quyền micro" as not passed<br>The SW shall disable the start control on S09<br>The SW shall display the guidance to grant the microphone permission in the app settings of the system |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission = not granted; system permission request displayed |
| | UI | Screen = S09 (Checklist trước khi live); start control enabled before the denial |
| | Data | Permission result = denied |
| Output Data | State | Session state = PRECHECK |
| | Audio | Microphone not used |
| | UI | Item "Quyền micro" = not passed; start control "Bắt đầu Live" = disabled; guidance to the app settings displayed |
| | Data | Permission = not granted |
| Acceptance Criteria | | 1. The start control shall be disabled while the microphone permission is not granted.<br>2. The SW shall start 0 foreground services and 0 ASR engines while the permission is not granted.<br>3. The SW shall enable the start control again within 1 second after the app detects that the permission is granted. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — quyền RECORD_AUDIO là quyền runtime; không có quyền thì FGS microphone và ASR không khởi chạy được trên Android |
| Source reference | | FR-LIVE-001: quyền micro là mục đầu tiên của checklist<br>C-3: FGS microphone chỉ start khi app ở tiền cảnh (cần quyền micro trước khi start) |
| Interfaces | | IF-OS-PERMISSION, IF-OS-FGS |

⚠️ Not yet confirmed (Q7): Then — nguồn chỉ nói "PRECHECK → LIVE khi checklist OK hoặc override"; agent giả định mục "Quyền micro" không override được (không có quyền thì không thể bắt đầu ASR), còn test micro và pin override được; thời hạn 1 giây khi cấp lại quyền là số của agent (ASSUMPTION A-F10-006, Q-spec-F10-05).

Business Rule: Khi S09 mở mà chưa có quyền, ứng dụng hiện hộp xin quyền của hệ điều hành; từ chối vĩnh viễn thì chỉ hướng dẫn mở cài đặt ứng dụng.

##### 3.2.1.4.2 Fail the Microphone Test on Low Signal

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted |
| | When | The user starts the 5-second microphone test on S09 and the peak signal level stays below -40 dBFS |
| | Then | The SW shall mark the item "Test micro 5 giây" as not passed<br>The SW shall display the message that no sufficient microphone signal was detected<br>The SW shall allow the user to run the test again<br>The SW shall discard the captured audio at the end of the test |
| Input Data | State | Session state = PRECHECK; item "Test micro 5 giây" = not yet tested |
| | Audio | Microphone muted or too far; measured peak level = -70 dBFS |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Pass threshold = -40 dBFS peak |
| Output Data | State | Session state = PRECHECK |
| | Audio | Microphone released; 0 bytes of audio stored |
| | UI | Item "Test micro 5 giây" = not passed; message displayed; test can be repeated |
| | Data | Test result = failed; peak level = -70 dBFS |
| Acceptance Criteria | | 1. The SW shall mark the item as not passed when the peak level is below -40 dBFS during the 5 seconds.<br>2. The SW shall allow the user to start the test again with 1 tap after a failed test, with no limit on the number of retests.<br>3. The SW shall store 0 bytes of the captured audio. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — mức tín hiệu đo được từ bộ đệm micro; ngưỡng là giả định (Q5) |
| Source reference | | FR-LIVE-001: test micro 5 giây (đo mức tín hiệu)<br>BR-004: không lưu âm thanh |
| Interfaces | | IF-MIC-AUDIO |

⚠️ Not yet confirmed (Q5): When và Acceptance Criteria 1 — cùng ngưỡng -40 dBFS như LD_LivePrecheck_UC_001_SC_ALTERNATE_001 (ASSUMPTION A-F10-005, Q-spec-F10-04).

Business Rule: Test micro không đạt không chặn vào LIVE; người dùng vào LIVE bằng override (xem LD_LivePrecheck_UC_002_SC_ALTERNATE_001).

##### 3.2.1.4.3 Fail the Battery Item Below 30% Without Charging

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_001_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The microphone permission is granted <br>AND the battery level is 29% and the device is not charging |
| | When | The user taps "Bắt đầu" on S08 |
| | Then | The SW shall set the session state to PRECHECK<br>The SW shall mark the item "Pin ≥30% hoặc đang sạc" as not passed<br>The SW shall display the suggestion to connect a charger |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted |
| | UI | Screen = S08 (Timeline) |
| | Data | Battery level = 29%; charging = no |
| Output Data | State | Session state = PRECHECK |
| | Audio | No audio captured |
| | UI | Screen = S09 (Checklist trước khi live); item "Pin ≥30% hoặc đang sạc" = not passed; suggestion to connect a charger displayed |
| | Data | Battery item result = failed (29% is below 30%) |
| Acceptance Criteria | | 1. The SW shall mark the battery item as not passed at a battery level of 29% without charging.<br>2. The SW shall keep the start control enabled when only the battery item is not passed. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — mức pin và trạng thái sạc đọc được từ hệ điều hành |
| Source reference | | FR-LIVE-001: pin ≥30% hoặc đang sạc |
| Interfaces | | IF-BATTERY-STATE, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q7): Acceptance Criteria 2 — mục pin không đạt vẫn cho phép vào LIVE bằng override (ASSUMPTION A-F10-006, Q-spec-F10-05).

### 3.2.2 LivePrecheck – Start LIVE Session
ID: LD_LivePrecheck_UC_002<br>
Description: The SW shall move the session from PRECHECK to LIVE when the checklist is OK or the user overrides, by starting the foreground microphone service only while the app is in the foreground, keeping the screen awake and starting an ASR engine that works offline.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Enter LIVE After the Checklist Passes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is in the foreground |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall start the foreground service of type microphone<br>The SW shall keep the screen awake for the whole session<br>The SW shall start the ASR engine<br>The SW shall set the session state to LIVE<br>The SW shall display S10 (Live Mode)<br>The SW shall record the start time and the dictionary version of the session |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission = granted; microphone test = passed; ASR stopped |
| | UI | Screen = S09 (Checklist trước khi live); start control "Bắt đầu Live" enabled |
| | Data | Checklist items all passed; dict_version = 12; app visible in the foreground |
| Output Data | State | Session state = LIVE; foreground service microphone = running; ASR = running |
| | Audio | The ASR engine captures the microphone input; the audio stays in RAM only |
| | UI | Screen = S10 (Live Mode); screen kept awake (FLAG_KEEP_SCREEN_ON); the ongoing notification of the foreground service displayed |
| | Data | started_at stored in live_sessions; dict_version = 12 stored for the session; 0 audio stored |
| Acceptance Criteria | | 1. The ASR shall be running and delivering text within 5 seconds after the user taps "Bắt đầu Live".<br>2. Exactly 1 foreground service of type microphone shall be running while the session state is LIVE.<br>3. The screen shall stay awake (0 automatic screen-off events) for the whole LIVE session.<br>4. The SW shall store started_at and dict_version 12 in the local database within 1 second after the tap.<br>5. The SW shall store 0 bytes of audio. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_MAIN_001; LD_LivePrecheck_UC_001_SC_ALTERNATE_001; LD_ConsentPrivacy_UC_001_SC_MAIN_002; LD_NFR_PERFORMANCE_003 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bấm nút ở tiền cảnh cho phép khởi chạy FGS loại microphone khi đã có quyền RECORD_AUDIO; FLAG_KEEP_SCREEN_ON là cờ cửa sổ chuẩn |
| Source reference | | FR-LIVE-001: PRECHECK → LIVE khi checklist OK<br>FR-LIVE-016: giữ màn hình sáng; FGS loại microphone khởi chạy lúc người dùng bấm Bắt đầu<br>C-3: dịch vụ micro chỉ khởi chạy khi app ở tiền cảnh<br>§5.2: PRECHECK → LIVE khi checklist OK/override<br>NFR-PERF-003: tải model ASR ≤5 giây |
| Interfaces | | IF-OS-FGS, IF-ASR-CONTROL, IF-ASR-TEXT, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q3): When — nút bắt đầu trên S09 là "Bắt đầu Live" và là thao tác khởi chạy FGS (ASSUMPTION A-F10-003, Q-spec-F10-03).

⚠️ Not yet confirmed (Q8): Acceptance Criteria 1 và 4 — nguồn chỉ nêu "tải model ASR ≤5 giây" (NFR-PERF-003); agent giả định mốc 5 giây từ lúc bấm đến lúc ASR đang chạy áp dụng cho mọi engine, và thời hạn 1 giây ghi `started_at` là số của agent (ASSUMPTION A-F10-011, Q-spec-F10-08).

Business Rule: Khi phiên vào LIVE, Guardian, Teleprompter và đồng hồ đạo diễn nhận trạng thái LIVE qua IF-SESSION-STATE; ứng dụng không cần mạng ở bất kỳ bước nào của scenario này (FR-ACC-001, chỉ trích). Kết quả override của PreCheck (FR-PRE-004) đã được nhận trước khi vào PRECHECK nên không đổi hành vi của scenario này.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Ask for Override Confirmation When the Checklist Has a Failed Item

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has a failed item that can be overridden |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall display the override confirmation that lists each item that is not passed<br>The SW shall keep the session state PRECHECK<br>The SW shall not start the foreground service and not start the ASR engine |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | Screen = S09 (Checklist trước khi live); start control enabled |
| | Data | Items not passed = 1 ("Pin ≥30% hoặc đang sạc", battery 29%) |
| Output Data | State | Session state = PRECHECK; foreground service = not started; ASR = stopped |
| | Audio | Microphone not used |
| | UI | Override confirmation displayed over S09 listing the item "Pin ≥30% hoặc đang sạc" with the options to confirm or to cancel |
| | Data | No log entry written yet |
| Acceptance Criteria | | 1. The confirmation shall list every item that is not passed (1 item in this scenario).<br>2. The SW shall start 0 foreground services and 0 ASR engines before the user confirms.<br>3. The session state shall remain PRECHECK until the user confirms. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_001_SC_EXCEPTION_003 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — hộp thoại xác nhận là thành phần UI chuẩn; việc chưa khởi chạy FGS giữ C-3 trong tầm kiểm soát |
| Source reference | | FR-LIVE-001: PRECHECK → LIVE khi checklist OK hoặc override<br>§5.2: PRECHECK → LIVE khi checklist OK/override |
| Interfaces | | IF-OS-FGS, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q9): Then — nguồn nêu "override" nhưng không mô tả hộp xác nhận của checklist; agent giả định hộp xác nhận liệt kê mục chưa đạt, các nhãn nút không có trong nguồn (ASSUMPTION A-F10-010, Q-spec-F10-07).

##### 3.2.2.2.2 Enter LIVE After the Override Is Confirmed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The override confirmation is displayed <br>AND The app is in the foreground |
| | When | The user confirms the override |
| | Then | The SW shall write one technical log entry that lists the overridden items<br>The SW shall start the foreground service of type microphone<br>The SW shall keep the screen awake for the whole session<br>The SW shall start the ASR engine<br>The SW shall set the session state to LIVE and display S10 (Live Mode) |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | Override confirmation displayed over S09 |
| | Data | Items overridden = 1 ("Pin ≥30% hoặc đang sạc") |
| Output Data | State | Session state = LIVE; foreground service microphone = running; ASR = running |
| | Audio | The ASR engine captures the microphone input; the audio stays in RAM only |
| | UI | Screen = S10 (Live Mode); screen kept awake |
| | Data | One technical log entry written (kept 30 days); started_at stored; 0 audio stored |
| Acceptance Criteria | | 1. The SW shall write exactly 1 technical log entry listing the overridden items when the user confirms.<br>2. The ASR shall be running and delivering text within 5 seconds after the user confirms.<br>3. Exactly 1 foreground service of type microphone shall be running after the confirmation. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_003 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — thao tác xác nhận diễn ra ở tiền cảnh nên FGS microphone khởi chạy hợp lệ |
| Source reference | | FR-LIVE-001: PRECHECK → LIVE khi checklist OK hoặc override<br>FR-LIVE-016: FGS loại microphone khởi chạy lúc người dùng bấm bắt đầu; giữ màn hình sáng<br>C-3: dịch vụ micro chỉ khởi chạy khi app ở tiền cảnh<br>§7.2: log kỹ thuật lưu 30 ngày |
| Interfaces | | IF-OS-FGS, IF-ASR-CONTROL, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q9): Then — việc ghi 1 dòng log kỹ thuật cho override của checklist là giả định, theo cách FR-PRE-004 ghi log override của PreCheck (ASSUMPTION A-F10-010, Q-spec-F10-07).

##### 3.2.2.2.3 Start With the Offline Model Engine Within 5 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is in the foreground <br>AND The offline model engine is the default engine with its model files present |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall load the ASR model from the device storage<br>The SW shall start the offline model engine that reads the microphone input directly<br>The SW shall set the session state to LIVE |
| Input Data | State | Session state = PRECHECK; ASR engine = stopped |
| | Audio | Microphone permission = granted; the platform recognizer is not used |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Model files present on the device; free storage of at least 500 MB was available when the model files were stored |
| Output Data | State | Session state = LIVE; ASR engine = offline model engine, running |
| | Audio | The engine captures the microphone input directly; no recognizer beep is produced; no volume or audio mode is changed |
| | UI | Screen = S10 (Live Mode) |
| | Data | Model loaded in RAM; 0 network requests sent |
| Acceptance Criteria | | 1. The ASR model shall be loaded and the ASR shall be running within 5 seconds after the user taps "Bắt đầu Live", measured on the 5 reference devices.<br>2. The SW shall send 0 network requests while it loads the model and starts the engine.<br>3. The SW shall change 0 volume or audio-mode settings when it uses the offline model engine. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_003 |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — engine đọc `AudioRecord` trực tiếp nên không phát beep của SpeechRecognizer; thời gian nạp mô hình được kiểm bằng benchmark trên 5 máy tham chiếu (LD_NFR_PERFORMANCE_003) |
| Source reference | | NFR-PERF-003: tải model ASR ≤5 giây (benchmark)<br>§2.2: ≥500MB trống cho model ASR offline<br>G2: ưu tiên engine không phát beep (sherpa-onnx đọc AudioRecord trực tiếp)<br>FR-ACC-001: Live Mode dùng được khi offline |
| Interfaces | | IF-ASR-CONTROL, IF-ASR-TEXT, IF-MIC-AUDIO, IF-OS-FGS |

⚠️ Not yet confirmed (Q8): Acceptance Criteria 1 — "tải model ASR ≤5 giây" được hiểu là từ lúc bấm đến lúc ASR đang chạy, trên 5 máy tham chiếu; engine mặc định (SpeechRecognizerAdapter hay SherpaOnnxAdapter) do POC tuần 1–2 chọn, chưa chốt (ASSUMPTION A-F10-011, Q-spec-F10-08).

##### 3.2.2.2.4 Switch the ASR Engine When the On-Device Recognizer Is Unavailable

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is in the foreground <br>AND The device is offline <br>AND The on-device recognizer is unavailable <br>AND The offline model engine has its model files present |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall check at run time whether the on-device recognizer is available<br>The SW shall select the offline model engine instead of the platform recognizer<br>The SW shall start the offline model engine and set the session state to LIVE<br>The SW shall not use any network recognition |
| Input Data | State | Session state = PRECHECK; default ASR engine = platform recognizer |
| | Audio | isOnDeviceRecognitionAvailable = false; microphone permission = granted |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Network = unavailable; model files of the offline model engine present |
| Output Data | State | Session state = LIVE; ASR engine in use = offline model engine, running |
| | Audio | The engine captures the microphone input directly |
| | UI | Screen = S10 (Live Mode) |
| | Data | Engine in use = offline model engine; 0 network requests sent |
| Acceptance Criteria | | 1. The SW shall check the availability of the on-device recognizer each time the session starts (1 check per start).<br>2. The SW shall start the alternative engine and the ASR shall be running within 5 seconds after the user taps "Bắt đầu Live".<br>3. The SW shall send 0 network requests for speech recognition. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_003 |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | UNKNOWN — tiếng Việt on-device của SpeechRecognizer không chắc có trên mọi máy và mức API của việc kiểm tra khả năng on-device chưa được xác minh; engine mô hình offline là phương án thay thế (Q10) |
| Source reference | | G4: chưa xác minh được tiếng Việt on-device trên mọi máy; kiểm tra isOnDeviceRecognitionAvailable lúc chạy, không có thì chuyển engine<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline<br>AC-ACC-001: tắt mạng và mở Live Mode, phiên chạy đầy đủ teleprompter và guardian<br>§6: ASR qua interface AsrEngine |
| Interfaces | | IF-ASR-CONTROL, IF-ASR-TEXT, IF-OS-FGS |

⚠️ Not yet confirmed (Q10): Then và Technical Feasibility — chính sách chọn engine: engine mặc định do POC chọn; lúc chạy kiểm tra khả năng on-device của SpeechRecognizer; không có thì chuyển sang engine còn lại; không bao giờ dùng nhận dạng qua mạng vì Live phải chạy offline (ASSUMPTION A-F10-008, Q-spec-F10-06).

##### 3.2.2.2.5 Start With the Platform Recognizer and Mute the Media Stream

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is in the foreground <br>AND The on-device recognizer is available |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall record the media stream volume and the audio mode of the device before it changes them<br>The SW shall mute the media stream for the session to suppress the beep of the platform recognizer<br>The SW shall start the foreground service of type microphone and the platform recognizer on the device<br>The SW shall set the session state to LIVE |
| Input Data | State | Session state = PRECHECK |
| | Audio | isOnDeviceRecognitionAvailable = true; default ASR engine = platform recognizer; media stream volume = 9 of 15 |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Network = available or unavailable (not used for recognition) |
| Output Data | State | Session state = LIVE; ASR engine in use = platform recognizer, running |
| | Audio | Media stream volume = 0 during the session; the platform recognizer beep is not audible |
| | UI | Screen = S10 (Live Mode) |
| | Data | Original media stream volume 9 of 15 and the original audio mode stored in the local database; 0 network requests sent for recognition |
| Acceptance Criteria | | 1. The SW shall store the original media stream volume and the original audio mode before it changes any of them (2 of 2 values stored).<br>2. The media stream volume shall be 0 within 1 second after the session state becomes LIVE.<br>3. The ASR shall be running and delivering text within 5 seconds after the user taps "Bắt đầu Live".<br>4. The SW shall send 0 network requests for speech recognition. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_003 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — SRS nguồn nêu cần POC trên từng OEM để xác nhận tắt tiếng luồng media loại bỏ beep của SpeechRecognizer và không dùng STREAM_SYSTEM làm mặc định (Phụ lục E.4) (Q11) |
| Source reference | | G2: nếu dùng SpeechRecognizer thì tắt tiếng media trong phiên, cảnh báo bằng rung hoặc STREAM_ALARM, PHẢI khôi phục âm lượng khi thoát (FR-LIVE-014)<br>FR-LIVE-014: khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi<br>FR-LIVE-016: FGS loại microphone khởi chạy lúc người dùng bấm bắt đầu<br>C-3: dịch vụ micro chỉ khởi chạy khi app ở tiền cảnh |
| Interfaces | | IF-OS-FGS, IF-ASR-CONTROL, IF-ASR-TEXT, IF-AUDIO-FOCUS, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Then và Technical Feasibility — chỉ khi dùng SpeechRecognizer, ứng dụng tắt tiếng luồng media trong phiên và ghi giá trị gốc để khôi phục khi rời phiên (LD_LiveInterruption_UC_003); việc tắt tiếng luồng media có loại bỏ được beep trên từng OEM chưa kiểm; âm báo "Ting" và cảnh báo không đi qua luồng media (ASSUMPTION A-F10-016, Q-beh-F10-07).

#### 3.2.2.3 Edge Scenario
None. Ngưỡng 5 giây của việc vào LIVE là Acceptance Criteria của LD_LivePrecheck_UC_002_SC_ALTERNATE_003; điều kiện biên pin 30% thuộc LD_LivePrecheck_UC_001_SC_EDGE_001.

#### 3.2.2.4 Exception Scenario
##### 3.2.2.4.1 Refuse to Start the Microphone Service From the Background

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is not in the foreground |
| | When | The system detects that the start of the foreground microphone service is requested |
| | Then | The SW shall not start the foreground service of type microphone<br>The SW shall not start the ASR engine<br>The SW shall keep the session state PRECHECK<br>The SW shall display S09 with the start control enabled when the app returns to the foreground |
| Input Data | State | Session state = PRECHECK |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | The app is in the background (the user left the app after the tap) |
| | Data | Start requested while the app is not visible |
| Output Data | State | Session state = PRECHECK; foreground service = not started; ASR = stopped |
| | Audio | Microphone not used |
| | UI | On return: Screen = S09 (Checklist trước khi live); start control enabled |
| | Data | 0 foreground services started |
| Acceptance Criteria | | 1. The SW shall start 0 foreground services of type microphone while the app is not in the foreground.<br>2. The session state shall remain PRECHECK (not LIVE) after the refused start.<br>3. The SW shall enable the start control within 1 second after the app returns to the foreground. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Android không cho tạo FGS microphone khi app ở nền ("you cannot create a microphone foreground service while your app is in the background"); ứng dụng chỉ cần không gọi và giữ PRECHECK |
| Source reference | | C-3: dịch vụ micro chỉ được khởi chạy khi app đang ở tiền cảnh<br>FR-LIVE-016: FGS loại microphone khởi chạy lúc người dùng bấm Bắt đầu<br>RK-5: vi phạm chính sách Play về FGS (chỉ thông tin) |
| Interfaces | | IF-OS-FGS |

⚠️ Not yet confirmed (Q12): Then — nguồn chỉ nêu ràng buộc C-3; phản ứng (giữ PRECHECK, không vào LIVE) và thời hạn 1 giây khi quay lại tiền cảnh là giả định (ASSUMPTION A-F10-009, Q-beh-F10-03).

##### 3.2.2.4.2 Stay in PRECHECK When No ASR Engine Can Start

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LivePrecheck_UC_002_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The microphone permission is granted <br>AND The pre-live checklist has no failed item <br>AND The app is in the foreground <br>AND No ASR engine is available |
| | When | The user taps "Bắt đầu Live" on S09 |
| | Then | The SW shall keep the session state PRECHECK<br>The SW shall display the message that speech recognition cannot start on this device<br>The SW shall offer the user to continue with the fixed-pace scroll mode<br>The SW shall not use any network recognition |
| Input Data | State | Session state = PRECHECK |
| | Audio | isOnDeviceRecognitionAvailable = false; model files of the offline model engine absent |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Network = available or unavailable (not used for recognition) |
| Output Data | State | Session state = PRECHECK; foreground service = not started; ASR = stopped |
| | Audio | Microphone not used |
| | UI | Message displayed on S09; the offer of the fixed-pace scroll mode displayed |
| | Data | 0 network requests sent for recognition |
| Acceptance Criteria | | 1. The SW shall start 0 ASR engines when no engine is available.<br>2. The session state shall remain PRECHECK after the tap.<br>3. The SW shall send 0 network requests for speech recognition. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_ALTERNATE_004 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — việc không có engine được phát hiện lúc chạy; chế độ cuộn đều WPM không cần ASR |
| Source reference | | G4: không có on-device thì chuyển engine<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline<br>FR-LIVE-004: Fallback cuộn đều theo WPM khi không dùng được ASR (chỉ trích) |
| Interfaces | | IF-ASR-CONTROL, IF-OS-FGS |

⚠️ Not yet confirmed (Q10): Then — nếu không engine nào chạy được, phiên giữ PRECHECK và đề nghị chế độ cuộn đều; việc vào FALLBACK sau đó thuộc LiveTeleprompter (ASSUMPTION A-F10-008, Q-spec-F10-06).

## 3.3 LiveInterruption
Description: Xử lý gián đoạn trong phiên LIVE (cuộc gọi đến, mất audio focus, rút/cắm tai nghe, micro bị app khác chiếm): chuyển PAUSED_INTERRUPTED, đồng hồ vẫn chạy, banner "Mất micro"; tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại hoặc sau lỗi ASR; khi rời phiên khôi phục mọi âm lượng/chế độ âm thanh đã đổi. Việc vào FALLBACK khi ASR lỗi ≥3 lần trong 60 giây thuộc LiveTeleprompter.

### 3.3.1 LiveInterruption – Pause on Audio Interruption
ID: LD_LiveInterruption_UC_001<br>
Description: The SW shall move the session from LIVE to PAUSED_INTERRUPTED and shall show the banner "Mất micro" when an incoming call, an audio focus loss, a headset change or a microphone taken by another app interrupts the microphone, while the director clock keeps running.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Pause When the Microphone Is Lost

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that the microphone is no longer available to the app because of an incoming call, an audio focus loss or a microphone taken by another app |
| | Then | The SW shall set the session state to PAUSED_INTERRUPTED<br>The SW shall display the banner "Mất micro" on S10<br>The SW shall keep the director clock running<br>The SW shall stop the delivery of ASR text<br>The SW shall notify the Guardian and the teleprompter that the session state is PAUSED_INTERRUPTED<br>The SW shall detect the interruption only from the signals of the operating system |
| Input Data | State | Session state = LIVE; elapsed time = 10 minutes 00 seconds |
| | Audio | ASR delivering text; an incoming call starts and the microphone is taken by the phone call |
| | UI | Screen = S10 (Live Mode) |
| | Data | Foreground service microphone = running |
| Output Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | ASR not delivering text; microphone not available to the app |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Elapsed time keeps counting (10:00 → 10:30 after 30 seconds); 0 items of data read from the TikTok, Shopee or Facebook app |
| Acceptance Criteria | | 1. The session state shall be PAUSED_INTERRUPTED within 1 second after the interruption is detected.<br>2. The banner "Mất micro" shall be displayed for as long as the session state is PAUSED_INTERRUPTED.<br>3. The elapsed time shall advance by 30 seconds (tolerance ±1 second) over a 30-second interruption.<br>4. The SW shall read 0 items of data of the TikTok, Shopee and Facebook apps; it shall use only the audio focus and microphone availability signals of the operating system. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — thay đổi audio focus, trạng thái cuộc gọi và việc micro bị client khác chiếm là tín hiệu của hệ điều hành; FGS vẫn chạy khi mất micro |
| Source reference | | FR-LIVE-014: cuộc gọi đến, mất audio focus, rút/cắm tai nghe, hoặc micro bị app khác chiếm → PAUSED_INTERRUPTED; đồng hồ vẫn chạy; banner "Mất micro"<br>§5.2: LIVE → PAUSED_INTERRUPTED khi cuộc gọi/mất mic<br>C-4: không đọc dữ liệu từ app TikTok/Shopee/Facebook trên cùng thiết bị |
| Interfaces | | IF-AUDIO-FOCUS, IF-ASR-TEXT, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q13): Then và Acceptance Criteria 1 — ngưỡng 1 giây để vào PAUSED_INTERRUPTED là số của agent (nguồn chỉ nêu ≤2 giây cho việc khởi động lại ASR); việc xử lý gián đoạn chỉ áp dụng khi ASR đang chạy (LIVE), ở FALLBACK không có ASR nên không có gì để tạm dừng (ASSUMPTION A-F10-012, Q-beh-F10-04).

Business Rule: C-4 là ràng buộc cấm đã nêu ở mục 2.2 (Out of Scope): khi micro bị app sàn chiếm, ứng dụng chỉ biết "micro không còn" qua hệ điều hành và không đọc nội dung hay trạng thái của app đó (kiểm bằng Inspection khai báo quyền). Guardian tạm dừng ở PAUSED_INTERRUPTED theo LiveGuardian (không báo, không nhắc, không ghi sự kiện).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Pause When the Headset Is Plugged In or Unplugged

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that the headset connection changes (the headset is plugged in or unplugged) |
| | Then | The SW shall set the session state to PAUSED_INTERRUPTED<br>The SW shall display the banner "Mất micro" on S10<br>The SW shall keep the director clock running<br>The SW shall stop the delivery of ASR text until the ASR is restarted on the new audio input |
| Input Data | State | Session state = LIVE |
| | Audio | ASR delivering text; the headset used as the audio input is unplugged (the plug-in case behaves the same) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Audio input before the event = headset; audio input after the event = built-in microphone |
| Output Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | ASR not delivering text until the restart on the new input |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Elapsed time keeps counting |
| Acceptance Criteria | | 1. The session state shall be PAUSED_INTERRUPTED within 1 second after each headset plug-in or unplug event.<br>2. The elapsed time shall keep advancing (tolerance ±1 second) while the session state is PAUSED_INTERRUPTED.<br>3. The SW shall restart the ASR on the new audio input within 2 seconds, as in LD_LiveInterruption_UC_002_SC_MAIN_001. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — rút/cắm tai nghe và đổi thiết bị âm thanh vào là sự kiện của hệ điều hành; nguồn vào mới sẵn sàng ngay nên việc phục hồi diễn ra liền sau đó |
| Source reference | | FR-LIVE-014: rút/cắm tai nghe → PAUSED_INTERRUPTED; đồng hồ vẫn chạy; banner "Mất micro"<br>§6: app PHẢI cho chọn nguồn vào (micro tích hợp hoặc micro cài áo có dây/BT) |
| Interfaces | | IF-AUDIO-FOCUS, IF-MIC-AUDIO, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q13): Then — rút/cắm tai nghe đổi nguồn vào âm thanh nên ASR phải khởi động lại trên nguồn mới; việc tạm dừng ngắn rồi phục hồi là cách hiểu của agent (ASSUMPTION A-F10-012, Q-beh-F10-04).

#### 3.3.1.3 Edge Scenario
None. UC này không có ngưỡng biên riêng: các số 1 giây và 30 giây là Acceptance Criteria của từng scenario; ngưỡng 2 giây của việc khởi động lại ASR thuộc LD_LiveInterruption_UC_002.

#### 3.3.1.4 Exception Scenario
None. Đã rà lần lượt: SW — gián đoạn là sự kiện được xử lý chứ không phải lỗi của SW; trạng thái phiên — ngoài LIVE không có ASR để tạm dừng (FALLBACK không dùng ASR, PRECHECK chưa có FGS, ENDED đã dừng); dịch vụ ngoài — lỗi và hết hạn của engine ASR thuộc LD_LiveInterruption_UC_002_SC_ALTERNATE_001 và LD_LiveInterruption_UC_002_SC_EXCEPTION_001; phần cứng — mất micro/rút tai nghe chính là trigger của UC này, còn thu hồi quyền micro làm hệ điều hành dừng tiến trình nên thuộc LD_LiveCheckpoint_UC_002.

### 3.3.2 LiveInterruption – Recover ASR After Interruption or ASR Error
ID: LD_LiveInterruption_UC_002<br>
Description: The SW shall restart the ASR engine within 2 seconds when the lost microphone resource returns or after a recoverable ASR error, and shall return the session to LIVE, so that ASR is inactive for no more than 1% of a session.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Restart ASR Within 2 Seconds When the Resource Returns

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_INTERRUPTED state |
| | When | The system detects that the microphone is available to the app again (the call ended, the audio focus was regained, the microphone was released by the other app, or the new audio input is ready) |
| | Then | The SW shall restart the ASR engine<br>The SW shall set the session state to LIVE<br>The SW shall remove the banner "Mất micro"<br>The SW shall notify the Guardian and the teleprompter that the session state is LIVE<br>The SW shall not reset the director clock |
| Input Data | State | Session state = PAUSED_INTERRUPTED; elapsed time = 10 minutes 30 seconds |
| | Audio | ASR not delivering text; the microphone is available again |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Foreground service microphone = running; sentence position saved in memory |
| Output Data | State | Session state = LIVE; ASR = running |
| | Audio | ASR delivering partial/final text again |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" removed |
| | Data | Elapsed time continuous (no reset); 0 audio stored |
| Acceptance Criteria | | 1. The ASR shall be running and delivering text within 2 seconds after the microphone is available again.<br>2. The session state shall be LIVE and the banner "Mất micro" shall be removed within 2 seconds after the microphone is available again.<br>3. The elapsed time after the recovery shall differ by 1 second or less from the continuous count since the start of the session.<br>4. The SW shall store 0 bytes of the audio captured after the restart. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_001_SC_MAIN_001; LD_NFR_RELIABILITY_002 |
| Priority | | Critical |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — khi audio focus trở lại hoặc micro được nhả, việc tạo lại phiên nhận dạng và bắt đầu nghe là thao tác của engine ASR; thời hạn 2 giây được kiểm bằng chèn lỗi (LD_NFR_RELIABILITY_002) |
| Source reference | | FR-LIVE-014: tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại<br>NFR-REL-002: ASR tự phục hồi ≤2 giây sau lỗi/ngắt (kiểm thử chèn lỗi)<br>§5.2: PAUSED_INTERRUPTED → LIVE khi ASR phục hồi |
| Interfaces | | IF-AUDIO-FOCUS, IF-ASR-CONTROL, IF-ASR-TEXT, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q13): When — "tài nguyên trở lại" được hiểu là cuộc gọi kết thúc, audio focus được cấp lại, micro được nhả hoặc nguồn vào âm thanh mới sẵn sàng (ASSUMPTION A-F10-012, Q-beh-F10-04).

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Restart ASR After a Recoverable ASR Error

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system receives an error from the ASR engine |
| | Then | The SW shall restart the ASR engine<br>The SW shall keep the session state LIVE while fewer than 3 ASR errors occurred in the last 60 seconds<br>The SW shall count the error for the fallback rule of the teleprompter |
| Input Data | State | Session state = LIVE |
| | Audio | ASR error received (for example the platform recognizer ended after a pause of the speaker) |
| | UI | Screen = S10 (Live Mode) |
| | Data | ASR errors in the last 60 seconds = 1 |
| Output Data | State | Session state = LIVE; ASR = running again |
| | Audio | ASR delivering partial/final text again after the restart |
| | UI | Screen = S10 (Live Mode); no banner |
| | Data | ASR error count in the last 60 seconds = 1 |
| Acceptance Criteria | | 1. The ASR shall be running again within 2 seconds after the error is received.<br>2. The session state shall remain LIVE (0 state changes) while fewer than 3 ASR errors occurred in the last 60 seconds.<br>3. The ASR shall be inactive for no more than 1% of the session time, as in LD_NFR_RELIABILITY_001. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_NFR_RELIABILITY_002; LD_NFR_RELIABILITY_001 |
| Priority | | Critical |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — SpeechRecognizer có thời gian chờ ngắn khi người nói ngừng (README speech_to_text nêu ≤5 giây) nên cần vòng tự khởi động lại; engine mô hình offline báo lỗi qua `onError(code)` |
| Source reference | | NFR-REL-002: ASR tự phục hồi ≤2 giây sau lỗi/ngắt<br>G3: SpeechRecognizer nghe liên tục rủi ro cao; lớp AsrEngine và vòng tự khởi động lại<br>FR-LIVE-004: tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây (chỉ trích)<br>NFR-REL-001: ASR không hoạt động ≤1% thời gian |
| Interfaces | | IF-ASR-CONTROL, IF-ASR-TEXT |

⚠️ Not yet confirmed (Q14): Then — kết thúc phiên nhận dạng do người nói ngừng cũng được tính là lỗi ASR cần khởi động lại; việc đếm lỗi để vào FALLBACK thuộc LiveTeleprompter (ASSUMPTION A-F10-015, Q-beh-F10-05).

#### 3.3.2.3 Edge Scenario
##### 3.3.2.3.1 Stay Paused Until the Last Lost Resource Returns

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_INTERRUPTED state <br>AND Two interruptions are active at the same time |
| | When | The system detects that one of the two lost resources returns |
| | Then | The SW shall keep the session state PAUSED_INTERRUPTED<br>The SW shall keep the banner "Mất micro" displayed<br>The SW shall not restart the ASR engine |
| Input Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | The call has ended; the microphone is still held by another app |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Lost resources = 2; returned resources = 1 |
| Output Data | State | Session state = PAUSED_INTERRUPTED; ASR = stopped |
| | Audio | ASR not delivering text |
| | UI | Banner "Mất micro" displayed |
| | Data | Lost resources = 1; elapsed time keeps counting |
| Acceptance Criteria | | 1. The SW shall make 0 ASR restart attempts while at least 1 lost resource has not returned.<br>2. The SW shall restart the ASR within 2 seconds after the last lost resource returns. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_001_SC_MAIN_001; LD_LiveInterruption_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — mỗi nguồn gián đoạn có sự kiện riêng của hệ điều hành nên có thể đếm số tài nguyên còn mất |
| Source reference | | FR-LIVE-014: tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại |
| Interfaces | | IF-AUDIO-FOCUS, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q13): Then — khi hai gián đoạn chồng nhau, phiên chỉ phục hồi khi tài nguyên cuối cùng trở lại (ASSUMPTION A-F10-012, Q-beh-F10-04).

#### 3.3.2.4 Exception Scenario
##### 3.3.2.4.1 Keep Paused and Retry When the ASR Restart Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_INTERRUPTED state <br>AND The microphone is available to the app again |
| | When | The system detects that the ASR engine fails to start |
| | Then | The SW shall keep the session state PAUSED_INTERRUPTED<br>The SW shall keep the banner "Mất micro" displayed<br>The SW shall retry the start of the ASR engine every 2 seconds<br>The SW shall write one technical log entry for each failed start<br>The SW shall propose the fixed-pace scroll mode after 3 failed starts within 60 seconds |
| Input Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | The microphone is available but the engine start fails |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Failed starts in the last 60 seconds = 1 |
| Output Data | State | Session state = PAUSED_INTERRUPTED; ASR = stopped, retrying |
| | Audio | ASR not delivering text |
| | UI | Banner "Mất micro" displayed; after the third failure the proposal of the fixed-pace scroll mode displayed |
| | Data | One technical log entry written per failed start (kept 30 days) |
| Acceptance Criteria | | 1. The SW shall retry the start of the ASR every 2 seconds while the start fails.<br>2. The SW shall write exactly 1 technical log entry per failed start.<br>3. The SW shall display the proposal of the fixed-pace scroll mode after 3 failed starts within 60 seconds.<br>4. The session state shall not become LIVE while the ASR is not running. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi khởi động engine báo qua `onError(code)` hoặc ngoại lệ khi tạo phiên; có thể thử lại theo chu kỳ |
| Source reference | | FR-LIVE-014: tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại<br>FR-LIVE-004: tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây<br>§7.2: log kỹ thuật lưu 30 ngày |
| Interfaces | | IF-ASR-CONTROL, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q15): Then — chu kỳ thử lại 2 giây và việc đề xuất cuộn đều sau 3 lần lỗi trong 60 giây (theo FR-LIVE-004) là giả định; §5.2 không có đường PAUSED_INTERRUPTED → FALLBACK nên phiên vẫn ở PAUSED_INTERRUPTED (ASSUMPTION A-F10-014, Q-beh-F10-06).

### 3.3.3 LiveInterruption – Restore Audio Settings When Leaving the Session
ID: LD_LiveInterruption_UC_003<br>
Description: The SW shall restore every volume and audio mode that it changed during the session to the values recorded before the change when the session is left, including after the process was killed.

#### 3.3.3.1 Main Scenario
##### 3.3.3.1.1 Restore Volume and Audio Mode When the Session Ends

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The SW changed the audio settings |
| | When | The system detects that the session state changes to ENDED |
| | Then | The SW shall restore the media stream volume to the value recorded before the session<br>The SW shall restore the audio mode and every other audio setting that the SW changed<br>The SW shall delete the recorded original values after the restoration |
| Input Data | State | Session state = LIVE |
| | Audio | Media stream volume = 0 (muted by the SW during the session to suppress the recognizer beep); recorded original media volume = 9 of 15 |
| | UI | Screen = S10 (Live Mode) |
| | Data | Original audio values recorded in the local database at the start of the session (see LD_LivePrecheck_UC_002_SC_ALTERNATE_005) |
| Output Data | State | Session state = ENDED |
| | Audio | Media stream volume = 9 of 15; audio mode = the mode before the session |
| | UI | Unchanged — no audio-related message displayed |
| | Data | Recorded original values deleted |
| Acceptance Criteria | | 1. The media stream volume shall equal the recorded original value (9 of 15, difference 0 steps) within 1 second after the session state becomes ENDED.<br>2. The SW shall leave 0 audio settings (volume of each stream, audio mode) different from the values before the session.<br>3. The SW shall delete 100% of the recorded original values after the restoration. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_ALTERNATE_005; LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — âm lượng luồng media và chế độ âm thanh đọc/ghi được qua AudioManager; giá trị gốc được lưu cục bộ lúc bắt đầu |
| Source reference | | FR-LIVE-014: khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi<br>G2: nếu dùng SpeechRecognizer thì tắt tiếng media trong phiên và PHẢI khôi phục âm lượng khi thoát (FR-LIVE-014) |
| Interfaces | | IF-AUDIO-FOCUS, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Then và Input Audio — G2 nêu việc tắt tiếng media khi dùng SpeechRecognizer nhưng không nêu cụ thể "mọi âm lượng/chế độ âm thanh đã đổi"; agent giả định ứng dụng ghi giá trị gốc lúc bắt đầu phiên và khôi phục mọi giá trị đã đổi khi phiên sang ENDED; ví dụ 9/15 là giá trị minh họa (ASSUMPTION A-F10-016, Q-beh-F10-07).

Business Rule: Chuyển sang ENDED do LD_LiveSessionEnd_UC_001 phát; chức năng này chỉ mô tả việc khôi phục. Engine mô hình offline không đổi âm lượng nên không có gì cần khôi phục (xem LD_LivePrecheck_UC_002_SC_ALTERNATE_003).

#### 3.3.3.2 Alternate Scenario
None. Không có biến thể hợp lệ nào khác: engine mô hình offline không đổi âm lượng/chế độ âm thanh (Acceptance Criteria 3 của LD_LivePrecheck_UC_002_SC_ALTERNATE_003) nên không có việc khôi phục riêng.

#### 3.3.3.3 Edge Scenario
None. UC này không có ngưỡng biên: yêu cầu là khôi phục đúng giá trị đã ghi (sai lệch 0 bước).

#### 3.3.3.4 Exception Scenario
##### 3.3.3.4.1 Restore Audio Settings After the Process Was Killed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveInterruption_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in RECOVERABLE state <br>AND The audio settings changed by the SW were not restored |
| | When | The user opens the app after the crash |
| | Then | The SW shall restore the media stream volume and the audio mode recorded before the session<br>The SW shall restore them before it displays the offer "Tiếp tục phiên"<br>The SW shall apply the muting again only after the user chooses "Tiếp tục phiên" |
| Input Data | State | Session state = RECOVERABLE |
| | Audio | Media stream volume = 0 left by the process that was killed; recorded original media volume = 9 of 15 |
| | UI | The app starts; the offer "Tiếp tục phiên" not yet displayed |
| | Data | Original audio values stored in the local database |
| Output Data | State | Session state = RECOVERABLE |
| | Audio | Media stream volume = 9 of 15; audio mode = the mode before the session |
| | UI | The offer "Tiếp tục phiên" displayed after the restoration |
| | Data | Original values kept until the session ends or is declined |
| Acceptance Criteria | | 1. The media stream volume shall equal the recorded original value (difference 0 steps) within 2 seconds after the app is opened.<br>2. The SW shall display the offer "Tiếp tục phiên" only after the restoration is complete.<br>3. The SW shall leave 0 audio settings different from the values before the session after the restoration. |
| Verification | | Test |
| Dependency | | LD_LiveInterruption_UC_003_SC_MAIN_001; LD_LiveCheckpoint_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — hệ điều hành giữ âm lượng đã đổi sau khi tiến trình bị dừng; giá trị gốc nằm trong cơ sở dữ liệu cục bộ nên đọc lại được lúc mở app |
| Source reference | | FR-LIVE-014: khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi<br>FR-LIVE-015: mở lại sau crash thì đề nghị "Tiếp tục phiên" |
| Interfaces | | IF-AUDIO-FOCUS, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Then — crash là một cách rời phiên không có bước kết thúc nên giá trị gốc được lưu riêng trong cơ sở dữ liệu lúc bắt đầu phiên và khôi phục khi mở lại app, trước đề nghị "Tiếp tục phiên"; âm tắt được áp dụng lại khi tiếp tục (ASSUMPTION A-F10-016, Q-beh-F10-07).

## 3.4 LiveCheckpoint
Description: Lưu checkpoint mỗi 5 giây vào SQLite (vị trí câu, thời gian, bộ đếm vi phạm) và khôi phục phiên sau crash: phiên LIVE bị crash chuyển RECOVERABLE và khi mở lại ứng dụng đề nghị "Tiếp tục phiên". Checkpoint không chứa âm thanh và không chứa transcript (BR-004).

### 3.4.1 LiveCheckpoint – Save Session Checkpoint
ID: LD_LiveCheckpoint_UC_001<br>
Description: The SW shall write a checkpoint of the running session to the local database every 5 seconds, containing the sentence position, the elapsed time and the violation counters.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Write the Checkpoint Every 5 Seconds

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that 5 seconds have elapsed since the last checkpoint |
| | Then | The SW shall write one checkpoint to the local database<br>The SW shall store in the checkpoint the current sentence position, the elapsed time and the violation counters<br>The SW shall keep only the latest checkpoint of the session |
| Input Data | State | Session state = LIVE |
| | Audio | ASR delivering text; no audio is read for the checkpoint |
| | UI | Screen = S10 (Live Mode) |
| | Data | Sentence position = 12; elapsed time = 600 seconds; violation counters = severity 1: 0, severity 2: 1, severity 3: 2 |
| Output Data | State | Session state = LIVE |
| | Audio | Unchanged — ASR keeps delivering text |
| | UI | Unchanged — no visible change on S10 |
| | Data | One checkpoint stored (sentence position 12, elapsed time 600 seconds, counters 0/1/2); the previous checkpoint replaced; 0 audio and 0 transcript stored |
| Acceptance Criteria | | 1. The SW shall write a checkpoint every 5 seconds (tolerance ±1 second) while the session state is LIVE.<br>2. Each checkpoint shall contain the sentence position, the elapsed time in seconds and the 3 violation counters (severity 1, 2 and 3).<br>3. The SW shall keep exactly 1 checkpoint per session after each write.<br>4. The checkpoint shall contain 0 bytes of audio and 0 characters of transcript. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_Teleprompter_UC_001_SC_MAIN_001; LD_GuardianAlert_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi một dòng nhỏ vào Room mỗi 5 giây là thao tác cục bộ, không cần mạng |
| Source reference | | FR-LIVE-015: checkpoint mỗi 5 giây (vị trí câu, thời gian, bộ đếm vi phạm) vào SQLite<br>BR-004: không lưu âm thanh dưới mọi hình thức<br>§7.2: âm thanh không bao giờ lưu |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then và Acceptance Criteria 1–3 — dung sai ±1 giây, việc chỉ giữ checkpoint mới nhất và "bộ đếm vi phạm" là 3 bộ đếm theo severity là giả định; nguồn chỉ nêu ba nhóm dữ liệu và chu kỳ 5 giây (ASSUMPTION A-F10-017, Q-spec-F10-09).

Business Rule: Checkpoint không ghi lại nội dung đã nói nên giữ nguyên chế độ riêng tư mặc định BẬT (FR-SET-002) và BR-004; `violation_events` và `mandatory_events` được Guardian ghi ngay khi phát sinh nên không phụ thuộc chu kỳ 5 giây.

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Keep Writing Checkpoints While the Session Is Paused

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PAUSED_INTERRUPTED state |
| | When | The system detects that 5 seconds have elapsed since the last checkpoint |
| | Then | The SW shall write one checkpoint to the local database<br>The SW shall store in the checkpoint the session state PAUSED_INTERRUPTED, the sentence position, the elapsed time and the violation counters |
| Input Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | ASR not delivering text |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Sentence position = 12; elapsed time = 615 seconds; violation counters = 0/1/2 |
| Output Data | State | Session state = PAUSED_INTERRUPTED |
| | Audio | Unchanged — ASR not delivering text |
| | UI | Unchanged — banner "Mất micro" displayed |
| | Data | One checkpoint stored with session state PAUSED_INTERRUPTED and elapsed time 615 seconds |
| Acceptance Criteria | | 1. The SW shall write a checkpoint every 5 seconds (tolerance ±1 second) while the session state is PAUSED_INTERRUPTED, PAUSED_MANUAL or FALLBACK.<br>2. The elapsed time stored in the checkpoint shall keep increasing while the session is paused, because the director clock keeps running. |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_001_SC_MAIN_001; LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — chu kỳ ghi độc lập với việc ASR có chạy hay không |
| Source reference | | FR-LIVE-015: checkpoint mỗi 5 giây vào SQLite<br>FR-LIVE-014: đồng hồ vẫn chạy khi PAUSED_INTERRUPTED |
| Interfaces | | IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q17): Then — nguồn chỉ nêu RECOVERABLE sau crash ở LIVE; agent giả định checkpoint cũng được ghi khi PAUSED_MANUAL, PAUSED_INTERRUPTED và FALLBACK để crash ở các trạng thái đó vẫn khôi phục được, và phiên luôn khôi phục về LIVE (ASSUMPTION A-F10-018, Q-beh-F10-08).

#### 3.4.1.3 Edge Scenario
None. UC này không có ngưỡng biên ngoài chu kỳ 5 giây, đã nằm ở Acceptance Criteria của LD_LiveCheckpoint_UC_001_SC_MAIN_001.

#### 3.4.1.4 Exception Scenario
##### 3.4.1.4.1 Continue the Session When the Checkpoint Cannot Be Written

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the local database cannot be written |
| | When | The system detects that 5 seconds have elapsed since the last checkpoint |
| | Then | The SW shall keep the session state LIVE<br>The SW shall not interrupt the ASR, the Guardian and the teleprompter<br>The SW shall write one technical log entry<br>The SW shall try to write the checkpoint again after the next 5 seconds |
| Input Data | State | Session state = LIVE |
| | Audio | ASR delivering text |
| | UI | Screen = S10 (Live Mode) |
| | Data | Local database not writable (for example the internal storage is full) |
| Output Data | State | Session state = LIVE |
| | Audio | Unchanged — ASR keeps delivering text |
| | UI | Unchanged — no banner and no interruption on S10 |
| | Data | No checkpoint written; one technical log entry written (kept 30 days) |
| Acceptance Criteria | | 1. The session state shall remain LIVE (0 state changes) when a checkpoint write fails.<br>2. The SW shall write exactly 1 technical log entry per failed checkpoint write and keep it for 30 days.<br>3. The SW shall try to write the next checkpoint 5 seconds (tolerance ±1 second) after the failed write. |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi ghi Room (ví dụ hết bộ nhớ trong) bắt được trên Android; phiên không phụ thuộc việc ghi thành công |
| Source reference | | FR-LIVE-015: checkpoint mỗi 5 giây vào SQLite<br>§7.2: log kỹ thuật lưu 30 ngày |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q18): Then — khi ghi checkpoint thất bại, phiên vẫn chạy, ghi 1 dòng log kỹ thuật (30 ngày theo §7.2) và thử lại ở chu kỳ kế (ASSUMPTION A-F10-019, Q-beh-F10-09).

### 3.4.2 LiveCheckpoint – Recover Session After a Crash
ID: LD_LiveCheckpoint_UC_002<br>
Description: The SW shall set a crashed LIVE session to RECOVERABLE, shall offer "Tiếp tục phiên" when the app is opened again and shall restore the sentence position, the elapsed time and the violation counters from the last checkpoint when the user resumes.

#### 3.4.2.1 Main Scenario
##### 3.4.2.1.1 Offer "Tiếp tục phiên" After a Crash

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The process of the app ended while the session state was LIVE and at least 1 checkpoint is stored |
| | When | The user opens the app after the crash |
| | Then | The SW shall set the session state to RECOVERABLE<br>The SW shall display the offer "Tiếp tục phiên" for the session<br>The SW shall not start the foreground service and not start the ASR engine before the user chooses |
| Input Data | State | Session state = LIVE (stored before the crash) |
| | Audio | Microphone not used; ASR stopped |
| | UI | The app is opened; Screen = S03 (Danh sách phiên) |
| | Data | Last checkpoint stored: sentence position 12, elapsed time 625 seconds, counters 0/1/2 |
| Output Data | State | Session state = RECOVERABLE |
| | Audio | Microphone not used |
| | UI | Screen = S03 (Danh sách phiên) with the offer "Tiếp tục phiên" showing the title of the session and the elapsed time 10:25 |
| | Data | Last checkpoint kept unchanged |
| Acceptance Criteria | | 1. The SW shall display the offer "Tiếp tục phiên" on the first screen after the app is opened, for 100% of the sessions that crashed in LIVE with at least 1 checkpoint.<br>2. The SW shall start 0 foreground services and 0 ASR engines before the user chooses.<br>3. The offer shall show the elapsed time of the last checkpoint (10:25 in this scenario). |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — phiên có trạng thái LIVE được lưu mà chưa có kết thúc thì nhận biết được lúc mở lại; checkpoint nằm trong Room |
| Source reference | | FR-LIVE-015: mở lại sau crash thì đề nghị "Tiếp tục phiên"<br>§5.2: LIVE → RECOVERABLE khi crash |
| Interfaces | | IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q19): Output UI — nguồn không nêu màn hình hiển thị đề nghị; agent giả định hộp đề nghị hiện trên S03 (màn hình đầu tiên khi mở app) và liệt kê tên phiên cùng thời gian của checkpoint (ASSUMPTION A-F10-020, Q-beh-F10-10).

Business Rule: Crash gồm cả việc hệ điều hành dừng tiến trình (ví dụ OEM diệt tiến trình, thu hồi quyền); RK-4 chỉ là thông tin (Deferred-Risk).

#### 3.4.2.2 Alternate Scenario
##### 3.4.2.2.1 Resume the Session From the Checkpoint

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in RECOVERABLE state <br>AND The microphone permission is granted <br>AND The app is in the foreground |
| | When | The user taps "Tiếp tục phiên" |
| | Then | The SW shall restore the sentence position, the elapsed time and the violation counters from the last checkpoint<br>The SW shall restore the stored mandatory-phrase events with status said of the session for the Guardian<br>The SW shall start the foreground service of type microphone<br>The SW shall start the ASR engine<br>The SW shall set the session state to LIVE and display S10 (Live Mode) |
| Input Data | State | Session state = RECOVERABLE |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | Screen = S03 (Danh sách phiên) with the offer "Tiếp tục phiên" |
| | Data | Last checkpoint: sentence position 12, elapsed time 625 seconds, counters 0/1/2; 40 seconds passed since the checkpoint was written |
| Output Data | State | Session state = LIVE; foreground service microphone = running; ASR = running |
| | Audio | The ASR engine captures the microphone input; the audio stays in RAM only |
| | UI | Screen = S10 (Live Mode) at sentence 12; screen kept awake |
| | Data | Violation counters = 0/1/2; elapsed time = 665 seconds (625 + 40); 0 audio stored |
| Acceptance Criteria | | 1. The restored sentence position shall equal the last checkpoint position (difference 0 sentences).<br>2. The restored violation counters shall equal the checkpoint values (3 of 3 counters equal).<br>3. The restored elapsed time shall equal the checkpoint elapsed time plus the real time passed since the checkpoint (tolerance ±1 second).<br>4. The ASR shall be running within 5 seconds after the user taps "Tiếp tục phiên".<br>5. Exactly 1 foreground service of type microphone shall be running after the resume. |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_002_SC_MAIN_001; LD_Teleprompter_UC_001_SC_EXCEPTION_001; LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004; LD_DirectorClock_UC_001_SC_ALTERNATE_002; LD_NFR_PERFORMANCE_003 |
| Priority | | Critical |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — thao tác bấm ở tiền cảnh cho phép khởi chạy lại FGS microphone (C-3); vị trí câu, thời gian và bộ đếm nằm trong checkpoint |
| Source reference | | FR-LIVE-015: mở lại sau crash thì đề nghị "Tiếp tục phiên"<br>§5.2: RECOVERABLE → LIVE khi "Tiếp tục phiên"<br>FR-LIVE-016: FGS loại microphone khởi chạy lúc người dùng bấm<br>C-3: dịch vụ micro chỉ khởi chạy khi app ở tiền cảnh |
| Interfaces | | IF-LOCALDB, IF-OS-FGS, IF-ASR-CONTROL, IF-ASR-TEXT, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q19): Then và Acceptance Criteria 3 — thời gian đã trôi qua tính theo đồng hồ thật (phiên live bên ngoài vẫn tiếp diễn trong lúc app chết) nên cộng thời gian kể từ checkpoint; lịch sử câu bắt buộc dựng lại từ sự kiện `said` đã lưu theo A-F08-008 của LiveGuardian (ASSUMPTION A-F10-020, Q-beh-F10-10).

##### 3.4.2.2.2 Decline to Resume and End the Session

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in RECOVERABLE state |
| | When | The user declines to resume the session |
| | Then | The SW shall set the session state to ENDED<br>The SW shall store the elapsed time of the last checkpoint as the actual duration of the session<br>The SW shall delete the checkpoint of the session |
| Input Data | State | Session state = RECOVERABLE |
| | Audio | Microphone not used |
| | UI | Screen = S03 (Danh sách phiên) with the offer "Tiếp tục phiên" |
| | Data | Last checkpoint: elapsed time 625 seconds, counters 0/1/2 |
| Output Data | State | Session state = ENDED |
| | Audio | Microphone not used |
| | UI | The offer closed; Screen = S03 (Danh sách phiên) |
| | Data | actual_seconds = 625 stored; ended_at stored; checkpoint deleted |
| Acceptance Criteria | | 1. The SW shall store actual_seconds equal to the elapsed time of the last checkpoint (625 seconds in this scenario).<br>2. The SW shall delete 100% of the checkpoints of the session after the user declines.<br>3. The SW shall start 0 foreground services and 0 ASR engines. |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — thao tác chỉ đọc checkpoint cuối và cập nhật dòng `live_sessions` |
| Source reference | | FR-LIVE-015: đề nghị "Tiếp tục phiên"<br>§7.1: live_sessions có ended_at, actual_seconds |
| Interfaces | | IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Then — §5.2 chỉ có RECOVERABLE → LIVE; agent giả định người dùng có thể từ chối và phiên → ENDED với dữ liệu của checkpoint cuối; nhãn của lựa chọn từ chối không có trong nguồn (ASSUMPTION A-F10-002, Q-spec-F10-02).

#### 3.4.2.3 Edge Scenario
##### 3.4.2.3.1 Crash Before the First Checkpoint

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The process of the app ended while the session state was LIVE and no checkpoint is stored |
| | When | The user opens the app after the crash |
| | Then | The SW shall not display the offer "Tiếp tục phiên"<br>The SW shall set the session state to READY |
| Input Data | State | Session state = LIVE (stored before the crash, less than 5 seconds after the start) |
| | Audio | Microphone not used |
| | UI | The app is opened; Screen = S03 (Danh sách phiên) |
| | Data | Checkpoints stored = 0 |
| Output Data | State | Session state = READY |
| | Audio | Microphone not used |
| | UI | Screen = S03 (Danh sách phiên); no offer displayed |
| | Data | Checkpoints stored = 0 |
| Acceptance Criteria | | 1. The SW shall display 0 offers "Tiếp tục phiên" when no checkpoint is stored.<br>2. The session state shall be READY after the app is opened. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — việc có hay không có checkpoint kiểm được trong Room lúc mở app |
| Source reference | | FR-LIVE-015: checkpoint mỗi 5 giây (crash trong 5 giây đầu chưa có checkpoint) |
| Interfaces | | IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Then — không có checkpoint thì không đề nghị khôi phục và phiên quay về READY để bắt đầu lại; nguồn không nêu (ASSUMPTION A-F10-002, Q-spec-F10-02).

#### 3.4.2.4 Exception Scenario
##### 3.4.2.4.1 Block the Resume When the Microphone Permission Is Missing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in RECOVERABLE state <br>AND The microphone permission is not granted |
| | When | The user taps "Tiếp tục phiên" |
| | Then | The SW shall keep the session state RECOVERABLE<br>The SW shall request the microphone permission<br>The SW shall not start the foreground service and not start the ASR engine |
| Input Data | State | Session state = RECOVERABLE |
| | Audio | Microphone permission = not granted (revoked in the system settings, which stopped the process) |
| | UI | Screen = S03 (Danh sách phiên) with the offer "Tiếp tục phiên" |
| | Data | Last checkpoint stored |
| Output Data | State | Session state = RECOVERABLE; foreground service = not started; ASR = stopped |
| | Audio | Microphone not used |
| | UI | The request of the microphone permission displayed; the offer "Tiếp tục phiên" still available |
| | Data | Last checkpoint kept unchanged |
| Acceptance Criteria | | 1. The SW shall start 0 foreground services and 0 ASR engines while the microphone permission is not granted.<br>2. The session state shall remain RECOVERABLE until the user taps "Tiếp tục phiên" again with the permission granted.<br>3. The SW shall keep 100% of the checkpoint data unchanged. |
| Verification | | Test |
| Dependency | | LD_LiveCheckpoint_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Recovery |
| Technical Feasibility | | FEASIBLE — thu hồi quyền micro trong cài đặt làm hệ điều hành dừng tiến trình; lúc mở lại quyền chưa có thì không thể khởi chạy FGS microphone |
| Source reference | | FR-LIVE-015: mở lại sau crash thì đề nghị "Tiếp tục phiên"<br>FR-LIVE-001: quyền micro<br>C-3: dịch vụ micro chỉ khởi chạy khi app ở tiền cảnh |
| Interfaces | | IF-OS-PERMISSION, IF-OS-FGS |

⚠️ Not yet confirmed (Q20): Then — nguồn không nêu việc tiếp tục khi quyền micro không còn; agent giả định phiên giữ RECOVERABLE và xin lại quyền (ASSUMPTION A-F10-021, Q-beh-F10-11).

## 3.5 LiveSessionEnd
Description: Kết thúc phiên LIVE (người dùng bấm "Kết thúc" hoặc hết hạn mức Free 30 phút) → ENDED, dừng ASR và FGS microphone, lưu thời lượng thực tế; rồi bàn giao phiên ENDED cho báo cáo để chuyển REPORTED. Việc khôi phục âm lượng khi sang ENDED mô tả ở LD_LiveInterruption_UC_003; nội dung báo cáo thuộc PostLiveReport.

### 3.5.1 LiveSessionEnd – End the LIVE Session
ID: LD_LiveSessionEnd_UC_001<br>
Description: The SW shall move the session to ENDED when the user ends the session or when the Free 30-minute limit is reached, shall stop the ASR and the foreground microphone service, and shall store the actual duration of the session.

#### 3.5.1.1 Main Scenario
##### 3.5.1.1.1 End the Session on User Request

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The user taps "Kết thúc" on S10 |
| | Then | The SW shall set the session state to ENDED<br>The SW shall stop the ASR engine<br>The SW shall stop the foreground service of type microphone<br>The SW shall release the keep-screen-on setting<br>The SW shall store the end time and the actual duration of the session<br>The SW shall delete the checkpoint of the session<br>The SW shall notify the Guardian, the teleprompter and the director clock that the session state is ENDED<br>The SW shall display S11 (Báo cáo) for the ended session |
| Input Data | State | Session state = LIVE; elapsed time = 3600 seconds |
| | Audio | ASR running; microphone captured by the app |
| | UI | Screen = S10 (Live Mode) |
| | Data | Foreground service microphone = running; checkpoint stored; entitlement = Free or Pro |
| Output Data | State | Session state = ENDED; ASR = stopped; foreground service = stopped |
| | Audio | Microphone released; 0 bytes of audio stored |
| | UI | Screen = S11 (Báo cáo); screen no longer forced awake |
| | Data | ended_at stored; actual_seconds = 3600 stored in live_sessions; checkpoint deleted |
| Acceptance Criteria | | 1. The session state shall be ENDED and the ASR and the foreground service shall be stopped within 2 seconds after the user taps "Kết thúc".<br>2. Exactly 0 foreground services of type microphone shall be running after the session state becomes ENDED.<br>3. The stored actual_seconds shall equal the elapsed time at the tap (3600 seconds, tolerance ±1 second).<br>4. The SW shall delete 100% of the checkpoints of the session after the end.<br>5. The SW shall set the screen-on flag to cleared after the end (0 forced screen-on windows). |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_DirectorClock_UC_001_SC_ALTERNATE_002 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dừng FGS và thả cờ giữ sáng màn hình là thao tác chuẩn; ghi `ended_at`/`actual_seconds` là cập nhật một dòng Room |
| Source reference | | §5.2: LIVE → ENDED khi Kết thúc<br>§7.1: live_sessions có ended_at, actual_seconds<br>FR-LIVE-016: FGS microphone và giữ màn hình sáng suốt phiên (kết thúc khi phiên ENDED)<br>FR-LIVE-015: checkpoint chỉ phục vụ khôi phục khi crash |
| Interfaces | | IF-ASR-CONTROL, IF-OS-FGS, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q21): Then — nguồn chỉ nêu nhãn "Kết thúc" ở §5.2; agent giả định không có hộp xác nhận, thời hạn 2 giây để dừng ASR và FGS là số của agent và việc chuyển sang S11 theo luồng chính S10 → S11 (§5.1); nguy cơ bấm nhầm "Kết thúc" chưa được nguồn xử lý (ASSUMPTION A-F10-022, Q-beh-F10-12).

Business Rule: Khi phiên sang ENDED, Guardian dừng và ghi `missed` cho câu bắt buộc đã nhắc mà chưa nói (LiveGuardian); âm lượng/chế độ âm thanh được khôi phục theo LD_LiveInterruption_UC_003_SC_MAIN_001.

#### 3.5.1.2 Alternate Scenario
##### 3.5.1.2.1 End the Session at the Free 30-Minute Limit

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The user has the Free plan |
| | When | The system detects that the elapsed time of the session reaches 30 minutes |
| | Then | The SW shall set the session state to ENDED<br>The SW shall stop the ASR engine and the foreground service of type microphone<br>The SW shall display the notice that the Free limit of 30 minutes per session was reached<br>The SW shall store the end time and the actual duration of 30 minutes |
| Input Data | State | Session state = LIVE; elapsed time = 1799 seconds before the limit |
| | Audio | ASR running |
| | UI | Screen = S10 (Live Mode) |
| | Data | Entitlement = Free; limit = 30 minutes per session |
| Output Data | State | Session state = ENDED; ASR = stopped; foreground service = stopped |
| | Audio | Microphone released |
| | UI | Notice of the Free limit displayed; then Screen = S11 (Báo cáo) |
| | Data | actual_seconds = 1800 stored; ended_at stored; checkpoint deleted |
| Acceptance Criteria | | 1. The session state shall become ENDED when the elapsed time reaches 1800 seconds (tolerance ±1 second) and shall not become ENDED before 1799 seconds.<br>2. The stored actual_seconds shall be 1800 (tolerance ±1 second).<br>3. The ASR and the foreground service shall be stopped within 2 seconds after the limit is reached.<br>4. The SW shall display the notice of the Free limit (1 notice). |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thời gian đã trôi qua do đồng hồ đạo diễn cấp nên phát hiện mốc 30 phút không cần mạng; entitlement được cache offline |
| Source reference | | BR-003: Free 30 phút/phiên, Pro không giới hạn<br>§5.2: LIVE → ENDED khi hết quota Free (30')<br>§10.1: Free thời lượng/phiên 30 phút |
| Interfaces | | IF-ASR-CONTROL, IF-OS-FGS, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q22): Then và Acceptance Criteria 1 — "hết quota Free (30')" được hiểu là thời gian đã trôi qua tính từ lúc vào LIVE (kể cả lúc tạm dừng) chạm 30 phút; ứng dụng không cảnh báo trước và nội dung thông báo chưa có trong nguồn (ASSUMPTION A-F10-023, Q-spec-F10-10).

##### 3.5.1.2.2 Continue the Session Past 30 Minutes on the Pro Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The user has the Pro plan |
| | When | The system detects that the elapsed time of the session reaches 30 minutes |
| | Then | The SW shall keep the session state LIVE<br>The SW shall keep the ASR engine and the foreground service running<br>The SW shall display no notice of a session limit |
| Input Data | State | Session state = LIVE; elapsed time = 1799 seconds before the mark |
| | Audio | ASR running |
| | UI | Screen = S10 (Live Mode) |
| | Data | Entitlement = Pro (valid or within the 7-day offline cache) |
| Output Data | State | Session state = LIVE; ASR = running; foreground service = running |
| | Audio | Unchanged — ASR keeps delivering text |
| | UI | Screen = S10 (Live Mode); no limit notice; elapsed time shown beyond 30:00 |
| | Data | No end time stored; the session continues |
| Acceptance Criteria | | 1. The session state shall remain LIVE at an elapsed time of 31 minutes (0 state changes at 30 minutes).<br>2. The SW shall display 0 notices of a session limit for a Pro session. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — không có giới hạn thời lượng nên không có logic kết thúc tự động; entitlement Pro được cache offline tối đa 7 ngày |
| Source reference | | BR-003: Pro không giới hạn thời lượng/phiên<br>§10.1: Pro thời lượng/phiên không giới hạn<br>NFR-REL-001: phiên 120 phút (chỉ đạt với Pro) |
| Interfaces | | IF-SESSION-STATE |

#### 3.5.1.3 Edge Scenario
##### 3.5.1.3.1 Reach the Free Limit While the Session Is PAUSED_INTERRUPTED

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The session is in PAUSED_INTERRUPTED state <br>AND The user has the Free plan |
| | When | The system detects that the elapsed time of the session reaches 30 minutes |
| | Then | The SW shall set the session state to ENDED<br>The SW shall stop the foreground service of type microphone<br>The SW shall remove the banner "Mất micro"<br>The SW shall display the notice that the Free limit of 30 minutes per session was reached<br>The SW shall store the end time and the actual duration of 30 minutes |
| Input Data | State | Session state = PAUSED_INTERRUPTED; elapsed time = 1799 seconds before the limit |
| | Audio | ASR not delivering text; microphone lost to another app |
| | UI | Screen = S10 (Live Mode); banner "Mất micro" displayed |
| | Data | Entitlement = Free; the director clock kept running during the interruption |
| Output Data | State | Session state = ENDED; foreground service = stopped |
| | Audio | Microphone not held by the app |
| | UI | Banner "Mất micro" removed; notice of the Free limit displayed; then Screen = S11 (Báo cáo) |
| | Data | actual_seconds = 1800 stored; ended_at stored; checkpoint deleted |
| Acceptance Criteria | | 1. The session state shall become ENDED when the elapsed time reaches 1800 seconds (tolerance ±1 second) although the ASR is not running.<br>2. The stored actual_seconds shall be 1800 (tolerance ±1 second), because the interrupted time counts.<br>3. The banner "Mất micro" shall be removed when the session state becomes ENDED. |
| Verification | | Test |
| Dependency | | LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001; LD_LiveInterruption_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — đồng hồ đạo diễn vẫn chạy khi PAUSED_INTERRUPTED nên mốc 30 phút vẫn phát hiện được |
| Source reference | | BR-003: Free 30 phút/phiên<br>FR-LIVE-014: đồng hồ vẫn chạy khi PAUSED_INTERRUPTED<br>§5.2: LIVE → ENDED khi hết quota Free (30') |
| Interfaces | | IF-SESSION-STATE, IF-OS-FGS, IF-LOCALDB |

⚠️ Not yet confirmed (Q1): Given và Then — §5.2 chỉ vẽ LIVE → ENDED; agent giả định hạn mức Free và thao tác kết thúc cũng áp dụng khi PAUSED_MANUAL, PAUSED_INTERRUPTED và FALLBACK (ASSUMPTION A-F10-001, Q-spec-F10-01).

#### 3.5.1.4 Exception Scenario
##### 3.5.1.4.1 Complete the End When the End Data Cannot Be Saved

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the local database cannot be written |
| | When | The user taps "Kết thúc" on S10 |
| | Then | The SW shall set the session state to ENDED<br>The SW shall stop the ASR engine and the foreground service of type microphone<br>The SW shall keep the end time and the actual duration in memory<br>The SW shall write one technical log entry<br>The SW shall try to save the end data again every 5 seconds while the app is running |
| Input Data | State | Session state = LIVE; elapsed time = 3600 seconds |
| | Audio | ASR running |
| | UI | Screen = S10 (Live Mode) |
| | Data | Local database not writable (for example the internal storage is full) |
| Output Data | State | Session state = ENDED; ASR = stopped; foreground service = stopped |
| | Audio | Microphone released |
| | UI | Screen = S11 (Báo cáo) |
| | Data | End data (actual_seconds = 3600) held in memory; one technical log entry written (kept 30 days); not yet stored in live_sessions |
| Acceptance Criteria | | 1. The session state shall become ENDED and the ASR and the foreground service shall be stopped within 2 seconds although the save fails.<br>2. The SW shall write exactly 1 technical log entry for the failed save and keep it for 30 days.<br>3. The SW shall try to save the end data again every 5 seconds (tolerance ±1 second) until the save succeeds or the app is closed. |
| Verification | | Test |
| Dependency | | LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi ghi Room bắt được; việc dừng dịch vụ không phụ thuộc việc ghi dữ liệu |
| Source reference | | FR-LIVE-015: ghi dữ liệu phiên vào SQLite (chu kỳ 5 giây được dùng lại cho việc thử lại)<br>§5.2: LIVE → ENDED khi Kết thúc<br>§7.1: live_sessions có ended_at, actual_seconds<br>§7.2: log kỹ thuật lưu 30 ngày |
| Interfaces | | IF-LOCALDB, IF-OS-FGS, IF-ASR-CONTROL |

⚠️ Not yet confirmed (Q23): Then — khi không ghi được dữ liệu kết thúc, phiên vẫn sang ENDED, giữ dữ liệu trong bộ nhớ và thử lại mỗi 5 giây (cùng chu kỳ checkpoint) là giả định (ASSUMPTION A-F10-024, Q-beh-F10-13).

### 3.5.2 LiveSessionEnd – Hand Over the Ended Session to the Report
ID: LD_LiveSessionEnd_UC_002<br>
Description: The SW shall move the session from ENDED to REPORTED when the report of the session is created, handing over the actual duration and the violation counters to the report.

#### 3.5.2.1 Main Scenario
##### 3.5.2.1.1 Mark the Session REPORTED When the Report Is Created

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LiveSessionEnd_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in ENDED state |
| | When | The system detects that the report of the session is created |
| | Then | The SW shall set the session state to REPORTED<br>The SW shall keep the actual duration and the end time of the session for the report and the session history |
| Input Data | State | Session state = ENDED |
| | Audio | Any |
| | UI | Screen = S11 (Báo cáo) |
| | Data | actual_seconds = 3600; report created for the session |
| Output Data | State | Session state = REPORTED |
| | Audio | Unchanged — no audio used |
| | UI | Screen = S11 (Báo cáo) shows the report of the session |
| | Data | Session status = REPORTED stored in live_sessions; actual_seconds = 3600 kept |
| Acceptance Criteria | | 1. The session state shall be REPORTED within 1 second after the report is created.<br>2. The SW shall keep 100% of the stored actual_seconds and ended_at values unchanged when the state becomes REPORTED. |
| Verification | | Test |
| Dependency | | LD_LiveSessionEnd_UC_001_SC_MAIN_001; LD_ReportSummary_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cập nhật trạng thái một dòng `live_sessions` sau khi báo cáo được tạo; không cần mạng |
| Source reference | | §5.2: ENDED → REPORTED khi tạo báo cáo<br>FR-RPT-001: báo cáo gồm thời lượng thực tế so với mục tiêu và tổng vi phạm theo mức (chỉ trích)<br>§7.1: live_sessions có status, actual_seconds |
| Interfaces | | IF-REPORT-HANDOVER, IF-LOCALDB, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q24): When — nguồn chỉ nêu "tạo báo cáo" ở §5.2; agent giả định báo cáo do PostLiveReport tạo (tự động khi phiên ENDED hoặc khi người dùng mở S11) và chức năng này chỉ chuyển trạng thái; thời hạn 1 giây là số của agent (ASSUMPTION A-F10-025, Q-spec-F10-11).

#### 3.5.2.2 Alternate Scenario
None. Chuyển ENDED → REPORTED chỉ có một đường duy nhất (tạo báo cáo).

#### 3.5.2.3 Edge Scenario
None. Không có ngưỡng hay giới hạn số lượng ở việc bàn giao; số liệu 1 giây là Acceptance Criteria của LD_LiveSessionEnd_UC_002_SC_MAIN_001.

#### 3.5.2.4 Exception Scenario
None. Đã rà lần lượt: SW — việc tạo báo cáo thất bại thuộc PostLiveReport, phiên chỉ ở lại ENDED cho tới khi báo cáo được tạo nên chức năng này không có hành vi mới; trạng thái phiên — chỉ phiên ENDED được bàn giao; dịch vụ ngoài — không dùng mạng (Live và báo cáo cục bộ); phần cứng — không dùng.

## 3.6 Rehearsal
Description: Rehearsal (S14) bản MVP rút gọn: người dùng diễn tập với kịch bản của phiên bằng giọng nói nhưng KHÔNG chấm điểm. Phần chấm điểm (bám kịch bản %, số vi phạm, tốc độ nói âm tiết/phút, độ phủ câu bắt buộc) là Deferred (P2) và là quyền lợi Pro (BR-003). Theo PROP-01/C3 (P3) có thêm LD_Rehearsal_UC_002: nghe thử kịch bản bằng giọng đọc của máy, không dùng micro.

### 3.6.1 Rehearsal – Run Rehearsal Without Scoring
ID: LD_Rehearsal_UC_001<br>
Description: The SW shall let the user rehearse the script of a READY session by voice on S14 without any scoring, without changing the session state and without storing any session event.

#### 3.6.1.1 Main Scenario
##### 3.6.1.1.1 Rehearse the Script Without Scoring

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND The microphone permission is granted |
| | When | The user taps the start control of the rehearsal on S14 |
| | Then | The SW shall start the ASR engine<br>The SW shall display the script on S14 and scroll it by the voice of the user<br>The SW shall display no score and no scoring item<br>The SW shall keep the session state READY<br>The SW shall store no violation event, no mandatory event and no checkpoint<br>The SW shall not start the foreground service of type microphone |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | Screen = S14 (Rehearsal); start control enabled |
| | Data | Script with 20 sentences loaded |
| Output Data | State | Session state = READY; rehearsal = running; ASR = running |
| | Audio | The ASR engine captures the microphone input while S14 is in the foreground; the audio stays in RAM only |
| | UI | Screen = S14 (Rehearsal) with the script; 0 scoring items displayed |
| | Data | 0 violation events, 0 mandatory events and 0 checkpoints stored; 0 audio stored |
| Acceptance Criteria | | 1. The SW shall display 0 of the 4 scoring items (script adherence in %, number of violations, speaking speed in syllables per minute, mandatory-phrase coverage).<br>2. The session state shall remain READY (0 state changes) during the rehearsal.<br>3. The SW shall store 0 violation events, 0 mandatory events and 0 checkpoints during the rehearsal.<br>4. The SW shall start 0 foreground services during the rehearsal.<br>5. The ASR shall be running within 5 seconds after the user taps the start control. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001; LD_Teleprompter_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_003 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dùng lại engine ASR và teleprompter của Live; app ở tiền cảnh nên không cần FGS |
| Source reference | | FR-LIVE-017: Rehearsal mode; MVP có bản rút gọn không chấm điểm<br>S14: Rehearsal<br>BR-004: không lưu âm thanh<br>PROP-01/B1: S14 luôn Pure Black, không đổi theo chủ đề (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ASR-CONTROL, IF-ASR-TEXT, IF-MIC-AUDIO |

⚠️ Not yet confirmed (Q25): Then và Output Data — nguồn chỉ nêu "bản rút gọn không chấm điểm"; agent giả định bản MVP là diễn tập bám giọng nói trên kịch bản, không cảnh báo từ cấm, không ghi sự kiện/checkpoint, không FGS, không đổi trạng thái phiên và không dùng hạn mức 30 phút (ASSUMPTION A-F10-026, Q-spec-F10-12).

Business Rule: Phần chấm điểm của FR-LIVE-017 là Deferred (P2) và không có scenario; xem mục 6.

Business Rule: S14 (Rehearsal) luôn Pure Black, không đổi theo chủ đề "Theo hệ thống", "Sáng", "Tối" (PROP-01/B1); bảng màu do AppSettings sở hữu.

#### 3.6.1.2 Alternate Scenario
##### 3.6.1.2.1 Show No Score to a Pro User

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND The microphone permission is granted <br>AND The user has the Pro plan |
| | When | The user taps the start control of the rehearsal on S14 |
| | Then | The SW shall start the ASR engine and scroll the script by the voice of the user<br>The SW shall display no score and no scoring item<br>The SW shall keep the session state READY |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = granted; ASR stopped |
| | UI | Screen = S14 (Rehearsal); start control enabled |
| | Data | Entitlement = Pro; script with 20 sentences loaded |
| Output Data | State | Session state = READY; rehearsal = running; ASR = running |
| | Audio | The ASR engine captures the microphone input; the audio stays in RAM only |
| | UI | Screen = S14 (Rehearsal) with the script; 0 scoring items displayed |
| | Data | 0 events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The SW shall display 0 of the 4 scoring items to a Pro user in the MVP.<br>2. The session state shall remain READY (0 state changes). |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_ALTERNATE_002 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — không có logic chấm điểm trong bản MVP nên Pro và Free thấy cùng giao diện |
| Source reference | | FR-LIVE-017: MVP có bản rút gọn không chấm điểm (chấm điểm là P2)<br>BR-003: Rehearsal chấm điểm là quyền lợi Pro<br>§10.1: Rehearsal chấm điểm Có (P2) |
| Interfaces | | IF-ASR-CONTROL, IF-ASR-TEXT |

Business Rule: Chấm điểm Rehearsal là quyền lợi Pro (BR-003) nhưng thuộc P2 nên chưa có ở MVP; khi P2 được mở, scenario này đổi (Deferred).

##### 3.6.1.2.2 End the Rehearsal

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The rehearsal is running |
| | When | The user taps the stop control of the rehearsal on S14 |
| | Then | The SW shall stop the ASR engine<br>The SW shall release the microphone<br>The SW shall keep the session state READY<br>The SW shall store no data of the rehearsal |
| Input Data | State | Session state = READY; rehearsal = running |
| | Audio | ASR running |
| | UI | Screen = S14 (Rehearsal) with the script |
| | Data | 0 events stored so far |
| Output Data | State | Session state = READY; rehearsal = stopped; ASR = stopped |
| | Audio | Microphone released; 0 bytes of audio stored |
| | UI | Screen = S14 (Rehearsal) with the start control displayed |
| | Data | 0 violation events, 0 mandatory events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The ASR shall be stopped and the microphone released within 2 seconds after the user taps the stop control.<br>2. The SW shall store 0 events and 0 checkpoints after the rehearsal.<br>3. The session state shall remain READY. |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_001_SC_MAIN_001 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dừng engine ASR là thao tác chuẩn |
| Source reference | | FR-LIVE-017: Rehearsal mode (bản MVP rút gọn)<br>S14: Rehearsal |
| Interfaces | | IF-ASR-CONTROL |

⚠️ Not yet confirmed (Q25): Then và Acceptance Criteria 1 — thao tác dừng diễn tập và thời hạn 2 giây là giả định (ASSUMPTION A-F10-026, Q-spec-F10-12).

#### 3.6.1.3 Edge Scenario
None. Bản MVP không có điểm số hay ngưỡng nào; thời lượng diễn tập không có giới hạn trong nguồn.

#### 3.6.1.4 Exception Scenario
##### 3.6.1.4.1 Disable the Rehearsal Start When the Microphone Permission Is Denied

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND The microphone permission is not granted |
| | When | The user denies the microphone permission request on S14 |
| | Then | The SW shall disable the start control of the rehearsal<br>The SW shall display the guidance to grant the microphone permission in the app settings of the system |
| Input Data | State | Session state = READY |
| | Audio | Microphone permission = not granted; system permission request displayed |
| | UI | Screen = S14 (Rehearsal); start control enabled before the denial |
| | Data | Permission result = denied |
| Output Data | State | Session state = READY; ASR = stopped |
| | Audio | Microphone not used |
| | UI | Start control of the rehearsal = disabled; guidance displayed |
| | Data | Permission = not granted |
| Acceptance Criteria | | 1. The start control shall be disabled while the microphone permission is not granted.<br>2. The SW shall start 0 ASR engines while the permission is not granted.<br>3. The SW shall enable the start control within 1 second after the app detects that the permission is granted. |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — quyền RECORD_AUDIO là quyền runtime; không có quyền thì ASR không chạy được |
| Source reference | | FR-LIVE-017: Rehearsal mode (bản MVP rút gọn)<br>FR-LIVE-001: quyền micro |
| Interfaces | | IF-OS-PERMISSION, IF-ASR-CONTROL |

### 3.6.2 Rehearsal – Listen to the Script with the Device Voice
ID: LD_Rehearsal_UC_002<br>
Description: The SW shall let the user listen to the script of a READY session read aloud sentence by sentence by the text-to-speech voice of the device on S14, marking the sentence being read and showing the estimated duration, without the microphone and without storing any audio.

Business Rule: Phát hành P3 (PROP-01/C3) — không thuộc MVP; không chặn việc phát hành MVP.

#### 3.6.2.1 Main Scenario
##### 3.6.2.1.1 Read the Script Aloud with the Device Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND A Vietnamese voice of the text-to-speech service is available on the device <br>AND The microphone permission is not granted |
| | When | The user taps the control "Nghe thử" on S14 |
| | Then | The SW shall read the script aloud sentence by sentence with the text-to-speech voice of the device<br>The SW shall mark the sentence being read as the current sentence on S14<br>The SW shall display the estimated duration of the reading<br>The SW shall change the control "Nghe thử" to the control "Dừng"<br>The SW shall not use the microphone and shall not request the microphone permission<br>The SW shall keep the session state READY and store no audio and no session event |
| Input Data | State | Session state = READY; reading by the device voice = stopped; ASR = stopped |
| | Audio | Microphone permission = not granted; no audio captured |
| | UI | Screen = S14 (Rehearsal) on a Pure Black background; control "Nghe thử" displayed |
| | Data | Script with 20 sentences loaded; a Vietnamese voice that runs on the device without the network is installed |
| Output Data | State | Session state = READY; reading by the device voice = running; ASR = stopped |
| | Audio | The device voice reads sentence 1 to sentence 20 in order through the speaker or the headset; the microphone is not used; 0 bytes of audio stored |
| | UI | Screen = S14 (Rehearsal) with the script; the sentence being read marked as the current sentence; the estimated duration displayed; control "Dừng" displayed in place of "Nghe thử" |
| | Data | 0 bytes of audio, 0 violation events, 0 mandatory events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The reading shall start within 2 seconds after the user taps "Nghe thử".<br>2. The sentences shall be read in the order of the script (sentence 1 to sentence 20) and the marked sentence shall always be the sentence whose reading started most recently.<br>3. The estimated duration shall be displayed within 1 second after the reading starts and shall differ by no more than 20% from the measured duration of the whole reading on each reference device that has a Vietnamese voice.<br>4. The SW shall use the microphone 0 times and shall request the microphone permission 0 times.<br>5. The SW shall store 0 bytes of audio, 0 violation events, 0 mandatory events and 0 checkpoints, and the session state shall remain READY (0 state changes).<br>6. The SW shall send 0 bytes of the script text over the network during the reading.<br>7. After the last sentence has been read, the control "Dừng" shall change back to "Nghe thử" and the mark of the current sentence shall be removed within 1 second. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in READY state; LD_Teleprompter_UC_001_SC_MAIN_001 (Data) — The session has a loaded script |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đọc từng câu theo hàng đợi của bộ đọc văn bản và nhận sự kiện bắt đầu/kết thúc từng câu là khả năng chuẩn của Android; độ lệch ≤20% của ước lượng thời lượng chưa đo (Q31) |
| Source reference | | FR-LIVE-017: Rehearsal mode; MVP có bản rút gọn không chấm điểm<br>S14: Rehearsal<br>BR-004: không lưu âm thanh<br>PROP-01/C3: nghe thử kịch bản bằng giọng đọc của máy, đánh dấu câu đang đọc, hiện ước lượng thời lượng, chạy cục bộ, không dùng micro (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TTS, IF-AUDIO-FOCUS |

⚠️ Not yet confirmed (Q31): Then và Acceptance Criteria 1, 3 và 7 — nguồn không nêu việc nghe thử; PROP-01/C3 chốt nút "Nghe thử" và "Dừng", đánh dấu câu đang đọc và hiện ước lượng thời lượng. Giả định: mỗi câu là một lượt đọc trong hàng đợi của bộ đọc và mốc bắt đầu đọc câu đánh dấu câu hiện tại; bắt đầu đọc ≤2 giây; ước lượng hiện lúc bắt đầu đọc và lệch ≤20% so với thời lượng đọc thật; đọc xong thì quay về nút "Nghe thử"; tốc độ và giọng theo mặc định của máy, không có cài đặt trong app (ASSUMPTION A-F10-033, Q-spec-F10-16).

Business Rule: Nghe thử chạy cục bộ, không lưu âm thanh (BR-004) và không dùng micro nên không cần quyền micro (khác LD_Rehearsal_UC_001); không chấm điểm. S14 luôn Pure Black, không đổi theo chủ đề (PROP-01/B1).

#### 3.6.2.2 Alternate Scenario
##### 3.6.2.2.1 Stop the Reading When the User Taps Stop

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The reading of the script by the device voice is running |
| | When | The user taps the control "Dừng" on S14 |
| | Then | The SW shall stop the reading<br>The SW shall remove the mark of the sentence being read<br>The SW shall change the control "Dừng" to the control "Nghe thử"<br>The SW shall keep the session state READY and store no data of the reading |
| Input Data | State | Session state = READY; reading by the device voice = running |
| | Audio | The device voice is speaking; audio focus held for the reading |
| | UI | Screen = S14 (Rehearsal) with sentence 7 marked as the current sentence; control "Dừng" displayed |
| | Data | 0 events stored so far |
| Output Data | State | Session state = READY; reading by the device voice = stopped |
| | Audio | The audio output is silent; audio focus released; 0 bytes of audio stored |
| | UI | Screen = S14 (Rehearsal) with the script; no sentence marked; control "Nghe thử" displayed |
| | Data | 0 violation events, 0 mandatory events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The audio output shall be silent within 1 second after the user taps "Dừng".<br>2. The control "Nghe thử" shall be displayed within 1 second after the user taps "Dừng".<br>3. The SW shall store 0 events and 0 checkpoints, and the session state shall remain READY (0 state changes). |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_002_SC_MAIN_001 (State) — The reading of the script by the device voice is running |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dừng bộ đọc văn bản là thao tác chuẩn của Android |
| Source reference | | FR-LIVE-017: Rehearsal mode (bản MVP rút gọn)<br>S14: Rehearsal<br>PROP-01/C3: nút "Dừng" khi nghe thử (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TTS, IF-AUDIO-FOCUS |

⚠️ Not yet confirmed (Q31): Acceptance Criteria 1 và 2 — thời hạn ≤1 giây là giả định (ASSUMPTION A-F10-033, Q-spec-F10-16).

##### 3.6.2.2.2 Switch from the Voice-Following Rehearsal to the Device Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The rehearsal is running <br>AND A Vietnamese voice of the text-to-speech service is available on the device |
| | When | The user taps the control "Nghe thử" on S14 |
| | Then | The SW shall stop the ASR engine and release the microphone<br>The SW shall restore every volume and audio mode that the SW changed for the speech recognition<br>The SW shall start reading the script aloud with the text-to-speech voice of the device<br>The SW shall keep the session state READY |
| Input Data | State | Session state = READY; rehearsal by voice = running; ASR = running |
| | Audio | The ASR engine captures the microphone input; microphone permission = granted |
| | UI | Screen = S14 (Rehearsal) with the script; control "Nghe thử" displayed |
| | Data | Script with 20 sentences loaded |
| Output Data | State | Session state = READY; rehearsal by voice = stopped; ASR = stopped; reading by the device voice = running |
| | Audio | Microphone released; the device voice reads the script through the speaker or the headset; 0 bytes of audio stored |
| | UI | Screen = S14 (Rehearsal) with the sentence being read marked; control "Dừng" displayed |
| | Data | 0 violation events, 0 mandatory events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The ASR shall be stopped and the microphone released before the reading starts, with 0 ms of overlap between the capture of the microphone and the reading.<br>2. The reading shall start within 2 seconds after the user taps "Nghe thử".<br>3. The session state shall remain READY (0 state changes) and the SW shall store 0 events and 0 checkpoints. |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_001_SC_MAIN_001 (State) — The rehearsal is running |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — app điều phối thứ tự dừng ASR rồi mới đọc |
| Source reference | | FR-LIVE-017: Rehearsal mode (bản MVP rút gọn)<br>FR-LIVE-014: "Khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi"<br>PROP-01/C3: không chạy cùng lúc với diễn tập bằng giọng nói, bật cái này tắt cái kia (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TTS, IF-ASR-CONTROL, IF-AUDIO-FOCUS |

⚠️ Not yet confirmed (Q32): Then và Acceptance Criteria 1 — PROP-01/C3 chốt "bật cái này tắt cái kia"; nguồn không nêu chi tiết. Giả định: chiều từ diễn tập bằng giọng nói sang nghe thử dừng ASR, nhả micro và khôi phục mọi âm lượng đã đổi cho ASR trước khi đọc; chiều ngược lại (bấm nút bắt đầu của LD_Rehearsal_UC_001 khi đang nghe thử) dừng bộ đọc trước khi ASR chạy và chưa có scenario riêng (ASSUMPTION A-F10-034, Q-beh-F10-16).

Business Rule: Diễn tập bằng giọng nói (ASR) và nghe thử không bao giờ chạy cùng lúc: bật cái này thì tắt cái kia.

#### 3.6.2.3 Edge Scenario
None. Bản nghe thử không có ngưỡng hay giới hạn riêng: số câu tối đa của kịch bản thuộc SessionSetup và TemplateLibrary, tốc độ và giọng đọc theo mặc định của máy.

#### 3.6.2.4 Exception Scenario
##### 3.6.2.4.1 Hide the Listen Control When the Device Has No Usable Vietnamese Voice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND No Vietnamese voice of the text-to-speech service that runs on the device is available |
| | When | The user opens S14 |
| | Then | The SW shall hide the control "Nghe thử" on S14<br>The SW shall keep the control that starts the rehearsal by voice unchanged<br>The SW shall display no error message |
| Input Data | State | Session state = READY |
| | Audio | Text-to-speech service without a Vietnamese voice that runs without the network (voice absent, not installed or requiring the network) |
| | UI | Screen = S14 (Rehearsal) being opened |
| | Data | Script with 20 sentences loaded |
| Output Data | State | Session state = READY; reading by the device voice = not available |
| | Audio | Text-to-speech service not used |
| | UI | Screen = S14 (Rehearsal) without the control "Nghe thử"; the control that starts the rehearsal by voice unchanged; no error message |
| | Data | Nothing stored |
| Acceptance Criteria | | 1. The control "Nghe thử" shall not be displayed on S14 (0 listen controls) while no usable Vietnamese voice is available.<br>2. The SW shall start 0 readings and shall send 0 bytes of the script text over the network.<br>3. The control that starts the rehearsal by voice shall stay unchanged and the SW shall display 0 error messages. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in READY state; LD_Teleprompter_UC_001_SC_MAIN_001 (Data) — The session has a loaded script |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — việc máy có giọng tiếng Việt chạy được không cần mạng chưa được kiểm chứng trên 5 máy tham chiếu; liệt kê giọng của bộ đọc và loại giọng cần mạng là truy vấn chuẩn của Android nhưng kết quả theo từng máy và từng bộ đọc chưa biết (Q33) |
| Source reference | | FR-LIVE-017: Rehearsal mode (bản MVP rút gọn)<br>BR-004: không lưu âm thanh<br>PROP-01/C3: máy không có giọng tiếng Việt chạy được thì ẩn nút "Nghe thử" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TTS |

⚠️ Not yet confirmed (Q33): Technical Feasibility và Then — chưa kiểm chứng việc máy tham chiếu có giọng tiếng Việt chạy ngoại tuyến (UNKNOWN). Giả định: app chỉ dùng giọng không cần mạng để văn bản kịch bản không rời máy, và ẩn nút "Nghe thử" khi không có giọng như vậy, không hiện lỗi (ASSUMPTION A-F10-035, Q-beh-F10-17).

##### 3.6.2.4.2 Stop the Reading When the Audio Focus Is Lost

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Rehearsal_UC_002_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The reading of the script by the device voice is running |
| | When | The system reports the loss of the audio focus to the app |
| | Then | The SW shall stop the reading<br>The SW shall remove the mark of the sentence being read<br>The SW shall change the control "Dừng" to the control "Nghe thử"<br>The SW shall keep the session state READY |
| Input Data | State | Session state = READY; reading by the device voice = running |
| | Audio | The audio focus is taken by another app, for example by an incoming call |
| | UI | Screen = S14 (Rehearsal) with sentence 7 marked as the current sentence; control "Dừng" displayed |
| | Data | 0 events stored so far |
| Output Data | State | Session state = READY; reading by the device voice = stopped |
| | Audio | The audio output is silent; the SW does not take the audio focus back by itself |
| | UI | Screen = S14 (Rehearsal) with the script; no sentence marked; control "Nghe thử" displayed |
| | Data | 0 violation events, 0 mandatory events and 0 checkpoints stored |
| Acceptance Criteria | | 1. The reading shall stop within 1 second after the loss of the audio focus is reported.<br>2. The SW shall not resume the reading by itself when the audio focus returns (0 automatic resumes).<br>3. The control "Nghe thử" shall be displayed within 1 second after the loss is reported and the session state shall remain READY. |
| Verification | | Test |
| Dependency | | LD_Rehearsal_UC_002_SC_MAIN_001 (State) — The reading of the script by the device voice is running |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — hệ điều hành báo mất audio focus cho app và dừng bộ đọc khi nhận tín hiệu là thao tác chuẩn |
| Source reference | | FR-LIVE-014: Gián đoạn gồm cuộc gọi đến, mất audio focus, rút/cắm tai nghe hoặc micro bị app khác chiếm<br>PROP-01/C3: mất audio focus (cuộc gọi) thì dừng nghe thử (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TTS, IF-AUDIO-FOCUS |

⚠️ Not yet confirmed (Q34): Then và Acceptance Criteria 1 và 2 — PROP-01/C3 chốt "mất audio focus thì dừng"; thời hạn ≤1 giây và việc không tự đọc tiếp khi audio focus trở lại là giả định; app xin audio focus trước khi đọc và nhả khi dừng (ASSUMPTION A-F10-036, Q-beh-F10-18).

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Cold Start and ASR Model Load Time

| ID | LD_NFR_PERFORMANCE_003 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall complete a cold start of the app within 3 seconds and shall load the ASR model of the offline model engine within 5 seconds, measured by benchmark on the 5 reference devices. |
| Acceptance Criteria | 1. The time from the launch of the app process to the first interactive frame of the first screen shall be 3 seconds or less for each of at least 10 cold starts on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet).<br>2. The time from the tap on "Bắt đầu Live" to the ASR running with the loaded model shall be 5 seconds or less for each of at least 10 starts on each of the 5 reference devices. |
| Verification | Test |
| Source reference | NFR-PERF-003: khởi động nguội ≤3 giây; tải model ASR ≤5 giây (benchmark)<br>§2.2: thiết bị tham chiếu kiểm thử ít nhất 5 máy |
| Priority | High |

⚠️ Not yet confirmed (Q26): Acceptance Criteria 1 và 2 — nguồn nêu "Benchmark" mà không nêu cỡ mẫu hay phân vị; agent giả định mọi lần đo trong ≥10 lần/máy đều ≤ ngưỡng, mốc đo cold start là "khung tương tác đầu tiên của màn hình đầu" và mốc tải model là từ lúc bấm "Bắt đầu Live" (ASSUMPTION A-F10-029, Q-spec-F10-13).

Business Rule: Việc tải model ≤5 giây được mô tả ở dạng hành vi tại LD_LivePrecheck_UC_002_SC_ALTERNATE_003; engine SpeechRecognizerAdapter không nạp model nên số 5 giây áp dụng cho engine mô hình offline (xem Q8).

## 4.2 Reliability & Availability Requirements

### 4.2.1 120-Minute Session Stability

| ID | LD_NFR_RELIABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Pro |
| Status | Draft |
| Description | The SW shall run a LIVE session of 120 minutes with 0 crashes and with the ASR inactive for no more than 1% of the session time, measured over 3 runs on each of the 5 reference devices. |
| Acceptance Criteria | 1. The SW shall record 0 crashes in each of the 15 runs (3 runs on each of the 5 reference devices) of 120 minutes.<br>2. The time during which no ASR engine is running (restart gaps) shall be 72 seconds or less (1% of 7200 seconds) in each run, excluding the time in which the microphone is held by another app or a call.<br>3. The foreground service of type microphone shall stay running and the screen shall stay awake for the whole run. |
| Verification | Demonstration |
| Source reference | NFR-REL-001: phiên 120 phút, 0 crash, ASR không hoạt động ≤1% thời gian; 3 lần × 5 máy<br>BR-003: Free 30 phút/phiên, Pro không giới hạn |
| Priority | Critical |

⚠️ Not yet confirmed (Q27): Product Variant và Acceptance Criteria 2 — phiên 120 phút vượt hạn mức Free 30 phút nên chỉ đạt ở Pro; thời gian micro bị app khác/cuộc gọi chiếm không tính vào "ASR không hoạt động" vì nguyên nhân bên ngoài (ASSUMPTION A-F10-027, Q-spec-F10-14).

### 4.2.2 ASR Self-Recovery Time

| ID | LD_NFR_RELIABILITY_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall restart the ASR and deliver text again within 2 seconds after an ASR error or after an interruption ends, measured by fault-injection tests on the 5 reference devices. |
| Acceptance Criteria | 1. The time from an injected ASR error to the first delivered ASR text shall be 2 seconds or less at the 95th percentile from at least 20 injected errors on each of the 5 reference devices.<br>2. The time from the return of the microphone resource (call ended, audio focus regained, microphone released) to the first delivered ASR text shall be 2 seconds or less at the 95th percentile from at least 20 injections on each of the 5 reference devices. |
| Verification | Test |
| Source reference | NFR-REL-002: ASR tự phục hồi ≤2 giây sau lỗi/ngắt; kiểm thử chèn lỗi<br>FR-LIVE-014: tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại |
| Priority | High |

⚠️ Not yet confirmed (Q27): Acceptance Criteria 1 và 2 — nguồn chỉ nêu "kiểm thử chèn lỗi"; p95 và ≥20 lần chèn/máy là giả định của agent (ASSUMPTION A-F10-027, Q-spec-F10-14).

### 4.2.3 Battery-Optimization Guidance for OEM Devices

| ID | LD_NFR_RELIABILITY_003 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall provide on the S09 checklist the guidance to turn off battery optimization and automatic start restriction for Xiaomi, Samsung, Oppo and Vivo, and shall check isIgnoringBatteryOptimizations, measured by the S09 checklist review. |
| Acceptance Criteria | 1. The S09 checklist shall contain guidance for each of the 4 manufacturers Xiaomi, Samsung, Oppo and Vivo (4 of 4).<br>2. The SW shall check isIgnoringBatteryOptimizations once each time S09 is displayed. |
| Verification | Inspection |
| Source reference | NFR-OEM-001: hướng dẫn tắt tối ưu pin/tự khởi chạy cho Xiaomi, Samsung, Oppo, Vivo; kiểm tra isIgnoringBatteryOptimizations; đo bằng Checklist S09<br>FR-LIVE-016: giữ phiên sống bằng FGS microphone và màn hình luôn sáng (RK-4 chỉ thông tin) |
| Priority | Medium |

Business Rule: Mức độ "tự khởi chạy" riêng của hãng không đọc được bằng API chuẩn nên chỉ có hướng dẫn (xem Q6 ở LD_LivePrecheck_UC_001_SC_ALTERNATE_003).

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): BR-004 (không lưu âm thanh dưới mọi hình thức), NFR-PRIV-001 và NFR-PRIV-002 thuộc AccountPrivacy theo registry; chức năng này thực hiện BR-004 qua Acceptance Criteria "0 byte âm thanh" của LD_LivePrecheck_UC_001_SC_ALTERNATE_001, LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LiveCheckpoint_UC_001_SC_MAIN_001 và bảng 5.1.2, 5.4.3. NFR-SEC-001, NFR-SEC-002 và NFR-SEC-003 không liên quan vì phiên Live không gọi mạng; C-4 là ràng buộc cấm nêu ở mục 2.2 và LD_LiveInterruption_UC_001_SC_MAIN_001.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1, nhấp nháy ≤3 lần/giây) và NFR-USE-001 (người mới đến Live Mode diễn tập ≤5 phút) thuộc AppSettings theo registry; chức năng này chỉ cấp S09, S10 và S14. Banner "Mất micro" chưa có token màu trong nguồn nên không đặt màu (xem Q13 ở LD_LiveInterruption_UC_001_SC_MAIN_001). Đã chốt (PROP-01/B0): bảng màu Live do AppSettings sở hữu đã giải quyết mâu thuẫn tương phản của hai màu nguồn; chức năng này không đặt màu nào. Đã chốt (PROP-01/B1): S10 và S14 luôn Pure Black, không đổi theo chủ đề.

## 4.5 Resource Constraints Requirements

### 4.5.1 Battery Drain During a Live Session

| ID | LD_NFR_RESOURCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall limit the battery drain of a LIVE session to 20% or less per 60 minutes at 50% screen brightness, measured by Battery Historian on the reference devices (target, verified at the POC). |
| Acceptance Criteria | 1. The battery level shall drop by 20 percentage points or less over 60 minutes of a LIVE session with the ASR running, the screen at 50% brightness and no charger connected, on each of 3 reference devices of the POC.<br>2. The measurement shall be repeated 3 times per device and the highest drop of the 3 runs shall be used. |
| Verification | Test |
| Source reference | NFR-BAT-001: tiêu hao ≤20% pin/60 phút ở độ sáng 50% (mục tiêu, kiểm chứng ở POC); Battery Historian<br>§11.2: POC tuần 1–2 chạy 60 phút trên 3 máy, đo độ trễ, pin, nhiệt |
| Priority | Medium |

⚠️ Not yet confirmed (Q28): Acceptance Criteria 1 và 2 — nguồn nêu 3 máy ở POC (§11.2) nhưng không nêu số lần đo; 3 lần/máy và dùng giá trị cao nhất là giả định; đây là mục tiêu kiểm chứng ở POC, chưa phải số đã đo (ASSUMPTION A-F10-031, Q-spec-F10-15).

### 4.5.2 Thermal Response During a Live Session

| ID | LD_NFR_RESOURCE_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall, when the thermal status reaches THERMAL_STATUS_SEVERE or higher during a LIVE session, reduce the non-essential visual effects and suggest connecting the charger or removing the case, measured by the thermal API of PowerManager. |
| Acceptance Criteria | 1. The SW shall reduce the non-essential visual effects within 5 seconds after the thermal status reaches THERMAL_STATUS_SEVERE or higher.<br>2. The SW shall display 1 suggestion to connect the charger and 1 suggestion to remove the case within 5 seconds after the thermal status reaches THERMAL_STATUS_SEVERE or higher.<br>3. The SW shall make 0 reductions to the severity 3 alert (red border, vibration and banner) while the effects are reduced. |
| Verification | Test |
| Source reference | NFR-THERM-001: khi THERMAL_STATUS_SEVERE trở lên giảm hiệu ứng, gợi ý cắm sạc/tháo ốp; PowerManager thermal API<br>NFR-PERF-001: cảnh báo từ cấm ≤300ms (p95) không bị giảm (chỉ trích) |
| Priority | Medium |

⚠️ Not yet confirmed (Q29): Description và Acceptance Criteria 1–3 — nguồn không nêu "hiệu ứng" cụ thể và thời hạn phản ứng; agent giả định là hiệu ứng thị giác không thiết yếu (hoạt ảnh), thời hạn 5 giây và không giảm cảnh báo severity 3; API trạng thái nhiệt của PowerManager chỉ có từ Android 10 (API 29) nên trên API 28 chưa xác minh (ASSUMPTION A-F10-028, Q-beh-F10-14).

Business Rule: Không có scenario riêng cho NFR-THERM-001 vì hành vi do khối này mô tả; "hiệu ứng" thuộc UI của LiveGuardian và LiveDirectorClock chỉ được giảm phần không thiết yếu.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (ASR qua interface, 100% chuỗi trong tài nguyên) thuộc AppSettings theo registry; chức năng này dùng interface `AsrEngine` với hai adapter ở các scenario LD_LivePrecheck_UC_002_SC_ALTERNATE_003, LD_LivePrecheck_UC_002_SC_ALTERNATE_004 và LD_LivePrecheck_UC_002_SC_ALTERNATE_005.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 Microphone (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_ALTERNATE_001,<br>LD_LivePrecheck_UC_001_SC_EXCEPTION_002,<br>LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_004,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_005,<hr>LD_LiveInterruption_UC_001_SC_MAIN_001,<br>LD_LiveInterruption_UC_001_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_002_SC_MAIN_001,<br>LD_LiveInterruption_UC_002_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_002_SC_EDGE_001,<br>LD_LiveInterruption_UC_002_SC_EXCEPTION_001,<hr>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001,<hr>LD_LiveSessionEnd_UC_001_SC_MAIN_001,<hr>LD_Rehearsal_UC_001_SC_MAIN_001,<br>LD_Rehearsal_UC_001_SC_ALTERNATE_001,<br>LD_Rehearsal_UC_001_SC_ALTERNATE_002 |
| HW Element | Microphone |
| Impact Type | Usage |
| Impact Description | The SW shall use the Microphone to capture the voice of the user for the 5-second microphone test and for speech recognition during the session, and shall release it when the test, the rehearsal or the session ends. |
| Severity | Low |
| Risk | The speech recognition may stop delivering text - because a phone call or another app can take the microphone while the session runs. |

### 5.1.2 Microphone (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_ALTERNATE_001,<br>LD_LivePrecheck_UC_001_SC_EXCEPTION_002,<br>LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<hr>LD_LiveInterruption_UC_002_SC_MAIN_001,<hr>LD_Rehearsal_UC_001_SC_MAIN_001 |
| HW Element | Microphone |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Microphone to keep the captured audio only in RAM and shall store 0 bytes of audio on disk and send 0 bytes over the network. |
| Severity | High |
| Risk | Audio may remain on the device - because the captured buffer is held in memory while the session runs and the process can be killed before the buffer is released. |

### 5.1.3 Screen (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<hr>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001,<hr>LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| HW Element | Screen |
| Impact Type | Usage |
| Impact Description | The SW shall use the Screen to keep the screen awake (FLAG_KEEP_SCREEN_ON) for the whole LIVE session and shall release the flag when the session ends. |
| Severity | Low |
| Risk | The battery drain rises - because the screen stays on for the whole LIVE session of up to 120 minutes. |

### 5.1.4 Battery (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_MAIN_001,<br>LD_LivePrecheck_UC_001_SC_ALTERNATE_002,<br>LD_LivePrecheck_UC_001_SC_EDGE_001,<br>LD_LivePrecheck_UC_001_SC_EXCEPTION_003 |
| HW Element | Battery |
| Impact Type | Usage |
| Impact Description | The SW shall use the Battery to read the battery level and the charging state for the checklist item "Pin ≥30% hoặc đang sạc". |
| Severity | Low |
| Risk | None identified. The scenarios only read the level and the charging state once when S09 is displayed. |

### 5.1.5 Battery (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002 |
| HW Element | Battery |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Battery to sustain a LIVE session within the drain budget of 20% or less per 60 minutes at 50% screen brightness (LD_NFR_RESOURCE_001). |
| Severity | High |
| Risk | The device may run out of battery before the session ends - because the screen, the microphone and the ASR run together for the whole LIVE session. |

### 5.1.6 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<hr>LD_LiveInterruption_UC_002_SC_MAIN_001,<br>LD_LiveInterruption_UC_002_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_002_SC_EDGE_001,<br>LD_LiveInterruption_UC_002_SC_EXCEPTION_001 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to load the ASR model within 5 seconds and to restart the ASR within 2 seconds after an interruption or an ASR error. |
| Severity | High |
| Risk | The restart may exceed 2 seconds - because the engine start shares the SoC with the screen rendering and the other live functions while the session runs. |

### 5.1.7 Speaker / Bluetooth headset output (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_Rehearsal_UC_002_SC_MAIN_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_002,<br>LD_Rehearsal_UC_002_SC_EXCEPTION_002 |
| HW Element | Speaker / Bluetooth headset output |
| Impact Type | Usage |
| Impact Description | The SW shall use the Speaker / Bluetooth headset output to play the text-to-speech voice that reads the script aloud, and shall silence it within 1 second when the reading stops. |
| Severity | Low |
| Risk | The user may not hear the reading - because the media volume of the device can be 0 or the audio can be routed to an output that is not in use when the reading starts. |

## 5.2 Operating System Impact

### 5.2.1 Foreground Service (microphone) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_EXCEPTION_001,<br>LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_004,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_005,<br>LD_LivePrecheck_UC_002_SC_EXCEPTION_001,<br>LD_LivePrecheck_UC_002_SC_EXCEPTION_002,<hr>LD_LiveInterruption_UC_001_SC_MAIN_001,<hr>LD_LiveCheckpoint_UC_002_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001,<br>LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001,<hr>LD_LiveSessionEnd_UC_001_SC_MAIN_001,<br>LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001,<br>LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002,<br>LD_LiveSessionEnd_UC_001_SC_EDGE_001,<br>LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001 |
| Resource Type | Foreground Service (microphone) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Foreground Service (microphone) to run the LIVE capture while the app is not on screen, and shall start it only while the app is in the foreground after a user action (C-3) with the microphone permission granted. |
| Severity | High |
| Risk | The microphone capture may not start or may stop - because Android refuses to create a microphone foreground service while the app is in the background, and the service is stopped when the process is killed. |

### 5.2.2 Audio Focus (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LiveInterruption_UC_001_SC_MAIN_001,<br>LD_LiveInterruption_UC_001_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_002_SC_MAIN_001,<br>LD_LiveInterruption_UC_002_SC_EDGE_001,<br>LD_LiveInterruption_UC_002_SC_EXCEPTION_001,<hr>LD_LiveSessionEnd_UC_001_SC_EDGE_001,<hr>LD_Rehearsal_UC_002_SC_MAIN_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_002,<br>LD_Rehearsal_UC_002_SC_EXCEPTION_002 |
| Resource Type | Audio Focus |
| Impact Type | Usage |
| Impact Description | The SW shall use Audio Focus to detect the loss and the return of the microphone resource and to pause and restart the ASR accordingly, and to request the audio focus before the reading of the script by the device voice, release it when the reading stops and stop the reading when the focus is lost. |
| Severity | Low |
| Risk | The session may show the state LIVE while the microphone is taken - because a focus-change signal can arrive after another app already holds the microphone. |

### 5.2.3 Audio routing and volume (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_005,<hr>LD_LiveInterruption_UC_001_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_003_SC_MAIN_001,<br>LD_LiveInterruption_UC_003_SC_EXCEPTION_001 |
| Resource Type | Audio routing and volume |
| Impact Type | Constraint |
| Impact Description | The SW shall use the audio routing and volume control to mute the media stream during a session with the platform recognizer, to select the new input after a headset change, and to restore every changed volume and audio mode to the recorded original value within 1 second after the session ends. |
| Severity | High |
| Risk | The device may stay muted after the session - because the media stream is muted for the whole session and the process can be killed before the restoration. |

⚠️ Not yet confirmed (Q11): Impact Description — việc tắt tiếng luồng media chỉ xảy ra với SpeechRecognizer; engine mô hình offline không đổi âm lượng (ASSUMPTION A-F10-016, Q-beh-F10-07).

### 5.2.4 Platform speech recognition (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_ALTERNATE_004,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_005,<br>LD_LivePrecheck_UC_002_SC_EXCEPTION_002,<hr>LD_LiveInterruption_UC_002_SC_MAIN_001,<br>LD_LiveInterruption_UC_002_SC_ALTERNATE_001,<br>LD_LiveInterruption_UC_002_SC_EXCEPTION_001 |
| Resource Type | Platform speech recognition |
| Impact Type | Constraint |
| Impact Description | The SW shall use the platform speech recognition to request partial and final results on the device, shall check at run time whether the on-device recognizer is available, and shall restart it within 2 seconds after an error or after the microphone returns. |
| Severity | High |
| Risk | The recognition may end after a pause of the speaker - because the platform recognizer has a short timeout when the speaker pauses and the Vietnamese on-device recognizer may not exist on the device. |

### 5.2.5 Power management (Doze, battery optimization, OEM kill) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_ALTERNATE_003,<hr>LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002 |
| Resource Type | Power management (Doze, battery optimization, OEM kill) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the power management of the system to keep the process alive for the whole LIVE session of up to 120 minutes and to check isIgnoringBatteryOptimizations on S09. |
| Severity | High |
| Risk | The session may be ended by the system - because the battery optimization or the automatic start restriction of the manufacturer can kill the process during a long session. |

### 5.2.6 Permission manager (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_001_SC_MAIN_001,<br>LD_LivePrecheck_UC_001_SC_EXCEPTION_001,<hr>LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001,<hr>LD_Rehearsal_UC_001_SC_EXCEPTION_001 |
| Resource Type | Permission manager |
| Impact Type | Usage |
| Impact Description | The SW shall use the permission manager to check and request the microphone runtime permission before the checklist, the resumption of a crashed session and the rehearsal use the microphone. |
| Severity | Low |
| Risk | The permission may be withdrawn while the session runs - because the user can revoke it in the system settings at any time, which stops the process. |

### 5.2.7 Notification manager (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<hr>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001 |
| Resource Type | Notification manager |
| Impact Type | Usage |
| Impact Description | The SW shall use the Notification manager to post the ongoing notification that the foreground microphone service requires for the whole LIVE session. |
| Severity | Low |
| Risk | None identified. The notification only reflects the running foreground service and is removed when the service stops. |

⚠️ Not yet confirmed (Q30): 5.2.7 — nội dung của thông báo FGS không có trong nguồn; chỉ nêu việc có thông báo đang chạy theo yêu cầu nền tảng của FGS (ASSUMPTION A-F10-013, Q-beh-F10-15).

### 5.2.8 Process lifecycle (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LiveCheckpoint_UC_001_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001,<br>LD_LiveCheckpoint_UC_002_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001,<br>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002,<br>LD_LiveCheckpoint_UC_002_SC_EDGE_001,<hr>LD_LiveInterruption_UC_003_SC_EXCEPTION_001 |
| Resource Type | Process lifecycle |
| Impact Type | Constraint |
| Impact Description | The SW shall use the process lifecycle of the system to survive the death of the process, by writing a checkpoint every 5 seconds and by restoring the session from the last checkpoint when the app is opened again. |
| Severity | High |
| Risk | Up to 5 seconds of the session progress may be lost - because the last checkpoint is written every 5 seconds before the process is killed. |

### 5.2.9 Text-to-speech service (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_Rehearsal_UC_002_SC_MAIN_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_001,<br>LD_Rehearsal_UC_002_SC_ALTERNATE_002,<br>LD_Rehearsal_UC_002_SC_EXCEPTION_001,<br>LD_Rehearsal_UC_002_SC_EXCEPTION_002 |
| Resource Type | Text-to-speech service |
| Impact Type | Constraint |
| Impact Description | The SW shall use the text-to-speech service of the device only with a Vietnamese voice that runs on the device without the network, shall read the script sentence by sentence, and shall hide the listen control when no such voice is available. |
| Severity | Medium |
| Risk | The reading may be unavailable or of low quality - because the Vietnamese voice depends on the device model and on the installed text-to-speech engine, and a voice that needs the network would send the script text out of the device. |

⚠️ Not yet confirmed (Q33): 5.2.9 — chưa kiểm chứng việc máy tham chiếu có giọng tiếng Việt chạy ngoại tuyến (xem LD_Rehearsal_UC_002_SC_EXCEPTION_001; ASSUMPTION A-F10-035, Q-beh-F10-17).

## 5.3 Communication Impact
No impact identified. The checklist, the LIVE session, the checkpoint, the end of the session and the rehearsal run fully on the device and send no network request for recognition (see LD_LivePrecheck_UC_002_SC_ALTERNATE_003 and LD_LivePrecheck_UC_002_SC_ALTERNATE_004); the ASR model is already stored on the device when the session starts. The listen-through of LD_Rehearsal_UC_002 uses only a voice that runs without the network, so the script text does not leave the device.

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<hr>LD_LiveInterruption_UC_002_SC_MAIN_001,<hr>LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the loaded ASR model, the audio buffer of the ASR and the session state (sentence position, elapsed time) for the whole LIVE session, and to hold the end data when it cannot be saved. |
| Severity | Low |
| Risk | None identified. The held data only serves the running session and is released when the session ends; the source gives no RAM budget (PD-07, PD-08). |

### 5.4.2 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_MAIN_001,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_005,<hr>LD_LiveInterruption_UC_003_SC_MAIN_001,<br>LD_LiveInterruption_UC_003_SC_EXCEPTION_001,<hr>LD_LiveCheckpoint_UC_001_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001,<br>LD_LiveCheckpoint_UC_002_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001,<br>LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002,<br>LD_LiveCheckpoint_UC_002_SC_EDGE_001,<hr>LD_LiveSessionEnd_UC_001_SC_MAIN_001,<br>LD_LiveSessionEnd_UC_001_SC_ALTERNATE_001,<br>LD_LiveSessionEnd_UC_001_SC_EDGE_001,<br>LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001,<br>LD_LiveSessionEnd_UC_002_SC_MAIN_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to persist the checkpoint every 5 seconds, the start and end data of the session, the original audio settings and the session state. |
| Severity | Low |
| Risk | The last checkpoint or the end data may be lost - because the process can be killed before a write completes while the session is still running. |

### 5.4.3 Room (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LiveCheckpoint_UC_001_SC_MAIN_001,<br>LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001 |
| Resource Type | Room |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Room database to store in each checkpoint only the sentence position, the elapsed time and the violation counters, with no audio and no transcript. |
| Severity | High |
| Risk | None identified. The checkpoint holds only numeric values and no spoken content. |

### 5.4.4 Internal storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LivePrecheck_UC_002_SC_ALTERNATE_002,<br>LD_LivePrecheck_UC_002_SC_ALTERNATE_003,<hr>LD_LiveInterruption_UC_002_SC_EXCEPTION_001,<hr>LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001,<hr>LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001 |
| Resource Type | Internal storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the internal storage (app-private files) to read the ASR model files (at least 500 MB of free storage for the model) and to keep the technical log entries for 30 days. |
| Severity | Low |
| Risk | The offline engine may not start - because the model files can be missing when the free storage was below 500 MB when the model was stored. |

Note: LD_LivePrecheck_UC_002_SC_ALTERNATE_001 không có mục nào ở section 5 vì chỉ hiện hộp xác nhận, không dùng thêm tài nguyên. NFR-THERM-001 không gắn scenario nên trạng thái nhiệt (Thermal management) chỉ được mô tả ở LD_NFR_RESOURCE_002.


# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-LIVE-001 | LD_LivePrecheck_UC_001_SC_MAIN_001, LD_LivePrecheck_UC_001_SC_ALTERNATE_001, LD_LivePrecheck_UC_001_SC_ALTERNATE_002, LD_LivePrecheck_UC_001_SC_EDGE_001, LD_LivePrecheck_UC_001_SC_EXCEPTION_001, LD_LivePrecheck_UC_001_SC_EXCEPTION_002, LD_LivePrecheck_UC_001_SC_EXCEPTION_003, LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_002, LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001, LD_Rehearsal_UC_001_SC_EXCEPTION_001 |
| FR-LIVE-014 | LD_LivePrecheck_UC_002_SC_ALTERNATE_005, LD_LiveInterruption_UC_001_SC_MAIN_001, LD_LiveInterruption_UC_001_SC_ALTERNATE_001, LD_LiveInterruption_UC_002_SC_MAIN_001, LD_LiveInterruption_UC_002_SC_EDGE_001, LD_LiveInterruption_UC_002_SC_EXCEPTION_001, LD_LiveInterruption_UC_003_SC_MAIN_001, LD_LiveInterruption_UC_003_SC_EXCEPTION_001, LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001, LD_LiveSessionEnd_UC_001_SC_EDGE_001, LD_NFR_RELIABILITY_002 |
| FR-LIVE-015 | LD_LiveInterruption_UC_003_SC_EXCEPTION_001, LD_LiveCheckpoint_UC_001_SC_MAIN_001, LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001, LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001, LD_LiveCheckpoint_UC_002_SC_MAIN_001, LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001, LD_LiveCheckpoint_UC_002_SC_ALTERNATE_002, LD_LiveCheckpoint_UC_002_SC_EDGE_001, LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001, LD_LiveSessionEnd_UC_001_SC_MAIN_001, LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001 |
| FR-LIVE-016 | LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_002, LD_LivePrecheck_UC_002_SC_ALTERNATE_005, LD_LivePrecheck_UC_002_SC_EXCEPTION_001, LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001, LD_LiveSessionEnd_UC_001_SC_MAIN_001, LD_NFR_RELIABILITY_003 |
| FR-LIVE-017 | LD_Rehearsal_UC_001_SC_MAIN_001, LD_Rehearsal_UC_001_SC_ALTERNATE_001, LD_Rehearsal_UC_001_SC_ALTERNATE_002, LD_Rehearsal_UC_001_SC_EXCEPTION_001 (chỉ phần MVP rút gọn: Rehearsal không chấm điểm); phần chấm điểm Rehearsal: Deferred (P2) — không viết scenario (BR-003: chấm điểm Rehearsal là tính năng Pro, chỉ trích) |
| C-3 | LD_LivePrecheck_UC_001_SC_EXCEPTION_001, LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_002, LD_LivePrecheck_UC_002_SC_ALTERNATE_005, LD_LivePrecheck_UC_002_SC_EXCEPTION_001, LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001, LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001 |
| C-4 | Prohibition — ràng buộc cấm "không đọc dữ liệu từ app TikTok/Shopee/Facebook trên cùng thiết bị": phủ bằng Inspection tại LD_LiveInterruption_UC_001_SC_MAIN_001; xem thêm 2.2 Out of Scope |
| NFR-PERF-003 | LD_LivePrecheck_UC_002_SC_MAIN_001, LD_LivePrecheck_UC_002_SC_ALTERNATE_003, LD_NFR_PERFORMANCE_003 |
| NFR-REL-001 | LD_LiveInterruption_UC_002_SC_ALTERNATE_001, LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002, LD_NFR_RELIABILITY_001 |
| NFR-REL-002 | LD_LiveInterruption_UC_002_SC_MAIN_001, LD_LiveInterruption_UC_002_SC_ALTERNATE_001, LD_NFR_RELIABILITY_002 |
| NFR-OEM-001 | LD_LivePrecheck_UC_001_SC_ALTERNATE_003, LD_NFR_RELIABILITY_003 |
| NFR-BAT-001 | LD_NFR_RESOURCE_001 |
| NFR-THERM-001 | LD_NFR_RESOURCE_002 |
| RK-1 | Deferred-Risk (PD-08) — ASR tiếng Việt kém; giảm thiểu nằm ở yêu cầu khác (FR-LIVE-004, NFR-REL-002); chức năng này chọn và khởi động lại engine ASR ở LD_LivePrecheck_UC_002_SC_ALTERNATE_004, LD_LivePrecheck_UC_002_SC_EXCEPTION_002 và LD_LiveInterruption_UC_002_SC_EXCEPTION_001; không viết scenario riêng cho rủi ro |
| RK-4 | Deferred-Risk (PD-08) — OEM diệt tiến trình; giảm thiểu nằm ở NFR-OEM-001 và FR-LIVE-016 (LD_NFR_RELIABILITY_003, LD_LivePrecheck_UC_001_SC_ALTERNATE_003); không viết scenario riêng cho rủi ro |
| RK-5 | Deferred-Risk (PD-08) — vi phạm chính sách Play về FGS; ràng buộc C-3 vẫn là yêu cầu (không hoãn), xem LD_LivePrecheck_UC_002_SC_EXCEPTION_001; không viết scenario riêng cho rủi ro |
| PROP-01/B1 (S10 và S14 luôn Pure Black) | LD_Rehearsal_UC_001_SC_MAIN_001, LD_Rehearsal_UC_002_SC_MAIN_001 |
| PROP-01/C3 (Release P3) | LD_Rehearsal_UC_002_SC_MAIN_001, LD_Rehearsal_UC_002_SC_ALTERNATE_001, LD_Rehearsal_UC_002_SC_ALTERNATE_002, LD_Rehearsal_UC_002_SC_EXCEPTION_001, LD_Rehearsal_UC_002_SC_EXCEPTION_002 |
