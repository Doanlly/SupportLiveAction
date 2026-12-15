# LD
Software Requirement Specification — PreCheck

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (4 UC, 24 scenario) | Viết đầy đủ function F04 PreCheck theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): C1 (phát hành MVP) thêm LD_PreLiveCheck_UC_001_SC_ALTERNATE_008, kịch bản nhập từ tệp hoặc dán bị quét y hệt kịch bản gõ tay, không có đường bỏ qua quét; C2 (phát hành P2) thêm LD_PreLiveCheck_UC_001_SC_ALTERNATE_009 và LD_PreLiveCheck_UC_002_SC_ALTERNATE_001, đánh dấu và ghi nhãn "từ do bạn thêm" cho từ khóa riêng, không có gợi ý thay thế, không nói đây là vi phạm pháp lý. 4 UC giữ nguyên, 27 scenario (3 mới); chốt ghi chú màu theo PROP-01/B0 (màu đánh dấu ở S07 không đổi). Cập nhật 1.2, 1.3, 1.4, 2.1, 2.2, 3.1 (Condition 24 đến 26), 4.4, 5.1.1, 5.4.1 và 6. Giả định mới: A-F04-022 đến A-F04-024. | Áp dụng gói đề xuất PROP-01 đã được chủ dự án duyệt | Claude | - | - |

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
  - [3.2 PreLiveCheck](#32-prelivecheck)
    - [3.2.1 PreLiveCheck – Scan and Mark Script](#321-prelivecheck--scan-and-mark-script)
    - [3.2.2 PreLiveCheck – Review and Replace Flagged Phrase](#322-prelivecheck--review-and-replace-flagged-phrase)
    - [3.2.3 PreLiveCheck – Warn and Insert Missing Mandatory Phrase](#323-prelivecheck--warn-and-insert-missing-mandatory-phrase)
    - [3.2.4 PreLiveCheck – Confirm Start Live With Unresolved Findings](#324-prelivecheck--confirm-start-live-with-unresolved-findings)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Pre-check Scan Latency](#411-pre-check-scan-latency)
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
    - [5.4.1 RAM (Usage)](#541-ram-usage)
    - [5.4.2 Room (Usage)](#542-room-usage)
    - [5.4.3 Internal storage (Usage)](#543-internal-storage-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **PreCheck** (tiền kiểm kịch bản) của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng tiền kiểm trên màn hình S07 (Biên tập kịch bản + tiền kiểm): quét kịch bản trên thiết bị để tìm cụm từ cấm, đánh dấu theo mức severity, hiện popover lý do kèm gợi ý thay thế, cảnh báo thiếu câu bắt buộc và hộp xác nhận khi bắt đầu live còn tồn tại vấn đề. Nội dung được trình bày dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-PRE-001, FR-PRE-002, FR-PRE-003, FR-PRE-004, AC-PRE-002. Module đích: `ui` và `matcher`. Màn hình: S07. Feature: `PreLiveCheck`.

Chỉ trích dẫn (thuộc function khác): BR-006, BR-007, BR-001 (thuộc TextMatcher; PreCheck chỉ nhận kết quả khớp và không mô tả lại thuật toán), BR-008 (câu bắt buộc TPBVSK; thuộc LiveGuardian, PreCheck dùng nguyên văn để kiểm và chèn), BR-005 (thuộc AccountPrivacy và PostLiveReport; PreCheck không khẳng định tuân thủ), BR-003 (phân tầng Free/Pro, thuộc BillingEntitlement), FR-AI-003 (bộ lọc server và prompt chèn câu bắt buộc, thuộc ScriptAI), FR-TPL-001 và FR-TPL-003 (lưu/sửa block và mẫu, thuộc SessionSetup), FR-SES-003 (nhân bản phiên, thuộc SessionSetup), FR-LIVE-001 (checklist trước khi lên sóng, thuộc LiveSessionLifecycle). Dữ liệu dùng: §7.1 `banned_terms` (rationale, source_ref, replacement), `mandatory_phrases`, `script_blocks`; Phụ lục A và B chỉ là dữ liệu minh họa (không tạo nội dung từ điển, theo `DICTIONARY_RULES.md`).

Tiền kiểm chỉ nhắc và gợi ý; app không khẳng định kịch bản tuân thủ chính sách sàn hay pháp luật (BR-005, quy tắc trung thực PD-05).

Mở rộng đã duyệt (PROP-01, chủ dự án duyệt 2026-12-14): (C1, phát hành MVP) kịch bản nhập từ tệp `.md`/`.txt` hoặc dán (LD_TemplateLibrary_UC_005 của SessionSetup) luôn được quét y hệt kịch bản gõ tay, không có đường bỏ qua quét (LD_PreLiveCheck_UC_001_SC_ALTERNATE_008); (C2, phát hành P2) tiền kiểm đánh dấu từ khóa riêng của người dùng theo mức người dùng chọn và ghi nhãn "từ do bạn thêm", không có gợi ý thay thế của từ điển và không nói đây là vi phạm pháp lý (LD_PreLiveCheck_UC_001_SC_ALTERNATE_009, LD_PreLiveCheck_UC_002_SC_ALTERNATE_001). Màu đánh dấu ở S07 không đổi.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| PreCheck / tiền kiểm | Quét kịch bản trước khi live để tìm cụm từ cấm và câu bắt buộc còn thiếu; chạy trên thiết bị, dùng chung engine so khớp với Guardian |
| Severity | Mức của từ cấm: 1 = lưu ý, 2 = cảnh báo, 3 = nghiêm trọng |
| Mark / đánh dấu | Kiểu hiển thị của cụm khớp trong văn bản block theo severity: severity 1 gạch chân xám-vàng; severity 2 nền vàng `#FBBF24`; severity 3 nền đỏ `#DC2626` |
| Finding | Một kết quả của lần quét: cụm khớp (mục từ điển, severity, vị trí) hoặc câu bắt buộc còn thiếu; chỉ tồn tại tạm trên thiết bị, không phải sự kiện vi phạm |
| Popover | Khung nhỏ hiện khi chạm vào chỗ đánh dấu: lý do, nguồn chính sách, gợi ý thay thế, nút thay 1 chạm |
| Debounce | Chờ 300 ms kể từ lần sửa cuối rồi mới quét; sửa tiếp trong thời gian chờ thì tính lại từ đầu |
| Câu bắt buộc | Câu người bán phải nói theo ngành hàng; câu TPBVSK lấy nguyên văn theo BR-008 |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| Override | Người dùng chọn tiếp tục bắt đầu live dù còn cụm severity 3 hoặc thiếu câu bắt buộc (FR-PRE-004) |
| Allowlist | Ngữ cảnh được phép của một cụm cấm (ví dụ "không cam kết 100%"), do TextMatcher quyết định (BR-007) |
| Từ khóa riêng (personal keyword) | Cụm do người dùng tự thêm để tránh nói (PROP-01/C2), kèm mức 1–3 (mặc định 2); không phải mục từ điển nên không có lý do, nguồn chính sách và câu thay thế của từ điển; lưu cục bộ theo chủ và không rời máy |
| Nhãn nguồn (source label) | Nhãn "từ do bạn thêm" của mục luật có nguồn là từ khóa riêng; tiền kiểm hiện nhãn này trong popover; nhãn không nói đây là vi phạm pháp lý (PD-05) |
| Nhật ký kỹ thuật | Log cục bộ trên thiết bị, giữ 30 ngày (§7.2); chứa mục ghi override của PreCheck |
| p95 | Phân vị thứ 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Quy tắc từ điển (`DICTIONARY_RULES.md`) | - | Quy tắc nội dung từ điển, allowlist (5.7), câu bắt buộc nguyên văn (5.8), giới hạn trung thực (8) |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/PreCheck_QA.md` |
| 5 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Chủ dự án duyệt 2026-12-14; mục C1 (nhập kịch bản bằng dán hoặc tệp) và C2 (từ khóa riêng) làm thêm 3 scenario cho PreCheck |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario của feature 3.2 PreLiveCheck (4 UC: quét và đánh dấu, xem lý do và thay thế, cảnh báo câu bắt buộc, xác nhận khi bắt đầu live).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của PreCheck: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with PreCheck |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Sửa văn bản block, chạm vào chỗ đánh dấu, bấm thay thế, "Chèn vào Block" và "Bắt đầu Live" trên S07 |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S07: văn bản có đánh dấu, popover, cảnh báo câu bắt buộc, hộp xác nhận |
| EXT-SCRIPT-AI | Chức năng ScriptAI (S06) | Internal service | Trả kịch bản do AI sinh ra (đã qua bộ lọc server FR-AI-003) cho trình biên tập S07; PreCheck không gọi Edge Function |
| EXT-SESSION-SETUP | Chức năng SessionSetup (nhập kịch bản bằng dán hoặc chọn tệp, LD_TemplateLibrary_UC_005) | Internal service | Lưu kịch bản nhập từ tệp `.md`/`.txt` hoặc văn bản dán thành block rồi báo cho PreCheck qua IF-SCRIPT-SCAN; PreCheck quét kịch bản này như mọi kịch bản và không có đường bỏ qua quét (PROP-01/C1) |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher; bên gọi trong TextMatcher gọi là EXT-PRECHECK) | Internal service | Nhận văn bản kịch bản; trả danh sách khớp (mã mục, severity, cơ sở khớp, cụm khớp, vị trí ký tự, câu thay thế, nhãn nguồn) hoặc độ phủ câu bắt buộc, hoặc trạng thái "index not ready" |
| EXT-DICT | Từ điển cục bộ | Data store | Cấp luật hiệu lực của phiên (BR-001), câu bắt buộc theo ngành, và lý do (`rationale`) cùng nguồn chính sách (`source_ref`) của từng mục theo mã mục |
| EXT-PERSONAL-KW | Từ khóa riêng của người dùng (PersonalKeywords, chức năng AppSettings; kho cục bộ theo chủ: khách hoặc tài khoản) | Data store | Cấp danh sách từ khóa riêng hiện hành của chủ hiện tại để TextMatcher hợp nhất vào luật hiệu lực của lần quét (LD_EffectiveRules_UC_002); PreCheck không ghi vào kho này (PROP-01/C2) |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) và nhật ký kỹ thuật | Data store | Lưu nội dung block sau khi thay thế/chèn câu; nhận mục ghi override (nhật ký kỹ thuật, 30 ngày) |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Nhận báo "tiền kiểm xong" (DRAFT → READY) và yêu cầu bắt đầu (READY → PRECHECK); hiển thị checklist S09 |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-SCRIPT-SCAN | ScriptAI / SessionSetup → PreCheck | thông báo có kịch bản hoặc block mới được lưu (block và câu đọc từ cơ sở dữ liệu cục bộ) | Kích hoạt quét khi AI trả kết quả (FR-PRE-001) hoặc khi kịch bản nhập từ tệp hoặc dán được lưu (PROP-01/C1) |
| IF-PRECHECK-INPUT | Người dùng → S07 | sửa văn bản, chạm đánh dấu, nút thay thế, "Chèn vào Block", "Bắt đầu Live", nút của hộp xác nhận, mở S07 | Hành động của người dùng trên S07 |
| IF-DICT-RULES | Dict → PreCheck/matcher | danh sách luật hiệu lực và câu bắt buộc của phiên (BR-001) | Luật dùng cho quét và cho kiểm câu bắt buộc |
| IF-PERSONAL-KEYWORDS | PersonalKeywords → PreCheck → TextMatcher | danh sách từ khóa riêng của chủ hiện tại: cụm, mức 1–3 (hoặc chưa chọn) | PreCheck đọc danh sách hiện hành rồi chuyển cho TextMatcher hợp nhất vào luật hiệu lực của lần quét; chỉ trong bộ nhớ, không gửi qua mạng (PROP-01/C2) |
| IF-MATCH-REQUEST | PreCheck → TextMatcher | văn bản kịch bản đã viết cần quét; câu bắt buộc cần đo độ phủ | Yêu cầu tìm cụm cấm hoặc đo độ phủ câu bắt buộc trong văn bản đã viết |
| IF-MATCH-RESULT | TextMatcher → PreCheck | danh sách khớp (mã mục, severity, cơ sở khớp, cụm khớp, vị trí ký tự, câu thay thế, nhãn nguồn), tỷ lệ độ phủ, hoặc trạng thái "index not ready" | PreCheck chỉ dùng kết quả này, không tự so khớp; lý do và nguồn chính sách lấy từ từ điển cục bộ theo mã mục; mục có nhãn nguồn "từ do bạn thêm" (từ khóa riêng) không có lý do, nguồn chính sách hay câu thay thế |
| IF-PRECHECK-UI | PreCheck → S07 | đánh dấu, popover, cảnh báo câu bắt buộc, hộp xác nhận, trạng thái nút "Bắt đầu Live" | Hiển thị trên S07 |
| IF-LOCALDB | PreCheck ↔ Room / nhật ký kỹ thuật | đọc/ghi nội dung block; ghi mục override | Offline-first |
| IF-PRECHECK-SESSION | PreCheck ↔ trạng thái phiên | báo tiền kiểm xong (DRAFT → READY); yêu cầu bắt đầu (READY → PRECHECK) | Chuyển trạng thái phiên |
| IF-PRECHECK-RESULT | PreCheck → live-engine | kết quả override FR-PRE-004 đã ghi log | Điều kiện để vào PRECHECK/LIVE khi kịch bản còn mục severity 3 hoặc thiếu câu bắt buộc |

## 2.2 SW Boundary
**In Scope**
- Quét kịch bản trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300 ms), dùng chung engine với Guardian (FR-PRE-001, BR-006).
- Đánh dấu theo severity: 1 gạch chân xám-vàng, 2 nền vàng `#FBBF24`, 3 nền đỏ `#DC2626` (FR-PRE-002).
- Popover lý do, nguồn chính sách, gợi ý thay thế và nút thay 1 chạm; "cam kết khỏi 100%" severity 3 đổi thành "hỗ trợ cải thiện, hiệu quả tùy cơ địa" (FR-PRE-002, AC-PRE-002).
- Cảnh báo câu bắt buộc còn thiếu và nút "Chèn vào Block" (FR-PRE-003, BR-008).
- Hộp xác nhận khi bấm "Bắt đầu Live" còn severity 3 hoặc thiếu câu bắt buộc; override và ghi log; chuyển READY → PRECHECK (FR-PRE-004, FR-LIVE-001 chỉ trích).
- Chuyển DRAFT → READY khi tiền kiểm của kịch bản đã nạp xong (§5.2 "kịch bản + tiền kiểm xong").
- Quét kịch bản nhập từ tệp hoặc dán y hệt kịch bản gõ tay: cùng engine, cùng đánh dấu, cùng cổng DRAFT → READY; không có đường bỏ qua quét (PROP-01/C1; LD_PreLiveCheck_UC_001_SC_ALTERNATE_008).
- Đánh dấu từ khóa riêng của người dùng theo mức người dùng chọn và ghi nhãn "từ do bạn thêm" trong popover, không có gợi ý thay thế của từ điển và không nói đây là vi phạm pháp lý (PROP-01/C2, phát hành P2; LD_PreLiveCheck_UC_001_SC_ALTERNATE_009, LD_PreLiveCheck_UC_002_SC_ALTERNATE_001).

**Out of Scope**
- Chuẩn hóa văn bản, so khớp âm tiết, allowlist, tính luật hiệu lực (BR-006, BR-007, BR-001) — chức năng TextMatcher; PreCheck chỉ nhận kết quả khớp.
- Nội dung từ điển và câu bắt buộc, đồng bộ và quản trị từ điển (FR-DICT-001, FR-DICT-002, FR-ADM-001, FR-ADM-002) — chức năng DictionarySync; tài liệu này không tạo nội dung từ điển.
- Sinh kịch bản bằng AI, bộ lọc server, quota, prompt chèn câu bắt buộc (FR-AI-001..FR-AI-005) — chức năng ScriptAI.
- Tạo/sửa/xóa kịch bản, kéo thả block, thư viện mẫu, lưu nội dung block (FR-TPL-001, FR-TPL-002, FR-TPL-003) và nhân bản phiên (FR-SES-003) — chức năng SessionSetup; PreCheck chỉ phản ứng khi văn bản đổi và ghi lại nội dung đã thay/chèn qua cùng cơ chế lưu.
- Nhập kịch bản bằng dán hoặc chọn tệp: đọc clipboard và tệp, tách thành block, giới hạn và lỗi nhập (PROP-01/C1) — chức năng SessionSetup (LD_TemplateLibrary_UC_005); PreCheck chỉ nhận thông báo có kịch bản mới được lưu.
- Quản lý từ khóa riêng (thêm, sửa, xóa, lưu cục bộ, trần số mục) và hợp nhất vào luật hiệu lực (PROP-01/C2) — chức năng AppSettings (PersonalKeywords) và TextMatcher (LD_EffectiveRules_UC_002); cảnh báo Live cho từ khóa riêng thuộc LiveGuardian.
- Khung timeline (FR-TML-001, FR-TML-002, FR-TML-003) — chức năng TimelinePlanner.
- Checklist trước khi lên sóng (quyền micro, test micro, pin, Không làm phiền, từ điển đã đồng bộ) và chuyển PRECHECK → LIVE (FR-LIVE-001, §5.2) — chức năng LiveSessionLifecycle.
- Cảnh báo từ cấm và nhắc câu bắt buộc lúc đang live (FR-LIVE-005, FR-LIVE-006, FR-LIVE-007) — chức năng LiveGuardian.
- Tiền kiểm nội dung panic do Pro tự soạn (FR-LIVE-010 "nội dung panic PHẢI đã qua tiền kiểm") — chức năng LiveDirectorClock (PanicButtons); chức năng đó dùng lại cùng engine, PreCheck không định nghĩa màn hình soạn panic.
- Tuyên bố miễn trừ trong onboarding và báo cáo (BR-005) — chức năng AccountPrivacy và PostLiveReport; PreCheck không hiển thị câu nào khẳng định kịch bản "tuân thủ" hay "an toàn".
- Tương phản, cỡ chữ, TalkBack (NFR-A11Y-001, FR-SET-001) — chức năng AppSettings.

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). PreCheck hoạt động khi phiên ở `DRAFT` và `READY`; việc bấm "Bắt đầu Live" ở `READY` được PreCheck kiểm trước khi phiên sang `PRECHECK` (checklist S09 thuộc LiveSessionLifecycle). Nguồn không định nghĩa "tiền kiểm xong" nên SRS này hiểu là lần quét của kịch bản đã nạp hoàn tất, bất kể còn cụm bị đánh dấu hay không (xem Q1).

#### State Machine: SM_PRECHECK_MODES — Chế độ vận hành liên quan
Initial: DRAFT · Final: PRECHECK
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | lần quét của kịch bản đã nạp hoàn tất | kịch bản có ít nhất 1 block | READY | Nút "Bắt đầu Live" được bật | Xem Q1 |
| 2 | READY | người dùng sửa văn bản block (sau 300 ms) hoặc thay/chèn câu | — | READY | Quét lại, làm mới đánh dấu và cảnh báo | FR-PRE-001 |
| 3 | READY | người dùng bấm "Bắt đầu Live" | không còn severity 3 và không thiếu câu bắt buộc | PRECHECK | Hiện checklist S09 | Xem Q2 |
| 4 | READY | người dùng bấm "Bắt đầu Live" | còn severity 3 hoặc thiếu câu bắt buộc | READY | Hiện hộp xác nhận | FR-PRE-004 |
| 5 | READY | người dùng chọn tiếp tục trong hộp xác nhận (override) | — | PRECHECK | Ghi 1 mục log; hiện checklist S09 | FR-PRE-004 |
| 6 | READY | người dùng chọn quay lại sửa trong hộp xác nhận | — | READY | Đóng hộp; về S07 | |

⚠️ Not yet confirmed (Q1): T-STM dòng 1 và 2 — DRAFT → READY khi lần quét của kịch bản đã nạp hoàn tất (không đòi sạch cụm cấm), nút "Bắt đầu Live" chỉ bật từ READY, và sửa văn bản ở READY không đưa phiên về DRAFT; SRS nguồn chỉ ghi "kịch bản + tiền kiểm xong" (ASSUMPTION A-F04-002, Q-spec-F04-02).

⚠️ Not yet confirmed (Q2): T-STM dòng 3–5 — cổng FR-PRE-004 đặt ở thời điểm bấm "Bắt đầu Live" tại READY (READY → PRECHECK) theo phân công của registry; chữ "override" ở dòng PRECHECK → LIVE của §5.2 được hiểu là override các mục checklist FR-LIVE-001 (thuộc LiveSessionLifecycle), khác với override của hộp xác nhận này; nút "Bắt đầu Live" có mặt trên S07 khi phiên ở READY; SRS LiveSessionLifecycle đang giả định nút "Bắt đầu" ở S08 và nút "Bắt đầu Live" ở S09, cần chốt một màn hình (ASSUMPTION A-F04-015, Q-spec-F04-10).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in DRAFT state | 1. Session state = DRAFT. 2. The session was created and its script is being prepared on S07. 3. The "Bắt đầu Live" button is disabled. |
| 2 | The session is in READY state | Session state = READY; the script and the pre-check scan are complete. |
| 3 | The session has a loaded script | The session has a script with at least one block, stored on the device. |
| 4 | The device is offline | No network connectivity is available. |
| 5 | the dictionary contains the severity 3 term "cam kết khỏi 100%" | The term exists in the effective rules of the session with severity 3 and the replacement "hỗ trợ cải thiện, hiệu quả tùy cơ địa" (AC-PRE-002). |
| 6 | the dictionary contains the severity 2 term "tốt nhất" | The term exists in the effective rules of the session with severity 2 and the replacement "được nhiều khách yêu thích". |
| 7 | the dictionary contains a severity 1 term | The effective rules of the session contain at least one term with severity 1; the term and its replacement are defined by the dictionary. |
| 8 | the dictionary contains the allowlist context "không cam kết 100%" | The effective rules of the session contain the allowlist context "không cam kết 100%" for the term "cam kết 100%" (BR-007). |
| 9 | the script contains the marked severity 3 phrase "cam kết khỏi 100%" | The script contains "cam kết khỏi 100%" in a block and the phrase is marked with severity 3 on S07. |
| 10 | the script contains the marked severity 3 phrase "cam kết khỏi 100%" twice | The script contains "cam kết khỏi 100%" in two different sentences and both occurrences are marked with severity 3 on S07. |
| 11 | the popover of a marked phrase is displayed | The popover of a marked phrase is displayed on S07 with the reason, the policy source, the suggested replacement and the replace button. |
| 12 | the session requires the TPBVSK mandatory phrase | The categories of the session include tpbvsk (chosen for the session or added by a TPBVSK product), and the effective rules of the session contain the TPBVSK mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (BR-008). |
| 13 | the session does not require the TPBVSK mandatory phrase | The categories of the session do not include tpbvsk, so the TPBVSK mandatory phrase is not a required phrase of the session. |
| 14 | the script does not contain the TPBVSK mandatory phrase | No sentence of the script contains the full TPBVSK mandatory phrase (all 17 syllables in order) after the BR-006 normalization. |
| 15 | the script contains the TPBVSK mandatory phrase | At least one sentence of the script contains the full TPBVSK mandatory phrase (all 17 syllables in order) after the BR-006 normalization. |
| 16 | the mandatory phrase warning is displayed | The warning that the TPBVSK mandatory phrase is missing is displayed on S07 with the button "Chèn vào Block". |
| 17 | the script contains a severity 3 phrase | At least one phrase of the script is marked with severity 3 on S07. |
| 18 | the script contains no severity 3 phrase | No phrase of the script is marked with severity 3 on S07; marks of severity 1 or 2 may remain. |
| 19 | a pre-check scan is pending | The last edit of the script was made less than 300 ms ago and the scan of that edit has not started. |
| 20 | the confirmation dialog is displayed | The confirmation dialog of the start is displayed on S07 and waits for the decision of the user. |
| 21 | the technical log cannot be written | A write of the pre-check to the technical log fails, for example because the internal storage is full. |
| 22 | The rule index is ready | Rule index state = Ready: the effective rules of the session are held in memory and the matcher answers a match request of the written script text (same wording as the TextMatcher condition). |
| 23 | the rule index is not ready | Rule index state = Loading: the matcher is still loading the effective rules of the session into memory and answers a match request with the status "index not ready". |
| 24 | the script was created by importing a file or pasted text | The script of the session was created by LD_TemplateLibrary_UC_005 from a `.md` or `.txt` file or from pasted text and is stored on the device as ordinary blocks (PROP-01/C1); the session stays in DRAFT state until the scan completes. |
| 25 | the effective rules contain the personal keywords | The effective rules of the session, merged by LD_EffectiveRules_UC_002, contain the personal keyword "shop hoa mai" of level 3 and the personal keyword "nói thật là" of the default level 2; every personal entry has the source label "từ do bạn thêm" and no replacement (PROP-01/C2). |
| 26 | the script contains the marked personal keyword "shop hoa mai" | The script contains "Shop Hoa Mai" in a block and the phrase is marked with the style of level 3 on S07 (PROP-01/C2). |

## 3.2 PreLiveCheck
Description: Quét kịch bản trên thiết bị (không cần mạng) để đánh dấu cụm từ cấm theo severity, cho người dùng xem lý do và thay thế 1 chạm, cảnh báo và chèn câu bắt buộc còn thiếu, và chặn nhẹ (hộp xác nhận, có override) khi bắt đầu live mà còn vấn đề. Chuẩn hóa và so khớp do TextMatcher thực hiện; nội dung từ điển do DictionarySync cung cấp; các cụm "cam kết khỏi 100%", "tốt nhất" và câu TPBVSK dưới đây là dữ liệu minh họa theo AC-PRE-002, Phụ lục A và BR-008, không phải nội dung từ điển. Từ PROP-01, kịch bản nhập từ tệp hoặc dán cũng được quét như mọi kịch bản (C1), và từ khóa riêng của người dùng được đánh dấu kèm nhãn "từ do bạn thêm" (C2, phát hành P2).

### 3.2.1 PreLiveCheck – Scan and Mark Script
ID: LD_PreLiveCheck_UC_001<br>
Description: The SW shall scan the script of the session on the device for phrases of the effective dictionary rules whenever the AI returns a result or the user edits the script text, and shall mark each matched phrase according to its severity.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Scan Script and Mark Severity 3 Phrase When the AI Result Arrives

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The rule index is ready <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The system receives the AI script result containing the phrase "cam kết khỏi 100%" |
| | Then | The SW shall scan all sentences of the script on the device<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background<br>The SW shall set the session state to READY<br>The SW shall enable the button "Bắt đầu Live" |
| Input Data | State | Session state = DRAFT<br>Rule index state = Ready<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S06 (Tạo kịch bản AI) while the AI request is in progress |
| | Data | AI script result of 5 blocks and 20 sentences, one sentence contains "cam kết khỏi 100%"; matched term severity = 3; replacement = "hỗ trợ cải thiện, hiệu quả tùy cơ địa" |
| Output Data | State | Session state = READY<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the script<br>Phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF`<br>Button "Bắt đầu Live" = enabled |
| | Data | One finding held on the device (term id, severity 3, position of the phrase); no violation event stored; no network request sent |
| Acceptance Criteria | | 1. The marks shall be displayed within 500 ms (p95) after the AI script result is received, without the 300 ms debounce wait.<br>2. The phrase "cam kết khỏi 100%" shall be displayed with the background `#DC2626`.<br>3. The session state shall be READY after the scan completes.<br>4. The button "Bắt đầu Live" shall be enabled: 1 enabled button on S07.<br>5. The scan shall store 0 violation events and shall send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_ScriptGeneration_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — matcher là module Kotlin thuần chạy trên thiết bị; đánh dấu là kiểu hiển thị chuẩn của văn bản Compose; không cần mạng; thời điểm nạp chỉ mục luật vào RAM trước khi quét xem ghi chú RULEINDEX bên dưới |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả; engine dùng chung với Guardian (BR-006)<br>FR-PRE-002: severity 3 nền đỏ `#DC2626`<br>BR-006: chuẩn hóa và so khớp theo âm tiết (engine dùng chung)<br>FR-AI-003: server đã lọc và thay mục severity 3 nhưng client vẫn quét độc lập<br>§5.2: DRAFT → READY khi "kịch bản + tiền kiểm xong" |
| Interfaces | | IF-SCRIPT-SCAN, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q3): Description/When và Acceptance Criteria 1 — debounce 300 ms chỉ áp cho lần người dùng sửa; kết quả AI được quét ngay khi nhận (SRS nguồn đặt "debounce 300ms" ngay sau "khi người dùng sửa văn bản") (ASSUMPTION A-F04-001, Q-spec-F04-01).

⚠️ Not yet confirmed (Q1): Then/Output State — phiên sang READY khi lần quét hoàn tất, không đòi sạch cụm cấm; nút "Bắt đầu Live" được bật ở READY (ASSUMPTION A-F04-002, Q-spec-F04-02).

⚠️ Not yet confirmed (Q4): Condition 5, Input Data và Output Data — cụm "cam kết khỏi 100%" và gợi ý "hỗ trợ cải thiện, hiệu quả tùy cơ địa" lấy theo AC-PRE-002; Phụ lục A nêu "cam kết 100%" với gợi ý "nhiều khách phản hồi tích cực" (đã dùng ở LiveGuardian) — hai dữ liệu minh họa khác nhau cho cùng ý (ASSUMPTION A-F04-004, Q-spec-F04-04).

Đã chốt (PROP-01/B0): Output UI — màn S07 (Pre-Live, không thuộc Live) giữ nền `#DC2626` cho severity 3 theo FR-PRE-002; chữ `#FFFFFF` trên nền đó đạt 4,83:1 (chữ `#000000` chỉ đạt 4,35:1) nên đạt ngưỡng tối thiểu 4,5:1 của S07, còn ngưỡng 7:1 của NFR-A11Y-001 chỉ áp cho Live; không đổi màu (chủ dự án duyệt 2026-12-14).

⚠️ Not yet confirmed (Q6): Acceptance Criteria 1 — 500 ms (p95) là số của agent; nguồn không nêu thời gian quét (ASSUMPTION A-F04-005, Q-beh-F04-01).

⚠️ Not yet confirmed (Q7): Given/Input State — lần quét văn bản đã viết cần chỉ mục luật đã sẵn sàng; TextMatcher nạp chỉ mục lúc PRECHECK nhưng cũng định nghĩa phép khớp văn bản đã viết ở trạng thái ngoài LIVE; giả định chỉ mục được nạp khi mở S07 (≤1 giây theo TextMatcher), các scenario quét khác chạy sau khi chỉ mục sẵn sàng, và thời gian nạp không tính vào ngân sách 500 ms (ASSUMPTION A-F04-021, Q-beh-F04-09).

⚠️ Not yet confirmed (Q8): Output Data/Acceptance Criteria 5 — kết quả quét chỉ giữ tạm trên thiết bị, không ghi `violation_events` (bảng đó dành cho lúc live: có `at_seconds`) (ASSUMPTION A-F04-006, Q-beh-F04-02).

Business Rule: PreCheck dùng đúng engine và luật hiệu lực của Guardian (BR-006, BR-001) và chỉ nhận kết quả khớp từ TextMatcher. Lần quét của máy khách độc lập với bộ lọc server (FR-AI-003) vì từ điển trên máy có thể khác bản server. Kết quả AI của một block tạo lại (FR-AI-005) cũng là "AI trả kết quả". Đánh dấu chỉ là gợi ý, không khẳng định tuân thủ (BR-005).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Scan Edited Text 300 ms After the Last Edit

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The user edits a sentence of a block so that it contains "cam kết khỏi 100%" |
| | Then | The SW shall start the scan 300 ms after the last edit<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY<br>Button "Bắt đầu Live" = enabled |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | Script of 5 blocks with 0 marks of severity 3 before the edit; no further edit after the last one; matched term severity = 3 |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF` |
| | Data | One finding held on the device (term id, severity 3, position of the phrase); no violation event stored |
| Acceptance Criteria | | 1. The scan shall start no earlier than 300 ms and no later than 350 ms after the last edit.<br>2. The marks shall be displayed within 500 ms (p95) after the scan starts.<br>3. The phrase shall be displayed with the background `#DC2626`.<br>4. The session state shall remain READY.<br>5. The scan shall store 0 violation events. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chờ 300 ms sau lần gõ cuối là thao tác chuẩn trên luồng sự kiện nhập văn bản; quét chạy cùng chỉ mục như ở MAIN_001 |
| Source reference | | FR-PRE-001: quét khi người dùng sửa văn bản (debounce 300ms)<br>FR-PRE-002: severity 3 nền đỏ `#DC2626`<br>FR-TPL-001: sửa nội dung từng block |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q3): Acceptance Criteria 1 — sai số 50 ms (300–350 ms) là số của agent; nguồn chỉ nêu "debounce 300ms"; debounce kiểu "chờ yên 300 ms sau lần sửa cuối" (ASSUMPTION A-F04-001, Q-spec-F04-01).

⚠️ Not yet confirmed (Q6): Acceptance Criteria 2 — 500 ms (p95) là số của agent (ASSUMPTION A-F04-005, Q-beh-F04-01).

##### 3.2.1.2.2 Mark Severity 2 Phrase With Yellow Background

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND the dictionary contains the severity 2 term "tốt nhất" |
| | When | The user edits a sentence of a block so that it contains "tốt nhất" |
| | Then | The SW shall start the scan 300 ms after the last edit<br>The SW shall mark the phrase "tốt nhất" with a yellow background<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY<br>Button "Bắt đầu Live" = enabled |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | Matched term severity = 2; replacement = "được nhiều khách yêu thích"; no further edit after the last one |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase "tốt nhất" = background Yellow `#FBBF24` with text `#000000` |
| | Data | One finding held on the device (term id, severity 2, position of the phrase); no violation event stored |
| Acceptance Criteria | | 1. The scan shall start no earlier than 300 ms and no later than 350 ms after the last edit.<br>2. The phrase shall be displayed with the background `#FBBF24` and the text `#000000` (contrast 12,58:1).<br>3. The session state shall remain READY.<br>4. The scan shall store 0 violation events. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường quét như severity 3; chỉ khác kiểu hiển thị |
| Source reference | | FR-PRE-002: severity 2 nền vàng `#FBBF24`<br>FR-PRE-001: quét khi người dùng sửa văn bản (debounce 300ms)<br>BR-003: Free có toàn bộ severity 3 và câu bắt buộc, Pro có bộ luật theo ngành đầy đủ (§10.1: severity 1–2) |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q9): Product Variant = Pro — BR-003 và §10.1 gán mục severity 1–2 cho gói Pro, nhưng Phụ lục A đặt "tốt nhất" ở nền tảng "all", ngành "all", mức 2; theo cùng quyết định với LiveGuardian (ASSUMPTION A-F04-007, Q-spec-F08-04).

⚠️ Not yet confirmed (Q5): Output UI — màu chữ `#000000` trên nền `#FBBF24` (12,58:1) là giả định; nguồn chỉ nêu nền vàng `#FBBF24` (ASSUMPTION A-F04-003, Q-spec-F04-15).

Business Rule: Mức severity 2 của "tốt nhất" là đề xuất của đội ngũ (Phụ lục A), không phải danh sách chính thức của sàn (A-5); app chỉ nhắc.

##### 3.2.1.2.3 Mark Severity 1 Phrase With Underline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND the dictionary contains a severity 1 term |
| | When | The user edits a sentence of a block so that it contains the severity 1 term |
| | Then | The SW shall start the scan 300 ms after the last edit<br>The SW shall mark the phrase with a grey-yellow underline and without a background<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY<br>Button "Bắt đầu Live" = enabled |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | Matched term severity = 1; no further edit after the last one |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase = underline in grey-yellow, background = none |
| | Data | One finding held on the device (term id, severity 1, position of the phrase); no violation event stored |
| Acceptance Criteria | | 1. The scan shall start no earlier than 300 ms and no later than 350 ms after the last edit.<br>2. The phrase shall be displayed with 1 underline and with 0 background fill.<br>3. The session state shall remain READY.<br>4. The scan shall store 0 violation events. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — gạch chân là kiểu hiển thị chuẩn của văn bản; chưa có token màu cho "xám-vàng" (xem câu hỏi bên dưới) |
| Source reference | | FR-PRE-002: severity 1 gạch chân xám-vàng<br>FR-PRE-001: quét khi người dùng sửa văn bản (debounce 300ms)<br>BR-003: mục severity 1–2 thuộc bộ chuyên sâu của gói Pro (§10.1) |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q10): Output UI — nguồn nêu "gạch chân xám-vàng" mà §6 không có token màu tương ứng; SRS này không đặt mã màu, SWE.3 dùng một hằng số duy nhất sau khi chủ dự án chốt (ASSUMPTION A-F04-008, Q-spec-F04-05).

⚠️ Not yet confirmed (Q9): Product Variant = Pro; Phụ lục A không có mục severity 1 nên "a severity 1 term" là mục minh họa tổng quát, không bịa cụm cụ thể (ASSUMPTION A-F04-007, Q-spec-F08-04).

Business Rule: Severity 1 chỉ là lưu ý, không chặn việc bắt đầu live (xem LD_PreLiveCheck_UC_004_SC_ALTERNATE_003).

##### 3.2.1.2.4 Not Mark a Phrase in an Allowlisted Context

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND the dictionary contains the allowlist context "không cam kết 100%" |
| | When | The user edits a sentence of a block so that it contains "không cam kết 100%" |
| | Then | The SW shall start the scan 300 ms after the last edit<br>The SW shall not mark any phrase in the sentence<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY<br>Button "Bắt đầu Live" = enabled |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | Sentence contains "không cam kết 100%"; the term "cam kết 100%" is severity 3; the allowlist context applies |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | No mark in the sentence |
| | Data | 0 findings for the sentence; no violation event stored |
| Acceptance Criteria | | 1. The scan shall start no earlier than 300 ms and no later than 350 ms after the last edit.<br>2. The SW shall display 0 marks in the sentence.<br>3. The session state shall remain READY.<br>4. The scan shall hold 0 findings for the sentence. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_005 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — BR-007 nêu allowlist theo ngữ cảnh nhưng §7.1 `banned_terms` không có trường allowlist; chưa rõ dữ liệu này nằm ở đâu và xuống thiết bị thế nào (Q-spec-F08-07) |
| Source reference | | FR-PRE-001: engine dùng chung với Guardian (BR-006)<br>BR-007: allowlist theo ngữ cảnh, ví dụ "không cam kết 100%" không tính là vi phạm |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q11): Technical Feasibility — nơi lưu allowlist trong schema §7.1 chưa rõ; PreCheck chỉ nhận kết quả "không khớp" từ TextMatcher, như Guardian (ASSUMPTION A-F08-013, Q-spec-F08-07).

Business Rule: Allowlist chỉ thêm khi có cụm phủ định/ngữ cảnh rõ ràng (DICTIONARY_RULES 5.7). Quyết định thuộc TextMatcher (BR-007); PreCheck không tự lọc ngữ cảnh.

##### 3.2.1.2.5 Show No Marks and No Compliance Claim When the Script Has No Findings

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state |
| | When | The system receives the AI script result containing no phrase of the effective rules |
| | Then | The SW shall scan all sentences of the script on the device<br>The SW shall mark no phrase<br>The SW shall not display any text that states or implies that the script complies with the platform policy or the law<br>The SW shall set the session state to READY |
| Input Data | State | Session state = DRAFT<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S06 (Tạo kịch bản AI) while the AI request is in progress |
| | Data | AI script result of 5 blocks and 20 sentences with 0 matched phrases |
| Output Data | State | Session state = READY<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the script without marks; no compliance wording; button "Bắt đầu Live" = enabled |
| | Data | 0 findings held on the device; no violation event stored |
| Acceptance Criteria | | 1. The scan shall hold 0 findings and S07 shall display 0 marks.<br>2. S07 shall display 0 texts that state or imply that the script complies with the platform policy or the law (string inspection of S07: 0 occurrences).<br>3. The session state shall be READY after the scan completes within 500 ms (p95) after the AI script result is received.<br>4. The button "Bắt đầu Live" shall be enabled: 1 enabled button on S07. |
| Verification | | Test |
| Dependency | | LD_ScriptGeneration_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kết quả "không khớp" là một kết quả hợp lệ của TextMatcher; việc không hiển thị câu khẳng định tuân thủ là ràng buộc nội dung chuỗi giao diện |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả<br>BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>§5.2: DRAFT → READY khi "kịch bản + tiền kiểm xong" |
| Interfaces | | IF-SCRIPT-SCAN, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q12): Then/Acceptance Criteria 2 — BR-005 yêu cầu tuyên bố miễn trừ ở onboarding và báo cáo; việc S07 không được hiển thị câu khẳng định tuân thủ là suy ra từ BR-005 và PD-05, và S07 không cần hiển thị tuyên bố miễn trừ (ASSUMPTION A-F04-020, Q-spec-F04-11).

Business Rule: Không có đánh dấu không có nghĩa là kịch bản tuân thủ: từ điển là khuyến nghị an toàn do đội ngũ biên soạn, không phải danh sách chính thức của sàn (A-5, PD-05, RK-6).

##### 3.2.1.2.6 Scan the Script While the Device Is Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_006 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND The device is offline <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The user edits a sentence of a block so that it contains "cam kết khỏi 100%" |
| | Then | The SW shall start the scan 300 ms after the last edit<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background<br>The SW shall send no network request |
| Input Data | State | Session state = READY<br>Network connectivity = none |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | Matched term severity = 3; the effective rules are stored on the device |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF` |
| | Data | One finding held on the device; 0 network requests sent |
| Acceptance Criteria | | 1. The scan shall start no earlier than 300 ms and no later than 350 ms after the last edit with the device offline.<br>2. The marks shall be displayed within 500 ms (p95) after the scan starts.<br>3. The scan and the marking shall send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — từ điển nền đóng gói trong APK và chỉ mục luật nằm trên thiết bị nên quét không cần mạng |
| Source reference | | FR-PRE-001: quét trên thiết bị<br>FR-PRE-002: severity 3 nền đỏ `#DC2626`<br>FR-DICT-001: APK đóng gói sẵn bản từ điển nền |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

Business Rule: Chỉ có Auth, đồng bộ, AI sinh kịch bản và xác minh mua hàng cần mạng; tiền kiểm là xử lý cục bộ (local-first, PD-07).

##### 3.2.1.2.7 Scan a Script Loaded From a Template or a Previous Session When S07 Opens

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_007 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The session has a loaded script <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The user opens S07 for the session |
| | Then | The SW shall scan all sentences of the script on the device<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background<br>The SW shall set the session state to READY |
| Input Data | State | Session state = DRAFT<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) before S07 opens |
| | Data | Script copied from a template or from a previous session, 4 blocks, one sentence contains "cam kết khỏi 100%"; matched term severity = 3 |
| Output Data | State | Session state = READY<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF`; button "Bắt đầu Live" = enabled |
| | Data | One finding held on the device; no violation event stored |
| Acceptance Criteria | | 1. The scan shall start within 500 ms after S07 opens, without the 300 ms debounce wait.<br>2. The marks shall be displayed within 500 ms (p95) after the scan starts.<br>3. The session state shall be READY after the scan completes.<br>4. The button "Bắt đầu Live" shall be enabled: 1 enabled button on S07. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_004_SC_MAIN_001; LD_SessionManagement_UC_003_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng đường quét như MAIN_001; chỉ khác trigger là mở S07 |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản<br>FR-TPL-003: thư viện mẫu có sẵn<br>FR-SES-003: nhân bản phiên cũ thành phiên mới |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q13): When/Then — FR-PRE-001 chỉ nêu hai trigger (AI trả kết quả, người dùng sửa); kịch bản lấy từ mẫu (FR-TPL-003) hoặc nhân bản phiên (FR-SES-003) không có trigger nào nên được quét một lần khi mở S07, vì cổng FR-PRE-004 cần kết quả quét hiện hành và từ điển trên máy có thể đã đổi (ASSUMPTION A-F04-014, Q-spec-F04-09).

⚠️ Not yet confirmed (Q6): Acceptance Criteria 1 và 2 — 500 ms là số của agent (ASSUMPTION A-F04-005, Q-beh-F04-01).

##### 3.2.1.2.8 Scan a Script Imported From a File or Pasted Text Like a Typed Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_008 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the script was created by importing a file or pasted text <br>AND The rule index is ready <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The system receives the notification that the imported script was saved |
| | Then | The SW shall scan all sentences of the imported script on the device exactly as it scans a script typed by hand<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background<br>The SW shall keep the button "Bắt đầu Live" disabled until the scan completes<br>The SW shall set the session state to READY after the scan completes<br>The SW shall enable the button "Bắt đầu Live" after the scan completes |
| Input Data | State | Session state = DRAFT<br>Rule index state = Ready<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) right after the import; the import menu is closed |
| | Data | Script of 4 blocks and 20 sentences created from a `.txt` file or from pasted text, one sentence contains "cam kết khỏi 100%"; matched term severity = 3; replacement = "hỗ trợ cải thiện, hiệu quả tùy cơ địa"; the same text typed by hand gives the same finding |
| Output Data | State | Session state = READY<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF`; button "Bắt đầu Live" = enabled after the scan completes |
| | Data | One finding held on the device (term id, severity 3, position of the phrase), equal to the finding of the same text typed by hand; no violation event stored; no network request sent |
| Acceptance Criteria | | 1. The scan shall start within 500 ms after the notification, without the 300 ms debounce wait.<br>2. The imported script shall give exactly the findings of the same text typed by hand: 1 of 1 finding equal in term, severity and position (0 differences).<br>3. The marks shall be displayed within 500 ms (p95) after the scan starts.<br>4. The button "Bắt đầu Live" shall stay disabled until the scan completes (0 enabled states before the completion) and shall be enabled after the session state becomes READY: 1 enabled button on S07.<br>5. The scan shall store 0 violation events and shall send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_001_SC_ALTERNATE_006 (Service) — returns the matches of the written script text with severity and positions; LD_TemplateLibrary_UC_005_SC_MAIN_001 (Data) — the script was created by importing a file or pasted text; LD_NFR_PERFORMANCE_141 (NFR-Timing) — marks displayed within 500 ms (p95) after the scan starts |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kịch bản nhập được lưu thành block như mọi kịch bản nên cùng đường quét và cùng trigger "có kịch bản mới được lưu" như kết quả AI (MAIN_001); không cần mạng |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300ms); engine dùng chung với Guardian (BR-006)<br>FR-PRE-002: severity 3 nền đỏ `#DC2626`<br>§5.2: DRAFT → READY khi "kịch bản + tiền kiểm xong"<br>PROP-01/C1: kịch bản nhập từ tệp hoặc dán luôn qua tiền kiểm, bị quét y hệt kịch bản gõ tay, không có đường vòng bỏ qua quét từ cấm (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SCRIPT-SCAN, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q23): When/Acceptance Criteria 1 — PROP-01/C1 nêu kịch bản nhập "luôn qua tiền kiểm" nhưng không nêu thời điểm quét; SessionSetup báo cho tiền kiểm qua IF-SCRIPT-SCAN và để phiên ở DRAFT. Giả định: PreCheck coi thông báo này như kết quả AI, quét ngay không debounce (debounce 300 ms chỉ cho lần người dùng sửa, A-F04-001), và không có đường nào bật "Bắt đầu Live" trước khi quét xong (ASSUMPTION A-F04-022, Q-spec-F04-12).

Business Rule: Nguồn gốc văn bản (gõ tay, AI, mẫu, nhân bản phiên, nhập tệp, dán) không làm đổi quy tắc quét: mọi kịch bản được lưu thành block và qua cùng lần quét; PreCheck không có tham số hay nút bỏ qua quét. Việc đọc tệp, tách `.md`/`.txt` thành block và các lỗi nhập thuộc SessionSetup (LD_TemplateLibrary_UC_005).

##### 3.2.1.2.9 Mark a Personal Keyword With the Style of Its Level

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_009 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The session has a loaded script <br>AND The rule index is ready <br>AND the effective rules contain the personal keywords |
| | When | The user opens S07 for the session |
| | Then | The SW shall scan all sentences of the script on the device against the effective rules that include the personal keywords<br>The SW shall mark the phrase "Shop Hoa Mai" with a red background because the level chosen by the user is 3<br>The SW shall mark the phrase "nói thật là" with a yellow background because the default level is 2<br>The SW shall set the session state to READY |
| Input Data | State | Session state = DRAFT<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) before S07 opens |
| | Data | Script of 4 blocks; one sentence is "Cuối tuần ghé Shop Hoa Mai nhé, nói thật là hàng rất đẹp!" (57 characters); personal keywords in the effective rules: "shop hoa mai" level 3 chosen by the user and "nói thật là" level 2 by default, both without replacement; no dictionary term matches the script |
| Output Data | State | Session state = READY<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); phrase "Shop Hoa Mai" = background Red `#DC2626` with text `#FFFFFF`; phrase "nói thật là" = background Yellow `#FBBF24` with text `#000000`; button "Bắt đầu Live" = enabled |
| | Data | 2 findings held on the device: "Shop Hoa Mai" at positions 14 to 26 with level 3 and "nói thật là" at positions 32 to 43 with level 2, both with the source label "từ do bạn thêm" and 0 replacements; no violation event stored; no network request sent |
| Acceptance Criteria | | 1. The scan shall hold exactly 2 findings, one for each personal keyword, and S07 shall display 2 marks.<br>2. The phrase "Shop Hoa Mai" shall be displayed with the background `#DC2626` (level 3) and the phrase "nói thật là" with the background `#FBBF24` (level 2, the default).<br>3. Each personal keyword shall be marked in the same style as a dictionary term of the same severity (2 of 2 marks).<br>4. The marks shall be displayed within 500 ms (p95) after the scan starts, and the scan shall store 0 violation events and send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules contain the personal keywords; LD_PhraseMatch_UC_001_SC_ALTERNATE_006 (Service) — returns the matches of the written script text with severity and positions; LD_NFR_PERFORMANCE_141 (NFR-Timing) — marks displayed within 500 ms (p95) after the scan starts |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — từ khóa riêng nằm trong luật hợp nhất của TextMatcher nên cùng đường quét và cùng kiểu đánh dấu theo mức như mục từ điển; không cần mạng |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300ms); engine dùng chung với Guardian (BR-006)<br>FR-PRE-002: đánh dấu theo mức độ (severity 2 nền vàng `#FBBF24`, severity 3 nền đỏ `#DC2626`)<br>PROP-01/C2: tiền kiểm đánh dấu từ khóa riêng theo mức người dùng chọn (mặc định 2) và ghi nhãn "từ do bạn thêm" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PRECHECK-INPUT, IF-PERSONAL-KEYWORDS, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q24): Then/Acceptance Criteria 2–3 — PROP-01/C2 nêu tiền kiểm đánh dấu từ khóa riêng nhưng không nêu kiểu đánh dấu. Giả định: từ khóa riêng được đánh dấu theo mức người dùng chọn bằng đúng kiểu của mục từ điển cùng mức (mức 1 gạch chân, mức 2 nền vàng, mức 3 nền đỏ) và có mặt ở cả hai gói; PreCheck lấy danh sách từ khóa riêng hiện hành của chủ hiện tại mỗi lần quét để TextMatcher hợp nhất, nên thay đổi ở S12 có hiệu lực từ lần mở S07 kế tiếp (ASSUMPTION A-F04-023, Q-spec-F04-13).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Từ khóa riêng không phải mục từ điển: không có lý do, nguồn chính sách hay câu thay thế của từ điển, và việc đánh dấu không có nghĩa là vi phạm pháp lý (PD-05, BR-005). Danh sách chỉ gồm mục của chủ hiện tại (khách hoặc tài khoản) và không bao giờ rời máy.

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Restart the Debounce When Edits Arrive Within 300 ms

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND The session has a loaded script <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" <br>AND a pre-check scan is pending |
| | When | The user edits the sentence again 200 ms after the previous edit |
| | Then | The SW shall cancel the pending scan<br>The SW shall start one scan 300 ms after the second edit<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background |
| Input Data | State | Session state = READY<br>Pending scan = yes (first edit made 200 ms before the second edit) |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); block text being edited |
| | Data | First edit leaves the text "cam kết khỏi"; second edit completes it to "cam kết khỏi 100%"; interval between the two edits = 200 ms |
| Output Data | State | Session state = READY<br>Pending scan = none after the scan completes |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF` |
| | Data | One scan run for the two edits; one finding held on the device |
| Acceptance Criteria | | 1. The SW shall run exactly 1 scan for the 2 edits made 200 ms apart.<br>2. The scan shall start no earlier than 300 ms and no later than 350 ms after the second edit.<br>3. The marks shall reflect the text after the second edit: the phrase "cam kết khỏi 100%" shall be marked with the background `#DC2626`. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — debounce "tính lại từ lần sửa cuối" là hành vi chuẩn của việc gom sự kiện nhập liệu |
| Source reference | | FR-PRE-001: quét khi người dùng sửa văn bản (debounce 300ms)<br>FR-PRE-002: severity 3 nền đỏ `#DC2626` |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q3): Then/Acceptance Criteria 1–2 — sửa trong vòng dưới 300 ms kể từ lần sửa trước thì hủy lần quét chờ và tính lại 300 ms; sai số 50 ms là số của agent (ASSUMPTION A-F04-001, Q-spec-F04-01).

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Hold the Scan While the Rule Index Is Loading

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the rule index is not ready <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" |
| | When | The system receives the AI script result containing the phrase "cam kết khỏi 100%" |
| | Then | The SW shall hold the scan until the rule index state is Ready<br>The SW shall display no mark while the scan is held<br>The SW shall keep the session state DRAFT and the button "Bắt đầu Live" disabled while the scan is held<br>The SW shall run the held scan once after the rule index state is Ready<br>The SW shall mark the phrase "cam kết khỏi 100%" with a red background after the held scan completes<br>The SW shall set the session state to READY after the held scan completes |
| Input Data | State | Session state = DRAFT<br>Rule index state = Loading<br>Button "Bắt đầu Live" = disabled |
| | Audio | Any |
| | UI | Screen = S06 (Tạo kịch bản AI) while the AI request is in progress |
| | Data | AI script result of 5 blocks and 20 sentences, one sentence contains "cam kết khỏi 100%"; effective rules of 300 terms still loading when the result arrives; matched term severity = 3 |
| Output Data | State | Session state = READY after the held scan completes<br>Rule index state = Ready<br>Pre-check scan = completed |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); no mark and button "Bắt đầu Live" = disabled while the scan is held; after the scan phrase "cam kết khỏi 100%" = background Red `#DC2626` with text `#FFFFFF` and button "Bắt đầu Live" = enabled |
| | Data | One scan run against the fully loaded rule index; one finding held on the device; no violation event stored |
| Acceptance Criteria | | 1. The SW shall display 0 marks and keep the session state DRAFT while the rule index state is Loading.<br>2. The held scan shall start within 100 ms after the rule index state becomes Ready.<br>3. The marks shall be displayed within 500 ms (p95) after the held scan starts.<br>4. The scan shall run 0 times against a partially loaded rule index: exactly 1 scan for the AI result. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_EXCEPTION_001; LD_PhraseMatch_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_141 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | UNKNOWN — thời điểm nạp chỉ mục luật trước trạng thái PRECHECK chưa được nguồn nêu (TextMatcher nạp chỉ mục ở PRECHECK), nên khoảng "chỉ mục chưa sẵn sàng" ở DRAFT chưa xác minh được |
| Source reference | | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản<br>§5.2: DRAFT → READY khi "kịch bản + tiền kiểm xong" |
| Interfaces | | IF-SCRIPT-SCAN, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q7): Given/Technical Feasibility — hành vi "giữ lần quét tới khi chỉ mục sẵn sàng rồi quét một lần" (không hiện lỗi, không quét trên chỉ mục nạp dở); nguồn không nêu chỉ mục chưa sẵn sàng ở trạng thái DRAFT/READY (ASSUMPTION A-F04-021, Q-beh-F04-09).

Business Rule: Chỉ có đường lỗi này trong UC_001 vì mọi nguồn lỗi khác của quét đã rà: quét chạy ở DRAFT và READY, không gọi ASR, mạng hay Supabase (xem LD_PreLiveCheck_UC_001_SC_ALTERNATE_006); không dùng micro, loa, rung, pin; lỗi ghi bộ nhớ khi lưu văn bản người dùng sửa thuộc FR-TPL-001 (SessionSetup).

### 3.2.2 PreLiveCheck – Review and Replace Flagged Phrase
ID: LD_PreLiveCheck_UC_002<br>
Description: The SW shall show the reason, the policy source and the suggested replacement of a marked phrase when the user taps the mark, and shall replace the marked phrase with the suggested replacement when the user taps the replace button once.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Show Popover When the User Taps a Marked Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains the marked severity 3 phrase "cam kết khỏi 100%" |
| | When | The user taps the marked phrase "cam kết khỏi 100%" |
| | Then | The SW shall display a popover next to the marked phrase<br>The SW shall show the reason of the term in the popover<br>The SW shall show the policy source of the term in the popover<br>The SW shall show the suggested replacement "hỗ trợ cải thiện, hiệu quả tùy cơ địa" in the popover<br>The SW shall show the replace button in the popover |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); the phrase is marked in red `#DC2626`; no popover displayed |
| | Data | Matched term severity = 3; reason = the `rationale` of the term; policy source = the `source_ref` of the term; replacement = "hỗ trợ cải thiện, hiệu quả tùy cơ địa" |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Popover displayed with 4 elements: reason, policy source, suggested replacement "hỗ trợ cải thiện, hiệu quả tùy cơ địa", replace button; popover in the Pure Black theme (background `#000000`, text `#FFFFFF`) |
| | Data | Script text unchanged |
| Acceptance Criteria | | 1. The popover shall display exactly 4 elements: the reason, the policy source, the suggested replacement and the replace button.<br>2. The reason and the policy source shall be 2 non-empty texts taken from the `rationale` and the `source_ref` of the matched term.<br>3. The suggested replacement shall be exactly "hỗ trợ cải thiện, hiệu quả tùy cơ địa".<br>4. The script text shall change by 0 characters when the popover opens. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_006; LD_DictSync_UC_001_SC_MAIN_001; LD_DictSync_UC_001_SC_ALTERNATE_004 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kết quả khớp của TextMatcher mang mã mục và câu thay thế; `rationale` và `source_ref` đã có trong bảng `banned_terms` (§7.1) và được đọc cục bộ theo mã mục, không cần mạng |
| Source reference | | FR-PRE-002: chạm vào chỗ đánh dấu thì hiện popover gồm lý do, nguồn chính sách, gợi ý thay thế và nút thay 1 chạm<br>AC-PRE-002: "cam kết khỏi 100%" bị đánh dấu severity 3 và thay 1 chạm thành "hỗ trợ cải thiện, hiệu quả tùy cơ địa" |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q14): Then/Output UI — "lý do" = `rationale` và "nguồn chính sách" = `source_ref` của mục (§7.1); popover theo chủ đề Pure Black của §6 (không có thành phần trắng diện tích lớn) và đóng khi chạm ra ngoài; nguồn không nêu bố cục (ASSUMPTION A-F04-009, Q-spec-F04-06).

Business Rule: Mọi mục từ điển phải có nguồn trích dẫn trước khi publish (FR-ADM-002, DICTIONARY_RULES 6) nên "nguồn chính sách" luôn có nội dung. Popover áp dụng cho cả ba mức severity; mức nào cũng có cùng bốn thành phần.

##### 3.2.2.1.2 Replace the Marked Phrase With One Tap

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_002_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains the marked severity 3 phrase "cam kết khỏi 100%" <br>AND the popover of a marked phrase is displayed |
| | When | The user taps the replace button in the popover |
| | Then | The SW shall replace the phrase "cam kết khỏi 100%" with "hỗ trợ cải thiện, hiệu quả tùy cơ địa" in the block text<br>The SW shall close the popover<br>The SW shall remove the red mark from the replaced phrase<br>The SW shall save the changed block text to the local database<br>The SW shall scan the script again 300 ms after the replacement |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); popover displayed for the phrase "cam kết khỏi 100%" |
| | Data | Block text contains "cam kết khỏi 100%" once; matched term severity = 3; replacement = "hỗ trợ cải thiện, hiệu quả tùy cơ địa" |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Popover closed; the phrase at the position = "hỗ trợ cải thiện, hiệu quả tùy cơ địa" without mark |
| | Data | Block text = original text with "cam kết khỏi 100%" replaced by "hỗ trợ cải thiện, hiệu quả tùy cơ địa", stored locally; one re-scan scheduled; no violation event stored |
| Acceptance Criteria | | 1. The block text shall contain "hỗ trợ cải thiện, hiệu quả tùy cơ địa" at the position of the phrase after exactly 1 tap and shall contain "cam kết khỏi 100%" 0 times at that position.<br>2. The popover shall be closed: 0 popovers displayed after the tap.<br>3. The mark of severity 3 shall be removed from the replaced phrase within 500 ms after the tap.<br>4. The changed block text shall be stored in the local database within 1000 ms after the tap.<br>5. The re-scan shall start no earlier than 300 ms and no later than 350 ms after the replacement, and shall hold 0 findings for the replaced phrase. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_002_SC_MAIN_001; LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_TemplateLibrary_UC_001_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thay một đoạn văn bản đã biết vị trí là thao tác sửa block thường; lưu cục bộ theo cơ chế của FR-TPL-001 |
| Source reference | | AC-PRE-002: bấm thay 1 chạm thì đổi thành "hỗ trợ cải thiện, hiệu quả tùy cơ địa"<br>FR-PRE-002: popover có nút thay 1 chạm<br>FR-PRE-001: sửa văn bản thì quét lại (debounce 300ms)<br>FR-TPL-001: sửa nội dung từng block |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q15): Then/Acceptance Criteria 3–5 — thay thế là một lần sửa block: cụm được thay nguyên văn bằng gợi ý, phần văn bản ngoài cụm giữ nguyên, lưu cục bộ ≤1000 ms, quét lại sau 300 ms; ngưỡng 500 ms và 1000 ms là số của agent (ASSUMPTION A-F04-010, Q-beh-F04-03).

⚠️ Not yet confirmed (Q4): Condition 5 — "cam kết khỏi 100%" và "hỗ trợ cải thiện, hiệu quả tùy cơ địa" theo AC-PRE-002 là dữ liệu minh họa, khác Phụ lục A ("cam kết 100%" → "nhiều khách phản hồi tích cực"); mục từ điển thật do AI dựng kèm nguồn (PD-04), không do tài liệu này tạo (ASSUMPTION A-F04-004, Q-spec-F04-04).

Business Rule: Câu thay thế do từ điển quy định và không được tự chứa cụm cảnh báo severity từ 2 trở lên (DICTIONARY_RULES 5.5); vì vậy lần quét lại không đánh dấu cụm vừa thay. Gợi ý "hỗ trợ cải thiện" dùng ngôn ngữ "hỗ trợ", "tùy cơ địa", không dùng "cam kết"/"đảm bảo" (RK-6).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Show the Label Instead of Dictionary Data in the Popover of a Personal Keyword

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the effective rules contain the personal keywords <br>AND the script contains the marked personal keyword "shop hoa mai" |
| | When | The user taps the marked phrase "Shop Hoa Mai" |
| | Then | The SW shall display a popover next to the marked phrase<br>The SW shall show the source label "từ do bạn thêm" in the popover<br>The SW shall not show a reason, a policy source, a suggested replacement or a replace button in the popover<br>The SW shall not state in the popover that the phrase violates a law or a platform policy |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); the phrase is marked with the background Red `#DC2626`; no popover displayed |
| | Data | Matched personal keyword "shop hoa mai" of level 3; the entry has no `rationale`, no `source_ref` and no replacement; source label = "từ do bạn thêm" |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Popover displayed with 1 element: the source label "từ do bạn thêm"; popover in the Pure Black theme (background `#000000`, text `#FFFFFF`) |
| | Data | Script text unchanged |
| Acceptance Criteria | | 1. The popover shall display exactly 1 element: the source label "từ do bạn thêm" (0 reasons, 0 policy sources, 0 suggested replacements and 0 replace buttons).<br>2. The popover shall contain 0 texts that state or imply that the phrase violates a law or a platform policy (string inspection of the popover: 0 occurrences).<br>3. The script text shall change by 0 characters when the popover opens. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules contain the personal keywords; LD_PreLiveCheck_UC_001_SC_ALTERNATE_009 (State) — the script contains the marked personal keyword 'shop hoa mai' |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — popover của chỗ đánh dấu đã có ở LD_PreLiveCheck_UC_002_SC_MAIN_001; với từ khóa riêng chỉ có nhãn nguồn vì mục không có lý do, nguồn chính sách và câu thay thế |
| Source reference | | FR-PRE-002: chạm vào chỗ đánh dấu thì hiện popover gồm lý do, nguồn chính sách, gợi ý thay thế và nút thay 1 chạm<br>BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>PROP-01/C2: tiền kiểm ghi nhãn "từ do bạn thêm", không có gợi ý thay thế của từ điển, không nói đây là vi phạm pháp lý (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PRECHECK-INPUT, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q25): Then/Output UI — PROP-01/C2 nêu "ghi nhãn" nhưng không nêu nhãn nằm ở đâu. Giả định: nhãn nằm trong popover của chỗ đánh dấu (thay cho lý do và nguồn chính sách), kiểu đánh dấu giữ nguyên theo mức; popover của từ khóa riêng không có câu thay thế và không có nút thay (ASSUMPTION A-F04-024, Q-spec-F04-14).

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Popover của mục từ điển giống nhau ở cả ba mức severity (LD_PreLiveCheck_UC_002_SC_MAIN_001, LD_PreLiveCheck_UC_002_SC_MAIN_002); biến thể duy nhất là từ khóa riêng, không có lý do, nguồn chính sách và câu thay thế nên không có nút thay.

#### 3.2.2.3 Edge Scenario
##### 3.2.2.3.1 Replace Only the Tapped Occurrence When the Phrase Appears Twice

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains the marked severity 3 phrase "cam kết khỏi 100%" twice <br>AND the popover of a marked phrase is displayed |
| | When | The user taps the replace button in the popover of the first occurrence |
| | Then | The SW shall replace only the first occurrence of "cam kết khỏi 100%" with "hỗ trợ cải thiện, hiệu quả tùy cơ địa"<br>The SW shall keep the second occurrence unchanged and marked with a red background<br>The SW shall close the popover |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); popover displayed for the first occurrence |
| | Data | Two sentences contain "cam kết khỏi 100%"; marks of severity 3 = 2 |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | First occurrence = "hỗ trợ cải thiện, hiệu quả tùy cơ địa" without mark; second occurrence = "cam kết khỏi 100%" with background Red `#DC2626`; popover closed |
| | Data | Marks of severity 3 = 1; the first block text changed and stored locally; the second block text unchanged |
| Acceptance Criteria | | 1. The SW shall replace exactly 1 occurrence of the phrase for 1 tap.<br>2. The second occurrence shall keep its text and shall remain marked with the background `#DC2626`: 1 mark of severity 3 remains.<br>3. The popover shall be closed: 0 popovers displayed after the tap. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_002_SC_MAIN_002 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mỗi đánh dấu giữ vị trí riêng của cụm khớp nên thay một vị trí không động tới vị trí khác |
| Source reference | | FR-PRE-002: popover có nút thay 1 chạm cho chỗ đánh dấu được chạm<br>AC-PRE-002: bấm thay 1 chạm thì đổi cụm bị đánh dấu |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q15): Then/Acceptance Criteria 1–2 — "thay 1 chạm" áp cho chỗ đánh dấu được chạm, không áp cho mọi lần xuất hiện của cụm; nguồn không nêu (ASSUMPTION A-F04-010, Q-beh-F04-03).

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) phần mềm — thay thế là thao tác trên văn bản đang hiện trên màn hình, kết quả luôn xác định; (2) trạng thái phiên — chỉ ở DRAFT/READY, không trạng thái nào từ chối; (3) dịch vụ ngoài — không dùng; (4) phần cứng — lỗi ghi bộ nhớ khi lưu block thuộc FR-TPL-001 (SessionSetup).

### 3.2.3 PreLiveCheck – Warn and Insert Missing Mandatory Phrase
ID: LD_PreLiveCheck_UC_003<br>
Description: The SW shall warn the user when a mandatory phrase required by the session is missing from the script, and shall insert the phrase into a block when the user taps the button "Chèn vào Block".

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Warn When the Script Lacks the TPBVSK Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the session requires the TPBVSK mandatory phrase <br>AND the script does not contain the TPBVSK mandatory phrase |
| | When | The system detects that a pre-check scan of the script completes |
| | Then | The SW shall display a warning that the TPBVSK mandatory phrase is missing from the script<br>The SW shall show the full mandatory phrase in the warning<br>The SW shall show the button "Chèn vào Block" in the warning |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); no mandatory phrase warning displayed |
| | Data | Session categories include tpbvsk (1 product of the TPBVSK category); mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables); 0 occurrences of the phrase in the script |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Warning displayed with the phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" and the button "Chèn vào Block" = enabled |
| | Data | One finding held on the device (missing mandatory phrase id); script text unchanged |
| Acceptance Criteria | | 1. The warning shall be displayed within 500 ms (p95) after the scan starts.<br>2. The warning shall show the full 17-syllable mandatory phrase verbatim from the dictionary.<br>3. The button label shall be exactly "Chèn vào Block": 1 enabled button in the warning.<br>4. The script text shall change by 0 characters. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_PhraseMatch_UC_003_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_141 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — câu bắt buộc nằm trong luật hiệu lực trên thiết bị; kiểm sự có mặt của câu trong kịch bản là tra cứu cục bộ cùng engine so khớp |
| Source reference | | FR-PRE-003: ngành yêu cầu câu bắt buộc mà kịch bản không có thì cảnh báo và hiện nút "Chèn vào Block"<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-PRE-001: quét trên thiết bị khi AI trả kết quả hoặc khi người dùng sửa văn bản |
| Interfaces | | IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q16): Condition 14–15 và Then — "kịch bản có câu bắt buộc" nghĩa là độ phủ do TextMatcher trả cho câu của kịch bản đạt 100% (đủ 17/17 âm tiết theo thứ tự sau chuẩn hóa BR-006; nguyên văn theo BR-008 và DICTIONARY_RULES 5.8); ngưỡng ≥80% âm tiết của FR-LIVE-007 chỉ dùng cho lời nói qua ASR, PreCheck chỉ áp ngưỡng 100% lên tỷ lệ độ phủ do TextMatcher trả; cảnh báo áp cho mọi câu bắt buộc của luật hiệu lực mà phiên yêu cầu, câu TPBVSK là dữ liệu minh họa (ASSUMPTION A-F04-011, Q-beh-F04-04).

⚠️ Not yet confirmed (Q17): Output UI — nguồn chỉ nêu nhãn nút "Chèn vào Block"; chuỗi và kiểu hiển thị của cảnh báo do SWE.3 Screen định nghĩa theo chủ đề Pure Black (§6) (ASSUMPTION A-F04-013, Q-spec-F04-08).

⚠️ Not yet confirmed (Q6): Acceptance Criteria 1 — 500 ms (p95) là số của agent (ASSUMPTION A-F04-005, Q-beh-F04-01).

Business Rule: Prompt AI đã phải yêu cầu chèn câu bắt buộc theo ngành (FR-AI-003) nên cảnh báo này chủ yếu xuất hiện khi AI bỏ sót hoặc người dùng xóa câu. Các câu bắt buộc khác ở Phụ lục B (mỹ phẩm, review có tài trợ, mọi phiên bán) là mẫu đội ngũ đề xuất, chưa kiểm chứng; quy tắc cảnh báo áp dụng cho từng câu bắt buộc mà luật hiệu lực yêu cầu. Cảnh báo chỉ nhắc, không khẳng định tuân thủ (BR-005).

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Insert the Mandatory Phrase Into a Block With One Tap

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the session requires the TPBVSK mandatory phrase <br>AND the script does not contain the TPBVSK mandatory phrase <br>AND the mandatory phrase warning is displayed |
| | When | The user taps the button "Chèn vào Block" |
| | Then | The SW shall insert the TPBVSK mandatory phrase as a new last sentence of the block of the TPBVSK product<br>The SW shall save the changed block text to the local database<br>The SW shall scan the script again 300 ms after the insertion<br>The SW shall remove the warning after the re-scan finds the phrase |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); warning displayed with the button "Chèn vào Block" |
| | Data | Block of the TPBVSK product with 5 sentences; mandatory phrase = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Block of the TPBVSK product shows 6 sentences, the last one = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; warning removed after the re-scan |
| | Data | Block text with 1 added sentence stored locally; the other blocks unchanged; mandatory phrase findings = 0 after the re-scan |
| Acceptance Criteria | | 1. The SW shall add exactly 1 sentence equal to the full 17-syllable mandatory phrase verbatim to the block, after exactly 1 tap.<br>2. The changed block text shall be stored in the local database within 1000 ms after the tap.<br>3. The re-scan shall start no earlier than 300 ms and no later than 350 ms after the insertion.<br>4. The warning shall be removed within 1000 ms after the tap: 0 mandatory phrase warnings displayed.<br>5. The SW shall change 0 characters in the other blocks. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_003_SC_MAIN_001; LD_PreLiveCheck_UC_001_SC_ALTERNATE_001; LD_TemplateLibrary_UC_001_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thêm một câu vào block đã biết là thao tác sửa block thường; lưu cục bộ theo cơ chế của FR-TPL-001 |
| Source reference | | FR-PRE-003: nút "Chèn vào Block"<br>BR-008: câu bắt buộc TPBVSK nguyên văn "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-TPL-001: sửa nội dung từng block<br>FR-PRE-001: sửa văn bản thì quét lại (debounce 300ms) |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-LOCALDB |

⚠️ Not yet confirmed (Q18): Then/Output UI — nguồn không nêu "Block" đích của nút "Chèn vào Block"; SRS này chèn thành câu cuối của block thuộc sản phẩm TPBVSK; nếu kịch bản không có block của sản phẩm đó thì chèn vào cuối block cuối cùng (ASSUMPTION A-F04-012, Q-spec-F04-07).

⚠️ Not yet confirmed (Q15): Acceptance Criteria 2 và 4 — lưu cục bộ và gỡ cảnh báo ≤1000 ms là số của agent (ASSUMPTION A-F04-010, Q-beh-F04-03).

Business Rule: Câu chèn vào lấy nguyên văn từ từ điển, không diễn giải lại (BR-008; DICTIONARY_RULES 5.8). Nếu cụm cấm của từ điển trùng một phần câu bắt buộc thì việc không đánh dấu câu bắt buộc là quyết định của TextMatcher/DictionarySync (BR-007), không phải của PreCheck.

##### 3.2.3.2.2 Not Warn When the Script Already Contains the Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the session requires the TPBVSK mandatory phrase <br>AND the script contains the TPBVSK mandatory phrase |
| | When | The system detects that a pre-check scan of the script completes |
| | Then | The SW shall not display the mandatory phrase warning<br>The SW shall not display the button "Chèn vào Block" |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); no mandatory phrase warning displayed |
| | Data | Session categories include tpbvsk (1 product of the TPBVSK category); 1 sentence of the script equals the 17-syllable mandatory phrase |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | No mandatory phrase warning; no button "Chèn vào Block" |
| | Data | 0 mandatory phrase findings held on the device |
| Acceptance Criteria | | 1. The SW shall display 0 mandatory phrase warnings.<br>2. The SW shall display 0 buttons "Chèn vào Block".<br>3. The session state shall remain READY. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_003_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng phép kiểm sự có mặt của câu như MAIN_001, kết quả "có" |
| Source reference | | FR-PRE-003: cảnh báo khi "kịch bản không có" câu bắt buộc<br>BR-008: câu bắt buộc TPBVSK nguyên văn<br>FR-AI-003: prompt phải yêu cầu chèn câu bắt buộc theo ngành |
| Interfaces | | IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q16): Given — "có câu bắt buộc" là chứa đủ 17 âm tiết theo thứ tự (ASSUMPTION A-F04-011, Q-beh-F04-04).

##### 3.2.3.2.3 Not Warn When the Session Does Not Require the TPBVSK Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_003_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the session does not require the TPBVSK mandatory phrase <br>AND the script does not contain the TPBVSK mandatory phrase |
| | When | The system detects that a pre-check scan of the script completes |
| | Then | The SW shall not display a warning about the TPBVSK mandatory phrase<br>The SW shall not display the button "Chèn vào Block" for the TPBVSK mandatory phrase |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); no mandatory phrase warning displayed |
| | Data | Session categories do not include tpbvsk (0 products of the TPBVSK category); 0 occurrences of the TPBVSK phrase in the script |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | No warning about the TPBVSK mandatory phrase; no button "Chèn vào Block" for it |
| | Data | 0 findings about the TPBVSK mandatory phrase held on the device |
| Acceptance Criteria | | 1. The SW shall display 0 warnings about the TPBVSK mandatory phrase.<br>2. The SW shall display 0 buttons "Chèn vào Block" for the TPBVSK mandatory phrase.<br>3. The session state shall remain READY. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — yêu cầu câu bắt buộc suy ra từ ngành hàng của phiên (BR-001, AC-SES-001); phiên không có ngành TPBVSK thì câu TPBVSK không thuộc luật hiệu lực của phiên |
| Source reference | | FR-PRE-003: chỉ cảnh báo "nếu ngành của phiên yêu cầu câu bắt buộc"<br>AC-SES-001: phiên TPBVSK có ≥1 câu bắt buộc TPBVSK trong luật hiệu lực<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI |

Business Rule: Phiên thuộc ngành khác có thể yêu cầu câu bắt buộc khác (Phụ lục B, mẫu chưa kiểm chứng); các câu đó được cảnh báo theo cùng quy tắc nhưng không thuộc scenario này.

#### 3.2.3.3 Edge Scenario
None. FR-PRE-003 không nêu ngưỡng, giới hạn số lượng hay mốc thời gian cho câu bắt buộc; việc kịch bản "có" hoặc "không có" câu là điều kiện nhị phân đã được phủ ở hai phía (LD_PreLiveCheck_UC_003_SC_MAIN_001 và LD_PreLiveCheck_UC_003_SC_ALTERNATE_002).

#### 3.2.3.4 Exception Scenario
None. Đã rà lần lượt: (1) phần mềm — luật hiệu lực luôn có sẵn trên thiết bị (FR-DICT-001) và việc kiểm/chèn câu là thao tác cục bộ; (2) trạng thái phiên — chỉ ở DRAFT/READY; (3) dịch vụ ngoài — không dùng mạng hay Supabase; (4) phần cứng — không dùng; lỗi ghi bộ nhớ khi lưu block thuộc FR-TPL-001 (SessionSetup).

### 3.2.4 PreLiveCheck – Confirm Start Live With Unresolved Findings
ID: LD_PreLiveCheck_UC_004<br>
Description: The SW shall show a confirmation dialog when the user taps the button "Bắt đầu Live" while a severity 3 phrase remains in the script or a mandatory phrase is missing, shall allow the user to override and continue to the pre-live checklist, and shall log the override.

#### 3.2.4.1 Main Scenario
##### 3.2.4.1.1 Show Confirmation Dialog When a Severity 3 Phrase Remains

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains a severity 3 phrase |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall display the confirmation dialog on S07<br>The SW shall show the number of remaining severity 3 phrases in the dialog<br>The SW shall offer the action to continue and the action to go back to editing in the dialog<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); button "Bắt đầu Live" = enabled; no dialog displayed |
| | Data | Marks of severity 3 = 2; missing mandatory phrases = 0 |
| Output Data | State | Session state = READY (no transition to PRECHECK) |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Confirmation dialog displayed with severity 3 count = 2, missing mandatory phrase count = 0 and 2 actions: continue and go back to editing |
| | Data | 0 override log entries written |
| Acceptance Criteria | | 1. The dialog shall show the number of remaining severity 3 phrases = 2 and the number of missing mandatory phrases = 0.<br>2. The dialog shall offer exactly 2 actions: continue (override) and go back to editing.<br>3. The session state shall remain READY: 0 transitions to PRECHECK while the dialog is displayed.<br>4. The SW shall write 0 override log entries while the dialog is displayed. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số cụm severity 3 là số đánh dấu hiện hành; hộp xác nhận là thành phần UI chuẩn |
| Source reference | | FR-PRE-004: bấm "Bắt đầu Live" khi còn mục severity 3 hoặc thiếu câu bắt buộc thì hiện hộp xác nhận<br>FR-PRE-002: severity 3 nền đỏ `#DC2626`<br>§5.2: READY → PRECHECK khi "Bắt đầu" |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q19): Then/Output UI — nội dung hộp là số cụm severity 3 còn lại, số câu bắt buộc còn thiếu và hai hành động (tiếp tục, quay lại sửa); nguồn chỉ nêu "hiện hộp xác nhận; cho phép override" (ASSUMPTION A-F04-016, Q-beh-F04-05).

⚠️ Not yet confirmed (Q17): Output UI — chuỗi tiếng Việt của hộp và nhãn hai nút không có trong nguồn; do SWE.3 Screen định nghĩa trong tài nguyên chuỗi (ASSUMPTION A-F04-013, Q-spec-F04-08).

⚠️ Not yet confirmed (Q2): Description/When — nút "Bắt đầu Live" bấm ở READY, cổng đặt trước khi sang PRECHECK (ASSUMPTION A-F04-015, Q-spec-F04-10).

Business Rule: Hộp xác nhận chỉ là gợi ý và cho phép override (FR-PRE-004); app không chặn cứng việc live và không khẳng định kịch bản tuân thủ (BR-005).

##### 3.2.4.1.2 Override and Continue to the Pre-Live Checklist

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the confirmation dialog is displayed |
| | When | The user taps the action to continue in the dialog |
| | Then | The SW shall write one override entry to the technical log<br>The SW shall request the session state change from READY to PRECHECK<br>The SW shall close the dialog<br>The SW shall display the pre-live checklist |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); confirmation dialog displayed with 2 remaining severity 3 phrases |
| | Data | Marks of severity 3 = 2; missing mandatory phrases = 0 |
| Output Data | State | Session state = PRECHECK |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Dialog closed; Screen = S09 (Checklist trước khi live) |
| | Data | One override entry in the technical log: session id, time of the tap, number of remaining severity 3 phrases = 2, number of missing mandatory phrases = 0; the entry contains no script text |
| Acceptance Criteria | | 1. The SW shall write exactly 1 override entry to the technical log, containing the session id, the time, the count of remaining severity 3 phrases and the count of missing mandatory phrases, and 0 characters of script text.<br>2. The override entry shall be kept for 30 days.<br>3. The session state shall be PRECHECK within 1 second after the tap.<br>4. The dialog shall be closed and S09 shall be displayed: 1 checklist screen.<br>5. The script text shall change by 0 characters. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_004_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi một dòng log cục bộ và yêu cầu chuyển trạng thái là thao tác chuẩn; checklist S09 do LiveSessionLifecycle hiển thị |
| Source reference | | FR-PRE-004: cho phép override và ghi log<br>FR-LIVE-001: checklist trước khi lên sóng (thuộc LiveSessionLifecycle)<br>§5.2: READY → PRECHECK khi "Bắt đầu" |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-PRECHECK-SESSION, IF-PRECHECK-RESULT, IF-LOCALDB |

⚠️ Not yet confirmed (Q20): Then/Output Data/Acceptance Criteria 1–2 — "ghi log" được hiểu là 1 mục trong nhật ký kỹ thuật (§7.2, giữ 30 ngày) gồm mã phiên, thời điểm và hai số đếm, không có nội dung kịch bản; §7.1 không có bảng riêng cho override (ASSUMPTION A-F04-017, Q-beh-F04-06).

⚠️ Not yet confirmed (Q2): Output State — override của hộp này khác override các mục checklist của FR-LIVE-001 (thuộc LiveSessionLifecycle); sau override phiên sang PRECHECK và checklist S09 chạy bình thường (ASSUMPTION A-F04-015, Q-spec-F04-10).

Business Rule: Override không bỏ qua checklist FR-LIVE-001 và không đổi nội dung kịch bản. Việc override chỉ ghi nhận quyết định của người dùng; app không khẳng định kịch bản tuân thủ (BR-005).

#### 3.2.4.2 Alternate Scenario
##### 3.2.4.2.1 Show Confirmation Dialog When a Mandatory Phrase Is Missing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains no severity 3 phrase <br>AND the session requires the TPBVSK mandatory phrase <br>AND the script does not contain the TPBVSK mandatory phrase |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall display the confirmation dialog on S07<br>The SW shall show the number of missing mandatory phrases in the dialog<br>The SW shall offer the action to continue and the action to go back to editing in the dialog<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); button "Bắt đầu Live" = enabled; mandatory phrase warning displayed; no dialog displayed |
| | Data | Marks of severity 3 = 0; missing mandatory phrases = 1 (the TPBVSK phrase) |
| Output Data | State | Session state = READY (no transition to PRECHECK) |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Confirmation dialog displayed with severity 3 count = 0, missing mandatory phrase count = 1 and 2 actions: continue and go back to editing |
| | Data | 0 override log entries written |
| Acceptance Criteria | | 1. The dialog shall show the number of remaining severity 3 phrases = 0 and the number of missing mandatory phrases = 1.<br>2. The dialog shall offer exactly 2 actions: continue (override) and go back to editing.<br>3. The session state shall remain READY: 0 transitions to PRECHECK while the dialog is displayed.<br>4. The SW shall write 0 override log entries while the dialog is displayed. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_003_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số câu bắt buộc còn thiếu là kết quả kiểm hiện hành của UC_003 |
| Source reference | | FR-PRE-004: bấm "Bắt đầu Live" khi thiếu câu bắt buộc thì hiện hộp xác nhận<br>FR-PRE-003: cảnh báo câu bắt buộc còn thiếu<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q19): Then/Output UI — một hộp xác nhận duy nhất nêu cả số cụm severity 3 và số câu thiếu (ASSUMPTION A-F04-016, Q-beh-F04-05).

##### 3.2.4.2.2 Cancel the Start and Return to Editing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the confirmation dialog is displayed |
| | When | The user taps the action to go back to editing in the dialog |
| | Then | The SW shall close the dialog<br>The SW shall keep the session in READY state<br>The SW shall keep the marks and the warnings on S07 unchanged<br>The SW shall write no override entry |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); confirmation dialog displayed |
| | Data | Marks of severity 3 = 2; missing mandatory phrases = 0 |
| Output Data | State | Session state = READY |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Dialog closed; Screen = S07 with the same marks and warnings |
| | Data | 0 override log entries written; script text unchanged |
| Acceptance Criteria | | 1. The dialog shall be closed: 0 dialogs displayed after the tap.<br>2. The session state shall remain READY.<br>3. S07 shall keep the same 2 marks of severity 3 and the same warnings.<br>4. The SW shall write 0 override log entries. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_004_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đóng hộp thoại không đổi trạng thái phiên hay dữ liệu |
| Source reference | | FR-PRE-004: hộp xác nhận, người dùng quyết định override hay không<br>§5.2: phiên chỉ sang PRECHECK khi người dùng bấm "Bắt đầu" |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI |

⚠️ Not yet confirmed (Q19): When/Then — lối quay lại sửa là một hành động của hộp xác nhận; nguồn chỉ nêu "cho phép override" (ASSUMPTION A-F04-016, Q-beh-F04-05).

##### 3.2.4.2.3 Continue Without Confirmation When No Blocking Finding Remains

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the script contains no severity 3 phrase <br>AND the session requires the TPBVSK mandatory phrase <br>AND the script contains the TPBVSK mandatory phrase |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall request the session state change from READY to PRECHECK without a confirmation dialog<br>The SW shall display the pre-live checklist<br>The SW shall write no override entry |
| Input Data | State | Session state = READY |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); button "Bắt đầu Live" = enabled; one severity 2 mark remains |
| | Data | Marks of severity 3 = 0; marks of severity 2 = 1; missing mandatory phrases = 0 |
| Output Data | State | Session state = PRECHECK |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Screen = S09 (Checklist trước khi live); no confirmation dialog displayed |
| | Data | 0 override log entries written |
| Acceptance Criteria | | 1. The SW shall display 0 confirmation dialogs.<br>2. The session state shall be PRECHECK within 1 second after the tap.<br>3. S09 shall be displayed: 1 checklist screen.<br>4. The SW shall write 0 override log entries. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_ALTERNATE_002; LD_PreLiveCheck_UC_003_SC_ALTERNATE_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ severity 3 và câu bắt buộc còn thiếu mới chặn; mức 1 và 2 không chặn |
| Source reference | | FR-PRE-004: hộp xác nhận chỉ khi "còn mục severity 3 hoặc thiếu câu bắt buộc"<br>FR-LIVE-001: checklist trước khi lên sóng (thuộc LiveSessionLifecycle)<br>FR-PRE-002: severity 2 nền vàng `#FBBF24`<br>BR-003: mục severity 1–2 thuộc bộ chuyên sâu của gói Pro (§10.1) |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q9): Product Variant = Pro vì Input Data có một đánh dấu severity 2; với gói Free (chỉ severity 3 và câu bắt buộc) kết quả như nhau (ASSUMPTION A-F04-007, Q-spec-F08-04).

Business Rule: Mục severity 1–2 còn lại chỉ là lưu ý, không kích hoạt hộp xác nhận (FR-PRE-004 chỉ nêu severity 3 và câu bắt buộc).

#### 3.2.4.3 Edge Scenario
##### 3.2.4.3.1 Evaluate the Pending Scan Before Showing the Dialog

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the dictionary contains the severity 3 term "cam kết khỏi 100%" <br>AND a pre-check scan is pending |
| | When | The user taps the button "Bắt đầu Live" |
| | Then | The SW shall run the pending scan at once without waiting for the rest of the 300 ms debounce<br>The SW shall display the confirmation dialog with the number of severity 3 phrases found by that scan<br>The SW shall keep the session in READY state |
| Input Data | State | Session state = READY<br>Pending scan = yes (last edit made 100 ms before the tap) |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); button "Bắt đầu Live" = enabled; no mark of severity 3 displayed yet |
| | Data | The last edit added "cam kết khỏi 100%" to a sentence; marks of severity 3 before the scan = 0 |
| Output Data | State | Session state = READY (no transition to PRECHECK) |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Phrase "cam kết khỏi 100%" = background Red `#DC2626`; confirmation dialog displayed with severity 3 count = 1 |
| | Data | One finding held on the device; 0 override log entries written |
| Acceptance Criteria | | 1. The SW shall run the pending scan before the decision: the dialog shall show the severity 3 count = 1, not 0.<br>2. The scan shall complete within 500 ms (p95) after the tap.<br>3. The session state shall remain READY: 0 transitions to PRECHECK. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_001_SC_EDGE_001; LD_PreLiveCheck_UC_004_SC_MAIN_001; LD_NFR_PERFORMANCE_141 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — quét chạy cục bộ trong ngân sách thời gian của LD_NFR_PERFORMANCE_141 nên có thể hoàn tất trước khi quyết định hiển thị hộp |
| Source reference | | FR-PRE-001: debounce 300ms sau lần sửa văn bản<br>FR-PRE-004: bấm "Bắt đầu Live" khi còn mục severity 3 thì hiện hộp xác nhận |
| Interfaces | | IF-PRECHECK-INPUT, IF-DICT-RULES, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-PRECHECK-UI, IF-PRECHECK-SESSION |

⚠️ Not yet confirmed (Q21): Then/Acceptance Criteria 1 — khi bấm trong lúc còn lần quét chờ, quét ngay rồi mới quyết định; nguồn không nêu (ASSUMPTION A-F04-018, Q-beh-F04-07).

⚠️ Not yet confirmed (Q6): Acceptance Criteria 2 — 500 ms (p95) là số của agent (ASSUMPTION A-F04-005, Q-beh-F04-01).

#### 3.2.4.4 Exception Scenario
##### 3.2.4.4.1 Continue When the Override Log Cannot Be Written

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PreLiveCheck_UC_004_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in READY state <br>AND the confirmation dialog is displayed <br>AND the technical log cannot be written |
| | When | The user taps the action to continue in the dialog |
| | Then | The SW shall request the session state change from READY to PRECHECK without waiting for the override entry<br>The SW shall not store the override entry<br>The SW shall display the pre-live checklist |
| Input Data | State | Session state = READY<br>Technical log = not writable |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm); confirmation dialog displayed |
| | Data | Marks of severity 3 = 2; the write of the override entry fails |
| Output Data | State | Session state = PRECHECK |
| | Audio | Not applicable — the pre-check does not use the microphone or any audio |
| | UI | Dialog closed; Screen = S09 (Checklist trước khi live); no error dialog displayed |
| | Data | 0 override entries stored |
| Acceptance Criteria | | 1. The session state shall be PRECHECK within 1 second after the tap although the log write fails.<br>2. The SW shall store 0 override entries.<br>3. S09 shall be displayed and 0 blocking error dialogs shall be displayed. |
| Verification | | Test |
| Dependency | | LD_PreLiveCheck_UC_004_SC_MAIN_002 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi ghi file (ví dụ hết bộ nhớ trong) bắt được trên Android và không phụ thuộc đường chuyển trạng thái |
| Source reference | | FR-PRE-004: cho phép override và ghi log<br>FR-LIVE-001: checklist trước khi lên sóng (thuộc LiveSessionLifecycle)<br>§7.2: log kỹ thuật lưu 30 ngày |
| Interfaces | | IF-PRECHECK-INPUT, IF-PRECHECK-UI, IF-PRECHECK-SESSION, IF-LOCALDB |

⚠️ Not yet confirmed (Q22): Then/Output — khi không ghi được log override thì vẫn cho tiếp tục, không lưu mục nào và không hiện lỗi chặn; nguồn không nêu (ASSUMPTION A-F04-019, Q-beh-F04-08).

Business Rule: Log override là ghi nhận cho người dùng, không phải điều kiện để được live; không có ghi nhận thì việc live vẫn tiếp tục.

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Pre-check Scan Latency

| ID | LD_NFR_PERFORMANCE_141 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall complete the pre-check scan of a script of up to 300 sentences and display the resulting marks and warnings within 500 ms (p95), measured from the scan start (the receipt of the AI script result, the opening of S07, or 300 ms after the last edit) to the first frame that shows the updated marks, with the rule index ready and holding at least 300 terms, on the 5 reference devices. |
| Acceptance Criteria | 1. The time from the scan start to the first frame with the updated marks shall be 500 ms or less at the 95th percentile on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet), from at least 100 scans per device.<br>2. The measurement shall use a script of 300 sentences and an effective rule index of at least 300 terms.<br>3. The 300 ms debounce wait and the loading of the rule index shall not be counted in the measured time. |
| Verification | Test |
| Source reference | FR-PRE-001: quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300ms); engine dùng chung với Guardian (BR-006)<br>FR-PRE-002: đánh dấu theo mức độ ngay sau quét |
| Priority | Medium |

⚠️ Not yet confirmed (Q6): Description và Acceptance Criteria 1–3 — 500 ms (p95), cỡ 300 câu, ≥100 lần quét mỗi máy và chỉ mục ≥300 mục luật là số của agent (cỡ chỉ mục theo seed ≥300 mục ở §11.2); nguồn chỉ nêu debounce 300 ms và không nêu thời gian quét (ASSUMPTION A-F04-005, Q-beh-F04-01).

Business Rule: Số lần quét, độ trễ 300 ms của debounce và các tham số hiển thị là tham số hành vi nằm ở Acceptance Criteria của scenario (LD_PreLiveCheck_UC_001_SC_ALTERNATE_001) chứ không thành NFR.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry; PreCheck chạy ở Pre-Live, không có phiên 120 phút hay ASR.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PRIV-001, NFR-PRIV-002, NFR-SEC-002 thuộc AccountPrivacy; NFR-SEC-001, NFR-SEC-003 thuộc ScriptAI. PreCheck không gọi mạng và không gửi văn bản kịch bản ra ngoài thiết bị (xem LD_PreLiveCheck_UC_001_SC_ALTERNATE_006); mục override trong nhật ký kỹ thuật không chứa nội dung kịch bản (xem LD_PreLiveCheck_UC_004_SC_MAIN_002).

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 (tương phản ≥7:1 trong Live, TalkBack ở Pre-Live) và NFR-USE-001 thuộc AppSettings. Đã chốt (PROP-01/B0): S07 là Pre-Live nên ngưỡng 7:1 chỉ áp cho Live; chữ `#FFFFFF` trên nền `#DC2626` của severity 3 ở S07 đạt 4,83:1 (tối thiểu 4,5:1) và màu đánh dấu không đổi.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle. Nguồn không nêu ngân sách RAM cho chỉ mục luật (PD-07, PD-08); xem bảng 5.4.1.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện trong tài nguyên, logic so khớp dùng lại được) thuộc AppSettings; PreCheck dùng chung module `matcher` với Guardian (BR-006).

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PreLiveCheck_UC_001_SC_MAIN_001,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_001,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_002,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_003,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_004,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_005,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_006,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_007,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_008,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_009,<br>LD_PreLiveCheck_UC_001_SC_EDGE_001,<br>LD_PreLiveCheck_UC_001_SC_EXCEPTION_001,<br>LD_PreLiveCheck_UC_003_SC_MAIN_001,<br>LD_PreLiveCheck_UC_004_SC_EDGE_001 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to complete the script scan and display the marks and warnings within 500 ms (p95) after the scan starts. |
| Severity | High |
| Risk | The marks may appear later than 500 ms (p95) on a throttled device - because the scan competes with the text input and the screen rendering on the same SoC while the user edits. |

## 5.2 Operating System Impact
No impact identified. The pre-check works on the script text and draws only app UI; it uses no foreground service, audio focus, microphone or permission, and the checklist and the foreground microphone service belong to LiveSessionLifecycle (Out of Scope in section 2.2).

## 5.3 Communication Impact
No impact identified. The pre-check runs fully on the device and sends no network request (see LD_PreLiveCheck_UC_001_SC_ALTERNATE_006).

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PreLiveCheck_UC_001_SC_MAIN_001,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_001,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_002,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_003,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_004,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_005,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_006,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_007,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_008,<br>LD_PreLiveCheck_UC_001_SC_ALTERNATE_009,<br>LD_PreLiveCheck_UC_001_SC_EDGE_001,<br>LD_PreLiveCheck_UC_001_SC_EXCEPTION_001,<br>LD_PreLiveCheck_UC_002_SC_MAIN_001,<br>LD_PreLiveCheck_UC_002_SC_MAIN_002,<br>LD_PreLiveCheck_UC_002_SC_ALTERNATE_001,<br>LD_PreLiveCheck_UC_002_SC_EDGE_001,<br>LD_PreLiveCheck_UC_003_SC_MAIN_001,<br>LD_PreLiveCheck_UC_003_SC_ALTERNATE_001,<br>LD_PreLiveCheck_UC_003_SC_ALTERNATE_002,<br>LD_PreLiveCheck_UC_003_SC_ALTERNATE_003,<br>LD_PreLiveCheck_UC_004_SC_MAIN_001,<br>LD_PreLiveCheck_UC_004_SC_MAIN_002,<br>LD_PreLiveCheck_UC_004_SC_ALTERNATE_001,<br>LD_PreLiveCheck_UC_004_SC_ALTERNATE_003,<br>LD_PreLiveCheck_UC_004_SC_EDGE_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the effective rule index and the findings of the current script (matched phrases with severity and position, and missing mandatory phrases) while S07 is open. |
| Severity | Low |
| Risk | None identified. The held data only serves the marks, the popover, the warning and the start decision, and it is rebuilt by the next scan. |

### 5.4.2 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PreLiveCheck_UC_002_SC_MAIN_002,<br>LD_PreLiveCheck_UC_002_SC_EDGE_001,<br>LD_PreLiveCheck_UC_003_SC_ALTERNATE_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to persist the changed text of a script block at the moment the user replaces a marked phrase or inserts the mandatory phrase. |
| Severity | Low |
| Risk | A replacement or an insertion may be lost - because the process can be killed before the write completes while the user keeps editing on S07. |

### 5.4.3 Internal storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PreLiveCheck_UC_004_SC_MAIN_002,<br>LD_PreLiveCheck_UC_004_SC_EXCEPTION_001 |
| Resource Type | Internal storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the internal storage (app-private files) to keep for 30 days the technical log entry written when the user overrides the start of the live session. |
| Severity | Low |
| Risk | None identified. The entry is written once per override and contains no script text; a failed write only skips the entry (see LD_PreLiveCheck_UC_004_SC_EXCEPTION_001). |

⚠️ Not yet confirmed (Q20): 5.4.3 — nội dung và thời hạn của mục log override là giả định đã nêu ở scenario (ASSUMPTION A-F04-017, Q-beh-F04-06).

Note: Scenario không có mục nào ở section 5: LD_PreLiveCheck_UC_004_SC_ALTERNATE_002 (chỉ đóng hộp thoại, không quét, không ghi dữ liệu, không giữ thêm dữ liệu; lý do ghi ở Q&A part của function). Mọi scenario còn lại được trích ở ít nhất một bảng 5.1.1, 5.4.1, 5.4.2 hoặc 5.4.3.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-PRE-001 | LD_PreLiveCheck_UC_001_SC_MAIN_001, LD_PreLiveCheck_UC_001_SC_ALTERNATE_001, LD_PreLiveCheck_UC_001_SC_ALTERNATE_002, LD_PreLiveCheck_UC_001_SC_ALTERNATE_003, LD_PreLiveCheck_UC_001_SC_ALTERNATE_004, LD_PreLiveCheck_UC_001_SC_ALTERNATE_005, LD_PreLiveCheck_UC_001_SC_ALTERNATE_006, LD_PreLiveCheck_UC_001_SC_ALTERNATE_007, LD_PreLiveCheck_UC_001_SC_EDGE_001, LD_PreLiveCheck_UC_001_SC_EXCEPTION_001, LD_PreLiveCheck_UC_002_SC_MAIN_002, LD_PreLiveCheck_UC_003_SC_MAIN_001, LD_PreLiveCheck_UC_003_SC_ALTERNATE_001, LD_PreLiveCheck_UC_004_SC_EDGE_001, LD_NFR_PERFORMANCE_141, LD_PreLiveCheck_UC_001_SC_ALTERNATE_008, LD_PreLiveCheck_UC_001_SC_ALTERNATE_009 |
| FR-PRE-002 | LD_PreLiveCheck_UC_001_SC_MAIN_001, LD_PreLiveCheck_UC_001_SC_ALTERNATE_001, LD_PreLiveCheck_UC_001_SC_ALTERNATE_002, LD_PreLiveCheck_UC_001_SC_ALTERNATE_003, LD_PreLiveCheck_UC_001_SC_ALTERNATE_006, LD_PreLiveCheck_UC_001_SC_EDGE_001, LD_PreLiveCheck_UC_002_SC_MAIN_001, LD_PreLiveCheck_UC_002_SC_MAIN_002, LD_PreLiveCheck_UC_002_SC_EDGE_001, LD_PreLiveCheck_UC_004_SC_MAIN_001, LD_PreLiveCheck_UC_004_SC_ALTERNATE_003, LD_NFR_PERFORMANCE_141, LD_PreLiveCheck_UC_001_SC_ALTERNATE_008, LD_PreLiveCheck_UC_001_SC_ALTERNATE_009, LD_PreLiveCheck_UC_002_SC_ALTERNATE_001 |
| FR-PRE-003 | LD_PreLiveCheck_UC_003_SC_MAIN_001, LD_PreLiveCheck_UC_003_SC_ALTERNATE_001, LD_PreLiveCheck_UC_003_SC_ALTERNATE_002, LD_PreLiveCheck_UC_003_SC_ALTERNATE_003, LD_PreLiveCheck_UC_004_SC_ALTERNATE_001 |
| FR-PRE-004 | LD_PreLiveCheck_UC_004_SC_MAIN_001, LD_PreLiveCheck_UC_004_SC_MAIN_002, LD_PreLiveCheck_UC_004_SC_ALTERNATE_001, LD_PreLiveCheck_UC_004_SC_ALTERNATE_002, LD_PreLiveCheck_UC_004_SC_ALTERNATE_003, LD_PreLiveCheck_UC_004_SC_EDGE_001, LD_PreLiveCheck_UC_004_SC_EXCEPTION_001 |
| AC-PRE-002 | LD_PreLiveCheck_UC_002_SC_MAIN_001, LD_PreLiveCheck_UC_002_SC_MAIN_002, LD_PreLiveCheck_UC_002_SC_EDGE_001 |
| RK-3 | Deferred-Risk (PD-08) — báo động giả; đã có BR-007 (TextMatcher); PreCheck chỉ trích kết quả khớp, xem LD_PreLiveCheck_UC_001_SC_ALTERNATE_004; không viết scenario riêng cho rủi ro |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; xem LD_PreLiveCheck_UC_001_SC_ALTERNATE_005; không viết scenario riêng cho rủi ro |
| PROP-01/C1 (MVP) | Kịch bản nhập từ tệp hoặc dán được quét y hệt kịch bản gõ tay, không có đường bỏ qua quét: LD_PreLiveCheck_UC_001_SC_ALTERNATE_008 |
| PROP-01/C2 (Release P2) | Đánh dấu và ghi nhãn "từ do bạn thêm" cho từ khóa riêng ở tiền kiểm: LD_PreLiveCheck_UC_001_SC_ALTERNATE_009, LD_PreLiveCheck_UC_002_SC_ALTERNATE_001 |
