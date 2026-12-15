# LD
Software Requirement Specification — TimelinePlanner

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (3 UC của feature TimelinePlan) | Viết đầy đủ function F06 TimelinePlanner theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |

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
  - [3.2 TimelinePlan](#32-timelineplan)
    - [3.2.1 TimelinePlan – Create and Edit Milestones](#321-timelineplan--create-and-edit-milestones)
    - [3.2.2 TimelinePlan – Apply a Template Frame](#322-timelineplan--apply-a-template-frame)
    - [3.2.3 TimelinePlan – Define a Repeat Milestone](#323-timelineplan--define-a-repeat-milestone)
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
    - [5.4.1 Room (Usage)](#541-room-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **TimelinePlanner** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của trình lập timeline đạo diễn trên màn hình S08 (Pre-Live): thêm, sửa, xóa mốc (thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt); áp dụng một chạm khung mẫu theo loại phiên và co giãn theo thời lượng dự kiến; định nghĩa mốc lặp mỗi N phút cho nhắc câu bắt buộc (mặc định TPBVSK 15 phút). TimelinePlanner là nơi định nghĩa mốc; việc phát mốc khi đồng hồ chạy thuộc LiveDirectorClock. Nội dung viết dưới dạng Use Case và Scenario có truy vết về SRS nguồn để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-TML-001, FR-TML-002, FR-TML-003. Module đích: `ui` và `core`; màn hình S08 (Timeline).

Chỉ trích dẫn (thuộc function khác): BR-002 và FR-SES-002 (khung timeline mặc định theo loại phiên; SessionSetup), FR-SES-001 (thời lượng 30/60/90/120 hoặc tùy chỉnh 10–240 phút; SessionSetup), BR-008 (câu bắt buộc TPBVSK, mặc định lặp 15 phút; LiveGuardian và từ điển), FR-LIVE-007 (nhắc câu bắt buộc; LiveGuardian), FR-LIVE-008 và FR-LIVE-009 (đồng hồ, thông báo mốc; LiveDirectorClock), BG-2 (KPI tỷ lệ hoàn thành mốc; PostLiveReport). Dữ liệu dùng: §7.1 `timeline_items`, `session_types.default_timeline`, `live_sessions`, `products`, `script_blocks`, `mandatory_phrases`.

Timeline chỉ lập kế hoạch và nhắc; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005); mốc lặp câu bắt buộc chỉ là lịch nhắc, không phải bảo đảm tuân thủ.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Timeline | Danh sách mốc (`timeline_items`) của một phiên, hiển thị theo thứ tự thời gian tăng dần trên S08 |
| Mốc (milestone) | Dòng `timeline_items` gồm thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt (FR-TML-001) |
| Loại hành động | Nhãn của mốc, lấy từ tên khối mặc định của loại phiên (BR-002) hoặc "Nhắc câu bắt buộc" cho mốc lặp |
| Mốc sản phẩm | Mốc có sản phẩm liên quan; với TPBVSK là mốc "đổi sang sản phẩm" mà đồng hồ đạo diễn dùng để báo Guardian |
| Mốc lặp | Mốc có `repeat_every_sec` khác rỗng; dùng cho nhắc câu bắt buộc mỗi N phút (FR-TML-003) |
| Khung mẫu | Bộ mốc mặc định của một loại phiên, định nghĩa theo tỷ lệ phần trăm thời lượng dự kiến (FR-TML-002, BR-002) |
| Co giãn | Quy đổi vị trí tỷ lệ của khung mẫu sang giây theo thời lượng dự kiến của phiên, làm tròn tới giây gần nhất |
| Thời lượng dự kiến | `live_sessions.planned_minutes`: 30, 60, 90, 120 hoặc tùy chỉnh 10–240 phút (FR-SES-001) |
| Pre-Live | Giai đoạn chuẩn bị trước khi live; phiên ở DRAFT hoặc READY (SRS nguồn §5.2) |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| UC / SC | Use Case / Scenario |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/TimelinePlanner_QA.md` |
| 4 | SRS LiveDirectorClock (`LD_SWE1_LiveDirectorClock_SRS.md`) | 0.1 | Bên đọc và phát mốc khi phiên LIVE |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 TimelinePlan).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của TimelinePlanner: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with TimelinePlanner |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Thêm, sửa, xóa mốc; chọn âm báo; bấm "Áp dụng khung mẫu"; thêm và sửa mốc lặp |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S08: danh sách mốc, biểu mẫu mốc, thông báo lỗi nhập |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Cấp `live_sessions`, `products`, `script_blocks`, `session_types.default_timeline`; nhận và giữ `timeline_items` |
| EXT-DICT | Từ điển cục bộ | Data store | Cấp luật hiệu lực của phiên: ngành nào có câu bắt buộc và nội dung câu (BR-001, BR-008) |
| EXT-SESSION-SETUP | Thiết lập phiên (chức năng SessionSetup) | Internal service | Cấp phiên đang chỉnh: loại phiên, thời lượng dự kiến, ngành hàng, sản phẩm; mở S08 sau S07 |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock) | Internal service | Đọc `timeline_items` khi phiên vào LIVE; thông báo mốc, phát mốc lặp và mốc đổi sản phẩm |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-UI-TIMELINE | TimelinePlanner ↔ UI | danh sách mốc, biểu mẫu mốc, nút "Áp dụng khung mẫu", "Thêm mốc lặp", thông báo lỗi nhập | Màn hình S08 |
| IF-LOCALDB | TimelinePlanner ↔ Room | đọc `live_sessions`, `products`, `script_blocks`, `session_types.default_timeline`; đọc và ghi `timeline_items` | Offline-first; ghi cục bộ trước |
| IF-SESSION-CONFIG | SessionSetup → TimelinePlanner | loại phiên, thời lượng dự kiến, ngành hàng, sản phẩm của phiên | Đầu vào của khung mẫu và của kiểm tra thời điểm mốc |
| IF-DICT-RULES | Dict → TimelinePlanner | ngành có câu bắt buộc và nội dung câu trong luật hiệu lực của phiên | Nội dung và mặc định của mốc lặp |
| IF-TIMELINE-DATA | TimelinePlanner → DirectorClock | `timeline_items` của phiên (mốc, mốc lặp, sản phẩm liên quan, âm báo) | DirectorClock đọc lúc phiên vào LIVE; TimelinePlanner không sửa trong LIVE |

## 2.2 SW Boundary
**In Scope**
- Thêm, sửa, xóa mốc gồm thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt; danh sách mốc theo thứ tự thời gian (FR-TML-001).
- Áp dụng một chạm khung mẫu của loại phiên, co giãn theo thời lượng dự kiến (FR-TML-002, BR-002 trích).
- Mốc lặp mỗi N phút cho nhắc câu bắt buộc; mặc định TPBVSK mỗi 15 phút; mốc sản phẩm cho mỗi lần đổi sản phẩm TPBVSK (FR-TML-003, BR-008 trích).

**Out of Scope**
- Hiển thị đồng hồ, banner mốc, âm "Ting", rung, nút "Xong"/"Bỏ qua", ghi kết quả mốc và phát tín hiệu cho Guardian (FR-LIVE-008, FR-LIVE-009) — chức năng LiveDirectorClock.
- Nhắc câu bắt buộc, thẻ xanh dương, ghi `mandatory_events` (FR-LIVE-007, BR-008) — chức năng LiveGuardian.
- Tạo/sửa phiên, thời lượng, loại phiên, ngành hàng, sản phẩm và nội dung `session_types.default_timeline` (FR-SES-001, FR-SES-002, FR-PRD-001, BR-002) — chức năng SessionSetup.
- Sinh kịch bản và khối kịch bản (FR-AI-001..005, FR-TPL-001..003) — chức năng ScriptAI và SessionSetup.
- Tính Execution Rate, báo cáo và KPI BG-2 (FR-RPT-001) — chức năng PostLiveReport.
- Nội dung từ điển và câu bắt buộc (FR-DICT-001, FR-DICT-002) — chức năng DictionarySync.
- Đồng bộ `timeline_items` lên Supabase theo §7.2 (offline-first, last-write-wins) — chức năng AccountPrivacy; TimelinePlanner chỉ ghi cục bộ.
- Hỗ trợ TalkBack ở Pre-Live, cỡ chữ, chuỗi giao diện (NFR-A11Y-001, NFR-MAINT-001) — chức năng AppSettings.
- Không có hành vi nào khẳng định phiên live "tuân thủ": timeline chỉ hỗ trợ (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). TimelinePlanner chỉ hoạt động ở Pre-Live (DRAFT, READY); từ PRECHECK trở đi timeline được đọc, không được sửa.

#### State Machine: SM_TIMELINEPLANNER_MODES — Chế độ vận hành liên quan
Initial: DRAFT · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | người dùng mở S08 | — | DRAFT | Timeline sửa được: thêm, sửa, xóa mốc, áp dụng khung mẫu, thêm mốc lặp | Xem Q1 |
| 2 | DRAFT | kịch bản + tiền kiểm xong | — | READY | Timeline vẫn sửa được ở S08 | Xem Q1 |
| 3 | READY | người dùng sửa timeline ở S08 | — | READY | Mốc được lưu; trạng thái READY không đổi | Xem Q1 |
| 4 | READY | Bắt đầu | — | PRECHECK | Timeline không còn sửa được; S09 hiển thị checklist | Xem Q1 |
| 5 | PRECHECK | checklist OK hoặc override | — | LIVE | DirectorClock đọc `timeline_items`; TimelinePlanner không sửa | |
| 6 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | `timeline_items` được giữ nguyên cho báo cáo | |

⚠️ Not yet confirmed (Q1): T-STM dòng 1–4 — timeline sửa được ở DRAFT và READY, khóa từ PRECHECK; sửa timeline ở READY không đưa phiên về DRAFT (READY chỉ cần kịch bản và tiền kiểm xong); nguồn không nêu việc sửa timeline theo trạng thái phiên (ASSUMPTION A-F06-001, Q-beh-F06-01).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The Timeline screen S08 is displayed | Screen S08 (Timeline) of the session is displayed in Pre-Live; session state = DRAFT or READY; the timeline is editable; no network is needed. |
| 2 | the session has a planned duration of 60 minutes | `live_sessions.planned_minutes` = 60 (FR-SES-001), i.e. 3,600 seconds. |
| 3 | the session has a custom planned duration of 10 minutes | `live_sessions.planned_minutes` = 10, the lower bound of the custom range 10–240 minutes (FR-SES-001), i.e. 600 seconds. |
| 4 | the session type is sales | `live_sessions.session_type` = sales (BR-002). Sales frame as a share of the planned duration: "Hook" at 0 %; "Body" from 5 % to 85 %, divided in equal parts among the products of the session with one milestone per product; "Urgency" at 85 %; "Outro" at 95 %; every time is rounded to the nearest second. |
| 5 | the session type is review | `live_sessions.session_type` = review (BR-002). Review frame: "Mở" at 0 %; "Trải nghiệm" at 10 %; "Ưu-nhược" at 50 %; "Kết luận" at 90 %; no milestone is related to a product. |
| 6 | the session type is knowledge | `live_sessions.session_type` = knowledge (BR-002). Knowledge frame: "Mở" at 0 %; "Kiến thức" from 5 % to 70 %, divided in equal parts among the knowledge blocks of the script with one milestone per block; "Q&A" at 75 %; "Kết" at 95 %; no milestone is related to a product. |
| 7 | the session has two products and none belongs to the TPBVSK category | Two `products` rows with the pin codes SP1 and SP2; the `category` of both is not tpbvsk. |
| 8 | the session has two products of the TPBVSK category | Two `products` rows SP1 and SP2 with `category` = tpbvsk; the effective rules contain the TPBVSK mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (BR-008). |
| 9 | the session has no product | The session has no `products` row. |
| 10 | the script of the session contains 2 knowledge blocks | The `script_blocks` of the script of the session contain 2 blocks with `block_type` = knowledge. |
| 11 | the timeline is empty | The `timeline_items` of the session contain no milestone. |
| 12 | the timeline contains a milestone at 10:00 with the sound enabled | One milestone with `at_seconds` = 600, `sound` = on, the action type "Body", the content "Giới thiệu sản phẩm SP1", the product SP1 and an empty `repeat_every_sec` (FR-TML-001), and no other milestone. |
| 13 | the timeline contains milestones at 10:00 and 20:00 with the sound enabled | Two milestones with `at_seconds` = 600 and 1200, `sound` = on, an empty `repeat_every_sec`; the milestone at 10:00 has the action type "Body", the content "Giới thiệu sản phẩm SP1" and the product SP1; the milestone at 20:00 has the action type "Urgency", the content "Chốt đơn" and no product; no other milestone. |
| 14 | the add-milestone form is filled with the time 10:00, the action type "Body", the content "Giới thiệu sản phẩm SP1", the product SP1 and the sound on | The form opened by the button "Thêm mốc" holds these valid values and the button "Lưu mốc" is enabled. |
| 15 | the edit form of the milestone at 10:00 is displayed with the time changed to 25:00 | The form opened for the milestone at 10:00 shows its saved values and the time field holds 25:00, i.e. 1,500 seconds. |
| 16 | the add-milestone form is filled with the time 60:00, the action type "Outro", the content "Chào kết thúc phiên", no product and the sound on | The form holds these valid values; the time equals the planned duration of the session. |
| 17 | the add-milestone form is filled with the time 61:00 | The time field holds 61:00, i.e. 3,660 seconds; the other fields hold valid values (the action type "Outro", the content "Chào kết thúc phiên"). |
| 18 | the add-milestone form is filled with the time 10:00 | The time field holds 10:00, i.e. 600 seconds; the other fields hold valid values (the action type "Urgency", the content "Chốt đơn"). |
| 19 | the timeline contains milestones at 10:00 and 25:00 and a repeat milestone every 20 minutes | Two milestones with `at_seconds` = 600 and 1500 and an empty `repeat_every_sec`; one repeat milestone with `at_seconds` = 1200 and `repeat_every_sec` = 1200. |
| 20 | the timeline contains a repeat milestone every 15 minutes for the TPBVSK mandatory phrase | A milestone with `at_seconds` = 900, `repeat_every_sec` = 900, the action type "Nhắc câu bắt buộc" and the TPBVSK mandatory phrase as content exists (FR-TML-003, BR-008). |
| 21 | the add-repeat-milestone form is displayed with the default interval of 15 minutes | The form opened by the button "Thêm mốc lặp" for a session with a TPBVSK product holds the interval 15 minutes, the action type "Nhắc câu bắt buộc" and the TPBVSK mandatory phrase as content. |
| 22 | the add-repeat-milestone form is filled with the interval 20 minutes | The interval field of the form holds 20 minutes; the content is the TPBVSK mandatory phrase. |
| 23 | the add-repeat-milestone form is filled with the interval 1 minute | The interval field of the form holds 1 minute; the content is the TPBVSK mandatory phrase. |
| 24 | the add-repeat-milestone form is filled with the interval 61 minutes | The interval field of the form holds 61 minutes; the content is the TPBVSK mandatory phrase. |
| 25 | the edit form of the repeat milestone is displayed with the interval changed to 10 minutes | The form opened for the existing repeat milestone shows its saved values and the interval field holds 10 minutes. |

## 3.2 TimelinePlan
Description: Trình lập timeline đạo diễn cho phiên live trên màn hình S08 (Pre-Live): thêm, sửa, xóa mốc; áp dụng một chạm khung mẫu theo loại phiên, co giãn theo thời lượng dự kiến; định nghĩa mốc lặp mỗi N phút cho nhắc câu bắt buộc (mặc định TPBVSK 15 phút). Mốc do chức năng này tạo; đồng hồ đạo diễn (LiveDirectorClock) đọc và phát khi phiên LIVE. Hoàn toàn trên thiết bị, không cần mạng.

### 3.2.1 TimelinePlan – Create and Edit Milestones
ID: LD_TimelinePlan_UC_001<br>
Description: The SW shall let the user add, edit and delete the milestones of the session timeline on the Timeline screen S08, each milestone holding a time mm:ss, an action type, a content, a related product and a sound on/off, shall list the milestones in ascending order of time and shall save every change to the local database.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Add a Milestone With Time, Action Type, Content, Product and Sound

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline is empty <br>AND the add-milestone form is filled with the time 10:00, the action type "Body", the content "Giới thiệu sản phẩm SP1", the product SP1 and the sound on |
| | When | The system detects that the user taps the button "Lưu mốc" |
| | Then | The SW shall add the milestone at 10:00 with the action type "Body", the content "Giới thiệu sản phẩm SP1", the product SP1 and the sound on to the timeline<br>The SW shall save the milestone to the local database<br>The SW shall display the milestone in the milestone list of S08 |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-milestone form is open with the values of the condition |
| | Data | Planned duration = 3,600 seconds; no `timeline_items` row; form time = 600 seconds |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Unchanged — no sound is played while editing; the sound setting is only stored |
| | UI | S08 lists one row "10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật"; the form is closed |
| | Data | One `timeline_items` row: `at_seconds` = 600, `action_type` = "Body", `content` = "Giới thiệu sản phẩm SP1", `product_id` = SP1, `repeat_every_sec` = empty, `sound` = on |
| Acceptance Criteria | | 1. The milestone shall be saved and shown in the milestone list within 1 second after the button "Lưu mốc" is tapped.<br>2. The saved time shall equal the typed time 10:00, i.e. 600 seconds.<br>3. The milestone shall still be in the timeline after the app is closed and opened again. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thao tác thêm một dòng `timeline_items` vào cơ sở dữ liệu cục bộ, không dùng mạng |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q2): Input Data và Output Data — loại hành động chọn từ danh sách theo loại phiên (tên khối của BR-002) cộng "Nhắc câu bắt buộc" cho mốc lặp; nội dung bắt buộc không rỗng; sản phẩm liên quan là tùy chọn; các chuỗi "Thêm mốc", "Lưu mốc", "Xóa mốc", "Âm báo" và dạng hàng của danh sách là giả định, nguồn không nêu (ASSUMPTION A-F06-002, Q-spec-F06-01).

⚠️ Not yet confirmed (Q3): Acceptance Criteria 1 và 2 — thời điểm nhập dạng mm:ss với phần phút không cắt ở 59 (tối đa 240:00) và lưu thành số giây nguyên; danh sách luôn xếp thời gian tăng dần; lưu và hiển thị trong ≤1 giây là tham số kiểm thử, nguồn không nêu (ASSUMPTION A-F06-003, Q-spec-F06-02).

Business Rule: Mốc có sản phẩm liên quan thuộc ngành có câu bắt buộc được đồng hồ đạo diễn dùng làm mốc đổi sản phẩm để báo Guardian (LD_DirectorClock_UC_003_SC_ALTERNATE_001); cờ âm báo quyết định âm "Ting" khi đến mốc (LD_DirectorClock_UC_002_SC_MAIN_001).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Re-Sort the List When the Time of a Milestone Is Edited

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline contains milestones at 10:00 and 20:00 with the sound enabled <br>AND the edit form of the milestone at 10:00 is displayed with the time changed to 25:00 |
| | When | The system detects that the user taps the button "Lưu mốc" |
| | Then | The SW shall change the time of the milestone "Giới thiệu sản phẩm SP1" from 10:00 to 25:00<br>The SW shall list the milestones in ascending order of time with 20:00 first and 25:00 second<br>The SW shall save the change to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = 2 milestones |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the edit form of the milestone at 10:00 is open |
| | Data | Milestones `at_seconds` = 600 and 1200; form time = 1,500 seconds |
| Output Data | State | Session state = DRAFT<br>Timeline = 2 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "20:00 · Urgency · Chốt đơn · Âm báo bật" first and "25:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật" second |
| | Data | `at_seconds` of the Body milestone changes from 600 to 1500; the milestone at 1200 and the other fields of both milestones keep their saved values |
| Acceptance Criteria | | 1. The list shall show the new order within 1 second after the button "Lưu mốc" is tapped.<br>2. The edited milestone shall hold the time 25:00, i.e. 1,500 seconds.<br>3. The action type, the content, the product and the sound of both milestones shall keep their saved values. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cập nhật một dòng `timeline_items` và sắp xếp lại theo `at_seconds` |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

##### 3.2.1.2.2 Turn the Sound Off for a Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline contains a milestone at 10:00 with the sound enabled |
| | When | The system detects that the user switches the toggle "Âm báo" of the milestone at 10:00 to off |
| | Then | The SW shall set the sound of the milestone at 10:00 to off<br>The SW shall save the change to the local database<br>The SW shall display "Âm báo tắt" on the row of the milestone |
| Input Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the row "10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật" |
| | Data | `sound` = on |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | The row shows "10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo tắt" |
| | Data | `sound` = off; `at_seconds`, `action_type`, `content` and `product_id` keep their saved values |
| Acceptance Criteria | | 1. The sound setting shall be saved and shown within 1 second after the toggle is switched.<br>2. The time 10:00, the action type, the content and the product of the milestone shall keep their saved values. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đổi một cờ bool của dòng `timeline_items` |
| Source reference | | FR-TML-001: "Mốc gồm: {…, âm báo bật/tắt}"<br>FR-LIVE-009: "âm "Ting" tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

Business Rule: Tắt âm báo chỉ bỏ âm "Ting"; banner và rung khi đến mốc do LiveDirectorClock quyết định (LD_DirectorClock_UC_002_SC_ALTERNATE_001).

##### 3.2.1.2.3 Delete a Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline contains milestones at 10:00 and 20:00 with the sound enabled |
| | When | The system detects that the user taps the button "Xóa mốc" of the milestone at 10:00 |
| | Then | The SW shall delete the milestone at 10:00 from the timeline<br>The SW shall save the deletion to the local database<br>The SW shall keep the milestone at 20:00 in the milestone list |
| Input Data | State | Session state = DRAFT<br>Timeline = 2 milestones |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the rows "10:00 · Body …" and "20:00 · Urgency …" |
| | Data | Milestones `at_seconds` = 600 and 1200 |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists only the row "20:00 · Urgency · Chốt đơn · Âm báo bật" |
| | Data | The `timeline_items` row with `at_seconds` = 600 is removed; the row with `at_seconds` = 1200 is unchanged |
| Acceptance Criteria | | 1. The milestone shall disappear from the list within 1 second after the button "Xóa mốc" is tapped.<br>2. The deletion shall be kept after the app is closed and opened again.<br>3. Exactly 1 milestone shall be removed. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa một dòng `timeline_items` |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

⚠️ Not yet confirmed (Q4): Then — xóa mốc có hiệu lực ngay khi bấm "Xóa mốc", không hỏi xác nhận và không có hoàn tác; FR-TML-001 chỉ nêu các trường của mốc, không nêu thao tác xóa (ASSUMPTION A-F06-004, Q-spec-F06-03).

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Accept a Milestone at the End of the Planned Duration

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline is empty <br>AND the add-milestone form is filled with the time 60:00, the action type "Outro", the content "Chào kết thúc phiên", no product and the sound on |
| | When | The system detects that the user taps the button "Lưu mốc" |
| | Then | The SW shall add the milestone at 60:00 with the action type "Outro" and the content "Chào kết thúc phiên" to the timeline<br>The SW shall save the milestone to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-milestone form is open |
| | Data | Planned duration = 3,600 seconds; form time = 3,600 seconds; no product |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists one row "60:00 · Outro · Chào kết thúc phiên · Âm báo bật" |
| | Data | One `timeline_items` row: `at_seconds` = 3600, `action_type` = "Outro", `product_id` = empty, `sound` = on |
| Acceptance Criteria | | 1. The milestone shall be accepted when its time equals the planned duration of 3,600 seconds.<br>2. The milestone shall be saved and shown within 1 second after the button "Lưu mốc" is tapped. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh số nguyên giây với `planned_minutes` × 60 |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, …}"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q5): Acceptance Criteria 1 — thời điểm mốc hợp lệ nằm trong 00:00 đến hết thời lượng dự kiến, gồm cả hai đầu; nguồn không nêu khoảng hợp lệ của mốc (ASSUMPTION A-F06-005, Q-spec-F06-04).

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Reject a Milestone Later Than the Planned Duration

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline is empty <br>AND the add-milestone form is filled with the time 61:00 |
| | When | The system detects that the user taps the button "Lưu mốc" |
| | Then | The SW shall reject the milestone<br>The SW shall display the message "Thời điểm mốc phải nằm trong 00:00–60:00"<br>The SW shall keep the timeline unchanged |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-milestone form is open |
| | Data | Planned duration = 3,600 seconds; form time = 3,660 seconds |
| Output Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Unchanged — no sound is played |
| | UI | The form stays open and shows the message "Thời điểm mốc phải nằm trong 00:00–60:00" |
| | Data | No `timeline_items` row is added |
| Acceptance Criteria | | 1. The message shall appear within 1 second after the button "Lưu mốc" is tapped.<br>2. The timeline shall contain 0 milestone after the rejection. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_001_SC_EDGE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra khoảng giá trị trước khi ghi |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, …}"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}" |
| Interfaces | | IF-UI-TIMELINE, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q6): Description — khi thời lượng dự kiến của phiên bị đổi ở S04 sau khi đã có mốc, các mốc nằm sau thời lượng mới được giữ nguyên và không bị xóa hay co giãn lại; người dùng tự sửa hoặc áp dụng lại khung; đồng hồ đạo diễn vẫn phát mốc nếu phiên chạy quá kế hoạch (ASSUMPTION A-F06-006, Q-beh-F06-02).

##### 3.2.1.4.2 Reject a Second Milestone at the Same Time

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the timeline contains a milestone at 10:00 with the sound enabled <br>AND the add-milestone form is filled with the time 10:00 |
| | When | The system detects that the user taps the button "Lưu mốc" |
| | Then | The SW shall reject the new milestone<br>The SW shall display the message "Đã có mốc ở thời điểm này"<br>The SW shall keep the existing milestone at 10:00 unchanged |
| Input Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-milestone form is open |
| | Data | Existing milestone `at_seconds` = 600; form time = 600 seconds |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 milestone |
| | Audio | Unchanged — no sound is played |
| | UI | The form stays open and shows the message "Đã có mốc ở thời điểm này" |
| | Data | No `timeline_items` row is added; the existing row with `at_seconds` = 600 keeps its saved values |
| Acceptance Criteria | | 1. The message shall appear within 1 second after the button "Lưu mốc" is tapped.<br>2. The timeline shall still contain exactly 1 milestone at 10:00. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra trùng `at_seconds` trước khi ghi |
| Source reference | | FR-TML-001: "Mốc gồm: {thời điểm mm:ss, …}"<br>FR-LIVE-009: "Đến mốc timeline: banner lớn, âm "Ting" tùy chọn" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

⚠️ Not yet confirmed (Q7): Then — mỗi thời điểm chỉ có tối đa một mốc thường để mỗi lần đến mốc chỉ có một banner ở LiveDirectorClock; mốc lặp không bị giới hạn này vì chỉ phát tín hiệu cho Guardian; nguồn không nêu (ASSUMPTION A-F06-007, Q-spec-F06-05).

Business Rule: Nội dung mốc không được để trống: nút "Lưu mốc" bị vô hiệu khi nội dung rỗng (Q2).

### 3.2.2 TimelinePlan – Apply a Template Frame
ID: LD_TimelinePlan_UC_002<br>
Description: The SW shall apply with one tap the template frame of the session type to the timeline of the session, scaled to the planned duration, shall relate each product milestone to a product of the session, and shall add the default repeat milestone of the TPBVSK mandatory phrase when the session has a TPBVSK product.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Apply the Sales Frame to a 60-Minute Session With Two Products

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session type is sales <br>AND the session has two products and none belongs to the TPBVSK category <br>AND the timeline is empty |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall add the milestone "Hook" at 00:00<br>The SW shall add the milestone "Body" at 03:00 related to the product SP1 with the content "Body SP1"<br>The SW shall add the milestone "Body" at 27:00 related to the product SP2 with the content "Body SP2"<br>The SW shall add the milestone "Urgency" at 51:00<br>The SW shall add the milestone "Outro" at 57:00<br>The SW shall set the sound of the 5 milestones to on<br>The SW shall not add a repeat milestone<br>The SW shall save the 5 milestones to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) with the empty timeline and the button "Áp dụng khung mẫu" |
| | Data | Planned duration = 3,600 seconds; session type = sales; products SP1 and SP2 (not TPBVSK) |
| Output Data | State | Session state = DRAFT<br>Timeline = 5 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "00:00 · Hook", "03:00 · Body SP1", "27:00 · Body SP2", "51:00 · Urgency", "57:00 · Outro", each with "Âm báo bật" |
| | Data | 5 `timeline_items` rows: `at_seconds` = 0, 180, 1620, 3060, 3420; `action_type` = "Hook", "Body", "Body", "Urgency", "Outro"; `product_id` = empty, SP1, SP2, empty, empty; `sound` = on; `repeat_every_sec` = empty |
| Acceptance Criteria | | 1. The 5 milestones shall appear in the list within 1 second after the button "Áp dụng khung mẫu" is tapped.<br>2. The times shall equal 0, 180, 1,620, 3,060 and 3,420 seconds, i.e. 0 %, 5 %, 45 %, 85 % and 95 % of 3,600 seconds.<br>3. The frame shall be applied with exactly 1 tap and no further confirmation. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001; LD_SessionManagement_UC_002_SC_MAIN_001; LD_ProductEntry_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép nhân tỷ lệ với thời lượng và ghi 5 dòng `timeline_items` cục bộ |
| Source reference | | FR-TML-002: "Khung mẫu 30/60/90/120 phút cho từng loại phiên, áp dụng 1 chạm, tự co giãn theo thời lượng"<br>BR-002: "sales: Hook/Body×SP/Urgency/Outro"<br>FR-SES-002: "Mỗi loại phiên PHẢI quy định cấu trúc block mặc định, khung timeline, bộ panic buttons và bộ luật bổ sung"<br>BG-2: "≥60% phiên có tỷ lệ hoàn thành mốc Timeline ≥70%" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q8): Then và Condition 4–6 — vị trí của khung mẫu tính theo tỷ lệ thời lượng dự kiến (sales: Hook 0 %, Body 5–85 % chia đều theo sản phẩm, Urgency 85 %, Outro 95 %; review: Mở 0 %, Trải nghiệm 10 %, Ưu-nhược 50 %, Kết luận 90 %; knowledge: Mở 0 %, Kiến thức 5–70 % chia đều, Q&A 75 %, Kết 95 %), làm tròn tới giây gần nhất; nội dung mặc định của mốc = nhãn loại hành động kèm mã ghim sản phẩm hoặc số thứ tự khối; âm báo mặc định bật; nguồn chỉ nêu tên khối của BR-002, không nêu vị trí, nội dung hay âm báo mặc định (ASSUMPTION A-F06-008, Q-spec-F06-06).

Business Rule: Khung mẫu 30 phút của phiên bán hàng có hai sản phẩm cho Hook 00:00, Body SP1 01:30, Body SP2 13:30, Urgency 25:30, Outro 28:30 (cùng tỷ lệ). Mốc 00:00 hiển thị ngay khi phiên vào LIVE ở LiveDirectorClock. Khung review và knowledge xem Condition 5 và 6, LD_TimelinePlan_UC_002_SC_ALTERNATE_002 và LD_TimelinePlan_UC_002_SC_ALTERNATE_003.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Add the Default TPBVSK Repeat Milestone With the Sales Frame

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session type is sales <br>AND the session has two products of the TPBVSK category <br>AND the timeline is empty |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall add the 5 milestones of the sales frame at 00:00, 03:00, 27:00, 51:00 and 57:00 with the two "Body" milestones related to the products SP1 and SP2<br>The SW shall add one repeat milestone with the action type "Nhắc câu bắt buộc", the content "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh", `at_seconds` = 900 and `repeat_every_sec` = 900<br>The SW shall save the 6 milestones to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) with the empty timeline and the button "Áp dụng khung mẫu" |
| | Data | Planned duration = 3,600 seconds; session type = sales; products SP1 and SP2 with `category` = tpbvsk |
| Output Data | State | Session state = DRAFT<br>Timeline = 6 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists the 5 rows of the sales frame and the row "Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc" |
| | Data | 5 frame rows with `at_seconds` = 0, 180, 1620, 3060, 3420 and `sound` = on; 1 repeat row with `at_seconds` = 900, `repeat_every_sec` = 900, `product_id` = empty, `sound` = off |
| Acceptance Criteria | | 1. The 6 milestones shall appear in the list within 1 second after the button "Áp dụng khung mẫu" is tapped.<br>2. The repeat milestone shall hold `at_seconds` = 900 and `repeat_every_sec` = 900.<br>3. Each "Body" milestone shall carry the `product_id` of its product so that the switch to a TPBVSK product can be detected in Live. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_002_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001; LD_DictSync_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thêm một dòng mốc lặp cùng lúc với khung; nội dung câu lấy từ luật hiệu lực đã nạp |
| Source reference | | FR-TML-003: "Mặc định với TPBVSK: mỗi 15 phút và mỗi lần đổi sản phẩm TPBVSK"<br>BR-008: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-TML-002: "áp dụng 1 chạm, tự co giãn theo thời lượng"<br>FR-LIVE-007: "đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG, IF-DICT-RULES |

⚠️ Not yet confirmed (Q9): Then — khung mẫu áp dụng cho phiên có sản phẩm TPBVSK thêm luôn mốc lặp mặc định 15 phút (`at_seconds` = `repeat_every_sec` = 900, âm báo tắt vì mốc lặp chỉ phát tín hiệu) và mỗi mốc "Body" gắn sản phẩm được coi là mốc đổi sang sản phẩm; nguồn không nêu thời điểm tạo mặc định (ASSUMPTION A-F06-009, Q-spec-F06-07).

Business Rule: Ở Live mốc lặp chỉ phát tín hiệu cho Guardian (LD_DirectorClock_UC_003_SC_MAIN_001) và các mốc "Body" gắn sản phẩm TPBVSK là mốc đổi sản phẩm (LD_DirectorClock_UC_003_SC_ALTERNATE_001); thẻ nhắc do LiveGuardian hiển thị.

##### 3.2.2.2.2 Apply the Knowledge Frame With Two Knowledge Blocks

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session type is knowledge <br>AND the script of the session contains 2 knowledge blocks <br>AND the session has no product <br>AND the timeline is empty |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall add the milestone "Mở" at 00:00<br>The SW shall add the milestone "Kiến thức" at 03:00 with the content "Kiến thức 1"<br>The SW shall add the milestone "Kiến thức" at 22:30 with the content "Kiến thức 2"<br>The SW shall add the milestone "Q&A" at 45:00<br>The SW shall add the milestone "Kết" at 57:00<br>The SW shall save the 5 milestones to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) with the empty timeline and the button "Áp dụng khung mẫu" |
| | Data | Planned duration = 3,600 seconds; session type = knowledge; 2 knowledge blocks; no product |
| Output Data | State | Session state = DRAFT<br>Timeline = 5 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "00:00 · Mở", "03:00 · Kiến thức 1", "22:30 · Kiến thức 2", "45:00 · Q&A", "57:00 · Kết", each with "Âm báo bật" |
| | Data | 5 `timeline_items` rows: `at_seconds` = 0, 180, 1350, 2700, 3420; `action_type` = "Mở", "Kiến thức", "Kiến thức", "Q&A", "Kết"; `product_id` = empty; `sound` = on |
| Acceptance Criteria | | 1. The 5 milestones shall appear in the list within 1 second after the button "Áp dụng khung mẫu" is tapped.<br>2. The times shall equal 0, 180, 1,350, 2,700 and 3,420 seconds, i.e. 0 %, 5 %, 37.5 %, 75 % and 95 % of 3,600 seconds.<br>3. The number of "Kiến thức" milestones shall equal the number of knowledge blocks, i.e. 2. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_002_SC_MAIN_001; LD_SessionManagement_UC_002_SC_ALTERNATE_003; LD_ScriptGeneration_UC_001_SC_ALTERNATE_002 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đếm số khối `script_blocks` loại knowledge rồi chia đều đoạn 5–70 % |
| Source reference | | BR-002: "knowledge: Mở/Kiến thức×N/Q&A/Kết; Không cần giỏ hàng"<br>FR-TML-002: "Khung mẫu 30/60/90/120 phút cho từng loại phiên, áp dụng 1 chạm, tự co giãn theo thời lượng" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q10): Given/Then — số mốc "Kiến thức" N lấy từ số khối kịch bản loại knowledge (tối thiểu 1; chưa có kịch bản thì N = 1) và các mốc kiến thức không gắn sản phẩm; BR-002 chỉ ghi "Kiến thức×N" mà không nói N lấy từ đâu (ASSUMPTION A-F06-010, Q-beh-F06-03).

##### 3.2.2.2.3 Replace the Existing Milestones With the Review Frame

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session type is review <br>AND the session has no product <br>AND the timeline contains milestones at 10:00 and 25:00 and a repeat milestone every 20 minutes |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall remove the milestones at 10:00 and 25:00<br>The SW shall add the milestone "Mở" at 00:00<br>The SW shall add the milestone "Trải nghiệm" at 06:00<br>The SW shall add the milestone "Ưu-nhược" at 30:00<br>The SW shall add the milestone "Kết luận" at 54:00<br>The SW shall keep the repeat milestone every 20 minutes unchanged<br>The SW shall save the changes to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = 3 milestones including 1 repeat milestone |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) listing the milestones at 10:00 and 25:00 and the repeat milestone |
| | Data | Planned duration = 3,600 seconds; session type = review; milestones `at_seconds` = 600 and 1500; repeat milestone `at_seconds` = 1200 and `repeat_every_sec` = 1200 |
| Output Data | State | Session state = DRAFT<br>Timeline = 5 milestones including 1 repeat milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "00:00 · Mở", "06:00 · Trải nghiệm", "30:00 · Ưu-nhược", "54:00 · Kết luận" and the repeat milestone "Mốc lặp mỗi 20 phút" |
| | Data | The rows with `at_seconds` = 600 and 1500 are removed; 4 rows are added with `at_seconds` = 0, 360, 1800, 3240 and `sound` = on; the repeat row with `at_seconds` = 1200 and `repeat_every_sec` = 1200 is unchanged |
| Acceptance Criteria | | 1. The list shall show the 4 frame milestones and the repeat milestone within 1 second after the button "Áp dụng khung mẫu" is tapped.<br>2. The times shall equal 0, 360, 1,800 and 3,240 seconds, i.e. 0 %, 10 %, 50 % and 90 % of 3,600 seconds.<br>3. Exactly 2 existing milestones shall be removed and exactly 1 repeat milestone shall remain. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_002_SC_MAIN_001; LD_SessionManagement_UC_002_SC_ALTERNATE_001; LD_TimelinePlan_UC_003_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa các dòng không lặp rồi thêm các dòng của khung trong một thao tác ghi |
| Source reference | | FR-TML-002: "áp dụng 1 chạm, tự co giãn theo thời lượng"<br>BR-002: "review: Mở/Trải nghiệm/Ưu-nhược/Kết luận" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q11): Then — áp dụng khung thay toàn bộ mốc không lặp đang có và giữ nguyên mốc lặp, không hỏi xác nhận (đúng "1 chạm"); khung review không gắn sản phẩm; nguồn không nêu xử lý mốc có sẵn (ASSUMPTION A-F06-011, Q-beh-F06-04).

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Scale the Sales Frame to the Minimum Custom Duration of 10 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a custom planned duration of 10 minutes <br>AND the session type is sales <br>AND the session has two products and none belongs to the TPBVSK category <br>AND the timeline is empty |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall add the milestone "Hook" at 00:00<br>The SW shall add the milestone "Body" at 00:30 related to the product SP1 with the content "Body SP1"<br>The SW shall add the milestone "Body" at 04:30 related to the product SP2 with the content "Body SP2"<br>The SW shall add the milestone "Urgency" at 08:30<br>The SW shall add the milestone "Outro" at 09:30<br>The SW shall save the 5 milestones to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) with the empty timeline and the button "Áp dụng khung mẫu" |
| | Data | Planned duration = 600 seconds; session type = sales; products SP1 and SP2 (not TPBVSK) |
| Output Data | State | Session state = DRAFT<br>Timeline = 5 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "00:00 · Hook", "00:30 · Body SP1", "04:30 · Body SP2", "08:30 · Urgency", "09:30 · Outro" |
| | Data | 5 `timeline_items` rows: `at_seconds` = 0, 30, 270, 510, 570; `sound` = on |
| Acceptance Criteria | | 1. The times shall equal 0, 30, 270, 510 and 570 seconds, i.e. 0 %, 5 %, 45 %, 85 % and 95 % of 600 seconds.<br>2. All 5 times shall be at most 600 seconds, the planned duration.<br>3. The 5 milestones shall appear within 1 second after the button "Áp dụng khung mẫu" is tapped. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_002_SC_MAIN_001; LD_SessionManagement_UC_001_SC_EDGE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng phép nhân tỷ lệ với thời lượng 600 giây |
| Source reference | | FR-TML-002: "tự co giãn theo thời lượng"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}"<br>BR-002: "sales: Hook/Body×SP/Urgency/Outro" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q12): Given/Then — các khung 30/60/90/120 phút của FR-TML-002 dùng cùng vị trí tỷ lệ nên thời lượng tùy chỉnh 10–240 phút cũng có khung; bốn nút 30/60/90/120 chỉ là giá trị chọn sẵn của FR-SES-001; SessionSetup mô tả `default_timeline` là khung cho 4 thời lượng (LD_SessionManagement_UC_002_SC_MAIN_001) và nguồn không nói đó là bốn bộ khung riêng hay một bộ co giãn (ASSUMPTION A-F06-012, Q-spec-F06-08).

##### 3.2.2.3.2 Apply the Sales Frame When the Session Has No Product

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_002_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session type is sales <br>AND the session has no product <br>AND the timeline is empty |
| | When | The system detects that the user taps the button "Áp dụng khung mẫu" |
| | Then | The SW shall add the milestone "Hook" at 00:00<br>The SW shall add one milestone "Body" at 03:00 with no related product and the content "Body"<br>The SW shall add the milestone "Urgency" at 51:00<br>The SW shall add the milestone "Outro" at 57:00<br>The SW shall save the 4 milestones to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline) with the empty timeline and the button "Áp dụng khung mẫu" |
| | Data | Planned duration = 3,600 seconds; session type = sales; no `products` row |
| Output Data | State | Session state = DRAFT<br>Timeline = 4 milestones |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists "00:00 · Hook", "03:00 · Body", "51:00 · Urgency", "57:00 · Outro" |
| | Data | 4 `timeline_items` rows: `at_seconds` = 0, 180, 3060, 3420; `product_id` = empty for all; `sound` = on |
| Acceptance Criteria | | 1. Exactly 1 "Body" milestone shall be added when the session has 0 product.<br>2. The 4 milestones shall appear within 1 second after the button "Áp dụng khung mẫu" is tapped. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi không có sản phẩm, đoạn Body không chia và chỉ có một mốc |
| Source reference | | BR-002: "sales: Hook/Body×SP/Urgency/Outro"<br>FR-TML-002: "Khung mẫu 30/60/90/120 phút cho từng loại phiên, áp dụng 1 chạm, tự co giãn theo thời lượng" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q13): Then — phiên bán hàng chưa có sản phẩm vẫn nhận khung với đúng một mốc "Body" không gắn sản phẩm; nguồn không nêu trường hợp thiếu sản phẩm (ASSUMPTION A-F06-013, Q-beh-F06-05).

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — mọi loại phiên MVP (sales, review, knowledge) đều có khung và thời lượng luôn nằm trong 10–240 phút (FR-SES-001), nên áp dụng khung không có đầu vào sai; việc thay mốc đang có xem LD_TimelinePlan_UC_002_SC_ALTERNATE_003; (2) trạng thái phiên — timeline chỉ sửa được ở DRAFT và READY (T-STM dòng 1–4, Q1); (3) dịch vụ ngoài — không dùng mạng; (4) phần cứng — không dùng trực tiếp micro, loa, rung hay pin.

### 3.2.3 TimelinePlan – Define a Repeat Milestone
ID: LD_TimelinePlan_UC_003<br>
Description: The SW shall let the user define a repeat milestone that signals a mandatory phrase every N minutes, shall store N as the repeat interval of the milestone, shall offer the default interval of 15 minutes for the TPBVSK mandatory phrase, and shall reject an interval outside the range from 1 minute to the planned duration or a second repeat milestone for the same phrase.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Add the Repeat Milestone With the Default Interval of 15 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline is empty <br>AND the add-repeat-milestone form is displayed with the default interval of 15 minutes |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall add a repeat milestone with the action type "Nhắc câu bắt buộc" and the content "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>The SW shall set the first time of the repeat milestone to 15:00 and its repeat interval to 900 seconds<br>The SW shall set the sound of the repeat milestone to off<br>The SW shall save the repeat milestone to the local database<br>The SW shall display the row "Mốc lặp mỗi 15 phút" in the milestone list of S08 |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the form opened by the button "Thêm mốc lặp" with the interval 15 minutes |
| | Data | Planned duration = 3,600 seconds; products SP1 and SP2 with `category` = tpbvsk; TPBVSK mandatory phrase in the effective rules |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists the row "Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc"; the form is closed |
| | Data | One `timeline_items` row: `at_seconds` = 900, `repeat_every_sec` = 900, `action_type` = "Nhắc câu bắt buộc", `content` = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh", `product_id` = empty, `sound` = off |
| Acceptance Criteria | | 1. The repeat milestone shall be saved and shown within 1 second after the button "Lưu mốc lặp" is tapped.<br>2. The repeat interval shall equal 900 seconds, i.e. 15 × 60.<br>3. The first time shall equal 900 seconds, i.e. 15:00. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001; LD_DictSync_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thêm một dòng `timeline_items` có `repeat_every_sec`; nội dung câu lấy từ luật hiệu lực đã nạp |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút và mỗi lần đổi sản phẩm TPBVSK"<br>BR-008: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}"<br>FR-LIVE-007: "đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-SESSION-CONFIG, IF-DICT-RULES |

⚠️ Not yet confirmed (Q14): Then — mốc lặp có thời điểm đầu và chu kỳ cùng bằng N × 60 giây (lần phát đầu sau N phút), loại hành động "Nhắc câu bắt buộc", nội dung là câu bắt buộc của ngành, âm báo tắt vì mốc lặp chỉ phát tín hiệu; N mặc định 15 cho TPBVSK theo FR-TML-003; §7.1 `mandatory_phrases` cũng có `trigger` và `interval_min` nên chu kỳ có hai nơi lưu, nguồn không nêu quan hệ giữa chúng (ASSUMPTION A-F06-014, Q-spec-F06-09).

Business Rule: Ở Live đồng hồ đạo diễn phát tín hiệu từ 15:00 rồi mỗi 900 giây (LD_DirectorClock_UC_003_SC_MAIN_001); Guardian quyết có nhắc hay không theo điều kiện "chưa ghi nhận trong 15 phút gần nhất" (FR-LIVE-007). Mốc lặp không phải mốc có banner nên không tính vào tỷ lệ hoàn thành mốc.

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Add a Repeat Milestone With a Custom Interval of 20 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline is empty <br>AND the add-repeat-milestone form is filled with the interval 20 minutes |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall add a repeat milestone with the action type "Nhắc câu bắt buộc"<br>The SW shall set the first time of the repeat milestone to 20:00 and its repeat interval to 1200 seconds<br>The SW shall save the repeat milestone to the local database<br>The SW shall display the row "Mốc lặp mỗi 20 phút" in the milestone list of S08 |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-repeat-milestone form is open with the interval 20 minutes |
| | Data | Planned duration = 3,600 seconds; products SP1 and SP2 with `category` = tpbvsk; form interval = 20 minutes |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists the row "Mốc lặp mỗi 20 phút · Nhắc câu bắt buộc" |
| | Data | One `timeline_items` row: `at_seconds` = 1200, `repeat_every_sec` = 1200, `action_type` = "Nhắc câu bắt buộc", `sound` = off |
| Acceptance Criteria | | 1. The repeat interval shall equal 1,200 seconds, i.e. 20 × 60.<br>2. The repeat milestone shall be saved and shown within 1 second after the button "Lưu mốc lặp" is tapped. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_003_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cách ghi với chu kỳ mặc định, chỉ khác giá trị N |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc"<br>FR-TML-001: "Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-DICT-RULES |

##### 3.2.3.2.2 Change the Interval of an Existing Repeat Milestone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline contains a repeat milestone every 15 minutes for the TPBVSK mandatory phrase <br>AND the edit form of the repeat milestone is displayed with the interval changed to 10 minutes |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall change the repeat interval of the repeat milestone from 900 seconds to 600 seconds<br>The SW shall change the first time of the repeat milestone from 15:00 to 10:00<br>The SW shall save the change to the local database<br>The SW shall display the row "Mốc lặp mỗi 10 phút" in the milestone list of S08 |
| Input Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the edit form of the repeat milestone is open with the interval 10 minutes |
| | Data | Repeat milestone `at_seconds` = 900 and `repeat_every_sec` = 900; form interval = 10 minutes |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists the row "Mốc lặp mỗi 10 phút · Nhắc câu bắt buộc" |
| | Data | `at_seconds` changes from 900 to 600 and `repeat_every_sec` changes from 900 to 600; `action_type`, `content` and `sound` keep their saved values |
| Acceptance Criteria | | 1. The repeat interval shall equal 600 seconds, i.e. 10 × 60, within 1 second after the button "Lưu mốc lặp" is tapped.<br>2. The timeline shall contain exactly 1 repeat milestone. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cập nhật hai cột của một dòng `timeline_items` |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút …" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

#### 3.2.3.3 Edge Scenario
##### 3.2.3.3.1 Accept a Repeat Interval of 1 Minute

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline is empty <br>AND the add-repeat-milestone form is filled with the interval 1 minute |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall add a repeat milestone with the action type "Nhắc câu bắt buộc"<br>The SW shall set the first time of the repeat milestone to 01:00 and its repeat interval to 60 seconds<br>The SW shall save the repeat milestone to the local database |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-repeat-milestone form is open with the interval 1 minute |
| | Data | Planned duration = 3,600 seconds; form interval = 1 minute |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Unchanged — no sound is played while editing |
| | UI | S08 lists the row "Mốc lặp mỗi 1 phút · Nhắc câu bắt buộc" |
| | Data | One `timeline_items` row: `at_seconds` = 60, `repeat_every_sec` = 60, `sound` = off |
| Acceptance Criteria | | 1. The repeat milestone shall be accepted when the interval equals 1 minute, i.e. 60 seconds.<br>2. The repeat milestone shall be saved and shown within 1 second after the button "Lưu mốc lặp" is tapped. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — giá trị nguyên nhỏ nhất của khoảng hợp lệ |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB |

Business Rule: Với chu kỳ 1 phút đồng hồ đạo diễn phát tín hiệu mỗi 60 giây; Guardian vẫn chỉ nhắc khi câu chưa được ghi nhận trong 15 phút gần nhất (FR-LIVE-007).

#### 3.2.3.4 Exception Scenario
##### 3.2.3.4.1 Reject a Repeat Interval Longer Than the Planned Duration

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline is empty <br>AND the add-repeat-milestone form is filled with the interval 61 minutes |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall reject the repeat milestone<br>The SW shall display the message "Nhập số phút từ 1 đến 60"<br>The SW shall keep the timeline unchanged |
| Input Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-repeat-milestone form is open with the interval 61 minutes |
| | Data | Planned duration = 3,600 seconds; form interval = 61 minutes, i.e. 3,660 seconds |
| Output Data | State | Session state = DRAFT<br>Timeline = empty |
| | Audio | Unchanged — no sound is played |
| | UI | The form stays open and shows the message "Nhập số phút từ 1 đến 60" |
| | Data | No `timeline_items` row is added |
| Acceptance Criteria | | 1. The message shall appear within 1 second after the button "Lưu mốc lặp" is tapped.<br>2. The timeline shall contain 0 milestone after the rejection. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_003_SC_MAIN_001; LD_TimelinePlan_UC_003_SC_EDGE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra khoảng giá trị trước khi ghi |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc"<br>FR-SES-001: "Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}" |
| Interfaces | | IF-UI-TIMELINE, IF-SESSION-CONFIG |

⚠️ Not yet confirmed (Q15): Description và Then — chu kỳ N là số phút nguyên từ 1 đến thời lượng dự kiến của phiên (ở đây 1–60); nguồn chỉ nói "mỗi N phút", không nêu khoảng hợp lệ (ASSUMPTION A-F06-015, Q-spec-F06-10).

##### 3.2.3.4.2 Reject a Second Repeat Milestone for the Same Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TimelinePlan_UC_003_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The Timeline screen S08 is displayed <br>AND the session has a planned duration of 60 minutes <br>AND the session has two products of the TPBVSK category <br>AND the timeline contains a repeat milestone every 15 minutes for the TPBVSK mandatory phrase <br>AND the add-repeat-milestone form is displayed with the default interval of 15 minutes |
| | When | The system detects that the user taps the button "Lưu mốc lặp" |
| | Then | The SW shall reject the new repeat milestone<br>The SW shall display the message "Đã có mốc lặp cho câu bắt buộc này"<br>The SW shall keep the existing repeat milestone unchanged |
| Input Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Any |
| | UI | Screen = S08 (Timeline); the add-repeat-milestone form is open with the interval 15 minutes |
| | Data | Existing repeat milestone `at_seconds` = 900 and `repeat_every_sec` = 900 for the TPBVSK mandatory phrase |
| Output Data | State | Session state = DRAFT<br>Timeline = 1 repeat milestone |
| | Audio | Unchanged — no sound is played |
| | UI | The form stays open and shows the message "Đã có mốc lặp cho câu bắt buộc này" |
| | Data | No `timeline_items` row is added; the existing repeat row keeps `at_seconds` = 900 and `repeat_every_sec` = 900 |
| Acceptance Criteria | | 1. The message shall appear within 1 second after the button "Lưu mốc lặp" is tapped.<br>2. The timeline shall still contain exactly 1 repeat milestone. |
| Verification | | Test |
| Dependency | | LD_TimelinePlan_UC_003_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm tra trùng câu bắt buộc trong các mốc lặp trước khi ghi |
| Source reference | | FR-TML-003: "Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút …"<br>FR-LIVE-007: "đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc" |
| Interfaces | | IF-UI-TIMELINE, IF-LOCALDB, IF-DICT-RULES |

⚠️ Not yet confirmed (Q16): Then — mỗi câu bắt buộc có tối đa một mốc lặp trong timeline để Guardian không nhận tín hiệu trùng; người dùng muốn đổi chu kỳ thì sửa mốc sẵn có (LD_TimelinePlan_UC_003_SC_ALTERNATE_002); nguồn không nêu (ASSUMPTION A-F06-016, Q-beh-F06-06).

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001 thuộc LiveGuardian và NFR-PERF-002 thuộc LiveTeleprompter theo registry. Nguồn không nêu ngân sách thời gian cho thao tác lập timeline; độ trễ 1 giây ở Acceptance Criteria là tham số kiểm thử của scenario (Q3), không thành NFR.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Lập timeline chạy ở Pre-Live; việc giữ mốc sau khi đóng và mở lại app được nêu ở Acceptance Criteria của LD_TimelinePlan_UC_001_SC_MAIN_001 và LD_TimelinePlan_UC_001_SC_ALTERNATE_003.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): BR-004, NFR-PRIV-001 và NFR-PRIV-002 thuộc AccountPrivacy theo registry; TimelinePlanner không thu âm thanh hay transcript và không gọi mạng. NFR-SEC-001, NFR-SEC-002 và NFR-SEC-003 không liên quan vì mốc chỉ ghi cục bộ.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (có TalkBack ở Pre-Live) và NFR-USE-001 thuộc AppSettings theo registry. S08 là màn hình Pre-Live; nguồn không nêu yêu cầu giao diện riêng cho timeline ngoài các trường của mốc.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Nguồn không nêu ngân sách bộ nhớ hay dung lượng cho timeline (PD-07, PD-08); xem bảng 5.4.1.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry; các chuỗi "Thêm mốc", "Lưu mốc", "Áp dụng khung mẫu", "Thêm mốc lặp" và các thông báo lỗi nhập thuộc phạm vi đó.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. TimelinePlanner chỉ nhận chạm và hiển thị trên màn hình chuẩn của thiết bị; không dùng micro, loa, rung, pin hay cảm biến.

## 5.2 Operating System Impact
No impact identified. Chức năng không dùng quyền hay API hệ điều hành nào ngoài lưu trữ riêng của ứng dụng; không dùng luồng âm thanh (âm "Ting" chỉ phát ở Live do LiveDirectorClock).

## 5.3 Communication Impact
No impact identified. TimelinePlanner chạy hoàn toàn trên thiết bị và không gửi yêu cầu mạng; việc đồng bộ `timeline_items` lên Supabase không thuộc chức năng này.

## 5.4 Memory / Storage Impact

### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_TimelinePlan_UC_001_SC_MAIN_001,<br>LD_TimelinePlan_UC_001_SC_ALTERNATE_001,<br>LD_TimelinePlan_UC_001_SC_ALTERNATE_002,<br>LD_TimelinePlan_UC_001_SC_ALTERNATE_003,<br>LD_TimelinePlan_UC_001_SC_EDGE_001,<br>LD_TimelinePlan_UC_001_SC_EXCEPTION_001,<br>LD_TimelinePlan_UC_001_SC_EXCEPTION_002,<br>LD_TimelinePlan_UC_002_SC_MAIN_001,<br>LD_TimelinePlan_UC_002_SC_ALTERNATE_001,<br>LD_TimelinePlan_UC_002_SC_ALTERNATE_002,<br>LD_TimelinePlan_UC_002_SC_ALTERNATE_003,<br>LD_TimelinePlan_UC_002_SC_EDGE_001,<br>LD_TimelinePlan_UC_002_SC_EDGE_002,<br>LD_TimelinePlan_UC_003_SC_MAIN_001,<br>LD_TimelinePlan_UC_003_SC_ALTERNATE_001,<br>LD_TimelinePlan_UC_003_SC_ALTERNATE_002,<br>LD_TimelinePlan_UC_003_SC_EDGE_001,<br>LD_TimelinePlan_UC_003_SC_EXCEPTION_001,<br>LD_TimelinePlan_UC_003_SC_EXCEPTION_002 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to read the session data and the milestones of the timeline and to persist each milestone that is added, changed, deleted, applied from a template frame or defined as a repeat milestone, at the moment of the user's action. |
| Severity | Low |
| Risk | A milestone change may be lost - because the process can be killed before the write completes while the user is editing the timeline. |

Note: Mọi scenario của function này đọc hoặc ghi `timeline_items` nên đều có mặt ở bảng 5.4.1; không có scenario nào thiếu mục ở section 5.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-TML-001 | LD_TimelinePlan_UC_001_SC_MAIN_001, LD_TimelinePlan_UC_001_SC_ALTERNATE_001, LD_TimelinePlan_UC_001_SC_ALTERNATE_002, LD_TimelinePlan_UC_001_SC_ALTERNATE_003, LD_TimelinePlan_UC_001_SC_EDGE_001, LD_TimelinePlan_UC_001_SC_EXCEPTION_001, LD_TimelinePlan_UC_001_SC_EXCEPTION_002 |
| FR-TML-002 | LD_TimelinePlan_UC_002_SC_MAIN_001, LD_TimelinePlan_UC_002_SC_ALTERNATE_001, LD_TimelinePlan_UC_002_SC_ALTERNATE_002, LD_TimelinePlan_UC_002_SC_ALTERNATE_003, LD_TimelinePlan_UC_002_SC_EDGE_001, LD_TimelinePlan_UC_002_SC_EDGE_002 |
| FR-TML-003 | LD_TimelinePlan_UC_002_SC_ALTERNATE_001, LD_TimelinePlan_UC_003_SC_MAIN_001, LD_TimelinePlan_UC_003_SC_ALTERNATE_001, LD_TimelinePlan_UC_003_SC_ALTERNATE_002, LD_TimelinePlan_UC_003_SC_EDGE_001, LD_TimelinePlan_UC_003_SC_EXCEPTION_001, LD_TimelinePlan_UC_003_SC_EXCEPTION_002 |
| BR-002 (cite) | Khung timeline theo loại phiên: LD_TimelinePlan_UC_002_SC_MAIN_001, LD_TimelinePlan_UC_002_SC_ALTERNATE_002, LD_TimelinePlan_UC_002_SC_ALTERNATE_003, LD_TimelinePlan_UC_002_SC_EDGE_001, LD_TimelinePlan_UC_002_SC_EDGE_002; khối mặc định và dữ liệu `session_types` thuộc SessionSetup; bộ panic thuộc LiveDirectorClock |
| BR-008 (cite) | Mặc định lặp 15 phút của câu bắt buộc TPBVSK: LD_TimelinePlan_UC_002_SC_ALTERNATE_001, LD_TimelinePlan_UC_003_SC_MAIN_001; việc nhắc câu thuộc LiveGuardian |
| FR-SES-001 | Out of scope — SessionSetup (thời lượng 30/60/90/120 hoặc tùy chỉnh 10–240 phút); TimelinePlanner dùng thời lượng ở LD_TimelinePlan_UC_001_SC_EXCEPTION_001, LD_TimelinePlan_UC_002_SC_EDGE_001 và LD_TimelinePlan_UC_003_SC_EXCEPTION_001 |
| FR-SES-002 | Out of scope — SessionSetup (mỗi loại phiên quy định khung timeline); TimelinePlanner dùng ở LD_TimelinePlan_UC_002_SC_MAIN_001 |
| FR-LIVE-007 | Out of scope — LiveGuardian (nhắc câu bắt buộc); chỉ trích ở LD_TimelinePlan_UC_002_SC_ALTERNATE_001 và LD_TimelinePlan_UC_003_SC_MAIN_001 |
| FR-LIVE-009 | Out of scope — LiveDirectorClock (thông báo mốc, âm "Ting"); chỉ trích ở LD_TimelinePlan_UC_001_SC_ALTERNATE_002 |
| BG-2 | KPI tham chiếu — tỷ lệ hoàn thành mốc đo ở PostLiveReport; mốc do TimelinePlanner tạo ở LD_TimelinePlan_UC_001_SC_MAIN_001 và LD_TimelinePlan_UC_002_SC_MAIN_001 là mẫu số của KPI |
