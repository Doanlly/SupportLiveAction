# LD
Software Requirement Specification — SessionSetup

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (8 UC, 29 scenario) | Viết đầy đủ function F02 SessionSetup theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 (chủ dự án duyệt 2026-12-14): thêm UC LD_TemplateLibrary_UC_005 nhập kịch bản bằng dán văn bản hoặc chọn tệp .md/.txt (mục C1, 12 scenario) và scenario LD_TemplateLibrary_UC_001_SC_EXCEPTION_002 giới hạn Free ở chế độ khách (mục A1); thêm Condition 18–22, entity và interface cho bộ chọn tệp, clipboard và tiền kiểm; cập nhật Section 1, 2, 5, 6 | Áp dụng gói đề xuất PROP-01 đã duyệt; không đổi ID có sẵn | Claude | - | - |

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
  - [3.2 SessionManagement](#32-sessionmanagement)
    - [3.2.1 SessionManagement – Create and Save Session](#321-sessionmanagement--create-and-save-session)
    - [3.2.2 SessionManagement – Apply Session Type Defaults](#322-sessionmanagement--apply-session-type-defaults)
    - [3.2.3 SessionManagement – Duplicate Session](#323-sessionmanagement--duplicate-session)
  - [3.3 ProductEntry](#33-productentry)
    - [3.3.1 ProductEntry – Save Product](#331-productentry--save-product)
  - [3.4 TemplateLibrary](#34-templatelibrary)
    - [3.4.1 TemplateLibrary – Save and Edit Script](#341-templatelibrary--save-and-edit-script)
    - [3.4.2 TemplateLibrary – Delete Script](#342-templatelibrary--delete-script)
    - [3.4.3 TemplateLibrary – Reorder Product Blocks](#343-templatelibrary--reorder-product-blocks)
    - [3.4.4 TemplateLibrary – Start Script from Template](#344-templatelibrary--start-script-from-template)
    - [3.4.5 TemplateLibrary – Import Script from Pasted Text or File](#345-templatelibrary--import-script-from-pasted-text-or-file)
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
    - [5.2.1 Clipboard manager (Usage)](#521-clipboard-manager-usage)
    - [5.2.2 System file picker (Usage)](#522-system-file-picker-usage)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Room (Usage)](#541-room-usage)
    - [5.4.2 Room (Constraint)](#542-room-constraint)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **SessionSetup** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của việc chuẩn bị một phiên live trước khi live: tạo, sửa và nhân bản phiên (S03, S04), nhập sản phẩm (S05), soạn tay, chọn mẫu và nhập kịch bản có sẵn bằng dán văn bản hoặc tệp `.md`/`.txt` (phần soạn tay của S07), dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán. Mọi thao tác ghi cục bộ trước và không cần mạng (offline-first).

## 1.2 Scope
Phạm vi (function sở hữu): FR-SES-001, FR-SES-002, FR-SES-003, FR-PRD-001, FR-TPL-001, FR-TPL-002, FR-TPL-003, AC-SES-001, BR-001 (phần nạp luật hiệu lực khi tạo phiên) và BR-002. Module đích: `ui` và `core`. Màn hình: S03 (Danh sách phiên), S04 (Tạo/sửa phiên), S05 (Sản phẩm) và phần soạn tay của S07 (Biên tập kịch bản + tiền kiểm).

Chỉ trích dẫn (thuộc function khác): BR-001 phần tính luật hiệu lực (thuộc TextMatcher; SessionSetup chỉ kích hoạt việc nạp lúc lưu phiên và kiểm tra kết quả quan sát được), BR-003 (thuộc BillingEntitlement; ở đây chỉ thể hiện giới hạn Free lưu tối đa 3 kịch bản), FR-AI-001 (thuộc ScriptAI; ở đây chỉ nguồn kịch bản `source` ∈ {ai, template, manual}), FR-TML-002 (thuộc TimelinePlanner; khung timeline theo loại phiên), FR-ACC-001 (offline-first), §7.1 (`live_sessions`, `products`, `scripts`, `script_blocks`, `session_types`, `timeline_items`), §7.2 (offline-first, last-write-wins) và PD-07 (local-first).

Hoãn: FR-PRD-002 (P2), FR-PRD-003 (P3) và các loại phiên P2 (talkshow, auction, cohost); xem 2.2 và mục 6.

Bổ sung theo gói đề xuất PROP-01 (chủ dự án duyệt 2026-12-14): mục C1 — nhập kịch bản bằng dán văn bản hoặc chọn tệp `.md`/`.txt` (UC LD_TemplateLibrary_UC_005); mục A1 — giới hạn Free lưu tối đa 3 kịch bản áp dụng như nhau ở chế độ khách, tính theo chủ bản ghi (scenario LD_TemplateLibrary_UC_001_SC_EXCEPTION_002; BR-003 chỉ trích). Chế độ khách (dùng app không cần đăng nhập) do AccountPrivacy sở hữu; SessionSetup chỉ làm việc cục bộ nên hành vi quan sát được của các scenario khác không đổi giữa hai chế độ (xem ghi chú sau bảng ở 3.1).

SessionSetup chỉ lưu thông tin và nhắc; app không khẳng định phiên live tuân thủ chính sách sàn hay pháp luật (BR-005, PD-05). Giá gói Pro chỉ là tham số `PRICE_X1` và `PRICE_X2`, không xuất hiện trong tài liệu này.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Phiên | Một buổi live được chuẩn bị trong app: bản ghi `live_sessions` kèm sản phẩm, kịch bản và mốc timeline |
| Loại phiên | Bán hàng (sales), Review (review), Chia sẻ kiến thức (knowledge); mỗi loại quy định cấu trúc block mặc định, khung timeline, bộ nút panic và bộ luật bổ sung (FR-SES-002) |
| Ngành hàng | Nhóm sản phẩm của phiên (ví dụ "mỹ phẩm", "thời trang", TPBVSK); một phiên có 1 đến n ngành |
| Luật hiệu lực | Tập mục từ điển áp dụng cho phiên: platform ∈ {nền tảng của phiên, all}, category ∈ {ngành của phiên, all}, session_types là null hoặc chứa loại phiên, chưa bị gỡ ở `dict_version` (BR-001) |
| Mã ghim | Mã SP1, SP2, … của sản phẩm trong phiên (FR-PRD-001) |
| USP | Điểm bán độc đáo của sản phẩm; mỗi sản phẩm có 2 đến 3 USP |
| Block | Một khối của kịch bản (hook, body, urgency, outro, …); block body gắn với một sản phẩm |
| Kịch bản | Bản ghi `scripts` kèm `script_blocks`; nguồn `source` ∈ {ai, template, manual} |
| Mẫu | Kịch bản có sẵn trong app, ít nhất 2 mẫu cho mỗi loại phiên MVP (FR-TPL-003) |
| TPBVSK | Thực phẩm bảo vệ sức khỏe; ngành có câu bắt buộc theo BR-008 |
| DRAFT / READY | Trạng thái phiên: DRAFT = đang chuẩn bị; READY = kịch bản và tiền kiểm đã xong (§5.2 nguồn) |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| Chế độ khách | Dùng app khi chưa đăng nhập (nút "Dùng thử không cần đăng nhập" ở S02): không có phiên đăng nhập Supabase và không có JWT; mọi dữ liệu lưu cục bộ và không có gì rời khỏi máy; gói luôn là Free (PROP-01/A1; chức năng AccountPrivacy sở hữu) |
| Chủ bản ghi | Người sở hữu một bản ghi cục bộ: một tài khoản đã đăng nhập, hoặc "khách" (không có tài khoản); mỗi chế độ chỉ thấy bản ghi của chủ hiện tại và giới hạn Free của BR-003 tính theo chủ |
| Nhập kịch bản | Tạo kịch bản của phiên từ văn bản có sẵn bằng nút "Nhập kịch bản" ở S07: "Dán văn bản" (đọc clipboard) hoặc "Chọn tệp" (tệp `.md` hoặc `.txt`) (PROP-01/C1) |
| Câu (khi nhập kịch bản) | Đoạn văn bản kết thúc ở dấu `.`, `!`, `?`, `…` hoặc ở chỗ xuống dòng; dòng tiêu đề `##` không tính; dùng cho trần 300 câu của việc nhập kịch bản (ASSUMPTION A-F02-027) |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Quy tắc từ điển (`DICTIONARY_RULES.md`) | - | Quy tắc nội dung từ điển và câu bắt buộc |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/SessionSetup_QA.md` |
| 5 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Mục A1 (chế độ khách) và C1 (nhập kịch bản) do chủ dự án duyệt 2026-12-14; nguồn của các dòng `PROP-01/…` ở Source reference |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 SessionManagement, 3.3 ProductEntry, 3.4 TemplateLibrary).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của SessionSetup: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with SessionSetup |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Nhập tên phiên, nền tảng, loại phiên, ngành hàng, thời lượng; nhập sản phẩm; soạn, sửa, xóa kịch bản; kéo thả block; chọn mẫu; nhập kịch bản (dán văn bản hoặc chọn tệp); nhân bản phiên |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Nhận và cấp `live_sessions`, `products`, `scripts`, `script_blocks`, `timeline_items`; cấp định nghĩa loại phiên `session_types`; hoạt động offline-first |
| EXT-DICT | Từ điển cục bộ | Data store | Cấp bản từ điển đã cài (`dict_version`) và các mục luật theo nền tảng, ngành và loại phiên (BR-001) |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher) | Internal service | Tính luật hiệu lực của phiên khi SessionSetup yêu cầu nạp lúc lưu phiên (BR-001 phần tính luật) |
| EXT-ENTITLEMENT | Quyền gói (chức năng BillingEntitlement) | Internal service | Cấp gói của người dùng (Free hoặc Pro) và giới hạn lưu tối đa 3 kịch bản của gói Free (BR-003); ở chế độ khách gói luôn là Free (PROP-01/A1) |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Sở hữu vòng đời trạng thái phiên; SessionSetup chỉ đọc và đặt DRAFT; READY do PreCheck, PRECHECK do LiveSessionLifecycle |
| EXT-SYNC | Đồng bộ nền (module `sync`, chức năng AccountPrivacy) | Internal service | Đẩy phiên, sản phẩm, kịch bản lên máy chủ khi có mạng theo last-write-wins (§7.2); ở chế độ khách không đẩy gì lên máy chủ (PROP-01/A1) |
| EXT-FILE-PICKER | Bộ chọn tệp của Android | Internal service | Cấp nội dung của tệp `.md` hoặc `.txt` do người dùng chọn ("Chọn tệp"); app không cần quyền lưu trữ; tệp ở nhà cung cấp đám mây (ví dụ Google Drive) hiện sẵn trong bộ chọn |
| EXT-CLIPBOARD | Clipboard của Android | Internal service | Cấp văn bản người dùng đã sao chép khi người dùng chạm "Dán văn bản" và app ở foreground |
| EXT-PRECHECK | Tiền kiểm trên thiết bị (chức năng PreCheck) | Internal service | Nhận thông báo có kịch bản mới được lưu và quét kịch bản (FR-PRE-001); ngoài phạm vi SessionSetup |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-UI-SETUP | Người dùng ↔ UI | tên phiên, nền tảng, loại phiên, ngành hàng, thời lượng, trường sản phẩm, nội dung block, thao tác kéo thả, chọn mẫu, nhập kịch bản (dán văn bản hoặc chọn tệp) | Biểu mẫu và danh sách trên S03, S04, S05, S07 |
| IF-LOCALDB | core ↔ Room | đọc và ghi `live_sessions`, `products`, `scripts`, `script_blocks`, `timeline_items`; đọc `session_types` | Offline-first; mọi thao tác ghi cục bộ trước |
| IF-DICT-RULES | Dict → core | bản từ điển đã cài và các mục luật theo nền tảng, ngành, loại phiên | Nạp lúc lưu phiên (BR-001) |
| IF-EFFECTIVE-RULES | TextMatcher → core | luật hiệu lực của phiên, gồm cả câu bắt buộc theo ngành và loại phiên | Kết quả của BR-001 gắn với phiên; SessionSetup không tự tính |
| IF-ENTITLEMENT | BillingEntitlement → core | gói (Free hoặc Pro), số kịch bản đã lưu của chủ bản ghi, giới hạn 3 của gói Free | Cho phép hoặc từ chối lưu kịch bản (BR-003); ở chế độ khách gói là Free |
| IF-SESSION-STATE | core ↔ trạng thái phiên | DRAFT, READY (đọc); DRAFT (đặt khi sửa phiên hoặc xóa kịch bản) | Đổi trạng thái của phiên đang chuẩn bị |
| IF-SYNC | sync ↔ Supabase | bản ghi người dùng (RLS) | Đồng bộ khi có mạng (HTTPS, JWT); SessionSetup không phụ thuộc |
| IF-FILE-PICKER | Bộ chọn tệp → core | nội dung của một tệp `.md` hoặc `.txt` do người dùng chọn | Nhập kịch bản bằng "Chọn tệp"; không cần quyền lưu trữ (PROP-01/C1) |
| IF-CLIPBOARD | Clipboard → core | văn bản trong clipboard, đọc khi người dùng chạm "Dán văn bản" | Nhập kịch bản bằng "Dán văn bản" (PROP-01/C1) |
| IF-SCRIPT-SCAN | core → PreCheck | thông báo có kịch bản mới được lưu (block và câu đọc từ cơ sở dữ liệu cục bộ) | Kích hoạt quét tiền kiểm cho kịch bản nhập vào (FR-PRE-001); cùng interface mà PreCheck đã định nghĩa cho ScriptAI |

## 2.2 SW Boundary
**In Scope**
- Tạo, sửa và nhân bản phiên: tên phiên, nền tảng {tiktok, shopee, facebook, khac}, loại phiên, ngành hàng (1..n), thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}; nạp luật hiệu lực lúc lưu phiên (FR-SES-001, FR-SES-003, AC-SES-001, BR-001 phần nạp).
- Mặc định của ba loại phiên MVP: cấu trúc block, khung timeline, bộ nút panic và bộ luật bổ sung; review có tài trợ phải công khai hợp tác (FR-SES-002, BR-002).
- Nhập và lưu sản phẩm: mã ghim, tên, ngành, giá niêm yết, giá live, quà tặng, 2–3 USP, số lượng deal, giấy xác nhận quảng cáo; chặn lưu khi dưới 2 USP (FR-PRD-001).
- Soạn tay kịch bản: lưu, sửa, xóa kịch bản, sửa từng block, kéo thả đổi thứ tự block sản phẩm, chọn mẫu có sẵn (FR-TPL-001, FR-TPL-002, FR-TPL-003).
- Nhập kịch bản có sẵn vào phiên ở S07: nút "Nhập kịch bản" với hai lựa chọn "Dán văn bản" (đọc clipboard) và "Chọn tệp" (tệp `.md` hoặc `.txt` qua bộ chọn tệp của Android, không cần quyền lưu trữ); tách khối theo dòng tiêu đề `##`; trần 300 câu và trần kích thước tệp; bốn lỗi "Tệp trống", "Tệp quá lớn", "Không đọc được tệp (sai mã hóa)", "Vượt giới hạn gói Free"; kịch bản nhập vào luôn được báo cho tiền kiểm (FR-TPL-001, PROP-01/C1).
- Thể hiện giới hạn quan sát được của gói Free: lưu tối đa 3 kịch bản, tính theo chủ bản ghi (tài khoản hoặc khách) và áp dụng như nhau ở chế độ khách (BR-003 chỉ trích; PROP-01/A1).

**Out of Scope**
- Tính luật hiệu lực, chuẩn hóa văn bản, so khớp và allowlist (BR-001 phần tính, BR-006, BR-007) — chức năng TextMatcher.
- Đồng bộ và quản trị từ điển, nội dung từ điển và câu bắt buộc theo ngành (FR-DICT-001, FR-DICT-002, FR-ADM-001, FR-ADM-002) — chức năng DictionarySync.
- Sinh kịch bản bằng AI, giọng điệu, chỉnh lại một block bằng AI (FR-AI-001 và các FR-AI khác) — chức năng ScriptAI; ở đây chỉ nguồn `source` ∈ {ai, template, manual}.
- Quét tiền kiểm, chèn câu bắt buộc vào kịch bản và chuyển phiên sang READY (FR-PRE-001, FR-PRE-003) — chức năng PreCheck.
- Dựng khung timeline và mốc theo sản phẩm (FR-TML-001, FR-TML-002) — chức năng TimelinePlanner; nội dung nút panic trong Live Mode (FR-LIVE-010) — chức năng LiveDirectorClock.
- Hạn mức và quyền theo gói, mua gói (BR-003 là chủ sở hữu BillingEntitlement) — chức năng BillingEntitlement.
- Vòng đời phiên từ PRECHECK trở đi, Live Mode, báo cáo (FR-LIVE-001) — chức năng LiveSessionLifecycle.
- Đồng bộ lên máy chủ và thời hạn lưu giữ (§7.2, FR-ACC-001) — chức năng AccountPrivacy.
- Chế độ khách: vào app không cần đăng nhập, cổng đăng nhập cho tính năng cần tài khoản, gộp dữ liệu khi khách đăng nhập, đăng xuất giữ hoặc xóa dữ liệu (PROP-01/A1) — chức năng AccountPrivacy; SessionSetup chỉ thể hiện giới hạn Free theo chủ bản ghi.
- Nhập kịch bản từ liên kết (ví dụ liên kết Google Drive) và từ định dạng khác ngoài `.md`/`.txt` (PDF, DOCX): không hỗ trợ; tệp ở Google Drive hiện sẵn trong bộ chọn tệp của Android nên không có chức năng dán liên kết (PROP-01/C1).
- Dán link sản phẩm từ sàn (FR-PRD-002, P2) và OCR bao bì (FR-PRD-003, P3) — hoãn, xem mục 6.
- Loại phiên talkshow, auction, cohost (P2, FR-SES-002, BR-002) — không có trong bộ chọn của MVP, xem mục 6.
- Không có hành vi nào của SessionSetup khẳng định phiên live "tuân thủ": phần luật hiệu lực và câu bắt buộc chỉ để nhắc (BR-005, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). SessionSetup làm việc với phiên ở `DRAFT` và `READY`: tạo, sửa, nhân bản phiên, nhập sản phẩm và soạn kịch bản. Chuyển DRAFT sang READY do PreCheck thực hiện; chuyển READY sang PRECHECK do LiveSessionLifecycle thực hiện.

#### State Machine: SM_SESSIONSETUP_MODES — Chế độ vận hành liên quan
Initial: DRAFT · Final: PRECHECK
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | người dùng tạo hoặc nhân bản phiên, hoặc sửa phiên rồi lưu | — | DRAFT | Phiên mới và phiên nhân bản bắt đầu ở DRAFT; lưu phiên nạp luật hiệu lực (BR-001) | |
| 2 | DRAFT | kịch bản + tiền kiểm xong | — | READY | Do PreCheck thực hiện; SessionSetup chỉ cung cấp kịch bản đã lưu | |
| 3 | READY | người dùng đổi nền tảng hoặc ngành hàng của phiên, hoặc xóa kịch bản của phiên | — | DRAFT | Luật hiệu lực nạp lại hoặc phiên không còn kịch bản, nên phải tiền kiểm lại | Xem Q1 |
| 4 | READY | người dùng bấm "Bắt đầu" | — | PRECHECK | Do LiveSessionLifecycle thực hiện; từ PRECHECK trở đi phiên không còn được sửa ở S04, S05, S07 | Xem Q2 |

⚠️ Not yet confirmed (Q1): T-STM dòng 3 — sửa nền tảng hoặc ngành hàng của phiên READY, hoặc xóa kịch bản của phiên READY, đưa phiên về DRAFT vì kết quả tiền kiểm cũ gắn với luật hiệu lực hoặc kịch bản cũ; nguồn chỉ nêu DRAFT → READY khi kịch bản + tiền kiểm xong (ASSUMPTION A-F02-006, Q-beh-F02-02).

⚠️ Not yet confirmed (Q2): T-STM dòng 4 — nguồn không nêu việc sửa phiên, sản phẩm và kịch bản ở các trạng thái từ PRECHECK trở đi; giả định chỉ sửa được ở DRAFT và READY, hành vi ở các trạng thái sau chưa được xác định (ASSUMPTION A-F02-023, Q-beh-F02-10).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 2 | The device is offline | No network connectivity is available. |
| 3 | The user has the Free plan | Entitlement = Free (BR-003): the Free plan saves at most 3 scripts. |
| 4 | The user has the Pro plan | Entitlement = Pro (BR-003), valid or within the 7-day offline cache; the Pro plan has no limit on saved scripts. |
| 5 | The session is in DRAFT state | Session state = DRAFT; the session is saved on the device and its script and pre-check scan are not complete. |
| 6 | The session is in READY state | Session state = READY; the script and the pre-check scan are complete. |
| 7 | A dictionary version is installed on the device | At least one dictionary version (the bundled base version or a later synchronized version) is installed on the device and available offline. |
| 8 | The session form on S04 is open for a new session | S04 (Tạo/sửa phiên) is displayed with an empty form for a session that is not yet saved. |
| 9 | The session form on S04 is filled in with valid values | 1. The session name is not empty. 2. A platform, a session type and at least one category are selected. 3. The planned duration is 30, 60, 90 or 120 minutes, or a custom value from 10 to 240 minutes. |
| 10 | The review session type is selected with the sponsored-content option on | The session type of the form is review and the sponsored-content option of S04 is on. |
| 11 | The product form on S05 is filled in with valid values | 1. The name, category, list price, live price and gift are entered. 2. At least 2 and at most 3 USPs are entered. 3. For the category tpbvsk the advertising approval flag is answered. |
| 12 | The session has two saved products | The session has the products SP1 and SP2 stored on the device. |
| 13 | The session has a loaded script | The session has a script with at least one block, stored on the device. |
| 14 | The script of the session has at least two product blocks | The script of the session has at least 2 blocks of type body, each referencing a different product. |
| 15 | The Free user holds 2 saved scripts | The user has the Free plan and the current owner of the records (the signed-in account, or the guest in guest mode) has 2 scripts saved on the device; one more script can be saved. |
| 16 | The Free user holds 3 saved scripts | The user has the Free plan and the current owner of the records (the signed-in account, or the guest in guest mode) has 3 scripts saved on the device; the Free limit is reached. |
| 17 | An earlier session with products, a script and timeline items exists | An earlier session of the user is stored on the device with at least 1 product, 1 script with blocks and at least 1 timeline item. |
| 18 | The user is in guest mode (no signed-in account) | No Supabase Auth session exists on the device; the user entered the app with "Dùng thử không cần đăng nhập" (PROP-01/A1). Records created in this mode have no owner account and stay on the device, and the Free plan applies (BR-003). |
| 19 | The script import menu on S07 is open | S07 (Biên tập kịch bản + tiền kiểm) shows the import menu opened by the button "Nhập kịch bản", with the choices "Dán văn bản" and "Chọn tệp". |
| 20 | The file picker of the script import is open | The Android file picker opened by "Chọn tệp" is displayed for .md and .txt files; the app holds 0 storage permissions. |
| 21 | The clipboard holds text | The Android clipboard holds text with at least 1 character other than whitespace, and the app is in the foreground. |
| 22 | The clipboard holds no text | The Android clipboard holds no text, or only whitespace characters, and the app is in the foreground. |

Ghi chú (PROP-01/A1): Condition 1 mô tả người dùng đã đăng nhập. Các scenario có Condition 1 chỉ đọc và ghi cục bộ nên hành vi quan sát được giống nhau ở chế độ khách (Condition 18); khác ở chỗ bản ghi tạo ra thuộc "khách" (không có tài khoản) thay vì một tài khoản, và giới hạn Free tính theo chủ bản ghi. Scenario nêu riêng khi hành vi khác nhau: LD_TemplateLibrary_UC_001_SC_EXCEPTION_002. Các scenario ở UC LD_TemplateLibrary_UC_005 không nêu chế độ đăng nhập vì hành vi giống nhau ở cả hai chế độ.

## 3.2 SessionManagement
Description: Tạo, sửa và nhân bản phiên live ở S03/S04: nhập tên phiên, nền tảng, loại phiên, ngành hàng (1..n) và thời lượng; nạp luật hiệu lực theo nền tảng × ngành × loại phiên lúc lưu phiên (BR-001); áp mặc định của loại phiên (BR-002). Mọi thao tác ghi cục bộ trước (offline-first). Phép tính luật hiệu lực do TextMatcher thực hiện; chức năng này kích hoạt việc nạp lúc lưu và kiểm tra kết quả quan sát được.

### 3.2.1 SessionManagement – Create and Save Session
ID: LD_SessionManagement_UC_001<br>
Description: The SW shall create a live session from a session name, a platform, a session type, one or more categories and a planned duration, and shall load the effective rules of the session from the installed dictionary version.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Create TikTok TPBVSK Sales Session

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with platform tiktok, category tpbvsk, session type sales and planned duration 60 minutes on S04 |
| | Then | The SW shall create one live session in DRAFT state with the entered values<br>The SW shall resolve the effective rules of the session from the installed dictionary version<br>The SW shall include in the effective rules at least one mandatory phrase of the category tpbvsk<br>The SW shall open S05 for the new session |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | title = "Live bán TPBVSK tối 20h"; platform = tiktok; session_type = sales; categories = {tpbvsk}; planned_minutes = 60 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session |
| | Data | One live_sessions row written: status = DRAFT, dict_version = N, started_at, ended_at, actual_seconds and execution_rate = null, privacy_mode = ON, updated_at = save time<br>Effective rules of the session: platform ∈ {tiktok, all}, category ∈ {tpbvsk, all}, session_types null or containing sales, not removed at dict_version N; including the mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Acceptance Criteria | | 1. The saved session shall have state DRAFT, platform tiktok, session type sales, categories {tpbvsk}, planned duration 60 minutes and dict_version equal to the installed version N.<br>2. 0 entries of the effective rules shall violate platform ∈ {tiktok, all}, category ∈ {tpbvsk, all}, session_types null or containing sales, or removal at dict_version N.<br>3. The effective rules shall contain at least 1 mandatory phrase of the category tpbvsk.<br>4. Exactly 1 live_sessions row shall be written to the local database, with privacy_mode = ON and updated_at set.<br>5. S05 shall be displayed for the new session after the save. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the dictionary is stored on the device (bundled base version), so the effective rules are resolved without network access and the session is a single local write |
| Source reference | | FR-SES-001: "Tạo phiên. Hệ thống PHẢI nạp từ điển theo nền tảng × ngành × loại phiên (BR-001)"<br>AC-SES-001: chọn TikTok + TPBVSK + Bán hàng, lưu phiên → luật hiệu lực có platform ∈ {tiktok, all}, category ∈ {tpbvsk, all} và có ≥1 câu bắt buộc TPBVSK<br>BR-001: Luật hiệu lực = (platform ∈ {phiên, all}) ∧ (category ∈ {phiên, all}) ∧ (session_types null hoặc chứa loại phiên) ∧ chưa bị gỡ ở `dict_version` hiện tại<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-SET-002: chế độ riêng tư mặc định BẬT<br>S04: Tạo/sửa phiên<br>§6: luồng chính S03 → S04 → S05 → S06 → S07 |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

⚠️ Not yet confirmed (Q3): Input Data — danh sách ngành hàng của S04 lấy theo các `category` của từ điển; nguồn chỉ nêu ví dụ "mỹ phẩm", "TPBVSK" (mã `tpbvsk`) và "thời trang" ở Phụ lục A, không liệt kê đầy đủ (ASSUMPTION A-F02-001, Q-spec-F02-01).

⚠️ Not yet confirmed (Q4): Then/Output Data — `dict_version` của phiên được ghi lúc lưu; bản từ điển mới áp dụng từ phiên kế tiếp (FR-DICT-002) hoặc khi sửa/nhân bản phiên (ASSUMPTION A-F02-002, Q-beh-F02-01).

⚠️ Not yet confirmed (Q5): Output Data — `updated_at` phục vụ last-write-wins (§7.2) nhưng bảng §7.1 không có cột này (ASSUMPTION A-F02-005, Q-spec-F02-04).

Business Rule: Phép tính luật hiệu lực (lọc theo platform, category, session_types, loại mục đã gỡ, lấy severity cao nhất khi trùng cụm) do TextMatcher thực hiện (BR-001 phần tính luật); chức năng này chỉ nạp kết quả lúc lưu phiên. Phiên có ngành TPBVSK luôn có câu bắt buộc TPBVSK trong luật hiệu lực; điều kiện tương đương khi thêm sản phẩm TPBVSK xem LD_ProductEntry_UC_001_SC_ALTERNATE_001. Đây là đầu vào cho nhắc câu bắt buộc ở Live (LiveGuardian).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Create Session for Platform khac

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with platform khac, category "mỹ phẩm", session type sales and planned duration 60 minutes on S04 |
| | Then | The SW shall create one live session in DRAFT state with platform khac<br>The SW shall resolve the effective rules with the entries of platform all only |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | platform = khac; categories = {mỹ phẩm}; session_type = sales; planned_minutes = 60 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session |
| | Data | One live_sessions row written: platform = khac, categories = {mỹ phẩm}, status = DRAFT, dict_version = N<br>Effective rules of the session: platform = all, category ∈ {mỹ phẩm, all}, session_types null or containing sales, not removed at dict_version N |
| Acceptance Criteria | | 1. The saved session shall have platform khac and state DRAFT.<br>2. The effective rules shall contain 0 entries of platform tiktok, shopee or facebook.<br>3. 0 entries of the effective rules shall have a category outside {mỹ phẩm, all}. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the platform dimension of the rule filter is a plain comparison on data stored on the device |
| Source reference | | FR-SES-001: nền tảng {tiktok, shopee, facebook, khac}<br>BR-001: (platform ∈ {phiên, all})<br>§7.1: cột `platform` của `banned_terms` có giá trị {all, tiktok, shopee, facebook}, không có khac |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

⚠️ Not yet confirmed (Q6): Then/AC 2 — cột `platform` của `banned_terms` chỉ có {all, tiktok, shopee, facebook}; đọc BR-001 đúng nghĩa thì nền tảng khac chỉ khớp mục platform all (ASSUMPTION A-F02-004, Q-spec-F02-03).

##### 3.2.1.2.2 Create Session with Multiple Categories

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with platform shopee, categories "mỹ phẩm" and tpbvsk, session type sales and planned duration 90 minutes on S04 |
| | Then | The SW shall create one live session in DRAFT state with the 2 selected categories<br>The SW shall resolve the effective rules for each of the 2 selected categories<br>The SW shall include in the effective rules at least one mandatory phrase of the category tpbvsk |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | platform = shopee; categories = {mỹ phẩm, tpbvsk}; session_type = sales; planned_minutes = 90 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session |
| | Data | One live_sessions row written: categories = {mỹ phẩm, tpbvsk}, planned_minutes = 90, status = DRAFT, dict_version = N<br>Effective rules of the session: platform ∈ {shopee, all}, category ∈ {mỹ phẩm, tpbvsk, all}, session_types null or containing sales, not removed at dict_version N; including the mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Acceptance Criteria | | 1. The saved session shall store exactly 2 categories and a planned duration of 90 minutes.<br>2. 0 entries of the effective rules shall have a category outside {mỹ phẩm, tpbvsk, all}.<br>3. The effective rules shall contain at least 1 mandatory phrase of the category tpbvsk. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the category dimension of the rule filter accepts a set of 1..n categories |
| Source reference | | FR-SES-001: ngành hàng (1..n); nạp từ điển theo nền tảng × ngành × loại phiên<br>BR-001: (category ∈ {phiên, all})<br>BR-008: câu bắt buộc TPBVSK |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

##### 3.2.1.2.3 Create Session While Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is offline <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with platform facebook, category "thời trang", session type sales and planned duration 30 minutes on S04 |
| | Then | The SW shall create one live session in DRAFT state on the device without network access<br>The SW shall resolve the effective rules from the installed dictionary version without network access<br>The SW shall show no network error message |
| Input Data | State | Session state = none (new session)<br>Network = unavailable |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | platform = facebook; categories = {thời trang}; session_type = sales; planned_minutes = 30 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session; no network error message |
| | Data | One live_sessions row written locally: status = DRAFT, dict_version = N, updated_at = save time; synchronization to the server pending until network connectivity is available<br>Effective rules of the session: platform ∈ {facebook, all}, category ∈ {thời trang, all}, session_types null or containing sales, not removed at dict_version N |
| Acceptance Criteria | | 1. 0 network requests shall be needed to save the session.<br>2. The saved session shall be listed on S03 after 1 restart of the app.<br>3. The effective rules shall equal the rules resolved for the same inputs with network connectivity (0 differences).<br>4. 0 network error messages shall be displayed. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — Room writes and the bundled base dictionary need no network access |
| Source reference | | FR-ACC-001: offline-first, Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>§7.2: offline-first, ghi cục bộ trước, đồng bộ khi có mạng<br>FR-DICT-001: APK đóng gói sẵn bản từ điển nền<br>FR-SES-001: tạo phiên, nạp từ điển theo nền tảng × ngành × loại phiên |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES, IF-SYNC |

Business Rule: Việc đồng bộ phiên lên máy chủ sau khi có mạng (last-write-wins theo `updated_at`, §7.2) thuộc AccountPrivacy (module `sync`); chức năng này chỉ bảo đảm ghi cục bộ và không đòi mạng.

##### 3.2.1.2.4 Reload Effective Rules After Editing Platform

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in READY state <br>AND A dictionary version is installed on the device |
| | When | The user changes the platform of the session from tiktok to shopee on S04 and saves it |
| | Then | The SW shall update the platform of the session to shopee<br>The SW shall re-resolve the effective rules of the session from the installed dictionary version<br>The SW shall change the session state from READY to DRAFT |
| Input Data | State | Session state = READY<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) opened for the saved session |
| | Data | platform tiktok → shopee; categories = {tpbvsk}; session_type = sales; products = 2; scripts = 1 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the session |
| | Data | live_sessions row updated: platform = shopee, status = DRAFT, dict_version = N, updated_at = save time<br>Effective rules of the session: platform ∈ {shopee, all}, category ∈ {tpbvsk, all}, session_types null or containing sales, not removed at dict_version N<br>Products and script of the session kept as they were |
| Acceptance Criteria | | 1. The stored platform shall be shopee and the session state shall be DRAFT.<br>2. The effective rules shall contain 0 entries of platform tiktok, facebook or khac after the save.<br>3. The session shall keep 2 products and 1 script after the save. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the rules are resolved again from the dictionary stored on the device and the state is a local field |
| Source reference | | FR-SES-001: lưu phiên thì nạp từ điển theo nền tảng × ngành × loại phiên<br>BR-001: luật hiệu lực theo platform, category, session_types<br>S04: Tạo/sửa phiên |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES, IF-SESSION-STATE |

⚠️ Not yet confirmed (Q1): Then/Output State — đổi nền tảng hoặc ngành của phiên READY đưa phiên về DRAFT vì kết quả tiền kiểm cũ gắn với luật hiệu lực cũ; nguồn không nêu (ASSUMPTION A-F02-006, Q-beh-F02-02).

Business Rule: Phiên chỉ ở READY khi kịch bản và tiền kiểm xong (§5.2); đổi luật hiệu lực làm kết quả tiền kiểm cũ không còn đúng nên phải quét lại.

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Save Session with Minimum Custom Duration of 10 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with a custom planned duration of 10 minutes, platform shopee, category "thời trang" and session type sales on S04 |
| | Then | The SW shall create one live session in DRAFT state with a planned duration of 10 minutes<br>The SW shall resolve the effective rules of the session from the installed dictionary version |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | planned_minutes = custom 10 (lower bound of the range 10–240); platform = shopee; categories = {thời trang}; session_type = sales |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session; 0 validation messages |
| | Data | One live_sessions row written: planned_minutes = 10, status = DRAFT, dict_version = N<br>Effective rules of the session: platform ∈ {shopee, all}, category ∈ {thời trang, all}, session_types null or containing sales, not removed at dict_version N |
| Acceptance Criteria | | 1. The stored planned duration shall be 10 minutes.<br>2. 0 validation messages shall be displayed for a custom duration of 10 minutes. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the range check is a comparison on one integer |
| Source reference | | FR-SES-001: thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút} |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

##### 3.2.1.3.2 Save Session with Maximum Custom Duration of 240 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values |
| | When | The user saves a new session with a custom planned duration of 240 minutes, platform tiktok, category "mỹ phẩm" and session type sales on S04 |
| | Then | The SW shall create one live session in DRAFT state with a planned duration of 240 minutes<br>The SW shall resolve the effective rules of the session from the installed dictionary version |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | planned_minutes = custom 240 (upper bound of the range 10–240); platform = tiktok; categories = {mỹ phẩm}; session_type = sales |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session; 0 validation messages |
| | Data | One live_sessions row written: planned_minutes = 240, status = DRAFT, dict_version = N<br>Effective rules of the session: platform ∈ {tiktok, all}, category ∈ {mỹ phẩm, all}, session_types null or containing sales, not removed at dict_version N |
| Acceptance Criteria | | 1. The stored planned duration shall be 240 minutes.<br>2. 0 validation messages shall be displayed for a custom duration of 240 minutes. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Service) — resolves effective rules by platform, category and session type |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the range check is a comparison on one integer |
| Source reference | | FR-SES-001: thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút} |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

⚠️ Not yet confirmed (Q7): Product Variant/Input Data — thời lượng kế hoạch 240 phút được lưu cho cả hai gói; nguồn không nêu gói Free có bị giới hạn thời lượng kế hoạch ở S04 hay không (BR-003 chỉ nêu Free 30 phút/phiên khi live) nên giả định không chặn lưu (ASSUMPTION A-F02-025, Q-spec-F02-15).

Business Rule: Hạn mức 30 phút/phiên của gói Free (BR-003) là giới hạn khi live do BillingEntitlement và LiveSessionLifecycle thực thi; thời lượng kế hoạch chỉ là kế hoạch.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Reject Session without Category

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device |
| | When | The user saves a new session on S04 with no category selected |
| | Then | The SW shall not create a live session<br>The SW shall keep S04 displayed<br>The SW shall mark the category field as required |
| Input Data | State | Session state = none (new session)<br>Sessions listed on S03 = M |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) with 0 categories selected |
| | Data | name, platform, session type and planned duration entered; categories = {} |
| Output Data | State | Session state = none (no session created) |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S04 (Tạo/sửa phiên) displayed with the category field marked as required |
| | Data | No live_sessions row written; effective rules not resolved; sessions listed on S03 = M |
| Acceptance Criteria | | 1. 0 live_sessions rows shall be written.<br>2. S04 shall remain displayed with 1 field (category) marked as required.<br>3. The number of sessions listed on S03 shall remain M. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the check runs on the form values before any write |
| Source reference | | FR-SES-001: ngành hàng (1..n) |
| Interfaces | | IF-UI-SETUP |

⚠️ Not yet confirmed (Q8): Then/AC — nguồn nêu "ngành hàng (1..n)" và dải 10–240 phút nhưng không nêu hành vi khi nhập sai; chọn chặn lưu, giữ S04 và đánh dấu trường; tên phiên không được rỗng (ASSUMPTION A-F02-003, Q-spec-F02-02).

##### 3.2.1.4.2 Reject Custom Duration Outside 10 to 240 Minutes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device |
| | When | The user saves a new session on S04 with a custom planned duration of 241 minutes |
| | Then | The SW shall not create a live session<br>The SW shall keep S04 displayed<br>The SW shall mark the duration field as outside the range 10 to 240 minutes |
| Input Data | State | Session state = none (new session)<br>Sessions listed on S03 = M |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) with the custom duration field = 241 |
| | Data | name, platform, session type and categories entered; planned_minutes = custom 241 (above the range 10–240) |
| Output Data | State | Session state = none (no session created) |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S04 (Tạo/sửa phiên) displayed with the duration field marked as outside the range 10 to 240 minutes |
| | Data | No live_sessions row written; effective rules not resolved; sessions listed on S03 = M |
| Acceptance Criteria | | 1. 0 live_sessions rows shall be written.<br>2. S04 shall remain displayed with 1 field (duration) marked as outside the range 10 to 240 minutes.<br>3. A custom duration of 9 minutes shall be rejected in the same way (0 live_sessions rows written). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the check runs on the form values before any write |
| Source reference | | FR-SES-001: thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút} |
| Interfaces | | IF-UI-SETUP |

⚠️ Not yet confirmed (Q8): Then/AC — cách xử lý giá trị ngoài dải 10–240 phút là giả định (ASSUMPTION A-F02-003, Q-spec-F02-02).

### 3.2.2 SessionManagement – Apply Session Type Defaults
ID: LD_SessionManagement_UC_002<br>
Description: The SW shall apply to a session the defaults of its session type, which are the default block structure, the default timeline frame, the panic button set and the supplementary rule set, for the three MVP types sales, review and knowledge.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Select Sales Session Type

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session form on S04 is open for a new session |
| | When | The user selects the session type sales on S04 |
| | Then | The SW shall set the session type of the form to sales<br>The SW shall set the default block structure to Hook, Body×SP, Urgency and Outro<br>The SW shall set the panic button set to "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới"<br>The SW shall set the default timeline frame to the sales frame for 30, 60, 90 and 120 minutes<br>The SW shall set the supplementary rule set to the full rule set |
| Input Data | State | Form state = new session; session type not selected |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) with the type selector listing the MVP session types |
| | Data | session_types definitions of sales, review and knowledge available on the device |
| Output Data | State | Form session type = sales |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S04 (Tạo/sửa phiên) with "Bán hàng" selected |
| | Data | Session type defaults of sales = {default_blocks = Hook, Body×SP, Urgency, Outro; default_timeline = sales frames for 30, 60, 90, 120 minutes; panic_set = "Phòng vắng", "Khách chê đắt", "Giữ chân người mới"; rule set = full} |
| Acceptance Criteria | | 1. The type selector shall list exactly 3 session types: "Bán hàng", "Review" and "Chia sẻ kiến thức".<br>2. The default block structure of sales shall have 4 block types in the order Hook, Body×SP, Urgency, Outro, with 1 Body block per product of the session.<br>3. The panic set of sales shall have exactly 3 buttons labelled "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới".<br>4. The default timeline frame of sales shall be defined for the 4 durations 30, 60, 90 and 120 minutes.<br>5. The supplementary rule set of sales shall include 100% of the entries whose session_types is null or contains sales. |
| Verification | | Inspection |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the type definitions are rows of `session_types` stored on the device |
| Source reference | | FR-SES-002: mỗi loại phiên quy định cấu trúc block mặc định, khung timeline, bộ panic buttons và bộ luật bổ sung; MVP gồm 3 loại: Bán hàng, Review, Chia sẻ kiến thức<br>BR-002: sales — Hook/Body×SP/Urgency/Outro; bộ luật đầy đủ<br>FR-LIVE-010: panic Bán hàng — [Phòng vắng] [Khách chê đắt] [Giữ chân người mới]<br>FR-TML-002: khung mẫu 30/60/90/120 phút cho từng loại phiên (do TimelinePlanner áp dụng) |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Then/Output Data — mặc định của loại phiên được tham chiếu từ dòng `session_types` (`default_blocks`, `default_timeline`, `panic_set_code`); nội dung khung timeline do TimelinePlanner, nội dung nút panic do LiveDirectorClock, cấu trúc block được dùng cho kịch bản soạn tay, mẫu và AI (ASSUMPTION A-F02-010, Q-beh-F02-03).

Business Rule: Loại phiên talkshow, auction, cohost là P2 (FR-SES-002, BR-002) nên không có trong bộ chọn của MVP (xem 2.2 và mục 6).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Select Review Session Type

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session form on S04 is open for a new session |
| | When | The user selects the session type review on S04 |
| | Then | The SW shall set the session type of the form to review<br>The SW shall set the default block structure to Mở, Trải nghiệm, Ưu-nhược and Kết luận<br>The SW shall display the sponsored-content option on S04<br>The SW shall set the panic button set to "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề"<br>The SW shall set the default timeline frame to the review frame for 30, 60, 90 and 120 minutes |
| Input Data | State | Form state = new session; session type not selected |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) with the type selector listing the MVP session types |
| | Data | session_types definitions of sales, review and knowledge available on the device |
| Output Data | State | Form session type = review |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S04 (Tạo/sửa phiên) with "Review" selected and the sponsored-content option displayed |
| | Data | Session type defaults of review = {default_blocks = Mở, Trải nghiệm, Ưu-nhược, Kết luận; default_timeline = review frames for 30, 60, 90, 120 minutes; panic_set = "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề"; supplementary rules = disclosure of the cooperation when the content is sponsored} |
| Acceptance Criteria | | 1. The default block structure of review shall have 4 blocks in the order Mở, Trải nghiệm, Ưu-nhược, Kết luận.<br>2. The sponsored-content option shall be displayed for review (1 option) and shall not be displayed for sales or knowledge (0 options).<br>3. The panic set of review shall have exactly 3 buttons labelled "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề".<br>4. The default timeline frame of review shall be defined for the 4 durations 30, 60, 90 and 120 minutes. |
| Verification | | Inspection |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — trường "được tài trợ" chưa có trong schema §7.1 nên chưa rõ lưu ở đâu (Q10); bộ panic của review là giả định (Q11) |
| Source reference | | FR-SES-002: loại phiên Review thuộc 3 loại MVP; mỗi loại có cấu trúc block mặc định, khung timeline, bộ panic và bộ luật bổ sung<br>BR-002: review — Mở/Trải nghiệm/Ưu-nhược/Kết luận; bắt buộc công khai hợp tác nếu được tài trợ (Luật QC 2025)<br>FR-LIVE-010: panic Chia sẻ — [Phòng vắng] [Câu hỏi khó] [Chuyển chủ đề]<br>A-3: "Các dạng live chia sẻ" gồm chia sẻ kiến thức, review, …<br>FR-TML-002: khung mẫu 30/60/90/120 phút cho từng loại phiên (do TimelinePlanner áp dụng) |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Then/Output Data/AC 3 — FR-LIVE-010 chỉ nêu hai bộ nút panic là Bán hàng và Chia sẻ; BR-002 không nêu bộ panic của review; review được xếp vào "Chia sẻ" theo A-3 của nguồn (ASSUMPTION A-F02-008, Q-spec-F02-06).

⚠️ Not yet confirmed (Q10): Then/AC 2 — "được tài trợ" là tùy chọn trên S04 chỉ cho loại review, lưu cùng phiên; §7.1 `live_sessions` không có trường này (ASSUMPTION A-F02-007, Q-spec-F02-05).

⚠️ Not yet confirmed (Q12): Output Data — `block_type` của review: Mở = hook, Trải nghiệm = experience, Ưu-nhược = body, Kết luận = verdict; nguồn (Phụ lục C) chỉ liệt kê enum, không ánh xạ nhãn (ASSUMPTION A-F02-009, Q-spec-F02-07).

##### 3.2.2.2.2 Apply Sponsored Review Disclosure Rule

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND A dictionary version is installed on the device <br>AND The session form on S04 is filled in with valid values <br>AND The review session type is selected with the sponsored-content option on |
| | When | The user saves a new review session with platform tiktok, category "mỹ phẩm" and planned duration 60 minutes on S04 |
| | Then | The SW shall create one live session in DRAFT state with session type review and the sponsored-content option on<br>The SW shall include in the effective rules the mandatory phrase of the cooperation disclosure |
| Input Data | State | Session state = none (new session)<br>Installed dictionary version = N |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) |
| | Data | platform = tiktok; categories = {mỹ phẩm}; session_type = review; sponsored-content option = on; planned_minutes = 60 |
| Output Data | State | Session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S05 (Sản phẩm) displayed for the new session |
| | Data | One live_sessions row written: session_type = review, status = DRAFT, dict_version = N; sponsored-content option stored as on<br>Effective rules of the session: platform ∈ {tiktok, all}, category ∈ {mỹ phẩm, all}, session_types null or containing review, not removed at dict_version N; including the mandatory phrase "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]." |
| Acceptance Criteria | | 1. The saved session shall have session type review and the sponsored-content option stored as on.<br>2. The effective rules shall contain at least 1 mandatory phrase with the text "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]."<br>3. 0 entries of the effective rules shall violate platform ∈ {tiktok, all}, category ∈ {mỹ phẩm, all} or session_types null or containing review. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_002_SC_ALTERNATE_001; LD_EffectiveRules_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — trường "được tài trợ" chưa có trong schema §7.1 và nguồn không nêu cách điền [nhãn hàng] (Q10) |
| Source reference | | BR-002: review — bắt buộc công khai hợp tác nếu được tài trợ (Luật QC 2025)<br>FR-SES-002: bộ luật bổ sung của từng loại phiên<br>Phụ lục B: Review có tài trợ — "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]." (Luật QC 75/2025 Điều 15a)<br>§9.2: câu bắt buộc cho phiên review có tài trợ |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

⚠️ Not yet confirmed (Q10): Given/Output Data — tùy chọn "được tài trợ" và việc thay [nhãn hàng] bằng tên nhãn hàng chưa được nguồn định nghĩa; MVP giữ nguyên chuỗi của Phụ lục B; bảng `mandatory_phrases` không có `session_types` nên việc chọn câu theo loại phiên và theo tùy chọn tài trợ do bên gọi (SessionSetup) quyết định (ASSUMPTION A-F02-007, Q-spec-F02-05).

Business Rule: Câu công khai hợp tác lấy nguyên văn từ từ điển (Phụ lục B); app chỉ nhắc, không khẳng định phiên tuân thủ (BR-005, PD-05). Phiên review không được tài trợ không có câu này trong luật hiệu lực.

##### 3.2.2.2.3 Select Knowledge Session Type

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session form on S04 is open for a new session |
| | When | The user selects the session type knowledge on S04 |
| | Then | The SW shall set the session type of the form to knowledge<br>The SW shall set the default block structure to Mở, Kiến thức×N, Q&A and Kết<br>The SW shall set the panic button set to "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề"<br>The SW shall not require any product for the session<br>The SW shall keep the medical-claim rules in the supplementary rule set |
| Input Data | State | Form state = new session; session type not selected |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên) with the type selector listing the MVP session types |
| | Data | session_types definitions of sales, review and knowledge available on the device |
| Output Data | State | Form session type = knowledge |
| | Audio | Unchanged — no audio is captured on S04 |
| | UI | Screen = S04 (Tạo/sửa phiên) with "Chia sẻ kiến thức" selected |
| | Data | Session type defaults of knowledge = {default_blocks = Mở, Kiến thức×N, Q&A, Kết with N = 1 initially; default_timeline = knowledge frames for 30, 60, 90, 120 minutes; panic_set = "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề"; products required = 0; supplementary rules = medical-claim rules still apply} |
| Acceptance Criteria | | 1. The default block structure of knowledge shall have 4 block types in the order Mở, Kiến thức×N, Q&A, Kết, with N = 1 knowledge block initially.<br>2. The panic set of knowledge shall have exactly 3 buttons labelled "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề".<br>3. A knowledge session shall require 0 products to continue from S05.<br>4. 0 entries of the medical-claim rules that apply to the session categories shall be removed from the effective rules because the session has no cart. |
| Verification | | Inspection |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the type definitions are rows of `session_types` stored on the device |
| Source reference | | FR-SES-002: Chia sẻ kiến thức thuộc 3 loại MVP; mỗi loại có cấu trúc block mặc định, khung timeline, bộ panic và bộ luật bổ sung<br>BR-002: knowledge — Mở/Kiến thức×N/Q&A/Kết; không cần giỏ hàng; luật khẳng định y tế vẫn áp dụng<br>FR-LIVE-010: panic Chia sẻ — [Phòng vắng] [Câu hỏi khó] [Chuyển chủ đề]<br>FR-TML-002: khung mẫu 30/60/90/120 phút cho từng loại phiên (do TimelinePlanner áp dụng) |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Output Data/AC 1 — N (số khối kiến thức) do người dùng chọn; số khối ban đầu N = 1 là giả định (ASSUMPTION A-F02-010, Q-beh-F02-03).

⚠️ Not yet confirmed (Q12): Output Data — `block_type` của knowledge: Mở = hook, Kiến thức = knowledge, Q&A = qa, Kết = outro (ASSUMPTION A-F02-009, Q-spec-F02-07).

#### 3.2.2.3 Edge Scenario
None. Ba loại phiên là tập hữu hạn chọn từ danh sách cố định, không có ngưỡng hay giới hạn số lượng nào được nguồn nêu cho việc chọn loại; số khối kiến thức N không có giới hạn trong nguồn.

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — loại phiên chọn từ danh sách cố định 3 mục nên không có đầu vào sai; (2) trạng thái phiên — chọn loại chỉ diễn ra ở S04 khi phiên chưa vào PRECHECK; (3) dịch vụ ngoài — không dùng mạng vì định nghĩa loại phiên nằm cục bộ; (4) phần cứng — không dùng micro, loa, rung hay pin.

### 3.2.3 SessionManagement – Duplicate Session
ID: LD_SessionManagement_UC_003<br>
Description: The SW shall create a new session in DRAFT state from an earlier session of the user by copying its settings, products, script and timeline items.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Duplicate Session with Products, Script and Timeline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Pro plan <br>AND An earlier session with products, a script and timeline items exists <br>AND A dictionary version is installed on the device |
| | When | The user duplicates the earlier session from the session list on S03 |
| | Then | The SW shall create a new session in DRAFT state with the title, platform, session type, categories and planned duration of the earlier session<br>The SW shall copy the products with new identifiers and the same pin codes<br>The SW shall copy the script with its blocks and point the product references of the blocks to the copied products<br>The SW shall copy the timeline items and point their product references to the copied products<br>The SW shall resolve the effective rules of the new session from the installed dictionary version<br>The SW shall leave the execution data of the earlier session out of the new session |
| Input Data | State | Earlier session state = ENDED<br>Installed dictionary version = N2 |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) with the earlier session listed |
| | Data | earlier session = {dict_version = N1, products = 2 (SP1, SP2), script = 1 with 5 blocks, timeline items = 3, execution_rate = 0.8, violation events = 4, mandatory events = 2} |
| Output Data | State | New session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S03 |
| | UI | Screen = S03 (Danh sách phiên) listing the new session with state DRAFT next to the earlier session |
| | Data | New live_sessions row: new id, same title, platform, session_type, categories and planned_minutes, status = DRAFT, dict_version = N2, started_at, ended_at, actual_seconds and execution_rate = null, updated_at = save time<br>New products rows 2 (SP1, SP2), new scripts row 1 with 5 script_blocks, new timeline_items rows 3, all references pointing to the new session and the new products<br>0 violation_events and 0 mandatory_events copied |
| Acceptance Criteria | | 1. The new session shall have state DRAFT and the same title, platform, session type, categories and planned duration as the earlier session.<br>2. The new session shall have 2 products with pin codes SP1 and SP2, 1 script with 5 blocks in the same order_idx and 3 timeline items.<br>3. 100% of the product references of the copied blocks and timeline items shall point to the products of the new session.<br>4. The new session shall have dict_version N2 and effective rules resolved from N2.<br>5. The new session shall have 0 violation events, 0 mandatory events and null started_at, ended_at, actual_seconds and execution_rate.<br>6. The earlier session shall remain unchanged (0 rows modified). |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_MAIN_001; LD_TemplateLibrary_UC_001_SC_MAIN_001; LD_TimelinePlan_UC_001_SC_MAIN_001; LD_Quota_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the copy is a local transaction over the session, product, script and timeline tables |
| Source reference | | FR-SES-003: nhân bản phiên cũ thành phiên mới<br>FR-SES-001: nạp từ điển theo nền tảng × ngành × loại phiên khi tạo phiên<br>BR-001: luật hiệu lực của phiên mới theo dict_version hiện tại<br>BR-003: Pro — lưu kịch bản không giới hạn<br>S03: Danh sách phiên |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q13): Then/Output Data — nguồn chỉ nêu "nhân bản phiên cũ thành phiên mới"; phạm vi sao chép (cài đặt, sản phẩm, kịch bản, mốc timeline; không sao chép dữ liệu thực thi và sự kiện), tiêu đề giữ nguyên và việc nạp lại luật theo bản từ điển hiện có là giả định (ASSUMPTION A-F02-021, Q-beh-F02-08).

#### 3.2.3.2 Alternate Scenario
None. Biến thể hợp lệ duy nhất theo gói Pro/Free đã được tách thành MAIN (Pro, kịch bản được sao chép) và EXCEPTION (Free đủ 3 kịch bản).

#### 3.2.3.3 Edge Scenario
None. Nguồn không nêu giới hạn số phiên hay số sản phẩm cho thao tác nhân bản; biên 3 kịch bản của gói Free được thể hiện ở LD_TemplateLibrary_UC_001_SC_EDGE_001 và EXCEPTION ở trên.

#### 3.2.3.4 Exception Scenario
##### 3.2.3.4.1 Duplicate Session without Script When Free Limit Is Reached

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_SessionManagement_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The Free user holds 3 saved scripts <br>AND An earlier session with products, a script and timeline items exists <br>AND A dictionary version is installed on the device |
| | When | The user duplicates the earlier session from the session list on S03 |
| | Then | The SW shall create a new session in DRAFT state with the settings, products and timeline items of the earlier session<br>The SW shall not copy the script of the earlier session<br>The SW shall notify the user that the script was not copied because the Free plan saves at most 3 scripts |
| Input Data | State | Earlier session state = ENDED<br>Saved scripts of the user = 3 |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) with the earlier session listed |
| | Data | earlier session = {products = 2, script = 1, timeline items = 3}; Free limit = 3 saved scripts |
| Output Data | State | New session state = DRAFT |
| | Audio | Unchanged — no audio is captured on S03 |
| | UI | Screen = S03 (Danh sách phiên) listing the new session with state DRAFT; 1 notice about the script limit |
| | Data | New live_sessions row, 2 products rows and 3 timeline_items rows written; 0 scripts rows written for the new session; saved scripts of the user = 3 |
| Acceptance Criteria | | 1. The new session shall have 2 products and 3 timeline items and 0 scripts.<br>2. The saved scripts of the user shall remain 3.<br>3. Exactly 1 notice about the script limit of the Free plan shall be displayed. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_EDGE_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count is read from the local database before the copy |
| Source reference | | FR-SES-003: nhân bản phiên cũ thành phiên mới<br>BR-003: lưu kịch bản — Free 3 |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q14): Then/Output Data — khi gói Free đã đủ 3 kịch bản, phiên vẫn được nhân bản nhưng không kèm kịch bản (thay vì từ chối cả thao tác) (ASSUMPTION A-F02-022, Q-beh-F02-09).

⚠️ Not yet confirmed (Q15): Given — giới hạn "Lưu kịch bản: 3" của gói Free được hiểu là tổng số kịch bản đã lưu trên thiết bị của tài khoản, mọi nguồn (ai, template, manual) (ASSUMPTION A-F02-016, Q-spec-F02-12).

## 3.3 ProductEntry
Description: Nhập và lưu sản phẩm của phiên ở S05: mã ghim (SP1..), tên, ngành, giá niêm yết, giá live, quà tặng, 2–3 USP, số lượng deal (tùy chọn) và giấy xác nhận quảng cáo (bool, bắt buộc với TPBVSK). Dưới 2 USP thì chặn lưu. Dán link sản phẩm (FR-PRD-002, P2) và OCR bao bì (FR-PRD-003, P3) hoãn.

### 3.3.1 ProductEntry – Save Product
ID: LD_ProductEntry_UC_001<br>
Description: The SW shall save a product of a session with its pin code, name, category, list price, live price, gift, two to three USPs, an optional deal quantity and an advertising approval flag, and shall block the save when the product has fewer than two USPs.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Save Product with Required Fields

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ProductEntry_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The product form on S05 is filled in with valid values |
| | When | The user saves a new product with category "mỹ phẩm", 2 USPs and a deal quantity of 100 on S05 |
| | Then | The SW shall create one product of the session with the next free pin code SP1<br>The SW shall store the name, category, list price, live price, gift, USPs and deal quantity entered by the user<br>The SW shall list the product on S05 |
| Input Data | State | Session state = DRAFT<br>Products of the session = 0 |
| | Audio | Any |
| | UI | Screen = S05 (Sản phẩm) |
| | Data | name = "Serum dưỡng ẩm A"; category = "mỹ phẩm"; list_price = 450000; live_price = 390000; gift = "Mặt nạ mini"; usps = 2 entries; deal_qty = 100; has_ad_approval = false; session categories = {mỹ phẩm} |
| Output Data | State | Session state = DRAFT; products of the session = 1 |
| | Audio | Unchanged — no audio is captured on S05 |
| | UI | Screen = S05 (Sản phẩm) listing 1 product with pin code SP1 |
| | Data | One products row written: pin_code = SP1, name, category = mỹ phẩm, list_price = 450000, live_price = 390000, gift, usps = 2 entries, deal_qty = 100, has_ad_approval = false; session categories unchanged = {mỹ phẩm} |
| Acceptance Criteria | | 1. Exactly 1 products row shall be written with pin_code SP1.<br>2. The products row shall store 2 USPs, deal_qty 100 and has_ad_approval false.<br>3. S05 shall list 1 product after the save.<br>4. The session categories shall remain {mỹ phẩm} (0 categories added). |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — a single local write after the form check |
| Source reference | | FR-PRD-001: trường dữ liệu mã ghim (SP1..), tên, ngành, giá niêm yết, giá live, quà tặng, 2–3 USP, số lượng deal (tùy chọn), có giấy xác nhận quảng cáo<br>S05: Sản phẩm |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then/AC 1 — mã ghim SPn do app cấp tự động theo thứ tự tạo, không sửa tay, không trùng trong phiên; nguồn chỉ nêu "mã ghim (SP1..)" (ASSUMPTION A-F02-011, Q-spec-F02-08).

⚠️ Not yet confirmed (Q17): Input Data — giá là số nguyên không âm tính bằng đồng (VND) và không có ràng buộc giá live ≤ giá niêm yết; nguồn không nêu kiểu dữ liệu (ASSUMPTION A-F02-015, Q-spec-F02-11).

⚠️ Not yet confirmed (Q18): Phạm vi — FR-PRD-001 chỉ định nghĩa trường và chặn lưu; việc xóa sản phẩm và giới hạn số sản phẩm không được nguồn nêu nên không có scenario (ASSUMPTION A-F02-024, Q-spec-F02-14).

Business Rule: Cùng quy tắc kiểm tra áp dụng khi sửa sản phẩm đã lưu (lưu = tạo mới hoặc cập nhật).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Save TPBVSK Product and Load TPBVSK Rules

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ProductEntry_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The product form on S05 is filled in with valid values |
| | When | The user saves a new product with category tpbvsk and the advertising approval flag answered true on S05 |
| | Then | The SW shall create one product of the session with the next free pin code SP2 and has_ad_approval true<br>The SW shall add the category tpbvsk to the categories of the session<br>The SW shall re-resolve the effective rules of the session<br>The SW shall include in the effective rules at least one mandatory phrase of the category tpbvsk |
| Input Data | State | Session state = DRAFT<br>Products of the session = 1 (SP1) |
| | Audio | Any |
| | UI | Screen = S05 (Sản phẩm) |
| | Data | name = "Viên uống bổ sung canxi B"; category = tpbvsk; list_price = 320000; live_price = 280000; gift = "Túi vải"; usps = 3 entries; has_ad_approval = true; session categories = {mỹ phẩm} |
| Output Data | State | Session state = DRAFT; the session contains a product of the TPBVSK category |
| | Audio | Unchanged — no audio is captured on S05 |
| | UI | Screen = S05 (Sản phẩm) listing 2 products |
| | Data | One products row written: pin_code = SP2, category = tpbvsk, has_ad_approval = true<br>Session categories = {mỹ phẩm, tpbvsk}<br>Effective rules of the session: platform ∈ {session platform, all}, category ∈ {mỹ phẩm, tpbvsk, all}; including the mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Acceptance Criteria | | 1. Exactly 1 products row shall be written with pin_code SP2, category tpbvsk and has_ad_approval true.<br>2. The session categories shall be {mỹ phẩm, tpbvsk} (2 categories) after the save.<br>3. The effective rules shall contain at least 1 mandatory phrase of the category tpbvsk with the text "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh".<br>4. 0 entries of the effective rules shall have a category outside {mỹ phẩm, tpbvsk, all}. |
| Verification | | Test |
| Dependency | | LD_ProductEntry_UC_001_SC_MAIN_001; LD_EffectiveRules_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the category of the product is compared with the session categories before the write, and the rules are resolved from the dictionary stored on the device |
| Source reference | | FR-PRD-001: ngành; có giấy xác nhận quảng cáo (bool, bắt buộc với TPBVSK)<br>BR-001: luật hiệu lực theo category của phiên<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>FR-LIVE-007: nhắc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc<br>§9.2: NĐ 15/2018 Điều 26–27 — TPBVSK phải đăng ký nội dung quảng cáo; trường `has_ad_approval` |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-DICT-RULES, IF-EFFECTIVE-RULES |

⚠️ Not yet confirmed (Q19): Then/Output Data — nếu ngành của sản phẩm chưa có trong ngành hàng của phiên thì app thêm ngành đó vào phiên và nạp lại luật hiệu lực, để phiên có sản phẩm TPBVSK luôn có câu bắt buộc TPBVSK; nguồn không nêu (ASSUMPTION A-F02-012, Q-beh-F02-04).

⚠️ Not yet confirmed (Q20): Given/AC 1 — "bắt buộc với TPBVSK" được hiểu là người dùng phải trả lời có/không cho cờ này khi lưu sản phẩm TPBVSK; giá trị false vẫn được lưu và không chặn (ASSUMPTION A-F02-013, Q-spec-F02-09).

Business Rule: Cả hai đường (phiên chọn ngành TPBVSK lúc tạo, xem LD_SessionManagement_UC_001_SC_MAIN_001, và thêm sản phẩm TPBVSK) cho cùng kết quả: phiên chứa ngành/sản phẩm TPBVSK thì luật hiệu lực có câu bắt buộc TPBVSK; LiveGuardian dựa vào đó để nhắc ở Live. App chỉ nhắc, không khẳng định tuân thủ (BR-005).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Save Product with Maximum 3 USPs

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ProductEntry_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The product form on S05 is filled in with valid values |
| | When | The user saves a new product with 3 USPs and no deal quantity on S05 |
| | Then | The SW shall create one product of the session with the next free pin code SP1<br>The SW shall store the 3 USPs and an empty deal quantity<br>The SW shall disable the add-USP control while 3 USPs are entered |
| Input Data | State | Session state = DRAFT<br>Products of the session = 0 |
| | Audio | Any |
| | UI | Screen = S05 (Sản phẩm) with 3 USP fields filled |
| | Data | name = "Kem chống nắng C"; category = "mỹ phẩm"; usps = 3 entries (upper bound of the range 2–3); deal_qty = empty; session categories = {mỹ phẩm} |
| Output Data | State | Session state = DRAFT; products of the session = 1 |
| | Audio | Unchanged — no audio is captured on S05 |
| | UI | Screen = S05 (Sản phẩm) listing 1 product with pin code SP1; add-USP control = Disabled |
| | Data | One products row written: pin_code = SP1, usps = 3 entries, deal_qty = null |
| Acceptance Criteria | | 1. The products row shall store exactly 3 USPs.<br>2. The products row shall store deal_qty = null.<br>3. The add-USP control shall be disabled while 3 USPs are entered (0 additional USP fields offered). |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the number of USP fields is bounded by the form |
| Source reference | | FR-PRD-001: 2–3 USP; số lượng deal (tùy chọn) |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q21): Then/AC 3 — §7.1 ghi `usps text[2..3]`; giả định mỗi USP không rỗng và ô thêm USP bị vô hiệu khi đã đủ 3 USP (ASSUMPTION A-F02-014, Q-spec-F02-10).

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Block Save with Fewer Than 2 USPs

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ProductEntry_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state |
| | When | The user saves a new product with 1 USP on S05 |
| | Then | The SW shall not save the product<br>The SW shall keep S05 displayed with the entered values<br>The SW shall mark the USP field as requiring at least 2 USPs |
| Input Data | State | Session state = DRAFT<br>Products of the session = P |
| | Audio | Any |
| | UI | Screen = S05 (Sản phẩm) with 1 USP entered |
| | Data | name, category, list_price, live_price and gift entered; usps = 1 entry |
| Output Data | State | Session state = DRAFT; products of the session = P |
| | Audio | Unchanged — no audio is captured on S05 |
| | UI | Screen = S05 (Sản phẩm) displayed with the entered values and the USP field marked as requiring at least 2 USPs |
| | Data | No products row written |
| Acceptance Criteria | | 1. 0 products rows shall be written.<br>2. The entered field values shall remain on S05 (0 values cleared).<br>3. 1 field (USP) shall be marked as requiring at least 2 USPs. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the check runs on the form values before any write |
| Source reference | | FR-PRD-001: 2–3 USP; dưới 2 USP thì chặn lưu |
| Interfaces | | IF-UI-SETUP |

##### 3.3.1.4.2 Block Save of TPBVSK Product without Advertising Approval Answer

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ProductEntry_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state |
| | When | The user saves a new product with category tpbvsk and the advertising approval flag unanswered on S05 |
| | Then | The SW shall not save the product<br>The SW shall keep S05 displayed with the entered values<br>The SW shall mark the advertising approval flag as required |
| Input Data | State | Session state = DRAFT<br>Products of the session = P |
| | Audio | Any |
| | UI | Screen = S05 (Sản phẩm) with category tpbvsk and the advertising approval flag unanswered |
| | Data | name, list_price, live_price, gift and 2 USPs entered; category = tpbvsk; has_ad_approval = unanswered |
| Output Data | State | Session state = DRAFT; products of the session = P |
| | Audio | Unchanged — no audio is captured on S05 |
| | UI | Screen = S05 (Sản phẩm) displayed with the entered values and the advertising approval flag marked as required |
| | Data | No products row written |
| Acceptance Criteria | | 1. 0 products rows shall be written.<br>2. The entered field values shall remain on S05 (0 values cleared).<br>3. 1 field (advertising approval) shall be marked as required. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the check runs on the form values before any write |
| Source reference | | FR-PRD-001: có giấy xác nhận quảng cáo (bool, bắt buộc với TPBVSK)<br>§9.2: NĐ 15/2018 Điều 26–27 — TPBVSK phải đăng ký nội dung quảng cáo |
| Interfaces | | IF-UI-SETUP |

⚠️ Not yet confirmed (Q20): Then/AC — cờ phải được trả lời (có/không) mới lưu được sản phẩm TPBVSK; nguồn không nêu có chặn lưu khi trả lời "không" hay không (ASSUMPTION A-F02-013, Q-spec-F02-09).

## 3.4 TemplateLibrary
Description: Biên tập kịch bản soạn tay và thư viện mẫu ở S07: lưu/sửa/xóa kịch bản, sửa nội dung từng block, kéo thả để đổi thứ tự block sản phẩm, chọn mẫu có sẵn (chế độ người mới) và nhập kịch bản có sẵn bằng dán văn bản hoặc chọn tệp `.md`/`.txt` (PROP-01/C1). Nguồn kịch bản `source` ∈ {ai, template, manual}; kịch bản do AI thuộc ScriptAI. Gói Free lưu tối đa 3 kịch bản, tính theo chủ bản ghi và áp dụng như nhau ở chế độ khách (BR-003, chủ sở hữu BillingEntitlement; PROP-01/A1).

### 3.4.1 TemplateLibrary – Save and Edit Script
ID: LD_TemplateLibrary_UC_001<br>
Description: The SW shall save a manual script of a session with its blocks, shall let the user edit the text of each block, and shall limit the Free plan to 3 saved scripts.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Save Manual Script with Default Blocks

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The session has two saved products |
| | When | The user saves a new manual script on S07 |
| | Then | The SW shall write one script of the session with source manual<br>The SW shall write 5 script blocks in the order hook, body for SP1, body for SP2, urgency and outro with the text entered by the user<br>The SW shall write the script on the device without network access |
| Input Data | State | Session state = DRAFT<br>Session type = sales; saved scripts of the user = 0 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the default block structure of sales |
| | Data | products = SP1, SP2; text entered in each of the 5 blocks |
| Output Data | State | Session state = DRAFT; scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the saved script with 5 blocks |
| | Data | One scripts row written: source = manual, tone = null, model_name = null, created_at = save time<br>5 script_blocks rows: order_idx 0 to 4 with block_type hook, body, body, urgency, outro; product_id of the 2 body blocks = SP1 and SP2 |
| Acceptance Criteria | | 1. Exactly 1 scripts row shall be written with source manual.<br>2. Exactly 5 script_blocks rows shall be written with order_idx 0, 1, 2, 3, 4 in the order hook, body, body, urgency, outro.<br>3. The 2 body blocks shall reference the products SP1 and SP2 respectively.<br>4. 0 network requests shall be needed to save the script. |
| Verification | | Test |
| Dependency | | LD_ProductEntry_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script and its blocks are local writes |
| Source reference | | FR-TPL-001: lưu/sửa/xóa kịch bản; sửa nội dung từng block<br>BR-002: sales — Hook/Body×SP/Urgency/Outro<br>FR-AI-001: kịch bản AI do Edge Function sinh (thuộc ScriptAI); ở đây source = manual<br>§7.1: scripts.source {ai, template, manual}; script_blocks order_idx, block_type, product_id<br>S07: Biên tập kịch bản + tiền kiểm |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q22): Then/Output Data — kịch bản soạn tay có `tone` và `model_name` rỗng; `order_idx` đánh liên tục từ 0; mỗi sản phẩm một block body theo thứ tự mã ghim (ASSUMPTION A-F02-017, Q-beh-F02-05).

Business Rule: Quét tiền kiểm khi người dùng sửa văn bản (FR-PRE-001, debounce 300 ms) thuộc PreCheck; chức năng này chỉ lưu nội dung.

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Edit Text of One Block

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The session has a loaded script |
| | When | The user edits the text of the body block of SP2 and saves the script on S07 |
| | Then | The SW shall update the text of the body block of SP2<br>The SW shall keep the text of the other blocks unchanged<br>The SW shall keep the number of saved scripts unchanged |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 1 with 5 blocks |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the body block of SP2 in edit |
| | Data | body block of SP2 = text before → text after |
| Output Data | State | Session state = DRAFT; scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the updated block |
| | Data | script_blocks row of the body block of SP2 updated with the new text and updated_at = save time; the other 4 script_blocks rows unchanged; scripts rows = 1 |
| Acceptance Criteria | | 1. Exactly 1 script_blocks row shall change.<br>2. The other 4 script_blocks rows shall remain unchanged.<br>3. The number of scripts rows shall remain 1. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — a block is one row addressed by its identifier |
| Source reference | | FR-TPL-001: sửa nội dung từng block |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

Business Rule: Việc quét lại văn bản vừa sửa (FR-PRE-001) và đổi trạng thái phiên sau khi sửa do PreCheck quyết định; xem Q2.

#### 3.4.1.3 Edge Scenario
##### 3.4.1.3.1 Save Third Script on Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The session is in DRAFT state <br>AND The Free user holds 2 saved scripts |
| | When | The user saves a new manual script on S07 |
| | Then | The SW shall write one script of the session with source manual<br>The SW shall keep the saved scripts of the user at the Free limit of 3 |
| Input Data | State | Session state = DRAFT<br>Saved scripts of the user = 2 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) |
| | Data | Free limit = 3 saved scripts; script to save = 1 new script with blocks |
| Output Data | State | Session state = DRAFT; saved scripts of the user = 3 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the saved script; 0 limit notices |
| | Data | One scripts row written with source manual and its script_blocks rows; saved scripts of the user = 3 |
| Acceptance Criteria | | 1. The save shall succeed when the user holds 2 saved scripts (limit 3 not exceeded).<br>2. The saved scripts of the user shall be 3 after the save.<br>3. 0 limit notices shall be displayed. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_MAIN_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count is read from the local database before the write |
| Source reference | | BR-003: lưu kịch bản — Free 3<br>FR-TPL-001: lưu kịch bản |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q15): Given/AC — "Lưu kịch bản: 3" của gói Free được hiểu là tổng số kịch bản đã lưu trên thiết bị của tài khoản, mọi nguồn (ai, template, manual); gói Pro không giới hạn (ASSUMPTION A-F02-016, Q-spec-F02-12).

#### 3.4.1.4 Exception Scenario
##### 3.4.1.4.1 Refuse Fourth Script on Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The session is in DRAFT state <br>AND The Free user holds 3 saved scripts |
| | When | The user saves a new manual script on S07 |
| | Then | The SW shall not save the script<br>The SW shall notify the user that the Free plan saves at most 3 scripts<br>The SW shall keep the entered block text on S07 |
| Input Data | State | Session state = DRAFT<br>Saved scripts of the user = 3 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the entered block text |
| | Data | Free limit = 3 saved scripts; script to save = 1 new script with blocks |
| Output Data | State | Session state = DRAFT; saved scripts of the user = 3 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with the entered block text and 1 notice about the Free limit of 3 scripts |
| | Data | No scripts row and no script_blocks row written; saved scripts of the user = 3 |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. The saved scripts of the user shall remain 3.<br>3. Exactly 1 notice about the Free limit of 3 scripts shall be displayed.<br>4. The entered block text shall remain on S07 (0 values cleared). |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_EDGE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count is read from the local database before the write |
| Source reference | | BR-003: lưu kịch bản — Free 3<br>FR-TPL-001: lưu kịch bản |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q15): Then — cách báo khi vượt giới hạn là giả định (thông báo không chặn việc giữ nội dung đang soạn) (ASSUMPTION A-F02-016, Q-spec-F02-12).

##### 3.4.1.4.2 Refuse Fourth Script in Guest Mode on Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is in guest mode (no signed-in account) <br>AND The user has the Free plan <br>AND The session is in DRAFT state <br>AND The Free user holds 3 saved scripts |
| | When | The user saves a new manual script on S07 |
| | Then | The SW shall not save the script<br>The SW shall notify the user that the Free plan saves at most 3 scripts<br>The SW shall keep the entered block text on S07<br>The SW shall count only the scripts that have no owner account toward the Free limit |
| Input Data | State | Session state = DRAFT<br>Saved scripts without an owner account (the guest) = 3; saved scripts owned by an account on the device = 2 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the entered block text; the 2 scripts owned by an account are not listed |
| | Data | Free limit = 3 saved scripts for each owner; script to save = 1 new script with blocks |
| Output Data | State | Session state = DRAFT; saved scripts of the guest = 3; saved scripts owned by an account = 2 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with the entered block text and 1 notice about the Free limit of 3 scripts |
| | Data | No scripts row and no script_blocks row written; the 3 scripts without an owner account and the 2 scripts owned by an account unchanged |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. The saved scripts of the guest shall remain 3.<br>3. The count compared with the limit shall be 3, not 5: the 2 scripts owned by an account shall not be counted.<br>4. Exactly 1 notice about the Free limit of 3 scripts shall be displayed.<br>5. The entered block text shall remain on S07 (0 values cleared).<br>6. 0 network requests shall be needed to refuse the save. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account); LD_Quota_UC_001_SC_ALTERNATE_001 (State) — The user has the Free plan; LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state; LD_TemplateLibrary_UC_001_SC_EDGE_001 (Data) — The Free user holds 3 saved scripts |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count of the current owner is read from the local database before the write |
| Source reference | | BR-003: lưu kịch bản — Free 3<br>FR-TPL-001: lưu kịch bản<br>FR-ACC-001: offline-first, mọi thao tác ghi cục bộ trước<br>PROP-01/A1: chế độ khách dùng gói Free; giới hạn Free tính theo chủ bản ghi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-ENTITLEMENT |

Business Rule: Đổi nguồn (PROP-01/A1: đăng nhập không còn là cổng bắt buộc; chế độ khách dùng gói Free). SRS nguồn coi đăng nhập là cổng bắt buộc; PROP-01/A1 (chủ dự án duyệt 2026-12-14) cho dùng SessionSetup ở chế độ khách và thắng nguồn. BR-003 áp dụng cục bộ cho khách: lưu tối đa 3 kịch bản, đếm theo chủ bản ghi (khách là một chủ không có tài khoản); kịch bản của tài khoản khác còn trên máy không hiện và không được đếm. Khi số kịch bản của chủ vượt 3 (ví dụ sau khi khách đăng nhập và gộp dữ liệu vào tài khoản), mọi kịch bản được giữ và chỉ việc tạo mới bị từ chối như ở scenario này cho tới khi số kịch bản xuống dưới 3. Hạn mức 30 phút mỗi phiên và các giới hạn Free khác của BR-003 thuộc BillingEntitlement.

### 3.4.2 TemplateLibrary – Delete Script
ID: LD_TemplateLibrary_UC_002<br>
Description: The SW shall delete a saved script of a session together with all of its blocks.

#### 3.4.2.1 Main Scenario
##### 3.4.2.1.1 Delete Saved Script of a READY Session

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The session is in READY state <br>AND The Free user holds 3 saved scripts |
| | When | The user deletes the script of the session on S07 |
| | Then | The SW shall remove the script and all of its blocks<br>The SW shall change the session state from READY to DRAFT<br>The SW shall keep the products and the timeline items of the session |
| Input Data | State | Session state = READY<br>Saved scripts of the user = 3 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the script |
| | Data | script = 1 with 5 blocks; products = 2; timeline items = 3 |
| Output Data | State | Session state = DRAFT; saved scripts of the user = 2 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing no script |
| | Data | scripts row and its 5 script_blocks rows removed; products rows = 2 and timeline_items rows = 3 unchanged; updated_at of the session = delete time |
| Acceptance Criteria | | 1. 0 rows of the deleted script and 0 of its script_blocks rows shall remain.<br>2. The session state shall be DRAFT after the deletion.<br>3. The session shall keep 2 products and 3 timeline items.<br>4. The saved scripts of the user shall be 2 after the deletion. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_EDGE_001; LD_PreLiveCheck_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the deletion is a local transaction over the script and its blocks |
| Source reference | | FR-TPL-001: lưu/sửa/xóa kịch bản<br>BR-003: lưu kịch bản — Free 3<br>§5.2: DRAFT → READY khi kịch bản + tiền kiểm xong |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-SESSION-STATE, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q23): Then/Output State — xóa kịch bản thực hiện ngay, không có bước xác nhận (nguồn không nêu); phiên READY trở về DRAFT vì không còn kịch bản; sản phẩm và mốc timeline giữ nguyên (ASSUMPTION A-F02-018, Q-beh-F02-06).

Business Rule: Xóa một kịch bản giải phóng một chỗ lưu của gói Free (3 → 2).

#### 3.4.2.2 Alternate Scenario
None. Nguồn chỉ nêu "xóa" một đường duy nhất; gói Pro không giới hạn nên không có biến thể khác về hành vi xóa.

#### 3.4.2.3 Edge Scenario
None. Biên 3 kịch bản của gói Free đã nằm ở điều kiện Given của scenario MAIN (3 → 2) và ở LD_TemplateLibrary_UC_001_SC_EDGE_001; nguồn không nêu ngưỡng khác cho thao tác xóa.

#### 3.4.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — thao tác xóa chỉ khả dụng cho kịch bản đang tồn tại nên không có đầu vào sai; (2) trạng thái phiên — việc khóa xóa ở các trạng thái từ PRECHECK trở đi chưa được nguồn nêu (Q2); (3) dịch vụ ngoài — xóa là thao tác cục bộ, không cần mạng; (4) phần cứng — không dùng micro, loa, rung hay pin.

### 3.4.3 TemplateLibrary – Reorder Product Blocks
ID: LD_TemplateLibrary_UC_003<br>
Description: The SW shall let the user change the order of the product blocks of a script by drag and drop.

#### 3.4.3.1 Main Scenario
##### 3.4.3.1.1 Drag Product Block to a New Position

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The script of the session has at least two product blocks |
| | When | The user drags the product block of SP2 above the product block of SP1 on S07 |
| | Then | The SW shall place the product block of SP2 before the product block of SP1<br>The SW shall keep the pin codes of the products unchanged<br>The SW shall keep the other blocks of the script in their positions |
| Input Data | State | Session state = DRAFT<br>Block order = hook, SP1, SP2, urgency, outro |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the 2 product blocks shown |
| | Data | script_blocks order_idx = hook 0, SP1 1, SP2 2, urgency 3, outro 4 |
| Output Data | State | Session state = DRAFT; block order = hook, SP2, SP1, urgency, outro |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the blocks in the new order |
| | Data | script_blocks order_idx = hook 0, SP2 1, SP1 2, urgency 3, outro 4; pin_code of the products = SP1 and SP2 unchanged |
| Acceptance Criteria | | 1. The order_idx of the blocks shall be hook 0, SP2 1, SP1 2, urgency 3, outro 4 after the drop.<br>2. The pin codes of the products shall remain SP1 and SP2 (0 changes).<br>3. The new order shall be unchanged after 1 reopening of S07. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — drag and drop on a list is standard touch interaction and the order is a persisted index |
| Source reference | | FR-TPL-002: kéo thả để đổi thứ tự block sản phẩm<br>BR-002: sales — Hook/Body×SP/Urgency/Outro |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q24): Then/Output Data — đổi thứ tự không đổi mã ghim của sản phẩm (mã ghim gắn với sản phẩm, không gắn với vị trí block); chỉ các block sản phẩm được kéo (ASSUMPTION A-F02-019, Q-beh-F02-07).

Business Rule: Các mốc timeline theo sản phẩm (FR-TML-001, FR-TML-003) do TimelinePlanner quản lý; chức năng này chỉ đổi thứ tự block trong kịch bản.

#### 3.4.3.2 Alternate Scenario
None. Nguồn chỉ nêu một thao tác kéo thả để đổi thứ tự block sản phẩm; không có biến thể hợp lệ nào khác.

#### 3.4.3.3 Edge Scenario
None. Nguồn không nêu ngưỡng số block sản phẩm; kịch bản chỉ có một block sản phẩm không có gì để sắp xếp lại.

#### 3.4.3.4 Exception Scenario
##### 3.4.3.4.1 Reject Drop Outside the Product Block Range

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The script of the session has at least two product blocks |
| | When | The user drops the product block of SP1 after the outro block on S07 |
| | Then | The SW shall not change the order of the blocks<br>The SW shall return the dragged block to its original position |
| Input Data | State | Session state = DRAFT<br>Block order = hook, SP1, SP2, urgency, outro |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the product block of SP1 being dragged |
| | Data | script_blocks order_idx = hook 0, SP1 1, SP2 2, urgency 3, outro 4; drop target = after the outro block |
| Output Data | State | Session state = DRAFT; block order = hook, SP1, SP2, urgency, outro |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the blocks in the original order |
| | Data | No script_blocks row changed |
| Acceptance Criteria | | 1. 0 script_blocks rows shall change.<br>2. The dragged block shall return to its original position (order_idx 1). |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the drop target is checked against the range of the product blocks before the order is written |
| Source reference | | FR-TPL-002: kéo thả để đổi thứ tự block sản phẩm |
| Interfaces | | IF-UI-SETUP |

⚠️ Not yet confirmed (Q24): Then — các block không phải block sản phẩm (hook, urgency, outro) giữ vị trí cố định; thả ngoài dải block sản phẩm bị từ chối (ASSUMPTION A-F02-019, Q-beh-F02-07).

### 3.4.4 TemplateLibrary – Start Script from Template
ID: LD_TemplateLibrary_UC_004<br>
Description: The SW shall offer a built-in library of at least 2 templates for each MVP session type and shall create a script from the template chosen by the user, so that a beginner can start without writing a script.

#### 3.4.4.1 Main Scenario
##### 3.4.4.1.1 Create Script from Sales Template

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state <br>AND The session has two saved products |
| | When | The user selects a template from the template library on S07 |
| | Then | The SW shall create one script of the session with source template<br>The SW shall create the blocks of the sales structure with one body block per product and the text of the template<br>The SW shall create the script without network access |
| Input Data | State | Session state = DRAFT<br>Session type = sales; saved scripts of the user = 0 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the template library open |
| | Data | template library = built-in templates, at least 2 per MVP session type; products = SP1, SP2 |
| Output Data | State | Session state = DRAFT; scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 5 blocks |
| | Data | One scripts row written: source = template, tone = null, model_name = null<br>5 script_blocks rows: order_idx 0 to 4 with block_type hook, body, body, urgency, outro filled with the template text; product_id of the 2 body blocks = SP1 and SP2 |
| Acceptance Criteria | | 1. The library shall list at least 2 templates for each of the 3 MVP session types (sales, review, knowledge).<br>2. Exactly 1 scripts row shall be written with source template.<br>3. Exactly 5 script_blocks rows shall be written in the order hook, body, body, urgency, outro, with the 2 body blocks referencing SP1 and SP2.<br>4. 0 network requests shall be needed to create the script.<br>5. The text of each built-in template shall contain 0 matches of severity 3 terms of the bundled dictionary. |
| Verification | | Test |
| Dependency | | LD_ProductEntry_UC_001_SC_MAIN_001; LD_ProductEntry_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the templates are static data bundled with the app and the blocks are local writes |
| Source reference | | FR-TPL-003: thư viện mẫu có sẵn, ≥2 mẫu cho mỗi loại phiên MVP (chế độ người mới)<br>BR-002: sales — Hook/Body×SP/Urgency/Outro<br>§7.1: scripts.source {ai, template, manual}<br>S07: Biên tập kịch bản + tiền kiểm |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB |

⚠️ Not yet confirmed (Q25): Then/AC — thư viện mẫu đóng gói sẵn trong app (dùng được khi offline), mỗi mẫu theo cấu trúc block của loại phiên; chọn mẫu tạo ngay một kịch bản `source` = template và tính vào giới hạn Free; mẫu không chứa mục severity 3; "chế độ người mới" không phải một chế độ riêng mà là lối vào thư viện mẫu (ASSUMPTION A-F02-020, Q-spec-F02-13).

Business Rule: NFR-USE-001 (người mới từ cài đặt đến Live Mode diễn tập ≤5 phút với mẫu có sẵn) thuộc AppSettings; thư viện mẫu là điều kiện để đạt NFR đó.

#### 3.4.4.2 Alternate Scenario
None. Cấu trúc block của loại review và knowledge do LD_SessionManagement_UC_002 định nghĩa; việc tạo kịch bản từ mẫu của hai loại này theo cùng một đường với scenario MAIN và không có hành vi quan sát được khác, còn số mẫu tối thiểu của cả ba loại được kiểm ở Acceptance Criteria 1 của scenario MAIN.

#### 3.4.4.3 Edge Scenario
None. Biên "≥2 mẫu cho mỗi loại phiên MVP" được kiểm ở Acceptance Criteria 1 của scenario MAIN; nguồn không nêu ngưỡng nào khác.

#### 3.4.4.4 Exception Scenario
##### 3.4.4.4.1 Refuse Template Script on Free Plan at Limit

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_004_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The session is in DRAFT state <br>AND The Free user holds 3 saved scripts |
| | When | The user selects a template from the template library on S07 |
| | Then | The SW shall not create a script<br>The SW shall notify the user that the Free plan saves at most 3 scripts |
| Input Data | State | Session state = DRAFT<br>Saved scripts of the user = 3 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the template library open |
| | Data | Free limit = 3 saved scripts; template = 1 built-in template of the session type |
| Output Data | State | Session state = DRAFT; saved scripts of the user = 3 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice about the Free limit of 3 scripts |
| | Data | No scripts row and no script_blocks row written; saved scripts of the user = 3 |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. The saved scripts of the user shall remain 3.<br>3. Exactly 1 notice about the Free limit of 3 scripts shall be displayed. |
| Verification | | Test |
| Dependency | | LD_TemplateLibrary_UC_001_SC_EDGE_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count is read from the local database before the write |
| Source reference | | BR-003: lưu kịch bản — Free 3<br>FR-TPL-003: thư viện mẫu có sẵn |
| Interfaces | | IF-UI-SETUP, IF-LOCALDB, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q25): Then — kịch bản tạo từ mẫu tính vào giới hạn 3 kịch bản của gói Free như kịch bản soạn tay (ASSUMPTION A-F02-020, Q-spec-F02-13).

### 3.4.5 TemplateLibrary – Import Script from Pasted Text or File
ID: LD_TemplateLibrary_UC_005<br>
Description: The SW shall let the user import a script into a session on S07 by pasting text or by choosing a .md or .txt file, shall split the text into blocks, shall refuse an import that is empty, too large, not readable as UTF-8 text or over the Free limit, and shall pass every imported script to the pre-check like a typed script.

Business Rule: Nhập kịch bản (PROP-01/C1, chủ dự án duyệt 2026-12-14). Cùng một đường cho chế độ khách và đã đăng nhập: kịch bản tạo ra thuộc chủ hiện tại (tài khoản đang đăng nhập hoặc "khách") nên Given của các scenario ở UC này không nêu chế độ đăng nhập. Mọi kịch bản nhập vào luôn được báo cho tiền kiểm (IF-SCRIPT-SCAN, FR-PRE-001) y hệt kịch bản gõ tay; UC này không có đường bỏ qua việc quét, còn việc quét và chuyển phiên từ DRAFT sang READY do PreCheck thực hiện. Bộ chọn tệp của Android không cần quyền lưu trữ; tệp ở Google Drive hiện sẵn trong bộ chọn nên không có chức năng dán liên kết. Thứ tự kiểm sau khi người dùng đã chọn nguồn: kích thước, mã hóa, nội dung trống, trần 300 câu, giới hạn gói Free; gặp lỗi đầu tiên thì dừng và 0 kịch bản được tạo. Ngưỡng 300 câu khớp ngưỡng quét của PreCheck (LD_NFR_PERFORMANCE_141).

#### 3.4.5.1 Main Scenario
##### 3.4.5.1.1 Import Script by Pasting Text

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The script import menu on S07 is open <br>AND The clipboard holds text |
| | When | The user taps "Dán văn bản" |
| | Then | The SW shall read the text from the clipboard<br>The SW shall create one script of the session with source manual and one block named "Nội dung" that holds the pasted text<br>The SW shall notify the pre-check that a new script was saved<br>The SW shall create the script without network access |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0; saved scripts of the current owner = 0 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the import menu of the button "Nhập kịch bản" open ("Dán văn bản", "Chọn tệp") |
| | Data | Clipboard text = 12 sentences on 4 lines, with 0 lines that start with "## " |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 1 block named "Nội dung" |
| | Data | One scripts row written: source = manual, tone = null, model_name = null, created_at = import time, owner = the current owner<br>1 script_blocks row: order_idx 0, block_type body, product_id null, text = the pasted text with line breaks normalized to LF, block name "Nội dung" kept in flags<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 1 scripts row shall be written with source manual and exactly 1 script_blocks row with order_idx 0.<br>2. The text of the block shall equal the clipboard text after line breaks are normalized to LF (0 characters lost).<br>3. The block shall be named "Nội dung".<br>4. Exactly 1 pre-check notification shall be sent for the new script.<br>5. 0 network requests shall be sent by the app to import the script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the clipboard text is read once after the tap while the app is in the foreground, and the script is a local write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>§7.1: scripts.source {ai, template, manual}; script_blocks order_idx, block_type, product_id, flags<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: nút "Nhập kịch bản", "Dán văn bản" đọc clipboard khi app ở foreground; kịch bản tạo ra luôn qua tiền kiểm (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-CLIPBOARD, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q26): Then/Output Data — kịch bản nhập vào được lưu như kịch bản soạn tay: `source` = manual, `tone` và `model_name` rỗng; mỗi khối là một dòng `script_blocks` có `block_type` = body và `product_id` rỗng, tên khối (tiêu đề `##`, hoặc "Nội dung" cho khối mặc định) lưu trong `flags` (ASSUMPTION A-F02-026, Q-spec-F02-16).

⚠️ Not yet confirmed (Q31): Then/Output State — phiên ở lại DRAFT ngay sau khi nhập; chức năng này chỉ báo cho tiền kiểm qua IF-SCRIPT-SCAN, còn việc quét và chuyển DRAFT sang READY do PreCheck thực hiện (T-STM dòng 2) (ASSUMPTION A-F02-031, Q-beh-F02-11).

⚠️ Not yet confirmed (Q32): Given/Input Data — UC này chỉ đặc tả cho phiên chưa có kịch bản, như LD_TemplateLibrary_UC_001 và UC_004; việc nhập vào phiên đã có kịch bản (thay thế, thêm kịch bản thứ hai hay chặn) nguồn không nêu (ASSUMPTION A-F02-032, Q-beh-F02-12).

#### 3.4.5.2 Alternate Scenario
##### 3.4.5.2.1 Import Markdown File with Headings into Named Blocks

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .md file that has the 3 heading lines "## Mở đầu", "## Giới thiệu sản phẩm" and "## Chốt đơn" |
| | Then | The SW shall read the file as UTF-8 text without requesting a storage permission<br>The SW shall create one script of the session with source manual and 3 blocks named "Mở đầu", "Giới thiệu sản phẩm" and "Chốt đơn" in the order of the file<br>The SW shall put the text under each heading into the block of that heading and shall not put the heading line into the block text<br>The SW shall notify the pre-check that a new script was saved |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban.md" in UTF-8: 3 heading lines that start with "## ", each followed by 4 sentences (12 sentences in total) |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 3 blocks named "Mở đầu", "Giới thiệu sản phẩm" and "Chốt đơn" |
| | Data | One scripts row written: source = manual, tone = null, model_name = null<br>3 script_blocks rows: order_idx 0, 1, 2 with block_type body and product_id null; block names kept in flags; each text holds the 4 sentences under its heading<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 1 scripts row and exactly 3 script_blocks rows (order_idx 0, 1, 2) shall be written.<br>2. The block names shall be "Mở đầu", "Giới thiệu sản phẩm" and "Chốt đơn", in the order of the headings in the file.<br>3. Each block text shall contain 4 sentences and 0 heading lines.<br>4. 0 storage permission requests shall be shown to the user.<br>5. Exactly 1 pre-check notification shall be sent for the new script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — the Android file picker can return a file that the user chose without a storage permission, but the MIME type that each file provider reports for a .md file was not verified on devices; the picker may have to offer all text files and the app checks the file extension after the choice |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: "Chọn tệp" .md/.txt qua bộ chọn tệp; mỗi dòng ## bắt đầu một khối, tiêu đề là tên khối (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q27): When/Then — cùng một quy tắc tách khối cho văn bản dán, tệp .md và tệp .txt: chỉ dòng bắt đầu bằng "## " mở một khối, tiêu đề là tên khối và phần bên dưới là nội dung; tiêu đề cấp khác và cú pháp Markdown khác giữ nguyên như văn bản; tiêu đề không có nội dung bên dưới không tạo khối; "câu" kết thúc ở dấu `.`, `!`, `?`, `…` hoặc ở chỗ xuống dòng, dòng tiêu đề không tính (ASSUMPTION A-F02-027, Q-spec-F02-17).

⚠️ Not yet confirmed (Q30): Technical Feasibility — loại MIME mà từng nhà cung cấp tệp báo cho tệp .md chưa kiểm trên thiết bị; nếu nhà cung cấp không đọc được tệp đã chọn (ví dụ mất mạng với tệp đám mây) thì không có chuỗi giao diện riêng được duyệt (ASSUMPTION A-F02-030, Q-beh-F02-13).

##### 3.4.5.2.2 Import Plain Text File into One Default Block

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .txt file that has 0 heading lines |
| | Then | The SW shall read the file as UTF-8 text without requesting a storage permission<br>The SW shall create one script of the session with source manual and one block named "Nội dung" that holds the whole text of the file<br>The SW shall notify the pre-check that a new script was saved |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban.txt" in UTF-8: 8 sentences on 8 lines, with 0 lines that start with "## " |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 1 block named "Nội dung" |
| | Data | One scripts row written: source = manual, tone = null, model_name = null<br>1 script_blocks row: order_idx 0, block_type body, product_id null, text = the 8 sentences, block name "Nội dung" kept in flags<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 1 scripts row and exactly 1 script_blocks row shall be written.<br>2. The block shall be named "Nội dung" and shall hold all 8 sentences in the order of the file (0 sentences lost).<br>3. Exactly 1 pre-check notification shall be sent for the new script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the file is read once through the file picker and the script is a local write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: văn bản không có ## là một khối mặc định (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-SCRIPT-SCAN |

##### 3.4.5.2.3 Import Markdown File with Text before the First Heading

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .md file that has 2 sentences before its first heading line and the 2 heading lines "## Giới thiệu sản phẩm" and "## Chốt đơn" |
| | Then | The SW shall create one script of the session with source manual and 3 blocks<br>The SW shall put the 2 sentences before the first heading into the first block named "Nội dung"<br>The SW shall create one block for each heading line, named by the heading, after the first block<br>The SW shall notify the pre-check that a new script was saved |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban-co-mo-dau.md" in UTF-8: 2 sentences, then "## Giới thiệu sản phẩm" with 3 sentences, then "## Chốt đơn" with 2 sentences |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 3 blocks named "Nội dung", "Giới thiệu sản phẩm" and "Chốt đơn" |
| | Data | One scripts row written: source = manual, tone = null, model_name = null<br>3 script_blocks rows: order_idx 0, 1, 2 with block_type body and product_id null; block names kept in flags; texts of 2, 3 and 2 sentences<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 3 script_blocks rows (order_idx 0, 1, 2) shall be written for exactly 1 scripts row.<br>2. The first block shall be named "Nội dung" and shall hold the 2 sentences that come before the first heading line.<br>3. The blocks 1 and 2 shall be named "Giới thiệu sản phẩm" and "Chốt đơn".<br>4. 0 blocks without text shall be created.<br>5. Exactly 1 pre-check notification shall be sent for the new script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the text before the first heading line is held in one default block while the file is split |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: văn bản trước ## đầu tiên là một khối mặc định (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q27): Then — văn bản trước dòng "## " đầu tiên thành một khối mặc định tên "Nội dung" (tên khối là giả định; PROP-01/C1 ghi "ASSUMPTION tên khối") (ASSUMPTION A-F02-027, Q-spec-F02-17).

##### 3.4.5.2.4 Cancel the File Picker without Choosing a File

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user closes the file picker without choosing a file |
| | Then | The SW shall not create a script<br>The SW shall return to S07 as it was before the import<br>The SW shall not display an error notice |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 |
| | Data | Chosen file = none |
| Output Data | State | Session state = DRAFT; scripts of the session = 0 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed as before the import, with 0 notices |
| | Data | No scripts row and no script_blocks row written; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. The scripts of the session shall remain 0.<br>3. 0 notices shall be displayed.<br>4. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the file picker returns no file when the user leaves it |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: hủy bộ chọn tệp thì 0 thay đổi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER |

Business Rule: Đóng bộ chọn tệp mà không chọn tệp là việc người dùng chủ động hủy chứ không phải lỗi nên không có thông báo (PROP-01/C1: 0 thay đổi).

#### 3.4.5.3 Edge Scenario
##### 3.4.5.3.1 Paste with an Empty Clipboard

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The script import menu on S07 is open <br>AND The clipboard holds no text |
| | When | The user taps "Dán văn bản" |
| | Then | The SW shall not create a script<br>The SW shall notify the user with the notice "Chưa có văn bản để dán"<br>The SW shall keep S07 as it was before the tap |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) with the import menu of the button "Nhập kịch bản" open |
| | Data | Clipboard text = none (empty clipboard, or only whitespace characters) |
| Output Data | State | Session state = DRAFT; scripts of the session = 0 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice "Chưa có văn bản để dán" |
| | Data | No scripts row and no script_blocks row written; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. Exactly 1 notice "Chưa có văn bản để dán" shall be displayed.<br>3. The same result shall occur when the clipboard holds only whitespace characters.<br>4. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the clipboard is read once and checked before any write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: clipboard rỗng thì 0 thay đổi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-CLIPBOARD |

⚠️ Not yet confirmed (Q29): Then/Output UI — PROP-01/C1 chỉ nêu "clipboard rỗng thì 0 thay đổi" và không có chuỗi giao diện cho trường hợp này; thông báo "Chưa có văn bản để dán" là chuỗi do F02 đặt, chỉ dùng ở UC này (ASSUMPTION A-F02-029, Q-spec-F02-19).

##### 3.4.5.3.2 Import Exactly 300 Sentences

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .txt file that has exactly 300 sentences |
| | Then | The SW shall create one script of the session with source manual and one block named "Nội dung" that holds all 300 sentences<br>The SW shall not cut or remove any sentence<br>The SW shall notify the pre-check that a new script was saved |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban-300-cau.txt" in UTF-8: 300 sentences, one per line, smaller than the file size ceiling of 1,048,576 bytes |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 1 block named "Nội dung" and 0 notices |
| | Data | One scripts row written: source = manual, tone = null, model_name = null<br>1 script_blocks row: order_idx 0, block_type body, product_id null, text = the 300 sentences<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 1 scripts row and exactly 1 script_blocks row shall be written.<br>2. The block shall hold 300 sentences (0 sentences removed or cut).<br>3. 0 notices shall be displayed.<br>4. Exactly 1 pre-check notification shall be sent for the new script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the sentences are counted before the write and the 300 sentences are one local write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: trần 300 câu (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q28): Given/AC — trần 300 câu lấy từ PROP-01/C1 (khớp ngưỡng quét của PreCheck); trần kích thước 1 MiB (1048576 byte) là giả định gợi ý của PROP-01/C1; vượt một trong hai trần thì từ chối cả nội dung, không cắt bớt (ASSUMPTION A-F02-028, Q-spec-F02-18).

Business Rule: Ngưỡng 300 câu khớp ngưỡng quét của PreCheck (LD_NFR_PERFORMANCE_141: quét kịch bản tới 300 câu trong ≤500 ms ở p95); kịch bản lớn nhất được nhập vẫn nằm trong ngân sách quét đó.

##### 3.4.5.3.3 Import File with a Byte Order Mark and CRLF Line Breaks

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .md file saved as UTF-8 with a byte order mark and with CRLF line breaks |
| | Then | The SW shall read the file as UTF-8 text and shall not keep the byte order mark in any block name or block text<br>The SW shall normalize the line breaks of the text to LF<br>The SW shall recognize the first heading line although the byte order mark comes before it<br>The SW shall notify the pre-check that a new script was saved |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban-bom.md": starts with the 3 bytes EF BB BF, uses CRLF line breaks, has the heading lines "## Mở đầu" and "## Chốt đơn", each followed by 2 sentences |
| Output Data | State | Session state = DRAFT (the scan of the new script is pending); scripts of the session = 1 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) showing the new script with 2 blocks named "Mở đầu" and "Chốt đơn" |
| | Data | One scripts row written: source = manual, tone = null, model_name = null<br>2 script_blocks rows: order_idx 0, 1 with block_type body and product_id null; block names "Mở đầu" and "Chốt đơn" kept in flags; texts of 2 sentences each, with 0 carriage return characters<br>1 pre-check notification sent through IF-SCRIPT-SCAN for the new script |
| Acceptance Criteria | | 1. Exactly 1 scripts row and exactly 2 script_blocks rows (order_idx 0, 1) shall be written.<br>2. The first block name shall equal "Mở đầu" exactly (0 byte order mark characters in the name).<br>3. The text of each block shall contain 0 carriage return characters.<br>4. Exactly 1 pre-check notification shall be sent for the new script. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the first 3 bytes are checked for the byte order mark and the line breaks are normalized before the file is split |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>FR-PRE-001: quét kịch bản trên thiết bị khi có văn bản mới (thuộc PreCheck; ở đây chỉ báo cho tiền kiểm)<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: UTF-8 có hoặc không BOM; xuống dòng CRLF/LF chuẩn hóa (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q27): Then — BOM UTF-8 (3 byte EF BB BF) bị bỏ khỏi nội dung và tên khối; xuống dòng CRLF và CR đơn được chuẩn hóa thành LF trước khi tách khối (ASSUMPTION A-F02-027, Q-spec-F02-17).

#### 3.4.5.4 Exception Scenario
##### 3.4.5.4.1 Refuse an Empty File

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .txt file that has 0 bytes |
| | Then | The SW shall not create a script<br>The SW shall notify the user with the notice "Tệp trống"<br>The SW shall keep S07 as it was before the import |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "trong.txt" of 0 bytes |
| Output Data | State | Session state = DRAFT; scripts of the session = 0 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice "Tệp trống" |
| | Data | No scripts row and no script_blocks row written; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. Exactly 1 notice "Tệp trống" shall be displayed.<br>3. The same result shall occur for a file that holds only whitespace characters and for a file that holds only heading lines (0 sentences).<br>4. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the sentences of the file are counted before any write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: lỗi "Tệp trống", 0 kịch bản được tạo (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER |

⚠️ Not yet confirmed (Q27): Given/Then — "trống" gồm tệp 0 byte, tệp chỉ có ký tự khoảng trắng và tệp chỉ có dòng tiêu đề (0 câu); cả ba dùng cùng chuỗi "Tệp trống" (ASSUMPTION A-F02-027, Q-spec-F02-17).

##### 3.4.5.4.2 Refuse a File over the Size Ceiling

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .txt file that has 301 sentences |
| | Then | The SW shall not create a script<br>The SW shall notify the user with the notice "Tệp quá lớn"<br>The SW shall not cut the text to the ceiling<br>The SW shall keep S07 as it was before the import |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban-301-cau.txt" in UTF-8: 301 sentences, smaller than 1,048,576 bytes; ceilings = 300 sentences and 1,048,576 bytes |
| Output Data | State | Session state = DRAFT; scripts of the session = 0 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice "Tệp quá lớn" |
| | Data | No scripts row and no script_blocks row written; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. Exactly 1 notice "Tệp quá lớn" shall be displayed.<br>3. The same result shall occur for a file larger than 1,048,576 bytes and for pasted text that has 301 sentences.<br>4. 0 of the 301 sentences shall be saved (no cut to 300).<br>5. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the size and the sentence count are checked before any write |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: lỗi "Tệp quá lớn"; trần 300 câu và trần kích thước tệp (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER |

⚠️ Not yet confirmed (Q28): Then/AC — chuỗi "Tệp quá lớn" dùng cho cả trần kích thước 1 MiB và trần 300 câu, kể cả khi nguồn là văn bản dán (PROP-01/C1 không duyệt chuỗi riêng cho văn bản dán); từ chối cả nội dung chứ không cắt bớt (ASSUMPTION A-F02-028, Q-spec-F02-18).

##### 3.4.5.4.3 Refuse a File That Is Not Valid UTF-8 Text

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The file picker of the script import is open |
| | When | The user chooses a .txt file that was saved as UTF-16 |
| | Then | The SW shall not create a script<br>The SW shall notify the user with the notice "Không đọc được tệp (sai mã hóa)"<br>The SW shall keep S07 as it was before the import |
| Input Data | State | Session state = DRAFT<br>Scripts of the session = 0 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | File "kich-ban-utf16.txt" in UTF-16 with a byte order mark (bytes FF FE) |
| Output Data | State | Session state = DRAFT; scripts of the session = 0 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice "Không đọc được tệp (sai mã hóa)" |
| | Data | No scripts row and no script_blocks row written; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. Exactly 1 notice "Không đọc được tệp (sai mã hóa)" shall be displayed.<br>3. 0 replacement characters shall be written to any block (0 garbled scripts).<br>4. The same result shall occur for a binary file that has the name extension .txt.<br>5. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the bytes are decoded as strict UTF-8 before any write and a decoding error stops the import |
| Source reference | | FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: lỗi "Không đọc được tệp (sai mã hóa)"; chỉ nhận UTF-8 có hoặc không BOM (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER |

⚠️ Not yet confirmed (Q27): When/Then — "sai mã hóa" là nội dung không phải UTF-8 hợp lệ hoặc có ký tự NUL (ví dụ UTF-16, tệp nhị phân đổi đuôi .txt); app không đoán mã hóa khác và không thay ký tự lỗi bằng ký tự thay thế (ASSUMPTION A-F02-027, Q-spec-F02-17).

##### 3.4.5.4.4 Refuse an Import over the Free Limit

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user has the Free plan <br>AND The session is in DRAFT state <br>AND The Free user holds 3 saved scripts <br>AND The file picker of the script import is open |
| | When | The user chooses a valid .txt file that has 8 sentences |
| | Then | The SW shall not create a script<br>The SW shall notify the user with the notice "Vượt giới hạn gói Free"<br>The SW shall keep S07 as it was before the import |
| Input Data | State | Session state = DRAFT<br>Saved scripts of the current owner = 3 |
| | Audio | Any |
| | UI | Screen = Android file picker opened by the choice "Chọn tệp" of S07 for .md and .txt files |
| | Data | Free limit = 3 saved scripts for each owner; file "kich-ban.txt" in UTF-8 with 8 sentences (valid) |
| Output Data | State | Session state = DRAFT; saved scripts of the current owner = 3 |
| | Audio | Unchanged — no audio is captured on S07 |
| | UI | Screen = S07 (Biên tập kịch bản + tiền kiểm) displayed with 1 notice "Vượt giới hạn gói Free" |
| | Data | No scripts row and no script_blocks row written; saved scripts of the current owner = 3; 0 pre-check notifications sent |
| Acceptance Criteria | | 1. 0 scripts rows and 0 script_blocks rows shall be written.<br>2. The saved scripts of the current owner shall remain 3.<br>3. Exactly 1 notice "Vượt giới hạn gói Free" shall be displayed.<br>4. The same result shall occur for a guest and for a signed-in Free account that each hold 3 saved scripts (limit counted for each owner).<br>5. 0 pre-check notifications shall be sent. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_ALTERNATE_001 (State) — The user has the Free plan; LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state; LD_TemplateLibrary_UC_001_SC_EDGE_001 (Data) — The Free user holds 3 saved scripts |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — the script count of the current owner is read from the local database before the write |
| Source reference | | BR-003: lưu kịch bản — Free 3<br>FR-TPL-001: lưu kịch bản soạn tay; nhập kịch bản là thêm một đường tạo kịch bản source = manual<br>S07: Biên tập kịch bản + tiền kiểm<br>PROP-01/C1: giới hạn Free 3 kịch bản như soạn tay; lỗi "Vượt giới hạn gói Free" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-UI-SETUP, IF-FILE-PICKER, IF-LOCALDB, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q28): Then — giới hạn Free được kiểm sau cùng, sau khi tệp đã hợp lệ (kích thước, mã hóa, nội dung, 300 câu); PROP-01/C1 không nêu thứ tự khi nhiều lỗi cùng xảy ra (ASSUMPTION A-F02-028, Q-spec-F02-18).

⚠️ Not yet confirmed (Q15): Given/AC — "Lưu kịch bản: 3" tính trên tổng số kịch bản đã lưu của chủ bản ghi, mọi nguồn (ai, template, manual), nên kịch bản nhập vào tính vào giới hạn như kịch bản soạn tay (ASSUMPTION A-F02-016, Q-spec-F02-12).


# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001 thuộc LiveGuardian, NFR-PERF-002 thuộc LiveTeleprompter, NFR-PERF-003 thuộc LiveSessionLifecycle và NFR-ACC-001 thuộc TextMatcher theo registry. Nguồn không nêu ngân sách thời gian cho việc tạo hay lưu phiên nên không viết NFR (PD-07, PD-08).

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Tính offline-first của việc chuẩn bị phiên (FR-ACC-001) được thể hiện ở Acceptance Criteria của LD_SessionManagement_UC_001_SC_ALTERNATE_003.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PRIV-001, NFR-PRIV-002 và BR-004 thuộc AccountPrivacy; NFR-SEC-001 và NFR-SEC-003 thuộc ScriptAI; NFR-SEC-002 thuộc AccountPrivacy và DictionarySync theo registry. SessionSetup không gọi mạng và không thu âm thanh; chế độ riêng tư mặc định BẬT được ghi vào phiên mới (xem LD_SessionManagement_UC_001_SC_MAIN_001).

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-USE-001 và NFR-A11Y-001 thuộc AppSettings theo registry. Thư viện mẫu dành cho người mới (FR-TPL-003) là điều kiện để đạt NFR-USE-001 và được nêu ở Acceptance Criteria của LD_TemplateLibrary_UC_004_SC_MAIN_001.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Việc chuẩn bị phiên không chạy micro hay ASR nên không có ràng buộc tài nguyên riêng; xem mục 5.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. SessionSetup chỉ dùng màn hình và cảm ứng của app (biểu mẫu, danh sách, kéo thả); không dùng micro, bộ rung, loa, pin hay bộ nhớ ngoài (các scenario đều có Audio = Unchanged).

## 5.2 Operating System Impact
### 5.2.1 Clipboard manager (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_TemplateLibrary_UC_005_SC_MAIN_001,<br>LD_TemplateLibrary_UC_005_SC_EDGE_001 |
| Resource Type | Clipboard manager |
| Impact Type | Usage |
| Impact Description | The SW shall use the Android clipboard manager to read the text that the user copied, once for each tap on "Dán văn bản" while the app is in the foreground. |
| Severity | Low |
| Risk | None identified. The SW reads the clipboard only after the user taps "Dán văn bản" and writes nothing to the clipboard. |

### 5.2.2 System file picker (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_TemplateLibrary_UC_005_SC_ALTERNATE_001,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_002,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_003,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_004,<br>LD_TemplateLibrary_UC_005_SC_EDGE_002,<br>LD_TemplateLibrary_UC_005_SC_EDGE_003,<br>LD_TemplateLibrary_UC_005_SC_EXCEPTION_001,<br>LD_TemplateLibrary_UC_005_SC_EXCEPTION_002,<br>LD_TemplateLibrary_UC_005_SC_EXCEPTION_003,<br>LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| Resource Type | System file picker |
| Impact Type | Usage |
| Impact Description | The SW shall use the Android system file picker to let the user choose one .md or .txt file and to read the content of that file once, without requesting a storage permission. |
| Severity | Low |
| Risk | None identified. The SW reads only the file that the user chose and keeps no access to it after the import. |

Note: SessionSetup không dùng foreground service, audio focus, quyền hệ điều hành hay tiến trình nền; việc chuyển trạng thái phiên và quyền hệ điều hành thuộc LiveSessionLifecycle (xem 2.2). Clipboard và bộ chọn tệp chỉ được dùng khi người dùng chủ động chạm "Nhập kịch bản" (PROP-01/C1). Tên tài nguyên "Clipboard manager" và "System file picker" chưa có trong bảng tài nguyên của playbook Environment (đề xuất bổ sung ở Q&A part).

## 5.3 Communication Impact
No impact identified. SessionSetup làm việc hoàn toàn trên thiết bị và không gửi network request (xem LD_SessionManagement_UC_001_SC_ALTERNATE_003); việc đồng bộ lên máy chủ khi có mạng thuộc AccountPrivacy (module `sync`). Nhập kịch bản (LD_TemplateLibrary_UC_005) chỉ đọc nội dung do bộ chọn tệp hoặc clipboard cấp; nếu người dùng chọn tệp ở nhà cung cấp lưu trữ đám mây thì việc tải thuộc nhà cung cấp đó, app không gửi network request.

## 5.4 Memory / Storage Impact

### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_SessionManagement_UC_001_SC_MAIN_001,<br>LD_SessionManagement_UC_001_SC_ALTERNATE_001,<br>LD_SessionManagement_UC_001_SC_ALTERNATE_002,<br>LD_SessionManagement_UC_001_SC_ALTERNATE_003,<br>LD_SessionManagement_UC_001_SC_ALTERNATE_004,<br>LD_SessionManagement_UC_001_SC_EDGE_001,<br>LD_SessionManagement_UC_001_SC_EDGE_002,<br>LD_SessionManagement_UC_002_SC_ALTERNATE_002,<br>LD_SessionManagement_UC_003_SC_MAIN_001,<br>LD_SessionManagement_UC_003_SC_EXCEPTION_001,<hr>LD_ProductEntry_UC_001_SC_MAIN_001,<br>LD_ProductEntry_UC_001_SC_ALTERNATE_001,<br>LD_ProductEntry_UC_001_SC_EDGE_001,<hr>LD_TemplateLibrary_UC_001_SC_MAIN_001,<br>LD_TemplateLibrary_UC_001_SC_ALTERNATE_001,<br>LD_TemplateLibrary_UC_001_SC_EDGE_001,<br>LD_TemplateLibrary_UC_002_SC_MAIN_001,<br>LD_TemplateLibrary_UC_003_SC_MAIN_001,<br>LD_TemplateLibrary_UC_004_SC_MAIN_001,<br>LD_TemplateLibrary_UC_005_SC_MAIN_001,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_001,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_002,<br>LD_TemplateLibrary_UC_005_SC_ALTERNATE_003,<br>LD_TemplateLibrary_UC_005_SC_EDGE_002,<br>LD_TemplateLibrary_UC_005_SC_EDGE_003 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to persist the sessions, products, scripts, script blocks and timeline items that the user saves, edits, deletes, duplicates, reorders or imports, at the moment of each save. |
| Severity | Low |
| Risk | A saved change may be lost - because the process can be killed before the write completes while the user is still editing. |

### 5.4.2 Room (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_SessionManagement_UC_003_SC_EXCEPTION_001,<hr>LD_TemplateLibrary_UC_001_SC_EDGE_001,<br>LD_TemplateLibrary_UC_001_SC_EXCEPTION_001,<br>LD_TemplateLibrary_UC_001_SC_EXCEPTION_002,<br>LD_TemplateLibrary_UC_002_SC_MAIN_001,<br>LD_TemplateLibrary_UC_004_SC_EXCEPTION_001,<br>LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| Resource Type | Room |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Room database to hold at most 3 saved scripts for an owner on the Free plan (a signed-in account, or the guest in guest mode), counted across all sessions and all script sources (BR-003). |
| Severity | Medium |
| Risk | A Free user may be refused a new script and lose the text being typed - because the number of saved scripts on the device has already reached the limit of 3. |

Note: Các scenario không có mục nào ở section 5 vì không ghi và không dùng thêm tài nguyên (chỉ kiểm tra biểu mẫu rồi từ chối, hoặc chỉ đọc định nghĩa loại phiên để điền biểu mẫu, hoặc chỉ từ chối thao tác kéo thả): LD_SessionManagement_UC_001_SC_EXCEPTION_001, LD_SessionManagement_UC_001_SC_EXCEPTION_002, LD_SessionManagement_UC_002_SC_MAIN_001, LD_SessionManagement_UC_002_SC_ALTERNATE_001, LD_SessionManagement_UC_002_SC_ALTERNATE_003, LD_ProductEntry_UC_001_SC_EXCEPTION_001, LD_ProductEntry_UC_001_SC_EXCEPTION_002, LD_TemplateLibrary_UC_003_SC_EXCEPTION_001 (lý do ghi ở Q&A part của function).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-SES-001 | LD_SessionManagement_UC_001_SC_MAIN_001, LD_SessionManagement_UC_001_SC_ALTERNATE_001, LD_SessionManagement_UC_001_SC_ALTERNATE_002, LD_SessionManagement_UC_001_SC_ALTERNATE_003, LD_SessionManagement_UC_001_SC_ALTERNATE_004, LD_SessionManagement_UC_001_SC_EDGE_001, LD_SessionManagement_UC_001_SC_EDGE_002, LD_SessionManagement_UC_001_SC_EXCEPTION_001, LD_SessionManagement_UC_001_SC_EXCEPTION_002, LD_SessionManagement_UC_003_SC_MAIN_001 |
| FR-SES-002 | LD_SessionManagement_UC_002_SC_MAIN_001, LD_SessionManagement_UC_002_SC_ALTERNATE_001, LD_SessionManagement_UC_002_SC_ALTERNATE_002, LD_SessionManagement_UC_002_SC_ALTERNATE_003 |
| FR-SES-003 | LD_SessionManagement_UC_003_SC_MAIN_001, LD_SessionManagement_UC_003_SC_EXCEPTION_001 |
| FR-PRD-001 | LD_ProductEntry_UC_001_SC_MAIN_001, LD_ProductEntry_UC_001_SC_ALTERNATE_001, LD_ProductEntry_UC_001_SC_EDGE_001, LD_ProductEntry_UC_001_SC_EXCEPTION_001, LD_ProductEntry_UC_001_SC_EXCEPTION_002 |
| FR-TPL-001 | LD_TemplateLibrary_UC_001_SC_MAIN_001, LD_TemplateLibrary_UC_001_SC_ALTERNATE_001, LD_TemplateLibrary_UC_001_SC_EDGE_001, LD_TemplateLibrary_UC_001_SC_EXCEPTION_001, LD_TemplateLibrary_UC_001_SC_EXCEPTION_002, LD_TemplateLibrary_UC_002_SC_MAIN_001, LD_TemplateLibrary_UC_005_SC_MAIN_001, LD_TemplateLibrary_UC_005_SC_ALTERNATE_001, LD_TemplateLibrary_UC_005_SC_ALTERNATE_002, LD_TemplateLibrary_UC_005_SC_ALTERNATE_003, LD_TemplateLibrary_UC_005_SC_ALTERNATE_004, LD_TemplateLibrary_UC_005_SC_EDGE_001, LD_TemplateLibrary_UC_005_SC_EDGE_002, LD_TemplateLibrary_UC_005_SC_EDGE_003, LD_TemplateLibrary_UC_005_SC_EXCEPTION_001, LD_TemplateLibrary_UC_005_SC_EXCEPTION_002, LD_TemplateLibrary_UC_005_SC_EXCEPTION_003, LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| FR-TPL-002 | LD_TemplateLibrary_UC_003_SC_MAIN_001, LD_TemplateLibrary_UC_003_SC_EXCEPTION_001 |
| FR-TPL-003 | LD_TemplateLibrary_UC_004_SC_MAIN_001, LD_TemplateLibrary_UC_004_SC_EXCEPTION_001 |
| PROP-01/C1 (Nhập kịch bản bằng dán văn bản hoặc chọn tệp .md/.txt; chủ dự án duyệt 2026-12-14) | LD_TemplateLibrary_UC_005_SC_MAIN_001, LD_TemplateLibrary_UC_005_SC_ALTERNATE_001, LD_TemplateLibrary_UC_005_SC_ALTERNATE_002, LD_TemplateLibrary_UC_005_SC_ALTERNATE_003, LD_TemplateLibrary_UC_005_SC_ALTERNATE_004, LD_TemplateLibrary_UC_005_SC_EDGE_001, LD_TemplateLibrary_UC_005_SC_EDGE_002, LD_TemplateLibrary_UC_005_SC_EDGE_003, LD_TemplateLibrary_UC_005_SC_EXCEPTION_001, LD_TemplateLibrary_UC_005_SC_EXCEPTION_002, LD_TemplateLibrary_UC_005_SC_EXCEPTION_003, LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| PROP-01/A1 (Chế độ khách — giới hạn Free theo chủ bản ghi; chủ dự án duyệt 2026-12-14) | LD_TemplateLibrary_UC_001_SC_EXCEPTION_002 |
| AC-SES-001 | LD_SessionManagement_UC_001_SC_MAIN_001 |
| BR-001 | LD_SessionManagement_UC_001_SC_MAIN_001, LD_SessionManagement_UC_001_SC_ALTERNATE_001, LD_SessionManagement_UC_001_SC_ALTERNATE_002, LD_SessionManagement_UC_001_SC_ALTERNATE_004, LD_SessionManagement_UC_003_SC_MAIN_001, LD_ProductEntry_UC_001_SC_ALTERNATE_001 |
| BR-002 | LD_SessionManagement_UC_002_SC_MAIN_001, LD_SessionManagement_UC_002_SC_ALTERNATE_001, LD_SessionManagement_UC_002_SC_ALTERNATE_002, LD_SessionManagement_UC_002_SC_ALTERNATE_003, LD_TemplateLibrary_UC_001_SC_MAIN_001, LD_TemplateLibrary_UC_003_SC_MAIN_001, LD_TemplateLibrary_UC_004_SC_MAIN_001 |
| FR-PRD-002 | Deferred (P2) — dán link sản phẩm từ sàn (OpenGraph); MVP nhập sản phẩm thủ công (LD_ProductEntry_UC_001_SC_MAIN_001); không viết scenario |
| FR-PRD-003 | Deferred (P3) — OCR bao bì on-device; không viết scenario |
| FR-SES-002 (loại phiên P2) | Out of scope — loại phiên talkshow, auction, cohost là P2 (FR-SES-002, BR-002); bộ chọn của MVP chỉ có 3 loại, xem LD_SessionManagement_UC_002_SC_MAIN_001; không viết scenario |
| RK-2 | Deferred-Risk (PD-08) — sàn thay đổi chính sách; từ điển có phiên bản (FR-DICT-001, FR-ADM-002); SessionSetup chỉ ghi `dict_version` của phiên, xem LD_SessionManagement_UC_001_SC_MAIN_001; không viết scenario riêng cho rủi ro |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; SessionSetup chỉ nạp luật và nhắc, không khẳng định tuân thủ (xem 2.2); không viết scenario riêng cho rủi ro |
