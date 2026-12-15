# LD
Software Requirement Specification — AccountPrivacy

**Project Code: LD**

| Version | 0.3 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (4 Feature, 11 UC, 38 scenario, 4 NFR) | Viết đầy đủ function F01 AccountPrivacy theo registry chốt 2026-12-13; thêm Feature UserDataSync cho đồng bộ, lưu giữ và telemetry (quyết định A-006); không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng gói PROP-01 đã duyệt (nhóm MVP A1-A4): chế độ khách (T-STM, LD_AccountAuth_UC_004, LD_AccountAuth_UC_005, đồng ý cho khách, khách không đồng bộ); Google qua Credential Manager và email OTP qua SMTP riêng có giới hạn gửi (UC_001); đăng xuất và mục Tài khoản của S12 (UC_006, UC_007); trang web xin xóa tài khoản (UC_008); quy tắc loại trừ từ khóa riêng khỏi đồng bộ và telemetry (C2: LD_UserDataSync_UC_001_SC_ALTERNATE_005, LD_UserDataSync_UC_003_SC_ALTERNATE_003); không có Retired ID, ID cũ giữ nguyên | Chủ dự án duyệt toàn bộ gói PROP-01 ngày 2026-12-14 (PD-09); Đổi nguồn: đăng nhập không còn là cổng bắt buộc (A-F01-028) | Claude | - | - |
| 3 | 2026-12-14 | 0.3 | Áp dụng PROP-01/B6 (phát hành P2): Feature LocalData với 4 UC mới (LD_LocalData_UC_001 sao lưu dữ liệu ra tệp JSON, LD_LocalData_UC_002 khôi phục, LD_LocalData_UC_003 xuất dữ liệu cá nhân, LD_LocalData_UC_004 xem dung lượng và dọn báo cáo cũ); thực thể EXT-FILE-PICKER và giao diện IF-FILE-PICKER; không có Retired ID, ID cũ giữ nguyên | Chủ dự án duyệt toàn bộ gói PROP-01 ngày 2026-12-14 (PD-09); B6 là P2 nên không chặn phát hành MVP (A-F01-046..053) | Claude | - | - |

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
  - [3.2 AccountAuth](#32-accountauth)
    - [3.2.1 AccountAuth – Sign In](#321-accountauth--sign-in)
    - [3.2.2 AccountAuth – Use Downloaded Sessions Offline](#322-accountauth--use-downloaded-sessions-offline)
    - [3.2.3 AccountAuth – Delete Account and All Data](#323-accountauth--delete-account-and-all-data)
    - [3.2.4 AccountAuth – Use the App in Guest Mode](#324-accountauth--use-the-app-in-guest-mode)
    - [3.2.5 AccountAuth – Merge Local Data Into the Account After Sign-In](#325-accountauth--merge-local-data-into-the-account-after-sign-in)
    - [3.2.6 AccountAuth – Sign Out](#326-accountauth--sign-out)
    - [3.2.7 AccountAuth – View the Account Section in S12](#327-accountauth--view-the-account-section-in-s12)
    - [3.2.8 AccountAuth – Open the Web Page to Request Account Deletion](#328-accountauth--open-the-web-page-to-request-account-deletion)
  - [3.3 ConsentPrivacy](#33-consentprivacy)
    - [3.3.1 ConsentPrivacy – Record Consent Choices](#331-consentprivacy--record-consent-choices)
    - [3.3.2 ConsentPrivacy – Withdraw a Consent Item](#332-consentprivacy--withdraw-a-consent-item)
    - [3.3.3 ConsentPrivacy – Apply Privacy Mode to Live Data](#333-consentprivacy--apply-privacy-mode-to-live-data)
    - [3.3.4 ConsentPrivacy – View Data-Processing Notice](#334-consentprivacy--view-data-processing-notice)
  - [3.4 Onboarding](#34-onboarding)
    - [3.4.1 Onboarding – Complete the Onboarding](#341-onboarding--complete-the-onboarding)
  - [3.5 UserDataSync](#35-userdatasync)
    - [3.5.1 UserDataSync – Synchronize User Data Offline-First](#351-userdatasync--synchronize-user-data-offline-first)
    - [3.5.2 UserDataSync – Apply Retention Periods](#352-userdatasync--apply-retention-periods)
    - [3.5.3 UserDataSync – Record and Upload Anonymous Telemetry](#353-userdatasync--record-and-upload-anonymous-telemetry)
  - [3.6 LocalData](#36-localdata)
    - [3.6.1 LocalData – Back Up the Data to a JSON File](#361-localdata--back-up-the-data-to-a-json-file)
    - [3.6.2 LocalData – Restore the Data From a JSON File](#362-localdata--restore-the-data-from-a-json-file)
    - [3.6.3 LocalData – Export the Personal Data](#363-localdata--export-the-personal-data)
    - [3.6.4 LocalData – View the Storage Size and Clean Old Data](#364-localdata--view-the-storage-size-and-clean-old-data)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
    - [4.3.1 User Table Row-Level Security](#431-user-table-row-level-security)
    - [4.3.2 Consent, Withdrawal, Deletion and Notice](#432-consent-withdrawal-deletion-and-notice)
    - [4.3.3 No Voiceprint and No Speaker Identification](#433-no-voiceprint-and-no-speaker-identification)
    - [4.3.4 No Audio Stored and No Transcript Sent Without Consent](#434-no-audio-stored-and-no-transcript-sent-without-consent)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Background task scheduling (Constraint)](#521-background-task-scheduling-constraint)
    - [5.2.2 Credential Manager (Usage)](#522-credential-manager-usage)
    - [5.2.3 Browser (Usage)](#523-browser-usage)
    - [5.2.4 Document picker (Usage)](#524-document-picker-usage)
  - [5.3 Communication Impact](#53-communication-impact)
    - [5.3.1 HTTPS network (Usage)](#531-https-network-usage)
    - [5.3.2 HTTPS network (Constraint)](#532-https-network-constraint)
    - [5.3.3 Network connectivity state (Usage)](#533-network-connectivity-state-usage)
    - [5.3.4 Email delivery through SMTP (Constraint)](#534-email-delivery-through-smtp-constraint)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Room (Usage)](#541-room-usage)
    - [5.4.2 Room (Constraint)](#542-room-constraint)
    - [5.4.3 Encrypted key-value storage (Usage)](#543-encrypted-key-value-storage-usage)
    - [5.4.4 Internal storage (Usage)](#544-internal-storage-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **AccountPrivacy** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng tài khoản và quyền riêng tư: chế độ khách ("Dùng thử không cần đăng nhập" ở S02) và đăng nhập không bắt buộc (S02), gộp dữ liệu trên máy khi khách đăng nhập, đăng xuất và mục Tài khoản của S12, dùng Live Mode offline với phiên đã tải về, xóa tài khoản và dữ liệu (trong app và qua trang web), sao lưu, khôi phục và xuất dữ liệu cá nhân ra tệp JSON cùng việc dọn báo cáo cũ (phát hành P2), màn hình đồng ý riêng và rút lại từng mục, chế độ riêng tư, thông báo xử lý dữ liệu, onboarding (S01) kèm tuyên bố miễn trừ, đồng bộ offline-first, thời hạn lưu giữ và telemetry ẩn danh opt-in. Nội dung được viết dưới dạng Use Case và Scenario có truy vết về SRS nguồn để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-ACC-001, FR-ACC-002, FR-ACC-003, FR-SET-002, BR-004, BR-005 (phần onboarding), AC-ACC-001, AC-ACC-002, NFR-PRIV-001, NFR-PRIV-002 và NFR-SEC-002 (khía cạnh bảng người dùng và RLS). Theo quyết định A-006 của Q&A Log chung, function còn sở hữu: quy tắc đồng bộ offline-first và thời hạn lưu giữ của §7.2, danh sách sự kiện telemetry ẩn danh opt-in của §12 (gắn với FR-ACC-003(c)), thông báo xử lý dữ liệu theo PDPL (chỉ yêu cầu quan sát được; nội dung pháp lý là `UNKNOWN`) và onboarding S01. Màn hình: S01, S02, S12 (phần Quyền riêng tư) và màn hình đồng ý riêng (không có mã S trong §5.1). Module đích: `core`, `sync` và Supabase Auth.

Theo gói PROP-01 đã được chủ dự án duyệt ngày 2026-12-14 (PD-09), function còn sở hữu: chế độ khách, quy tắc sở hữu bản ghi cục bộ và gộp dữ liệu khi khách đăng nhập (A1, Đổi nguồn: đăng nhập không còn là cổng bắt buộc, A-F01-028); Google qua Credential Manager của Android và email OTP gửi bằng SMTP riêng có giới hạn gửi (A2); đăng xuất và mục Tài khoản của S12 (A3); liên kết mở trang web xin xóa tài khoản (A4); mục "Dữ liệu của tôi" của S12 ở phát hành P2: sao lưu dữ liệu ra tệp JSON, khôi phục từ tệp đó theo kiểu thêm vào, xuất dữ liệu cá nhân, xem dung lượng và dọn báo cáo cũ (B6). Về từ khóa riêng của người dùng (C2, P2; danh sách do AppSettings quản lý), function này chỉ định nghĩa quy tắc loại trừ: từ khóa riêng và các sự kiện vi phạm sinh từ chúng không vào đồng bộ và không vào telemetry. Vị trí và thứ tự các mục Tài khoản và Dữ liệu của tôi trong S12 do AppSettings cố định; function này chỉ định nghĩa hành vi của từng mục.

Chỉ trích dẫn (thuộc function khác): FR-LIVE-001, FR-LIVE-002, FR-LIVE-005, FR-LIVE-014 (Live Mode chạy offline thuộc LiveSessionLifecycle, LiveTeleprompter và LiveGuardian; function này chỉ bảo đảm đăng nhập và đồng bộ không chặn Live), FR-RPT-001 (tuyên bố miễn trừ trong báo cáo thuộc PostLiveReport), FR-RPT-002 (P2), FR-DICT-001 (từ điển nền), R3 (PDPL 91/2025/QH15, NĐ 356/2025/NĐ-CP, NĐ 15/2018/NĐ-CP; chỉ trích mã nguồn, không tạo số hiệu mới), G9 (thiếu bảo mật/quyền riêng tư) và A-4 (người dùng mục tiêu). Dữ liệu dùng: §7.1 `users`, `live_sessions.privacy_mode`, `violation_events`; §7.2 và §12.

App không khẳng định phiên live hay việc xử lý dữ liệu đã được rà soát pháp lý hay tuân thủ pháp luật (BR-005, quy tắc trung thực PD-05); mọi nội dung pháp lý cụ thể chưa có nguồn chính thống được ghi `UNKNOWN`.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| PDPL | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 (R3 của SRS nguồn); điều khoản cụ thể chưa được xác minh trong tài liệu này |
| NĐ 356/2025 | Nghị định 356/2025/NĐ-CP hướng dẫn PDPL (R3); chưa được xác minh trong tài liệu này |
| Supabase Auth | Dịch vụ xác thực của Supabase dùng cho đăng nhập email OTP và Google |
| OTP | Mã dùng một lần gửi qua email để đăng nhập |
| Phiên đăng nhập (Auth session) | Thông tin đăng nhập do Supabase Auth cấp, lưu trên thiết bị để người dùng không phải đăng nhập lại |
| Mục đồng ý | Ba mục của FR-ACC-003: (a) "Xử lý giọng nói trên thiết bị", (b) "Lưu transcript" (mặc định TẮT), (c) "Telemetry ẩn danh" (mặc định TẮT) |
| Màn hình đồng ý | Màn hình riêng chứa ba mục đồng ý, không gộp với điều khoản chung; §5.1 không gán mã S cho màn hình này |
| Chế độ riêng tư | Cài đặt của FR-SET-002, mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ) |
| Transcript | Văn bản kết quả ASR của phiên; chỉ lưu khi chế độ riêng tư TẮT và mục (b) đã đồng ý; chỉ trên thiết bị, tối đa 30 ngày (§7.2) |
| Sự kiện vi phạm | Bản ghi `violation_events` của một lần báo; chỉ chứa mã mục, severity, thời điểm (giây) và cụm khớp; không có âm thanh và không có transcript |
| Telemetry ẩn danh | Sự kiện đo lường opt-in của §12 (`session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered` kèm `dict_version`, `asr_engine`); không chứa định danh người dùng |
| Mã định danh cài đặt ẩn danh | Số ngẫu nhiên theo từng cài đặt, không liên kết với tài khoản, dùng để gom sự kiện telemetry của cùng một cài đặt (giả định, xem Q-spec-F01-14) |
| RLS | Row-Level Security của Postgres: người dùng chỉ truy cập các hàng của mình (`user_id = auth.uid()`) |
| Bản ghi chờ đồng bộ | Bản ghi đã lưu cục bộ nhưng chưa được máy chủ nhận |
| last-write-wins | Xung đột giải theo `updated_at` mới hơn (§7.2) |
| Thông báo xử lý dữ liệu | Màn hình thông báo về xử lý dữ liệu cá nhân; nội dung pháp lý là `UNKNOWN` cho tới khi tra được nguồn bậc 1 (PD-05) |
| Tuyên bố miễn trừ | Câu nguyên văn của BR-005 hiển thị ở onboarding |
| Log kỹ thuật | Bản ghi chẩn đoán cục bộ, lưu 30 ngày (§7.2) |
| UNKNOWN | Nhãn "chưa xác minh được", không bịa (PD-05) |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| Chế độ khách (guest mode) | Cách dùng app khi chưa đăng nhập, chọn ở S02 bằng "Dùng thử không cần đăng nhập" (PROP-01/A1); không phải đăng nhập ẩn danh của Supabase: không có phiên Auth, không có bản ghi và không có JWT trên máy chủ cho khách; gói là Free (BR-003 áp dụng cục bộ) |
| Chủ bản ghi (owner) | Mỗi bản ghi cục bộ có chủ là một tài khoản hoặc là khách (không chủ); mỗi chế độ chỉ thấy bản ghi của chủ hiện tại |
| Cổng đăng nhập (sign-in gate) | Thông báo "Cần đăng nhập để dùng tính năng này" với nút "Đăng nhập" và "Để sau", hiện khi khách mở tính năng cần tài khoản (sinh kịch bản bằng AI, mua hoặc khôi phục gói Pro) |
| Credential Manager | API của Android để người dùng chọn tài khoản Google; cần Google Play services và một tài khoản Google trên máy |
| SMTP riêng | Dịch vụ gửi thư do dự án chọn (tham số `SMTP_PROVIDER`) mà Supabase Auth dùng để gửi email OTP, thay cho dịch vụ gửi thư tích hợp sẵn; số email gửi trong một giờ bị giới hạn |
| Trang web xin xóa tài khoản | Trang công khai ngoài app (địa chỉ là tham số `ACCOUNT_DELETION_URL`) để người dùng xin xóa tài khoản và dữ liệu khi không dùng luồng xóa trong app |
| Từ khóa riêng | Cụm do người dùng tự thêm ở S12, lưu cục bộ theo chủ bản ghi và không bao giờ rời máy kể cả khi đã đăng nhập; mục khớp mang nhãn "từ do bạn thêm" (PROP-01/C2, P2) |
| Tệp sao lưu | Một tệp JSON do người dùng chọn nơi lưu (qua bộ chọn tệp của Android), chứa số phiên bản định dạng và dữ liệu của chủ hiện tại: phiên (kèm mục timeline), sản phẩm, kịch bản (kèm block), sự kiện vi phạm của báo cáo và cài đặt; không chứa âm thanh, transcript, token đăng nhập, chuỗi bí mật, quyết định đồng ý, định danh tài khoản và từ khóa riêng (PROP-01/B6, P2) |
| Tệp xuất dữ liệu cá nhân | Một tệp JSON do người dùng chọn nơi lưu, liệt kê các nhóm dữ liệu mà app đang giữ về chủ hiện tại; tiện ích cho người dùng, không khẳng định nghĩa vụ pháp lý (PROP-01/B6, P2; căn cứ pháp lý là UNKNOWN) |
| Bộ chọn tệp (file picker) | Màn hình chọn tệp của Android (Storage Access Framework) để người dùng chọn nơi lưu hoặc chọn tệp cần mở; ứng dụng chỉ nhận địa chỉ của tệp được chọn và không cần quyền lưu trữ |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 (PD-05: không luật sư, nguồn pháp lý bậc 1; PD-07: local-first, Live offline) |
| 3 | Quy tắc từ điển (`DICTIONARY_RULES.md`) | - | Mục 2–3: nguồn pháp lý bậc 1 và quy tắc không bịa; áp dụng cho tuyên bố miễn trừ và thông báo xử lý dữ liệu |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/AccountPrivacy_QA.md` |
| 5 | SRS LiveGuardian (`LD_SWE1_LiveGuardian_SRS.md`) | 0.1 | Nguồn ID thật cho phụ thuộc vào cảnh báo từ cấm và NFR độ trễ |
| 6 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Gói 15 mục đã được chủ dự án duyệt ngày 2026-12-14; phần áp dụng ở file này: A1 chế độ khách, A2 đăng nhập khả thi, A3 đăng xuất và mục Tài khoản, A4 trang web xin xóa tài khoản, C2 từ khóa riêng không vào đồng bộ và telemetry, B6 Dữ liệu của tôi (phát hành P2) |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành gồm chế độ khách).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 AccountAuth, 3.3 ConsentPrivacy, 3.4 Onboarding, 3.5 UserDataSync, 3.6 LocalData ở phát hành P2).
- Section 4 là yêu cầu phi chức năng (RLS, đồng ý và xóa dữ liệu, không voiceprint, không lưu âm thanh); Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của AccountPrivacy: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with AccountPrivacy |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Nhập email và mã OTP hoặc chọn tài khoản Google; chọn chế độ khách ("Dùng thử không cần đăng nhập"); đăng xuất; xem onboarding và tuyên bố miễn trừ; chọn ngành; bật/tắt từng mục đồng ý và chế độ riêng tư; yêu cầu xóa tài khoản (trong app hoặc qua trang web); sao lưu, khôi phục và xuất dữ liệu cá nhân ra tệp JSON, xem dung lượng và dọn báo cáo cũ (P2); đọc thông báo xử lý dữ liệu |
| EXT-AUTH | Supabase Auth (email OTP / Google) | External service | Gửi mã OTP qua email bằng SMTP riêng của dự án (EXT-SMTP), xác minh mã, nhận danh tính Google từ Credential Manager, cấp, làm mới và thu hồi phiên đăng nhập |
| EXT-GOOGLE | Tài khoản Google trên thiết bị (nhà cung cấp đăng nhập Google) | External service | Cung cấp danh tính Google (qua EXT-CREDENTIAL-MANAGER) cho Supabase Auth |
| EXT-SUPABASE-DB | Supabase Postgres có RLS | External service | Nhận và trả bản ghi người dùng đã đồng bộ (`user_id = auth.uid()`); không còn bản ghi của người dùng sau khi xóa; xóa bản ghi quá hạn |
| EXT-EDGE-DELETE | Edge Function xóa tài khoản (tên do SWE.2 đặt; ngoài 4 function của Phụ lục E) | External service | Xóa người dùng Auth và dữ liệu máy chủ của tài khoản theo yêu cầu có JWT |
| EXT-TELEMETRY-SINK | Điểm nhận telemetry ẩn danh | External service | Nhận sự kiện telemetry opt-in (nơi lưu do SWE.2 chọn; xem Q-spec-F01-14) |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Lưu bản ghi người dùng kèm chủ bản ghi (tài khoản hoặc khách), trạng thái đồng ý, ngành mặc định, dấu hoàn tất onboarding, đánh dấu chờ đồng bộ, transcript, hàng đợi telemetry |
| EXT-OS | Hệ điều hành Android | Internal service | Cho biết trạng thái kết nối mạng; lập lịch tác vụ nền; kho khóa mã hóa cho phiên đăng nhập |
| EXT-ASR | Engine ASR qua interface `AsrEngine` | Internal service | Chỉ được khởi động khi mục (a) đã đồng ý; cấp văn bản cho phần lưu transcript |
| EXT-DICT | Từ điển cục bộ có phiên bản | Data store | Cấp danh sách ngành (category) cho chọn ngành và `dict_version` cho telemetry |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát trạng thái LIVE/ENDED; đồng bộ và telemetry không chạy khi phiên ở LIVE |
| EXT-LIVE-ENGINE | Live engine (điều phối phiên Live) | Internal service | Phát sự kiện `session_started`, `violation`, `asr_error`, `fallback_entered` cho telemetry |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock) | Internal service | Phát sự kiện `milestone_done` cho telemetry |
| EXT-CREDENTIAL-MANAGER | Credential Manager của Android | Internal service | Hiện hộp chọn tài khoản Google của hệ thống và trả danh tính Google cho ứng dụng; cần Google Play services và một tài khoản Google trên máy |
| EXT-SMTP | Dịch vụ gửi thư SMTP của dự án (tham số `SMTP_PROVIDER`) | External service | Nhận yêu cầu gửi email chứa mã OTP từ Supabase Auth và gửi tới hộp thư của người dùng; số email gửi trong một giờ bị giới hạn (số liệu `UNKNOWN`) |
| EXT-BROWSER | Trình duyệt web của máy | Internal service | Mở trang web xin xóa tài khoản tại `ACCOUNT_DELETION_URL` khi người dùng chọn "Xin xóa tài khoản qua web" |
| EXT-DELETION-WEB | Trang web xin xóa tài khoản (sản phẩm ngoài app) | External service | Trang công khai nêu cách xin xóa tài khoản và dữ liệu; yêu cầu được xác minh bằng email gửi tới hộp thư `DELETION_REQUEST_EMAIL` |
| EXT-FILE-PICKER | Bộ chọn tệp của Android (Storage Access Framework) | Internal service | Cho người dùng chọn nơi và tên tệp để lưu tệp sao lưu hoặc tệp xuất dữ liệu cá nhân, và chọn tệp sao lưu để khôi phục; chỉ trả về địa chỉ của tệp được chọn nên app không cần quyền lưu trữ (PROP-01/B6, P2) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-AUTH | UI ↔ Supabase Auth | email, OTP / token Google, phiên đăng nhập | Đăng nhập và đăng xuất (HTTPS) |
| IF-SYNC | sync ↔ Supabase | bản ghi người dùng (RLS), `updated_at` | Đồng bộ khi có mạng (HTTPS, JWT) |
| IF-LOCALDB | core ↔ Room | đọc/ghi thực thể §7.1, trạng thái đồng ý, đánh dấu chờ đồng bộ, transcript, hàng đợi telemetry | Offline-first |
| IF-ACCOUNT-DELETE | client → EXT-EDGE-DELETE | yêu cầu xóa tài khoản (JWT) → kết quả | Xóa tài khoản và dữ liệu máy chủ |
| IF-CONSENT-STATE | core → live-engine / ASR / telemetry / lưu transcript | trạng thái đã đồng ý hoặc chưa đồng ý của (a), (b), (c) và chế độ riêng tư | Cổng cho xử lý giọng nói, lưu transcript và telemetry |
| IF-ASR-TEXT | ASR → live-engine | partial/final text + timestamp | Văn bản nguồn của transcript (khi được phép) |
| IF-ASR-CONTROL | live-engine → ASR | start / stop / chọn engine | Chỉ start khi mục (a) đã đồng ý |
| IF-SYNC-SESSION-STATE | Trạng thái phiên → sync / telemetry / điều khiển đăng xuất | LIVE / không LIVE | Đồng bộ và tải telemetry chỉ chạy khi không LIVE; đăng xuất không khả dụng khi LIVE |
| IF-NETWORK-STATE | OS → sync / UI | có mạng / không có mạng | Quyết định đăng nhập, xóa tài khoản, đồng bộ |
| IF-TELEMETRY-EVENT | live-engine / đồng hồ đạo diễn → hàng đợi telemetry | tên sự kiện, `dict_version`, `asr_engine` | Ghi sự kiện telemetry khi mục (c) đã đồng ý |
| IF-TELEMETRY | client → EXT-TELEMETRY-SINK | lô sự kiện telemetry ẩn danh | Tải lên khi có mạng và không LIVE |
| IF-CREDENTIAL-MANAGER | UI ↔ EXT-CREDENTIAL-MANAGER | yêu cầu chọn tài khoản Google → danh tính Google | Đăng nhập Google; cần Google Play services và tài khoản Google trên máy |
| IF-SMTP | EXT-AUTH → EXT-SMTP | email chứa mã OTP | Gửi email OTP bằng SMTP riêng của dự án; có giới hạn số email gửi (số liệu `UNKNOWN`) |
| IF-BROWSER | UI → EXT-BROWSER | địa chỉ `ACCOUNT_DELETION_URL` | Mở trang web xin xóa tài khoản |
| IF-DELETION-WEB | người dùng (qua trình duyệt) ↔ EXT-DELETION-WEB | yêu cầu xóa tài khoản, email xác minh | Sản phẩm ngoài app; yêu cầu nội dung của trang kiểm bằng LD_AccountAuth_UC_008_SC_ALTERNATE_001 |
| IF-FILE-PICKER | UI ↔ EXT-FILE-PICKER | địa chỉ tệp do người dùng chọn; nội dung tệp JSON ghi ra hoặc đọc vào | Ghi tệp sao lưu và tệp xuất dữ liệu cá nhân, đọc tệp sao lưu để khôi phục; không cần quyền lưu trữ (P2) |

## 2.2 SW Boundary
**In Scope**
- Đăng nhập không bắt buộc bằng email OTP (gửi bằng SMTP riêng của dự án, có giới hạn gửi) hoặc Google (qua Credential Manager của Android) với Supabase Auth trên S02 và giữ phiên đăng nhập trên thiết bị (FR-ACC-001; PROP-01/A2).
- Chế độ khách ("Dùng thử không cần đăng nhập" trên S02): dùng app cục bộ không có tài khoản, cổng đăng nhập cho tính năng cần tài khoản, quy tắc sở hữu bản ghi cục bộ, màn hình đồng ý ở chế độ khách, khách không đồng bộ gì lên máy chủ, và gộp dữ liệu trên máy khi khách đăng nhập (Đổi nguồn, PROP-01/A1).
- Đăng xuất (giữ hoặc xóa dữ liệu trên máy) và mục "Tài khoản" của S12 (PROP-01/A3); mở trang web xin xóa tài khoản từ mục "Tài khoản" (PROP-01/A4).
- Dùng Live Mode offline với phiên đã tải về: đăng nhập và đồng bộ không chặn Live, khách dùng Live Mode theo cùng quy tắc (FR-ACC-001, AC-ACC-001).
- Xóa tài khoản và toàn bộ dữ liệu trong app (S12): dữ liệu cục bộ xóa ngay, máy chủ trả 0 bản ghi sau tác vụ xóa và xóa hết trong ≤30 ngày (FR-ACC-002, AC-ACC-002).
- Màn hình đồng ý riêng với ba mục (a), (b), (c), rút lại từng mục, (b) và (c) mặc định TẮT (FR-ACC-003).
- Chế độ riêng tư mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm (FR-SET-002); không lưu âm thanh dưới mọi hình thức và không gửi transcript lên máy chủ khi chưa có đồng ý (b) (BR-004).
- Onboarding S01 (3 bước + chọn ngành) kèm tuyên bố miễn trừ nguyên văn (BR-005).
- Thông báo xử lý dữ liệu: có màn hình thông báo, rút lại được từng mục, xóa được dữ liệu; nội dung pháp lý là `UNKNOWN` (NFR-PRIV-001).
- Đồng bộ offline-first, last-write-wins theo `updated_at`, đơn thiết bị (§7.2).
- Thời hạn lưu giữ: sự kiện vi phạm 12 tháng, transcript ≤30 ngày chỉ trên thiết bị, log kỹ thuật 30 ngày, âm thanh không bao giờ lưu (§7.2).
- Telemetry ẩn danh opt-in gắn với mục (c) (§12, FR-ACC-003).
- Từ khóa riêng của người dùng và các sự kiện vi phạm sinh từ chúng chỉ ở trên máy: đồng bộ không tải chúng lên và telemetry `violation` không có sự kiện cho chúng, kể cả khi đã đăng nhập (PROP-01/C2, P2).
- Mục "Dữ liệu của tôi" của S12 (phát hành P2, PROP-01/B6): sao lưu dữ liệu của chủ hiện tại ra một tệp JSON do người dùng chọn nơi lưu; khôi phục từ tệp đó bằng cách thêm vào, không ghi đè; xuất dữ liệu cá nhân ra tệp JSON; xem dung lượng theo nhóm và dọn báo cáo cũ hơn ngưỡng người dùng chọn; chỉ dùng dữ liệu cục bộ (đã đăng nhập thì xuất sau khi đồng bộ), không cần quyền lưu trữ, không dùng được khi có phiên ở LIVE.
- Không tạo voiceprint hay định danh người nói (NFR-PRIV-002); RLS cho mọi bảng người dùng (NFR-SEC-002).

**Out of Scope**
- Chạy Live Mode (teleprompter, Guardian, gián đoạn, checkpoint) (FR-LIVE-001, FR-LIVE-002, FR-LIVE-005, FR-LIVE-014, FR-LIVE-015) — chức năng LiveTeleprompter, LiveGuardian và LiveSessionLifecycle; function này chỉ bảo đảm đăng nhập và đồng bộ không chặn Live khi offline.
- Tuyên bố miễn trừ trong báo cáo (FR-RPT-001, BR-005) — chức năng PostLiveReport.
- Gửi transcript lên máy chủ cho gợi ý cải thiện bằng AI (FR-RPT-002) — Deferred (P2); MVP không gửi transcript lên máy chủ.
- Nội dung chi tiết của thông báo xử lý dữ liệu theo PDPL và NĐ 356/2025 — `UNKNOWN`, tra nguồn bậc 1 ở bước sau (PD-05, R3); không tự viết ở đây.
- Từ điển chỉ admin ghi và quyền admin (NFR-SEC-002 phần từ điển, FR-ADM-001, FR-ADM-002) — chức năng DictionarySync; đồng bộ delta từ điển (FR-DICT-001, FR-DICT-002) cũng thuộc DictionarySync.
- Gói Free/Pro, entitlement, quota và hủy gói Pro trên Google Play (FR-PAY-001, FR-PAY-002, BR-003) — chức năng BillingEntitlement; xóa tài khoản không hủy gói Google Play (xem ghi chú ở LD_AccountAuth_UC_003_SC_MAIN_001).
- Danh sách phiên, tạo phiên, sản phẩm, kịch bản (FR-SES-001, FR-PRD-001, FR-TPL-001) — chức năng SessionSetup; function này chỉ đồng bộ các bản ghi đó.
- Cỡ chữ, hướng màn hình, giao diện tiếng Anh (FR-SET-001, FR-SET-003) — chức năng AppSettings.
- Đồng bộ nhiều thiết bị (P3, §11.2) và iOS (A-2).
- Các Edge Function `generate-script`, `verify-purchase`, `rtdn-webhook`, `dict-delta` — ScriptAI, BillingEntitlement, DictionarySync; function này chỉ định nghĩa giao diện IF-ACCOUNT-DELETE.
- Nội dung và việc dựng trang web xin xóa tài khoản (sản phẩm ngoài app, EXT-DELETION-WEB, IF-DELETION-WEB): chỉ yêu cầu nội dung của trang được nêu và kiểm bằng LD_AccountAuth_UC_008_SC_ALTERNATE_001 (Inspection); lưu trữ trang và giá trị `ACCOUNT_DELETION_URL`, `DELETION_REQUEST_EMAIL` do chủ dự án cung cấp trước khi phát hành, không chặn việc (Q-spec-F01-20, Q-spec-F01-21).
- Khai báo liên kết trang xóa tài khoản trong biểu mẫu Data safety của Google Play và điều kiện hiện hành của Google Play về xóa tài khoản: việc phát hành, không phải hành vi phần mềm; điều kiện hiện hành chưa kiểm chứng (`UNKNOWN`, Q-spec-F01-22).
- Sinh kịch bản bằng AI, mua và khôi phục gói Pro cho khách: các tính năng này cần tài khoản; hành vi của từng tính năng thuộc ScriptAI và BillingEntitlement, còn cổng đăng nhập thuộc function này (LD_AccountAuth_UC_004_SC_ALTERNATE_001).
- Đăng nhập bằng SMS, Zalo, Facebook hoặc passkey: không thêm (PROP-01 đã loại).
- Thêm, sửa, xóa từ khóa riêng và cảnh báo từ khóa riêng khi Live (PROP-01/C2, P2) — chức năng AppSettings, TextMatcher, PreCheck và LiveGuardian; function này chỉ bảo đảm từ khóa riêng và sự kiện vi phạm sinh từ chúng không rời máy.
- Sao lưu tự động theo lịch hoặc lên đám mây do app quản lý, và đồng bộ nhiều thiết bị (P3, §11.2): không có; người dùng tự chọn nơi lưu tệp sao lưu và tệp xuất (PROP-01/B6, P2). Vị trí và thứ tự mục "Dữ liệu của tôi" trong S12 thuộc AppSettings.
- Căn cứ pháp lý và nội dung bắt buộc của việc xuất dữ liệu cá nhân: chưa kiểm chứng (`UNKNOWN`, PD-05, Q-spec-F01-23); SRS này chỉ mô tả hành vi quan sát được của tiện ích dành cho người dùng, không khẳng định nghĩa vụ pháp lý.

## 2.3 Operating Modes
Chế độ liên quan gồm vòng đời tài khoản và đồng ý, kể cả chế độ khách GUEST (bảng thứ nhất), và chế độ đồng bộ (bảng thứ hai). GUEST là trạng thái dùng được đầy đủ, không phải trạng thái chờ đăng nhập: không có phiên Auth và không có yêu cầu nào tới máy chủ người dùng (PROP-01/A1). Với trạng thái phiên (§5.2, do LiveSessionLifecycle sở hữu), function này chỉ phân biệt LIVE và không LIVE: khi phiên ở LIVE, function không gửi yêu cầu mạng nào (Live Mode chạy hoàn toàn offline, FR-ACC-001, PD-07).

#### State Machine: SM_ACCOUNTPRIVACY_MODES — Vòng đời tài khoản và đồng ý
Initial: FIRST_LAUNCH · Final: — (không có trạng thái cuối; sau khi xóa tài khoản ứng dụng quay về FIRST_LAUNCH)
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FIRST_LAUNCH | người dùng xác nhận chọn ngành | có ≥1 ngành được chọn | SIGNED_OUT | lưu ngành mặc định, đặt dấu hoàn tất onboarding, hiển thị S02 | Xem Q1 |
| 2 | SIGNED_OUT | đăng nhập thành công (OTP hoặc Google) | tài khoản chưa có quyết định đồng ý | CONSENT_PENDING | hiển thị màn hình đồng ý | Xem Q1 |
| 3 | SIGNED_OUT | đăng nhập thành công (OTP hoặc Google) | tài khoản đã có quyết định đồng ý | SIGNED_IN | khôi phục trạng thái đồng ý, hiển thị S03; nếu máy có bản ghi không chủ thì hiển thị hộp thoại gộp dữ liệu | Xem Q27 |
| 4 | CONSENT_PENDING | người dùng xác nhận lựa chọn đồng ý | — | SIGNED_IN | lưu từng mục đồng ý của tài khoản, hiển thị S03 hoặc màn hình đã mở đăng nhập (cổng đăng nhập, mục Tài khoản); nếu máy có bản ghi không chủ thì hiển thị hộp thoại gộp dữ liệu | Xem Q27 |
| 5 | CONSENT_PENDING | mở lại ứng dụng khi chưa xác nhận | — | CONSENT_PENDING | hiển thị lại màn hình đồng ý | |
| 6 | SIGNED_IN | người dùng xác nhận xóa tài khoản | máy chủ nhận yêu cầu xóa | FIRST_LAUNCH | xóa dữ liệu cục bộ của tài khoản, đăng xuất, hiển thị S01 | Xem Q1, Q38 |
| 7 | SIGNED_IN | máy chủ từ chối làm mới phiên đăng nhập khi có mạng | — | SIGNED_OUT | giữ dữ liệu cục bộ, hiển thị S02 | |
| 8 | SIGNED_OUT | người dùng chọn "Dùng thử không cần đăng nhập" trên S02 | — | GUEST | không tạo phiên Auth, không gửi yêu cầu nào, hiển thị S03 chỉ với bản ghi không chủ | Đã chốt (PROP-01/A1) |
| 9 | GUEST | người dùng mở tính năng cần tài khoản (sinh kịch bản AI, mua hoặc khôi phục gói Pro) | — | GUEST | hiển thị cổng đăng nhập ("Cần đăng nhập để dùng tính năng này", nút "Đăng nhập" và "Để sau"), chưa gọi tính năng | Đã chốt (PROP-01/A1) |
| 10 | GUEST | đăng nhập thành công (OTP hoặc Google) | tài khoản chưa có quyết định đồng ý | CONSENT_PENDING | hiển thị màn hình đồng ý của tài khoản với cả ba công tắc tắt (không điền sẵn từ quyết định của khách) | Xem Q27 |
| 11 | GUEST | đăng nhập thành công (OTP hoặc Google) | tài khoản đã có quyết định đồng ý | SIGNED_IN | khôi phục quyết định đồng ý của tài khoản, hiển thị màn hình đã mở đăng nhập hoặc S03; nếu máy có bản ghi không chủ thì hiển thị hộp thoại gộp dữ liệu | Xem Q27 |
| 12 | GUEST | khởi động lại ứng dụng | — | GUEST | hiển thị S03 (không hiển thị S01 và S02) | Đã chốt (PROP-01/A1) |
| 13 | GUEST | lần dùng micro đầu tiên | khách chưa có quyết định đồng ý cục bộ | GUEST | hiển thị màn hình đồng ý; chưa bật micro và ASR | Đã chốt (PROP-01/A1) |
| 14 | GUEST | khách xác nhận lựa chọn đồng ý | — | GUEST | lưu quyết định cục bộ, không gửi gì lên máy chủ, tiếp tục tính năng đang chờ | Đã chốt (PROP-01/A1) |
| 15 | SIGNED_IN | người dùng xác nhận đăng xuất | không có phiên ở LIVE | SIGNED_OUT | đăng xuất cục bộ (luôn thành công, kể cả khi offline), xóa bộ nhớ đệm quyền lợi Pro, giữ hoặc xóa bản ghi của tài khoản theo lựa chọn, hiển thị S02 | Đã chốt (PROP-01/A3) |

#### State Machine: SM_ACCOUNTPRIVACY_SYNC — Chế độ đồng bộ
Initial: SYNC_IDLE · Final: — (đồng bộ chạy liên tục suốt vòng đời ứng dụng)
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SYNC_IDLE | người dùng lưu thay đổi | — | SYNC_PENDING | ghi cục bộ trước, đánh dấu chờ đồng bộ | |
| 2 | SYNC_PENDING | chu kỳ đồng bộ đến hạn | có mạng và không LIVE | SYNC_RUNNING | tải lên bản ghi chờ, tải về bản ghi mới hơn | |
| 3 | SYNC_PENDING | chu kỳ đồng bộ đến hạn | không có mạng hoặc phiên ở LIVE | SYNC_PENDING | không gửi yêu cầu, giữ bản ghi chờ | |
| 4 | SYNC_RUNNING | máy chủ nhận | — | SYNC_IDLE | đánh dấu đã đồng bộ | |
| 5 | SYNC_RUNNING | yêu cầu thất bại | — | SYNC_PENDING | giữ bản ghi chờ, ghi log kỹ thuật | |
| 6 | SYNC_RUNNING | phiên vào LIVE | — | SYNC_PENDING | dừng gửi yêu cầu mới, bản ghi chưa xác nhận vẫn chờ | |

⚠️ Not yet confirmed (Q1): T-STM thứ nhất, dòng 6 — sau khi xóa tài khoản ứng dụng quay về trạng thái lần chạy đầu (hiển thị lại S01); SRS nguồn không nêu hành vi sau khi xóa (ASSUMPTION A-F01-001, Q-beh-F01-01).

⚠️ Not yet confirmed (Q27): T-STM thứ nhất, dòng 3, 4, 10 và 11 — PROP-01/A1 chốt lối vào và lối ra của chế độ khách nhưng không nêu thứ tự sau khi khách đăng nhập; giả định: màn hình đồng ý của tài khoản (nếu tài khoản chưa có quyết định) hiện trước, rồi tới màn hình đích (S03 hoặc màn hình đã mở đăng nhập) kèm hộp thoại gộp dữ liệu phủ lên (nếu máy có bản ghi không chủ), để quyết định đồng ý của tài khoản có trước khi dữ liệu trên máy có thể thuộc về tài khoản (ASSUMPTION A-F01-029, Q-beh-F01-11).

Đã chốt (PROP-01/A1): thứ tự lần chạy đầu là S01 rồi S02; từ S02 người dùng chọn "Dùng thử không cần đăng nhập" (GUEST, S03 ngay, màn hình đồng ý riêng hiện trước lần dùng micro đầu tiên, quyết định chỉ lưu cục bộ) hoặc đăng nhập (màn hình đồng ý của tài khoản rồi S03). Chế độ khách không phải đăng nhập ẩn danh của Supabase (không có bản ghi hay JWT trên máy chủ cho khách); khởi động lại khi đang ở chế độ khách hiển thị S03 (LD_Onboarding_UC_001_SC_ALTERNATE_002); đăng xuất về S02 (LD_AccountAuth_UC_006_SC_MAIN_001). Ở trạng thái GUEST, T-STM thứ hai không có chuyển trạng thái nào: bản ghi không chủ không được đánh dấu chờ đồng bộ và không có yêu cầu nào tới máy chủ người dùng (LD_UserDataSync_UC_001_SC_EDGE_001).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | no session is in LIVE state | Session state is not LIVE for every session on the device. |
| 3 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 4 | The device is online | Network connectivity is available. |
| 5 | The device is offline | No network connectivity is available. |
| 6 | The sign-in screen is displayed | S02 (Đăng nhập) is displayed and no Supabase Auth session exists on the device. |
| 7 | the one-time code entry is displayed | S02 displays the code entry field after a one-time code was requested for an email address. |
| 8 | the access token of the Auth session has expired | The stored access token is past its expiry time and cannot be refreshed because the device is offline. |
| 9 | the device holds a downloaded session | 1. The local database holds at least 1 session of the signed-in user with a script. 2. The effective dictionary rules of the session are stored on the device. |
| 10 | the account has 3 sessions | The account has 3 sessions, each with its script and products, stored on the device and on the server. |
| 11 | the delete confirmation dialog is displayed | S12 displays the confirmation dialog after the user chose "Xóa tài khoản"; the dialog states that the account and all its data will be deleted. |
| 12 | the deletion request cannot be completed | The device is offline, or the backend rejects or fails the account-deletion request. |
| 13 | the account has no stored consent decision | No consent record of the account exists on the device or on the server. |
| 14 | the account has a stored consent decision | A consent record of the account exists on the server and, after sign-in, on the device. |
| 15 | the consent screen is displayed | The consent screen is displayed; it is separate from the general terms and shows the 3 items (a), (b) and (c), each with its own switch. |
| 16 | the privacy settings screen is displayed | S12 (Cài đặt/Quyền riêng tư) is displayed. |
| 17 | the consent for voice processing on the device is granted | Consent item (a) "Xử lý giọng nói trên thiết bị" = granted. |
| 18 | the consent for transcript storage is granted | Consent item (b) "Lưu transcript" = granted. |
| 19 | the consent for transcript storage is not granted | Consent item (b) = not granted (default). |
| 20 | the consent for anonymous telemetry is granted | Consent item (c) "Telemetry ẩn danh" = granted. |
| 21 | the consent for anonymous telemetry is not granted | Consent item (c) = not granted (default). |
| 22 | The privacy mode is ON | Privacy mode = ON (default, FR-SET-002): no audio and no transcript are stored; only violation events are stored. |
| 23 | The privacy mode is OFF | Privacy mode = OFF (set by the user in S12): no audio is stored; a transcript is stored only when the consent for transcript storage is granted. |
| 24 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with severity 3 and the replacement "hỗ trợ cải thiện". |
| 25 | stored transcripts exist on the device | At least 1 transcript is stored on the device. |
| 26 | the onboarding is not completed | The onboarding-completed marker does not exist on the device (first launch). |
| 27 | the onboarding is completed | The onboarding-completed marker exists on the device. |
| 28 | the industry selection is displayed | S01 displays the industry selection after the 3 onboarding steps. |
| 29 | local changes are pending upload | At least 1 record was saved on the device and has not been uploaded; the server holds no newer version of it. |
| 30 | the server holds a newer version of a pending record | The server copy of a pending record has a later `updated_at` than the pending local copy. |
| 31 | queued telemetry events exist | At least 1 telemetry event is waiting in the local telemetry queue. |
| 32 | violation events older than 12 months exist | At least 1 violation event whose session started more than 12 months ago is stored on the device. |
| 33 | the user is in guest mode (no signed-in account) | 1. No Supabase Auth session exists on the device. 2. The user chose "Dùng thử không cần đăng nhập" and has not signed in since. 3. Every record the user creates has no account owner. |
| 34 | the sign-in gate is displayed | The message "Cần đăng nhập để dùng tính năng này" with the buttons "Đăng nhập" and "Để sau" is displayed over the screen of a feature that needs an account, to a user in guest mode. |
| 35 | the device holds records without an owner | At least 1 local record (session, product, script, report, personal keyword or consent record) has no account owner: it was created in guest mode or was left without an owner by "Không thêm". |
| 36 | the device holds no records without an owner | Every local record has an account owner, or the device holds no local record. |
| 37 | the merge dialog is displayed | The dialog "Thêm dữ liệu trên máy vào tài khoản này?" with the buttons "Thêm" and "Không thêm" is displayed over the destination screen after a sign-in, while the device holds records without an owner. |
| 38 | the merged records would exceed the Free limit | After the move the account would hold more than the Free limit of 3 saved scripts (BR-003): the account holds 2 saved scripts and the device holds 3 scripts without an owner. |
| 39 | the merge cannot be completed | The local database cannot complete the change of owner of all records without an owner (for example because the storage is full). |
| 40 | the device holds records of a signed-out account | At least 1 local record belongs to an account that is not signed in on the device (kept by "Giữ dữ liệu trên máy"). |
| 41 | the sign-out dialog is displayed | The dialog titled "Đăng xuất?" is displayed in S12 with the options "Giữ dữ liệu trên máy" (selected by default) and "Xóa dữ liệu trên máy" and the buttons "Đăng xuất" and "Hủy". |
| 42 | the session revocation cannot be completed | The device is offline, or Supabase Auth rejects or fails the request to revoke the session of the account. |
| 43 | the one-time code send limit is reached | The email-sending limit of the project's SMTP setup is reached, so Supabase Auth refuses to send one more one-time code. |
| 44 | no Google account is available for sign-in | Google Play services are missing on the device, or no Google account is signed in on the device, so the Android Credential Manager returns no account to choose. |
| 45 | the account section is displayed | S12 displays the section "Tài khoản", the first section of S12. |
| 46 | the web page cannot be opened | The device is offline, or no application on the device can open a web address. |
| 47 | the deletion-request web page is published | The page at ACCOUNT_DELETION_URL is reachable by anyone without signing in to the app. |
| 48 | the guest has no stored consent decision | No consent record without an account owner exists on the device. |
| 49 | the guest has a stored consent decision | Consent records without an account owner exist on the device (the guest confirmed the consent screen earlier). |
| 50 | the device holds a session created in guest mode | 1. The local database holds at least 1 session without an owner, with a script. 2. The effective dictionary rules of the session are stored on the device. |
| 51 | the device holds a personal keyword of the user | At least 1 personal keyword of the current owner (an entry of the S12 section "Từ khóa riêng", labelled "từ do bạn thêm" when it matches) is stored on the device. |
| 52 | the device holds violation events produced by personal keywords | At least 1 violation event of a session of the current owner was produced by a match of a personal keyword: its term id is the local code of that personal keyword. |
| 53 | the current owner holds data to back up | At least 1 session, product, script or violation event of the current owner (the guest, or the signed-in account) is stored on the device. |
| 54 | the current owner holds no data to back up | The current owner (the guest, or the signed-in account) has 0 sessions, 0 products, 0 scripts and 0 violation events stored on the device. |
| 55 | the file cannot be written | The place chosen by the user in the file picker refuses the new file, or its storage is full, so the file cannot be written completely. |
| 56 | a valid backup file exists on the device | A readable JSON file of the backup format exists in a place that the file picker can reach; its format version is not newer than the highest version that the installed app supports and all required groups and fields are present. |
| 57 | the backup file holds more scripts than the owner may still save | The current owner is on the Free plan with 2 saved scripts, and the valid backup file holds 3 scripts; the Free limit is 3 saved scripts (BR-003). |
| 58 | a file that is not a valid backup file exists on the device | A file exists in a place that the file picker can reach but it cannot be read as JSON, or a required group or field of the backup format is missing or has the wrong type, or it carries no format version. |
| 59 | a backup file with a newer format version exists on the device | A readable backup file exists in a place that the file picker can reach; its format version is greater than the highest version that the installed app supports. |
| 60 | the restore cannot be completed | The local database cannot add all records of the chosen backup file (for example because the storage is full). |
| 61 | the synchronization before the export cannot be completed | The device is offline, or the synchronization of the account fails, so pending local changes cannot be uploaded and newer records of the server cannot be downloaded. |
| 62 | the storage screen is displayed | S12 displays the screen "Dung lượng và dọn dữ liệu" with the size of each of the 3 data groups (sessions, reports, dictionary cache). |
| 63 | the current owner holds reports older than 90 days | At least 1 session of the current owner ended more than 90 days ago and still has stored violation events (its report). |
| 64 | the current owner holds reports at the 90-day boundary | The current owner holds 1 report of a session that ended 90 days ago and 1 report of a session that ended 91 days ago, and no other report. |

## 3.2 AccountAuth
Description: Đăng nhập không bắt buộc bằng email OTP (gửi bằng SMTP riêng) hoặc Google (qua Credential Manager) với Supabase Auth (S02) hoặc dùng chế độ khách; gộp dữ liệu trên máy khi khách đăng nhập; giữ phiên đăng nhập trên thiết bị để Live Mode dùng được khi offline với phiên đã tải về; đăng xuất và mục Tài khoản của S12; xóa tài khoản cùng toàn bộ dữ liệu ngay trong app (S12) hoặc xin xóa qua trang web. Chạy Live Mode (teleprompter, Guardian) thuộc function khác; function này chỉ bảo đảm tài khoản và mạng không chặn Live.

### 3.2.1 AccountAuth – Sign In
ID: LD_AccountAuth_UC_001<br>
Description: The SW shall let the user sign in on S02, as an option next to guest mode, with an email one-time password sent through the project's own SMTP service or with a Google account chosen in the Android Credential Manager, through Supabase Auth, and shall keep the Supabase Auth session on the device.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Request an Email One-Time Code

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND The sign-in screen is displayed |
| | When | The user submits an email address to receive a one-time code |
| | Then | The SW shall request Supabase Auth to send one one-time code to the email address<br>The SW shall display the one-time code entry on S02 |
| Input Data | State | Auth state = signed out<br>No Supabase Auth session on the device |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), email field filled |
| | Data | Email address in a valid format; network available |
| Output Data | State | Auth state = signed out, waiting for the one-time code |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) with the code entry field and the email address the code was sent to |
| | Data | 1 one-time code request issued to Supabase Auth for the email address; 0 Auth sessions on the device |
| Acceptance Criteria | | 1. The SW shall issue exactly 1 one-time code request per submission.<br>2. The code entry field shall be displayed on S02 once the request is accepted.<br>3. The device shall hold 0 Auth sessions until a code is verified. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Supabase Auth hỗ trợ đăng nhập bằng mã một lần gửi qua email (kiến thức nền, chưa đối chiếu tài liệu chính thức); cần mạng HTTPS; email gửi bằng SMTP riêng của dự án (tham số SMTP_PROVIDER) vì dịch vụ gửi thư tích hợp sẵn của Supabase không dành cho môi trường chạy thật; UNKNOWN — số email gửi tối đa trong một giờ (xem Q32) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A2: email OTP gửi bằng SMTP riêng (SMTP_PROVIDER), số email gửi trong một giờ bị giới hạn (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-SMTP, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q2): Then/Input UI — SRS nguồn không nêu chi tiết S02: độ dài mã, thời hạn hiệu lực, số lần thử và chuỗi giao diện đều không có trong nguồn (là cấu hình Supabase hoặc quyết định thiết kế), nên scenario mô tả thành phần giao diện mà không trích chuỗi; dòng `users` được tạo ở lần đăng nhập đầu với `locale` mặc định "vi" vì MVP chỉ có tiếng Việt (ASSUMPTION A-F01-002, Q-spec-F01-01).

⚠️ Not yet confirmed (Q32): Technical Feasibility/Then — PROP-01/A2 chốt email OTP gửi bằng SMTP riêng (tham số SMTP_PROVIDER; chủ dự án cung cấp giá trị trước khi phát hành, không chặn việc, Q-spec-F01-17) vì dịch vụ gửi thư tích hợp sẵn của Supabase không dành cho môi trường chạy thật (giới hạn rất thấp); khi dùng SMTP riêng, giới hạn gửi mặc định của Supabase là 30 email mỗi giờ cho cả dự án và chỉnh được — số liệu lấy từ PROPOSALS §2, chưa kiểm chứng trực tiếp trong lần này (UNKNOWN, Q-spec-F01-18); mọi người dùng chia sẻ một hạn mức nên khi đạt giới hạn mọi lần xin mã bị từ chối (LD_AccountAuth_UC_001_SC_EXCEPTION_003) (ASSUMPTION A-F01-041, Q-spec-F01-17, Q-spec-F01-18).

Business Rule: Email OTP là một trong hai cách đăng nhập của FR-ACC-001; Google là cách còn lại (LD_AccountAuth_UC_001_SC_MAIN_003). Sau khi đăng nhập thành công, luồng đi tiếp theo trạng thái đồng ý của tài khoản (ConsentPrivacy). Đăng nhập không còn là cổng bắt buộc: S02 còn nút "Dùng thử không cần đăng nhập" (LD_AccountAuth_UC_004_SC_MAIN_001); số email OTP gửi trong một giờ bị giới hạn (LD_AccountAuth_UC_001_SC_EXCEPTION_003).

##### 3.2.1.1.2 Sign In With the Email One-Time Code

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND the one-time code entry is displayed |
| | When | The user submits the correct one-time code received by email |
| | Then | The SW shall create one Supabase Auth session on the device<br>The SW shall keep the user signed in after the app is restarted<br>The SW shall ensure that one `users` row exists for the email address<br>The SW shall close S02 |
| Input Data | State | Auth state = signed out, waiting for the one-time code |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), code entry field displayed |
| | Data | One-time code = correct and not expired; network available |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | S02 closed; the next screen is chosen by LD_ConsentPrivacy_UC_001_SC_MAIN_001 or LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 (S03, or the screen from which the sign-in was started); if the device holds records without an owner, the dialog of LD_AccountAuth_UC_005_SC_ALTERNATE_001 follows |
| | Data | 1 Supabase Auth session stored on the device; 1 `users` row (id = Auth user id, email, locale, created_at) |
| Acceptance Criteria | | 1. The device shall hold exactly 1 valid Supabase Auth session after the correct code is submitted.<br>2. After the app is closed and reopened, the user shall remain signed in with 0 sign-in prompts while the session is valid.<br>3. Exactly 1 `users` row shall exist for the email address (`email` is unique, §7.1).<br>4. S02 shall be closed once the session is created. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Supabase Auth xác minh mã và cấp phiên; phiên lưu trên thiết bị để giữ đăng nhập (kiến thức nền) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>§7.1 users: id uuid PK, email unique, display_name, locale, created_at<br>S02: Đăng nhập<br>PROP-01/A1: khách đăng nhập thì được hỏi có thêm dữ liệu trên máy vào tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB |

##### 3.2.1.1.3 Sign In With a Google Account

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_MAIN_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND The sign-in screen is displayed |
| | When | The user selects a Google account in the Android account picker (Credential Manager) for sign-in |
| | Then | The SW shall obtain the Google identity of the selected account from the Android Credential Manager<br>The SW shall create one Supabase Auth session on the device<br>The SW shall keep the user signed in after the app is restarted<br>The SW shall ensure that one `users` row exists for the email address of the Google account<br>The SW shall close S02 |
| Input Data | State | Auth state = signed out |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), Google sign-in selected |
| | Data | Google account selected by the user in the account picker; network available; Google Play services and 1 Google account present on the device |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | S02 closed; the next screen is chosen by LD_ConsentPrivacy_UC_001_SC_MAIN_001 or LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 (S03, or the screen from which the sign-in was started); if the device holds records without an owner, the dialog of LD_AccountAuth_UC_005_SC_ALTERNATE_001 follows |
| | Data | 1 Supabase Auth session stored on the device; 1 `users` row (id = Auth user id, email of the Google account, locale, created_at) |
| Acceptance Criteria | | 1. The device shall hold exactly 1 valid Supabase Auth session after the Google account is selected.<br>2. After the app is closed and reopened, the user shall remain signed in with 0 sign-in prompts while the session is valid.<br>3. Exactly 1 `users` row shall exist for the email address of the Google account.<br>4. S02 shall be closed once the session is created.<br>5. The Android account picker shall be displayed 1 time and the Google identity shall be obtained from it before the Auth session is created. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Credential Manager của Android trả danh tính Google và Supabase Auth cấp phiên từ danh tính đó (kiến thức nền, chưa đối chiếu tài liệu chính thức trong lần này); cần Google Play services và một tài khoản Google trên máy; cấu hình khóa OAuth là việc của SWE.2 và SWE.3; UNKNOWN — cách đổi danh tính Google lấy phiên Supabase và hỗ trợ ở các phiên bản Android mục tiêu chưa kiểm chứng (xem Q33) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>§7.1 users: id uuid PK, email unique, display_name, locale, created_at<br>S02: Đăng nhập<br>PROP-01/A2: Google qua Credential Manager của Android (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-CREDENTIAL-MANAGER, IF-LOCALDB |

⚠️ Not yet confirmed (Q33): Technical Feasibility/Input Data — PROP-01/A2 chọn Google qua Credential Manager của Android (không dùng luồng trình duyệt); cơ chế cần Google Play services và một tài khoản Google trên máy, máy thiếu một trong hai thì dùng email OTP hoặc chế độ khách (LD_AccountAuth_UC_001_SC_EXCEPTION_004); cách đổi danh tính Google lấy phiên Supabase, cấu hình khóa và hỗ trợ ở các phiên bản Android mục tiêu chưa kiểm chứng (UNKNOWN) (ASSUMPTION A-F01-042, Q-spec-F01-19).

#### 3.2.1.2 Alternate Scenario
None. Hai cách đăng nhập (email OTP và Google) là hai luồng MAIN ngang hàng của FR-ACC-001; nguồn không nêu biến thể hợp lệ nào khác (ví dụ đăng nhập bằng mật khẩu). Chế độ khách là lựa chọn khác ở S02 (LD_AccountAuth_UC_004), không phải cách đăng nhập.

#### 3.2.1.3 Edge Scenario
None. Nguồn không nêu ngưỡng nào cho đăng nhập (độ dài mã, thời hạn mã, số lần thử là cấu hình Supabase, xem Q2); giới hạn số email gửi trong một giờ do PROP-01/A2 nêu được mô tả ở LD_AccountAuth_UC_001_SC_EXCEPTION_003.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Reject an Incorrect or Expired One-Time Code

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND the one-time code entry is displayed |
| | When | The user submits an incorrect or expired one-time code |
| | Then | The SW shall create no Supabase Auth session<br>The SW shall display an error message stating that the code is not valid<br>The SW shall keep the one-time code entry displayed on S02 |
| Input Data | State | Auth state = signed out, waiting for the one-time code |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), code entry field displayed |
| | Data | One-time code = incorrect or expired |
| Output Data | State | Auth state = signed out, waiting for the one-time code |
| | Audio | Any |
| | UI | S02 shows 1 error message and keeps the code entry field |
| | Data | 0 Auth sessions on the device; 0 `users` rows created by this submission |
| Acceptance Criteria | | 1. The device shall hold 0 Auth sessions after the rejected submission.<br>2. S02 shall display exactly 1 error message and keep the code entry field displayed.<br>3. The rejected submission shall create 0 `users` rows. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Supabase Auth trả lỗi khi mã sai hoặc hết hạn (kiến thức nền) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập |
| Interfaces | | IF-AUTH |

##### 3.2.1.4.2 Block Sign-In While the Device Is Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is offline <br>AND The sign-in screen is displayed |
| | When | The user requests sign-in on S02 |
| | Then | The SW shall create no Supabase Auth session<br>The SW shall display a message stating that a network connection is required to sign in<br>The SW shall keep S02 displayed |
| Input Data | State | Auth state = signed out<br>Network = none |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) |
| | Data | Sign-in request by email address or Google account |
| Output Data | State | Auth state = signed out |
| | Audio | Any |
| | UI | S02 shows 1 message that a network connection is required |
| | Data | 0 Auth sessions on the device; 0 sign-in requests sent |
| Acceptance Criteria | | 1. The device shall hold 0 Auth sessions after the request.<br>2. The SW shall send 0 sign-in requests to Supabase Auth while the device is offline.<br>3. S02 shall remain displayed with exactly 1 message that a network connection is required. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — Supabase Auth cần mạng HTTPS (§6); Android cho biết trạng thái kết nối |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>§6: Supabase qua HTTPS, JWT, RLS |
| Interfaces | | IF-AUTH, IF-NETWORK-STATE |

Business Rule: Chỉ phiên đã tải về chạy được Live Mode khi offline (LD_AccountAuth_UC_002_SC_MAIN_001); đăng nhập mới luôn cần mạng.

##### 3.2.1.4.3 Refuse to Send an Email One-Time Code When the Send Limit Is Reached

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND The sign-in screen is displayed <br>AND the one-time code send limit is reached |
| | When | The user submits an email address to receive a one-time code |
| | Then | The SW shall create no Supabase Auth session<br>The SW shall display a message asking the user to try again later<br>The SW shall keep the email entry displayed on S02<br>The SW shall not display the one-time code entry |
| Input Data | State | Auth state = signed out<br>No Supabase Auth session on the device |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), email field filled |
| | Data | Email address in a valid format; network available; the email-sending limit of the SMTP setup is reached |
| Output Data | State | Auth state = signed out |
| | Audio | Any |
| | UI | S02 shows 1 try-again-later message and keeps the email entry; the one-time code entry is not displayed |
| | Data | 0 one-time codes sent to the email address; 0 Auth sessions on the device |
| Acceptance Criteria | | 1. The SW shall send 0 one-time codes to the email address while the send limit is reached.<br>2. S02 shall display exactly 1 message asking the user to try again later and keep the email entry displayed.<br>3. The device shall hold 0 Auth sessions after the refused request.<br>4. The one-time code entry shall be displayed 0 times for the refused request. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Supabase Auth trả lỗi khi vượt giới hạn gửi email và ứng dụng chỉ hiển thị thông báo thử lại sau (kiến thức nền, chưa đối chiếu tài liệu chính thức); UNKNOWN — số email gửi tối đa trong một giờ của SMTP riêng (mặc định 30 email mỗi giờ cho cả dự án theo PROPOSALS §2, chưa kiểm chứng, chỉnh được; xem Q32) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A2: máy chủ từ chối gửi email OTP vì quá giới hạn gửi; người dùng thấy thông báo thử lại sau (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-SMTP, IF-NETWORK-STATE |

##### 3.2.1.4.4 Offer the Other Options When No Google Account Is Available

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_001_SC_EXCEPTION_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The device is online <br>AND The sign-in screen is displayed <br>AND no Google account is available for sign-in |
| | When | The user selects the Google sign-in on S02 |
| | Then | The SW shall create no Supabase Auth session<br>The SW shall display a message stating that no Google account is available on the device<br>The SW shall keep S02 displayed with the email sign-in and the button "Dùng thử không cần đăng nhập" available |
| Input Data | State | Auth state = signed out |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), Google sign-in selected |
| | Data | Google Play services missing or 0 Google accounts signed in on the device; network available |
| Output Data | State | Auth state = signed out |
| | Audio | Any |
| | UI | S02 shows 1 message that no Google account is available; the email sign-in and the button "Dùng thử không cần đăng nhập" remain available |
| | Data | 0 Auth sessions on the device; 0 sign-in requests sent to Supabase Auth |
| Acceptance Criteria | | 1. The device shall hold 0 Auth sessions after the selection.<br>2. S02 shall display exactly 1 message that no Google account is available and keep 2 other options available: the email sign-in and "Dùng thử không cần đăng nhập".<br>3. The SW shall send 0 sign-in requests to Supabase Auth for this selection. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Credential Manager không trả tài khoản nào khi máy thiếu Google Play services hoặc chưa đăng nhập tài khoản Google (kiến thức nền, chưa đối chiếu tài liệu chính thức; xem Q33) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A2: Google qua Credential Manager cần Google Play services và tài khoản Google trên máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-CREDENTIAL-MANAGER |

### 3.2.2 AccountAuth – Use Downloaded Sessions Offline
ID: LD_AccountAuth_UC_002<br>
Description: The SW shall let a signed-in user or a guest start Live Mode for a downloaded or locally created session with the network turned off, with the teleprompter and the Guardian fully working and without any sign-in prompt or network request.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Run a Downloaded Session in Live Mode Without Network

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the device holds a downloaded session <br>AND The device is offline <br>AND the consent for voice processing on the device is granted |
| | When | The user starts Live Mode for the downloaded session |
| | Then | The SW shall enter the LIVE state for the session without any network request<br>The SW shall run the teleprompter for the session script<br>The SW shall run the Guardian on the ASR text of the session |
| Input Data | State | Session state = PRECHECK<br>Auth state = signed in<br>Network = none |
| | Audio | Microphone available; ASR engine startable (consent (a) granted) |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Session and script stored in the local database; effective dictionary rules stored on the device |
| Output Data | State | Session state = LIVE<br>Auth state = signed in |
| | Audio | ASR running and delivering partial/final text; microphone active |
| | UI | Screen = S10 (Live Mode) with the teleprompter text and Guardian alerts; 0 sign-in prompts and 0 network-error messages |
| | Data | 0 network requests made; script and dictionary read from the local database |
| Acceptance Criteria | | 1. The SW shall send 0 network requests from the start of Live Mode until the session ends.<br>2. The SW shall display 0 sign-in prompts and 0 network-error messages during the session.<br>3. The teleprompter shall scroll at least 90% of 20 sentences correctly in a room below 45 dBA, as it does online (AC-LIVE-002).<br>4. The Guardian shall raise a severity 3 alert within 300 ms (p95) after an ASR partial result containing a prohibited phrase, as it does online (NFR-PERF-001). |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001; LD_AccountAuth_UC_001_SC_MAIN_002; LD_LivePrecheck_UC_002_SC_MAIN_001; LD_Teleprompter_UC_001_SC_MAIN_001; LD_SessionManagement_UC_001_SC_MAIN_001; LD_TemplateLibrary_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — kịch bản, từ điển và chỉ mục luật nằm sẵn trong Room và bộ nhớ; SRS nguồn §6 nêu Live Mode không cần mạng; ASR on-device cần mục (a) đã đồng ý |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>AC-ACC-001: đã đăng nhập và đã tải phiên; tắt mạng và mở Live Mode → phiên chạy đầy đủ teleprompter và guardian<br>AC-LIVE-002: ≥90% câu được cuộn đúng (20 câu, <45 dBA)<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>§6: Live Mode không cần mạng<br>PROP-01/A1: khách dùng Live Mode offline theo cùng quy tắc, không đòi đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB, IF-ASR-TEXT, IF-ASR-CONTROL, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q3): Given/Input Data — "đã tải về" được hiểu là phiên và kịch bản đã nằm trong cơ sở dữ liệu cục bộ (do đồng bộ tải về, xem LD_UserDataSync_UC_001_SC_ALTERNATE_001); chạy ASR cần mục đồng ý (a); hành vi chi tiết của teleprompter và Guardian thuộc LiveTeleprompter và LiveGuardian, scenario này chỉ bảo đảm chúng không bị chặn khi offline (ASSUMPTION A-F01-003, Q-spec-F01-02).

Business Rule: Live Mode không phụ thuộc mạng và không đòi đăng nhập trực tuyến (PD-07, local-first). Bước chuyển PRECHECK → LIVE (checklist, override) thuộc LiveSessionLifecycle. Đã chốt (PROP-01/A1): khách dùng Live Mode theo cùng quy tắc (LD_AccountAuth_UC_002_SC_ALTERNATE_002); khách không có phiên Auth nên không có gì hết hạn và Live Mode không đòi đăng nhập.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Run a Downloaded Session After the Access Token Expired

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the device holds a downloaded session <br>AND The device is offline <br>AND the consent for voice processing on the device is granted <br>AND the access token of the Auth session has expired |
| | When | The user starts Live Mode for the downloaded session |
| | Then | The SW shall enter the LIVE state for the session without any network request<br>The SW shall display no sign-in prompt<br>The SW shall keep the Supabase Auth session stored on the device |
| Input Data | State | Session state = PRECHECK<br>Auth state = signed in, access token expired<br>Network = none |
| | Audio | Microphone available; ASR engine startable (consent (a) granted) |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Session and script stored in the local database; 1 Auth session stored |
| Output Data | State | Session state = LIVE<br>Auth state = signed in, token refresh deferred until the network is available |
| | Audio | ASR running and delivering partial/final text |
| | UI | Screen = S10 (Live Mode); 0 sign-in prompts |
| | Data | 0 network requests made; 1 Auth session still stored |
| Acceptance Criteria | | 1. The SW shall send 0 network requests from the start of Live Mode until the session ends.<br>2. The SW shall display 0 sign-in prompts while the access token is expired and the device is offline.<br>3. The device shall still hold 1 Auth session after the LIVE session ends (0 sign-outs). |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — Live Mode không gọi Supabase nên token hết hạn không chặn được; thời hạn token là cấu hình phía Supabase và nguồn không nêu |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>AC-ACC-001: tắt mạng và mở Live Mode → phiên chạy đầy đủ teleprompter và guardian |
| Interfaces | | IF-LOCALDB, IF-AUTH, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q4): Given/Then — SRS nguồn không nêu thời hạn tối đa của đăng nhập khi offline; giả định Live Mode trên phiên đã tải về không bao giờ bị chặn bởi token hết hạn khi offline, và khi có mạng mà máy chủ từ chối làm mới phiên thì ứng dụng về S02, giữ dữ liệu cục bộ; cơ chế lưu phiên trên thiết bị (kho khóa mã hóa) chưa xác minh (UNKNOWN) (ASSUMPTION A-F01-004, Q-spec-F01-03).

##### 3.2.2.2.2 Run a Session Created in Guest Mode in Live Mode Without Network

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the device holds a session created in guest mode <br>AND The device is offline <br>AND the consent for voice processing on the device is granted |
| | When | The guest starts Live Mode for the session |
| | Then | The SW shall enter the LIVE state for the session without any network request<br>The SW shall run the teleprompter for the session script<br>The SW shall run the Guardian on the ASR text of the session<br>The SW shall display no sign-in prompt |
| Input Data | State | Session state = PRECHECK<br>Auth state = guest mode (no Auth session)<br>Network = none |
| | Audio | Microphone available; ASR engine startable (consent (a) granted by the guest) |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Session and script without an owner stored in the local database; effective dictionary rules stored on the device |
| Output Data | State | Session state = LIVE<br>Auth state = guest mode (no Auth session) |
| | Audio | ASR running and delivering partial/final text; microphone active |
| | UI | Screen = S10 (Live Mode) with the teleprompter text and Guardian alerts; 0 sign-in prompts and 0 network-error messages |
| | Data | 0 network requests made; script and dictionary read from the local database |
| Acceptance Criteria | | 1. The SW shall send 0 network requests from the start of Live Mode until the session ends.<br>2. The SW shall display 0 sign-in prompts and 0 network-error messages during the session.<br>3. The teleprompter shall scroll at least 90% of 20 sentences correctly in a room below 45 dBA, as it does for a signed-in user (AC-LIVE-002).<br>4. The Guardian shall raise a severity 3 alert within 300 ms (p95) after an ASR partial result containing a prohibited phrase, as it does for a signed-in user (NFR-PERF-001). |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account); LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 (State) — the consent for voice processing on the device is granted; LD_LivePrecheck_UC_002_SC_MAIN_001 (Activation) — The guest starts Live Mode for the session; LD_SessionManagement_UC_001_SC_MAIN_001 (Data) — the device holds a session created in guest mode |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — kịch bản, từ điển và chỉ mục luật của phiên tạo ở chế độ khách nằm sẵn trong Room và bộ nhớ như phiên đã tải về; khách không có phiên Auth nên không có gì hết hạn; ASR on-device cần mục (a) đã đồng ý |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>AC-ACC-001: tắt mạng và mở Live Mode → phiên chạy đầy đủ teleprompter và guardian<br>AC-LIVE-002: ≥90% câu được cuộn đúng (20 câu, <45 dBA)<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>PROP-01/A1: khách dùng Live Mode không cần đăng nhập, mọi thứ lưu cục bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB, IF-ASR-TEXT, IF-ASR-CONTROL, IF-NETWORK-STATE |

#### 3.2.2.3 Edge Scenario
None. Nguồn không nêu ngưỡng thời gian hay số lượng phiên tối đa cho việc dùng offline.

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: SW (Live offline chỉ đọc Room và bộ nhớ, không có lệnh gọi nào có thể lỗi vì mạng); trạng thái phiên (lỗi ASR, gián đoạn, checkpoint thuộc LiveSessionLifecycle); dịch vụ ngoài (Supabase không được gọi khi offline); phần cứng (micro, pin, nhiệt thuộc LiveSessionLifecycle và LiveGuardian).

### 3.2.3 AccountAuth – Delete Account and All Data
ID: LD_AccountAuth_UC_003<br>
Description: The SW shall delete the account and all its data from the device immediately and from the server (no record of the user returned after the deletion operation, residual data removed within 30 days) when the user confirms "Xóa tài khoản" in S12.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Delete the Account and All Data After Confirmation

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND the account has 3 sessions <br>AND the delete confirmation dialog is displayed |
| | When | The user confirms the account deletion |
| | Then | The SW shall send one deletion request for the account to the backend<br>The SW shall delete all data of the account from the device as soon as the backend accepts the request<br>The SW shall sign the user out<br>The SW shall display S01 as on a first launch |
| Input Data | State | Auth state = signed in<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), delete confirmation dialog displayed |
| | Data | 3 sessions with scripts, products, timeline items and events on the device and on the server; consent records, default industries and app files on the device |
| Output Data | State | Auth state = signed out<br>Account = deleted<br>Onboarding state = not completed |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), step 1 of 3 |
| | Data | Local rows of the account = 0 (the 3 sessions removed); a server query by the former user id returns 0 records in every user table; residual server data removed within 30 days |
| Acceptance Criteria | | 1. The local database shall contain 0 rows of the account's data (including the 3 sessions) when S01 is displayed.<br>2. A server query by the former user id shall return 0 records in every user table after the deletion operation completes.<br>3. The server shall remove all remaining data of the account within 30 days after the deletion request.<br>4. The device shall hold 0 Supabase Auth sessions after the deletion. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002; LD_SessionManagement_UC_001_SC_MAIN_001; LD_UserDataSync_UC_001_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa người dùng Auth cần quyền phía máy chủ nên do một Edge Function thực hiện (xem ghi chú bên dưới bảng); xóa Room và tệp riêng của ứng dụng là thao tác cục bộ |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>AC-ACC-002: tài khoản có 3 phiên; chọn "Xóa tài khoản" và xác nhận → dữ liệu cục bộ bị xóa ngay và API trả về 0 bản ghi của user sau tác vụ xóa<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: mỗi bản ghi cục bộ có chủ; xóa tài khoản chỉ xóa bản ghi của tài khoản đó (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ACCOUNT-DELETE, IF-LOCALDB, IF-AUTH |

⚠️ Not yet confirmed (Q5): Acceptance Criteria 2 và 3 — FR-ACC-002 ("máy chủ xóa trong ≤30 ngày") và AC-ACC-002 ("API trả về 0 bản ghi sau tác vụ xóa") được hiểu thành hai mốc: ngay sau tác vụ xóa, truy vấn theo user id cũ trả 0 bản ghi ở mọi bảng người dùng; phần dữ liệu còn lại (ví dụ bản sao lưu) xóa hết trong ≤30 ngày (ASSUMPTION A-F01-005, Q-spec-F01-04).

⚠️ Not yet confirmed (Q6): Then/Output — "toàn bộ dữ liệu" cục bộ gồm cơ sở dữ liệu Room, tệp riêng của ứng dụng, phiên đăng nhập, trạng thái đồng ý, ngành mặc định, dấu hoàn tất onboarding, hàng đợi telemetry và log kỹ thuật; sau đó ứng dụng về trạng thái lần chạy đầu (S01); nội dung hộp thoại xác nhận không có trong nguồn; xóa tài khoản không hủy gói Pro trên Google Play (BillingEntitlement) (ASSUMPTION A-F01-006, Q-beh-F01-02).

⚠️ Not yet confirmed (Q7): Technical Feasibility — Phụ lục E chỉ liệt kê 4 Edge Function (`generate-script`, `verify-purchase`, `rtdn-webhook`, `dict-delta`); xóa người dùng Auth cần quyền phía máy chủ nên giả định cần thêm một Edge Function xóa tài khoản (giao diện IF-ACCOUNT-DELETE), thiết kế do SWE.2 (ASSUMPTION A-F01-007, Q-spec-F01-05).

⚠️ Not yet confirmed (Q38): Then/Output Data — PROP-01/A1 gắn mỗi bản ghi cục bộ với một chủ; giả định xóa tài khoản chỉ xóa bản ghi của chính tài khoản đó (và phiên đăng nhập, đồng ý, bộ nhớ đệm quyền lợi của tài khoản), còn bản ghi không chủ do khách tạo và bản ghi của tài khoản khác còn trên máy được giữ nguyên; sau khi xóa, ứng dụng về trạng thái lần chạy đầu (S01) và các bản ghi không chủ hiện lại khi người dùng chọn chế độ khách (ASSUMPTION A-F01-039, Q-beh-F01-12).

Business Rule: Dữ liệu cục bộ chỉ bị xóa sau khi máy chủ nhận yêu cầu xóa, để kết quả "API trả về 0 bản ghi" của AC-ACC-002 là thật; hộp thoại xác nhận là bước "chọn Xóa tài khoản và xác nhận" của AC-ACC-002.

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Cancel the Account Deletion

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the account has 3 sessions <br>AND the delete confirmation dialog is displayed |
| | When | The user cancels the account deletion |
| | Then | The SW shall close the confirmation dialog<br>The SW shall send no deletion request<br>The SW shall keep all data of the account |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), delete confirmation dialog displayed |
| | Data | 3 sessions on the device and on the server |
| Output Data | State | Auth state = signed in<br>Account = active |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), dialog closed |
| | Data | 0 deletion requests sent; 3 sessions remain on the device |
| Acceptance Criteria | | 1. The SW shall send 0 deletion requests after the cancellation.<br>2. The device shall still hold 3 of 3 sessions after the cancellation.<br>3. The device shall still hold 1 Supabase Auth session after the cancellation. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hủy hộp thoại chỉ đóng giao diện, không gọi mạng |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app<br>AC-ACC-002: chọn "Xóa tài khoản" và xác nhận |
| Interfaces | | IF-ACCOUNT-DELETE |

#### 3.2.3.3 Edge Scenario
None. Nguồn chỉ nêu mốc "≤30 ngày" cho phần dữ liệu máy chủ còn lại, kiểm bằng AC 3 của LD_AccountAuth_UC_003_SC_MAIN_001; không có ngưỡng nào khác.

#### 3.2.3.4 Exception Scenario
##### 3.2.3.4.1 Keep All Data When the Deletion Request Cannot Be Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the account has 3 sessions <br>AND the delete confirmation dialog is displayed <br>AND the deletion request cannot be completed |
| | When | The user confirms the account deletion |
| | Then | The SW shall delete no data from the device<br>The SW shall keep the user signed in<br>The SW shall display an error message stating that the account was not deleted |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), delete confirmation dialog displayed |
| | Data | 3 sessions on the device and on the server; network unavailable or backend failing |
| Output Data | State | Auth state = signed in<br>Account = active |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) with 1 error message; the "Xóa tài khoản" entry remains available |
| | Data | 3 sessions remain on the device; 0 rows deleted locally |
| Acceptance Criteria | | 1. The device shall still hold 3 of 3 sessions after the failed request.<br>2. The device shall still hold 1 Supabase Auth session after the failed request.<br>3. S12 shall display exactly 1 error message and keep 1 "Xóa tài khoản" entry available for a retry. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — thứ tự "máy chủ nhận yêu cầu rồi mới xóa cục bộ" cho phép giữ nguyên dữ liệu khi yêu cầu thất bại |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>AC-ACC-002: dữ liệu cục bộ bị xóa ngay và API trả về 0 bản ghi của user sau tác vụ xóa |
| Interfaces | | IF-ACCOUNT-DELETE, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q8): Given/Then — việc xóa tài khoản cần mạng; khi offline hoặc máy chủ lỗi thì không xóa gì cục bộ và báo lỗi, vì xóa cục bộ trước sẽ mất JWT cần để hoàn tất yêu cầu xóa phía máy chủ (ASSUMPTION A-F01-008, Q-beh-F01-03).

### 3.2.4 AccountAuth – Use the App in Guest Mode
ID: LD_AccountAuth_UC_004<br>
Description: The SW shall let the user use the app without an account by choosing "Dùng thử không cần đăng nhập" on S02, shall keep every guest record on the device only, and shall show the sign-in gate when a guest opens a feature that needs an account.

#### 3.2.4.1 Main Scenario
##### 3.2.4.1.1 Enter Guest Mode From the Sign-In Screen

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The sign-in screen is displayed |
| | When | The user selects "Dùng thử không cần đăng nhập" on S02 |
| | Then | The SW shall create no Supabase Auth session<br>The SW shall send no request to any server<br>The SW shall treat the user as a guest with the Free plan (BR-003 applied on the device)<br>The SW shall display S03 showing only the records without an owner |
| Input Data | State | Auth state = signed out<br>Onboarding-completed marker = stored |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập), button "Dùng thử không cần đăng nhập" displayed |
| | Data | 0 Auth sessions; local records without an owner may exist |
| Output Data | State | Mode = GUEST<br>Auth state = guest mode (no Auth session)<br>Plan = Free |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) listing only the sessions without an owner |
| | Data | 0 Auth sessions on the device; 0 requests sent; 0 `users` rows created; guest-mode marker stored on the device |
| Acceptance Criteria | | 1. S03 shall be displayed once "Dùng thử không cần đăng nhập" is selected.<br>2. The device shall hold 0 Auth sessions and the SW shall send 0 requests to any server for this selection.<br>3. The plan shall be Free: the Free limits of BR-003 shall apply on the device (3 saved scripts, 30 minutes per session).<br>4. S03 shall list 0 sessions owned by an account. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái khách là một cờ cục bộ; bản ghi không chủ đọc ghi trong Room; không gọi mạng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>BR-003: Quota (Free: lưu kịch bản 3, thời lượng mỗi phiên 30 phút)<br>PROP-01/A1: chế độ khách "Dùng thử không cần đăng nhập", đăng nhập không còn là cổng bắt buộc (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

Business Rule: Đổi nguồn (PROP-01/A1: đăng nhập không còn là cổng bắt buộc). SRS nguồn (FR-ACC-001, S02) coi đăng nhập bằng email OTP hoặc Google là bước đầu tiên bắt buộc trước khi dùng app; PROP-01/A1 (chủ dự án duyệt 2026-12-14) thêm chế độ khách và thắng nguồn: S02 có thêm nút "Dùng thử không cần đăng nhập"; khách dùng được phiên, sản phẩm, kịch bản, tiền kiểm, timeline, Live Mode, báo cáo, luyện tập, cài đặt và đồng bộ từ điển, mọi thứ lưu cục bộ; khách không dùng được sinh kịch bản bằng AI và mua hoặc khôi phục gói Pro (cổng đăng nhập, LD_AccountAuth_UC_004_SC_ALTERNATE_001). Chế độ khách không phải đăng nhập ẩn danh của Supabase: không có phiên Auth, không có bản ghi hay JWT trên máy chủ cho khách. Gói của khách là Free (BR-003 áp dụng cục bộ). Không sửa SRS nguồn (A-F01-028).

#### 3.2.4.2 Alternate Scenario
##### 3.2.4.2.1 Show the Sign-In Gate When a Guest Opens a Feature That Needs an Account

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_004_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) |
| | When | The guest opens a feature that needs an account (generating a script with AI, buying or restoring the Pro plan) |
| | Then | The SW shall display the sign-in gate with the message "Cần đăng nhập để dùng tính năng này" and the buttons "Đăng nhập" and "Để sau"<br>The SW shall not call the feature (no `generate-script` call, no purchase call, no restore call)<br>The SW shall keep the guest on the screen where the feature was opened, behind the gate |
| Input Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | A screen with an entry to a feature that needs an account (for example the entry to generate a script with AI) |
| | Data | 0 Auth sessions |
| Output Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | The sign-in gate with the message "Cần đăng nhập để dùng tính năng này" and the buttons "Đăng nhập" and "Để sau", displayed over the screen where the feature was opened |
| | Data | 0 `generate-script` calls; 0 purchase or restore calls; 0 requests carrying a user record |
| Acceptance Criteria | | 1. The sign-in gate shall display the message "Cần đăng nhập để dùng tính năng này" and exactly 2 buttons, "Đăng nhập" and "Để sau".<br>2. The SW shall make 0 calls to `generate-script` and 0 purchase or restore calls while the guest has no account.<br>3. The gate shall be displayed 1 time per attempt for each of the 2 features: AI script generation, and Pro purchase or restore. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái khách được kiểm tra cục bộ trước khi gọi tính năng; không cần mạng để hiển thị cổng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>FR-AI-001: Edge Function kiểm tra JWT và quota<br>FR-PAY-001: xác minh phía server qua Edge Function và RTDN<br>PROP-01/A1: khách chạm tính năng cần tài khoản thì hiện cổng đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.2.4.2.2 Dismiss the Sign-In Gate With "Để sau"

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_004_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the sign-in gate is displayed |
| | When | The guest selects "Để sau" on the sign-in gate |
| | Then | The SW shall close the sign-in gate<br>The SW shall keep the guest on the screen where the feature was opened<br>The SW shall not call the feature |
| Input Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | The sign-in gate displayed over a screen |
| | Data | 0 Auth sessions |
| Output Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | Gate closed; the screen where the feature was opened is displayed |
| | Data | 0 Auth sessions; 0 `generate-script` calls; 0 purchase or restore calls |
| Acceptance Criteria | | 1. The gate shall be closed (0 gates displayed) and the previous screen shall be displayed after "Để sau" is selected.<br>2. The device shall hold 0 Auth sessions and the SW shall make 0 calls to the feature. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_ALTERNATE_001 (State) — the sign-in gate is displayed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đóng hộp thoại chỉ đổi giao diện, không gọi mạng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A1: nút "Để sau" đóng cổng đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.2.4.2.3 Go to Sign-In From the Gate and Remember the Screen to Return To

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_004_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the sign-in gate is displayed |
| | When | The guest selects "Đăng nhập" on the sign-in gate |
| | Then | The SW shall display S02<br>The SW shall keep the screen where the gate was opened as the screen to return to after a successful sign-in<br>The SW shall create no Auth session before the sign-in succeeds |
| Input Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | The sign-in gate displayed over a screen |
| | Data | 0 Auth sessions |
| Output Data | State | Auth state = guest mode (no Auth session), sign-in in progress |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập); the screen to return to = the screen where the gate was opened |
| | Data | 1 screen to return to kept in memory (not stored); 0 Auth sessions yet |
| Acceptance Criteria | | 1. S02 shall be displayed once "Đăng nhập" is selected on the gate.<br>2. The SW shall keep exactly 1 screen to return to, the screen where the gate was opened, so that the app shows that screen once the sign-in steps are done (LD_ConsentPrivacy_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001).<br>3. If the screen to return to is lost (the process was stopped while S02 was open), S03 shall be displayed after the sign-in steps. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_ALTERNATE_001 (State) — the sign-in gate is displayed |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — màn hình cần quay lại được giữ trong bộ nhớ của ứng dụng; không cần mạng để mở S02 |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A1: sau khi đăng nhập xong app quay lại đúng màn trước đó (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q28): Then/Output Data — PROP-01/A1 chốt "sau khi đăng nhập xong app quay lại đúng màn trước đó" nhưng không nêu nơi giữ màn hình đó; giả định giữ trong bộ nhớ (không lưu bền) và, nếu tiến trình bị hệ điều hành dừng khi đang ở S02, sau đăng nhập hiển thị S03 (ASSUMPTION A-F01-036, Q-beh-F01-14).

#### 3.2.4.3 Edge Scenario
None. Nguồn không nêu ngưỡng riêng cho chế độ khách; giới hạn Free của BR-003 tính theo chủ bản ghi và được kiểm ở SessionSetup (LD_TemplateLibrary_UC_001_SC_EXCEPTION_002).

#### 3.2.4.4 Exception Scenario
None. Đã rà lần lượt: SW (chế độ khách chỉ đặt cờ cục bộ và hiển thị S03, không có thao tác nào có thể lỗi); trạng thái (không có phiên Auth để hỏng; khởi động lại khi đang ở chế độ khách xem LD_Onboarding_UC_001_SC_ALTERNATE_002); dịch vụ ngoài (không gọi mạng); phần cứng (không dùng).

### 3.2.5 AccountAuth – Merge Local Data Into the Account After Sign-In
ID: LD_AccountAuth_UC_005<br>
Description: The SW shall ask a guest who signs in whether to add the records without an owner on the device to the account and, if the user agrees, shall move those records to the account without overwriting any record the account already holds.

#### 3.2.5.1 Main Scenario
##### 3.2.5.1.1 Move the Records Without an Owner to the Account

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the merge dialog is displayed <br>AND the device holds records without an owner |
| | When | The user selects "Thêm" in the merge dialog |
| | Then | The SW shall change the owner of every record without an owner (sessions with their products, scripts, timeline items and violation events) to the signed-in account<br>The SW shall keep every record the account already holds unchanged and shall keep a moved record that duplicates an existing record as a separate record<br>The SW shall mark the moved records as pending upload<br>The SW shall keep the transcripts and the consent records of the guest without an owner<br>The SW shall close the dialog and display the destination screen with the moved records listed |
| Input Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen with the merge dialog "Thêm dữ liệu trên máy vào tài khoản này?" and the buttons "Thêm" and "Không thêm" |
| | Data | 3 sessions without an owner; 2 sessions already owned by the account; 1 stored transcript of a session without an owner |
| Output Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | Dialog closed; the session list shows 5 sessions: the 2 sessions of the account and the 3 moved sessions |
| | Data | 3 sessions owned by the account after the move; the 2 earlier sessions unchanged; the 3 moved sessions marked pending upload; 1 transcript and the 3 consent records of the guest still without an owner |
| Acceptance Criteria | | 1. The account shall own 5 sessions after the move (2 earlier sessions and 3 moved sessions).<br>2. The 2 sessions the account already owned shall be unchanged (0 overwritten), and a moved record that duplicates an existing record shall be kept as a separate record (0 records merged or deleted).<br>3. The 3 moved sessions shall be marked pending upload so that the synchronization uploads them when the device is online and no session is in LIVE state.<br>4. The transcripts and the consent records of the guest shall remain without an owner (0 moved).<br>5. The merge dialog shall be displayed 0 times at the next sign-in of the account while the device holds no other record without an owner. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_005_SC_ALTERNATE_001 (State) — the merge dialog is displayed |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đổi chủ bản ghi là một giao dịch Room; đánh dấu chờ tải lên do lớp đồng bộ xử lý (kiến thức nền) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>BR-004: không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>PROP-01/A1: khách đăng nhập thì thêm dữ liệu trên máy vào tài khoản, không ghi đè (chủ dự án duyệt 2026-12-14)<br>PROP-01/C2: từ khóa riêng chỉ lưu cục bộ, không bao giờ rời máy, kể cả khi đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB, IF-SYNC |

⚠️ Not yet confirmed (Q29): Then/Output Data — PROP-01/A1 chốt "Thêm" chuyển chủ bản ghi và không ghi đè, nhưng không nêu: (1) bản ghi trùng thì giữ cả hai (giả định); (2) transcript và bản ghi đồng ý của khách không chuyển sang tài khoản, vì tài khoản có quyết định đồng ý riêng và transcript chỉ lưu khi mục (b) của chủ đó đã đồng ý (BR-004); (3) bản ghi chuyển chủ được đánh dấu chờ tải lên để đồng bộ như bản ghi mới; (4) "Không thêm" không được nhớ nên hộp thoại hỏi lại ở lần đăng nhập sau khi vẫn còn bản ghi không chủ (ASSUMPTION A-F01-030, A-F01-031, A-F01-033, Q-beh-F01-15).

Business Rule: Khi khách đăng nhập mà máy có bản ghi không chủ, app hỏi "Thêm dữ liệu trên máy vào tài khoản này?" (LD_AccountAuth_UC_005_SC_ALTERNATE_001); "Thêm" chuyển chủ bản ghi sang tài khoản và không bao giờ ghi đè dữ liệu sẵn có của tài khoản; "Không thêm" giữ bản ghi không chủ, chỉ thấy khi ở chế độ khách; không có bản ghi không chủ thì không hỏi (Đã chốt, PROP-01/A1). Từ khóa riêng và sự kiện vi phạm sinh từ chúng được chuyển chủ như mọi bản ghi nhưng không bao giờ được tải lên (LD_UserDataSync_UC_001_SC_ALTERNATE_005, Đã chốt, PROP-01/C2).

#### 3.2.5.2 Alternate Scenario
##### 3.2.5.2.1 Offer to Add the Data on the Device to the Account After Sign-In

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the device holds records without an owner |
| | When | The destination screen is displayed after a successful sign-in |
| | Then | The SW shall display the merge dialog "Thêm dữ liệu trên máy vào tài khoản này?" with the buttons "Thêm" and "Không thêm" over the destination screen<br>The SW shall change no record and send no request before the user answers |
| Input Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen (S03, or the screen from which the sign-in was started) displayed after the consent step |
| | Data | 3 sessions without an owner on the device |
| Output Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen with the dialog "Thêm dữ liệu trên máy vào tài khoản này?" and 2 buttons, "Thêm" and "Không thêm" |
| | Data | 0 records changed; 0 records marked pending upload by this step; 0 requests sent |
| Acceptance Criteria | | 1. The dialog shall show the question "Thêm dữ liệu trên máy vào tài khoản này?" and exactly 2 buttons, "Thêm" and "Không thêm".<br>2. 0 records shall change owner and 0 requests shall be sent before the user answers.<br>3. The dialog shall be displayed 1 time per sign-in while the device holds records without an owner. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đếm bản ghi không chủ trong Room rồi hiển thị hộp thoại; không cần mạng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A1: khách đăng nhập mà có bản ghi không chủ thì hỏi trước khi thêm vào tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

Business Rule: Hộp thoại hiện sau bước đồng ý của tài khoản và phủ lên màn hình đích (S03 hoặc màn hình đã mở đăng nhập), để quyết định đồng ý của tài khoản có trước khi dữ liệu trên máy có thể thuộc về tài khoản (xem Q27).

##### 3.2.5.2.2 Keep the Records Without an Owner When the User Selects "Không thêm"

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the merge dialog is displayed <br>AND the device holds records without an owner |
| | When | The user selects "Không thêm" in the merge dialog |
| | Then | The SW shall keep every record without an owner unchanged and without an owner<br>The SW shall mark no record as pending upload and send no request<br>The SW shall close the dialog and display the destination screen showing only the records of the account |
| Input Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen with the merge dialog and its 2 buttons |
| | Data | 3 sessions without an owner; 2 sessions owned by the account |
| Output Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | Dialog closed; the session list shows the 2 sessions of the account |
| | Data | 3 sessions still without an owner; 0 records marked pending upload; 0 requests sent |
| Acceptance Criteria | | 1. The 3 sessions shall remain without an owner after "Không thêm" (0 moved).<br>2. The destination screen shall list only the 2 sessions of the account (0 sessions without an owner listed).<br>3. The SW shall send 0 requests carrying the 3 sessions to the server. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_005_SC_ALTERNATE_001 (State) — the merge dialog is displayed |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — không ghi gì vào Room; bản ghi không chủ vẫn chỉ hiện ở chế độ khách |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A1: "Không thêm" giữ nguyên bản ghi không chủ, chỉ thấy ở chế độ khách (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.2.5.2.3 Show No Merge Dialog When the Device Holds No Records Without an Owner

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the device holds no records without an owner |
| | When | The destination screen is displayed after a successful sign-in |
| | Then | The SW shall display no merge dialog<br>The SW shall keep the destination screen displayed with no extra step |
| Input Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen (S03, or the screen from which the sign-in was started) displayed after the sign-in steps |
| | Data | 0 records without an owner on the device |
| Output Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen displayed with 0 merge dialogs |
| | Data | 0 records changed; 0 requests sent |
| Acceptance Criteria | | 1. The merge dialog shall be displayed 0 times when the device holds no records without an owner.<br>2. The destination screen shall be displayed once the sign-in steps are done (0 extra steps). |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — việc đếm bản ghi không chủ trả 0 thì bỏ qua hộp thoại |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A1: không có bản ghi không chủ thì không hỏi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.2.5.2.4 Show Only the Records of the Signed-In Account on a Shared Device

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the device holds records of a signed-out account |
| | When | The user opens S03 |
| | Then | The SW shall list only the sessions owned by the signed-in account<br>The SW shall not list the records of the signed-out account and shall not list the records without an owner<br>The SW shall keep the records of the signed-out account on the device unchanged |
| Input Data | State | Auth state = signed in as account B<br>Records of account A kept on the device after its sign-out |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) opened |
| | Data | 2 sessions of account A (signed out) kept on the device; 1 session of account B; 1 session without an owner |
| Output Data | State | Auth state = signed in as account B |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) listing 1 session (the session of account B) |
| | Data | 4 sessions on the device; 1 session visible; the 2 sessions of account A and the session without an owner unchanged |
| Acceptance Criteria | | 1. S03 shall list exactly 1 session, the session of the signed-in account.<br>2. The 2 sessions of the signed-out account shall remain on the device (0 deleted, 0 changed).<br>3. The 2 sessions of the signed-out account shall be listed 0 times to account B and shall become visible again only after account A signs in. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_006_SC_MAIN_001 (Data) — the device holds records of a signed-out account |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mọi truy vấn danh sách lọc theo chủ bản ghi là tài khoản đang đăng nhập |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S03: Danh sách phiên<br>PROP-01/A1: mỗi chế độ chỉ thấy bản ghi của chủ hiện tại; máy dùng chung không lộ dữ liệu (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

#### 3.2.5.3 Edge Scenario
##### 3.2.5.3.1 Keep All Records When the Merge Exceeds the Free Limit of Saved Scripts

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the merge dialog is displayed <br>AND the merged records would exceed the Free limit |
| | When | The user selects "Thêm" in the merge dialog |
| | Then | The SW shall change the owner of all 3 scripts without an owner to the account<br>The SW shall keep all 5 scripts of the account and refuse no moved script<br>The SW shall refuse the creation of a new script while the account holds 3 or more saved scripts, with the notice that the Free plan saves at most 3 scripts (the behaviour of LD_TemplateLibrary_UC_001_SC_EXCEPTION_001) |
| Input Data | State | Auth state = signed in<br>Plan = Free<br>Saved scripts of the account = 2<br>Scripts without an owner = 3 |
| | Audio | Any |
| | UI | The destination screen with the merge dialog and its 2 buttons |
| | Data | Free limit = 3 saved scripts for each owner; 2 scripts owned by the account; 3 scripts without an owner |
| Output Data | State | Auth state = signed in<br>Saved scripts of the account = 5 |
| | Audio | Any |
| | UI | Dialog closed; the script list shows 5 scripts |
| | Data | 5 scripts owned by the account; 0 scripts deleted; the creation of a new script refused until the saved scripts are fewer than 3 |
| Acceptance Criteria | | 1. The account shall own 5 saved scripts after the move (2 earlier scripts and 3 moved scripts), with 0 scripts deleted or refused.<br>2. The SW shall refuse the next attempt to save a new script while the account holds 3 or more saved scripts, and shall display exactly 1 notice about the Free limit of 3 scripts.<br>3. The limit shall be counted per owner: the count compared with the limit shall be 5 for the account, not the sum with the scripts of another owner. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_005_SC_ALTERNATE_001 (State) — the merge dialog is displayed; LD_TemplateLibrary_UC_001_SC_EXCEPTION_002 (Data) — the merged records would exceed the Free limit |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số kịch bản của chủ đọc từ cơ sở dữ liệu cục bộ; chỉ việc tạo mới bị chặn, không bản ghi nào bị xóa |
| Source reference | | BR-003: Quota (Free: lưu kịch bản 3)<br>FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A1: giới hạn Free tính theo chủ; khi gộp làm vượt giới hạn thì giữ tất cả bản ghi và chặn tạo mới (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q30): Then/Output Data — PROP-01/A1 chốt giới hạn Free tính theo chủ và khi gộp làm vượt giới hạn thì giữ tất cả bản ghi, chặn tạo mới tới khi dưới giới hạn, tái dùng hành vi đã có của SessionSetup; giả định "dưới giới hạn" nghĩa là số kịch bản đã lưu của tài khoản nhỏ hơn 3, và người dùng tự xóa bớt (không có xóa tự động) (ASSUMPTION A-F01-034, Q-beh-F01-16).

#### 3.2.5.4 Exception Scenario
##### 3.2.5.4.1 Change No Record When the Merge Cannot Be Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_005_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the merge dialog is displayed <br>AND the merge cannot be completed |
| | When | The user selects "Thêm" in the merge dialog |
| | Then | The SW shall change the owner of no record (the move is all-or-nothing)<br>The SW shall display an error message stating that the data on the device was not added to the account<br>The SW shall keep the merge dialog displayed so that the user can retry or select "Không thêm" |
| Input Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The destination screen with the merge dialog and its 2 buttons |
| | Data | 3 sessions without an owner; the local database cannot complete the change of owner |
| Output Data | State | Auth state = signed in<br>Mode = SIGNED_IN |
| | Audio | Any |
| | UI | The merge dialog stays displayed with 1 error message and the buttons "Thêm" and "Không thêm" |
| | Data | 0 records changed (the 3 sessions still without an owner); 0 records marked pending upload |
| Acceptance Criteria | | 1. 0 of the 3 records shall change owner when the move cannot be completed (all-or-nothing).<br>2. Exactly 1 error message shall be displayed and the 2 buttons "Thêm" and "Không thêm" shall remain available.<br>3. A retry after the cause is removed shall move all 3 sessions to the account. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_005_SC_ALTERNATE_001 (State) — the merge dialog is displayed |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — đổi chủ bản ghi chạy trong một giao dịch Room nên giao dịch lỗi thì không có thay đổi nào (kiến thức nền) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A1: "Thêm" không bao giờ ghi đè hay làm mất dữ liệu (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

### 3.2.6 AccountAuth – Sign Out
ID: LD_AccountAuth_UC_006<br>
Description: The SW shall let a signed-in user sign out from the "Tài khoản" section of S12 after a confirmation, shall always complete the sign-out on the device even when the server cannot be reached, and shall keep or delete the records of the account on the device as the user chooses.

#### 3.2.6.1 Main Scenario
##### 3.2.6.1.1 Sign Out and Keep the Data on the Device

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the sign-out dialog is displayed <br>AND The device is online <br>AND no session is in LIVE state |
| | When | The user selects "Đăng xuất" with the option "Giữ dữ liệu trên máy" selected |
| | Then | The SW shall send one request to Supabase Auth to revoke the session of the account<br>The SW shall delete the Supabase Auth session from the device<br>The SW shall delete the cached Pro entitlement of the account from the device<br>The SW shall keep the records of the account on the device and hide them until the same account signs in again<br>The SW shall display S02 |
| Input Data | State | Auth state = signed in<br>Dialog option = "Giữ dữ liệu trên máy" (default)<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the dialog "Đăng xuất?" with the options "Giữ dữ liệu trên máy" (selected) and "Xóa dữ liệu trên máy" and the buttons "Đăng xuất" and "Hủy" |
| | Data | 3 sessions owned by the account on the device; 1 Auth session; 1 cached Pro entitlement |
| Output Data | State | Auth state = signed out<br>Mode = SIGNED_OUT |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) |
| | Data | 0 Auth sessions on the device; 0 cached entitlements; the 3 sessions of the account kept on the device and listed nowhere; 1 revocation request sent |
| Acceptance Criteria | | 1. The device shall hold 0 Auth sessions and 0 cached Pro entitlements after the sign-out.<br>2. The 3 sessions of the account shall remain on the device (0 deleted) and shall be listed 0 times until the same account signs in again.<br>3. S02 shall be displayed after the sign-out.<br>4. The SW shall send exactly 1 revocation request to Supabase Auth when the device is online. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Supabase Auth hỗ trợ thu hồi phiên khi đăng xuất (kiến thức nền, chưa đối chiếu tài liệu chính thức); xóa phiên và bộ nhớ đệm quyền lợi là thao tác cục bộ |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>FR-PAY-002: Entitlement được cache offline tối đa 7 ngày<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/A3: đăng xuất giữ hoặc xóa dữ liệu trên máy và xóa bộ nhớ đệm quyền lợi Pro (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q31): Then/Output Data — PROP-01/A3 chốt hai lựa chọn khi đăng xuất và việc xóa bộ nhớ đệm quyền lợi Pro nhưng không nêu: (1) yêu cầu thu hồi phiên chỉ gửi khi có mạng và thất bại không chặn đăng xuất (LD_AccountAuth_UC_006_SC_EXCEPTION_001); (2) bản ghi giữ lại "ẩn" nghĩa là không hiển thị ở chế độ nào cho tới khi chính tài khoản đó đăng nhập lại; (3) hộp thoại luôn mở với lựa chọn mặc định "Giữ dữ liệu trên máy", không nhớ lựa chọn lần trước; (4) S12 không mở được từ Live nên đăng xuất không xảy ra khi LIVE (LD_AccountAuth_UC_006_SC_EDGE_002) (ASSUMPTION A-F01-037, A-F01-038, Q-beh-F01-17, Q-beh-F01-18).

#### 3.2.6.2 Alternate Scenario
##### 3.2.6.2.1 Sign Out and Delete the Data of the Account on the Device

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the sign-out dialog is displayed <br>AND no session is in LIVE state |
| | When | The user selects "Đăng xuất" with the option "Xóa dữ liệu trên máy" selected |
| | Then | The SW shall delete from the device every record owned by the account<br>The SW shall keep every record without an owner and every record of another account on the device<br>The SW shall keep the data of the account on the server unchanged<br>The SW shall delete the Supabase Auth session and the cached Pro entitlement of the account from the device<br>The SW shall display S02 |
| Input Data | State | Auth state = signed in<br>Dialog option = "Xóa dữ liệu trên máy"<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the dialog "Đăng xuất?" with the option "Xóa dữ liệu trên máy" selected |
| | Data | 3 sessions owned by the account; 1 session without an owner; 1 session owned by another signed-out account; 0 records pending upload |
| Output Data | State | Auth state = signed out<br>Mode = SIGNED_OUT |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) |
| | Data | 0 records owned by the account on the device; the session without an owner and the session of the other account unchanged; 0 deletion requests sent to the server for the data of the account |
| Acceptance Criteria | | 1. The device shall hold 0 records owned by the account after the sign-out.<br>2. The 2 other sessions (1 without an owner, 1 of another account) shall remain unchanged on the device.<br>3. The SW shall send 0 requests that delete data on the server, and the data of the account on the server shall be unchanged.<br>4. The device shall hold 0 Auth sessions and 0 cached Pro entitlements after the sign-out. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa các hàng theo chủ bản ghi trong Room và xóa phiên Auth là thao tác cục bộ |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>FR-PAY-002: Entitlement được cache offline tối đa 7 ngày<br>PROP-01/A3: lựa chọn "Xóa dữ liệu trên máy" xóa bản ghi cục bộ của tài khoản, bản trên máy chủ không đổi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB |

##### 3.2.6.2.2 Cancel the Sign-Out

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the sign-out dialog is displayed |
| | When | The user selects "Hủy" in the sign-out dialog |
| | Then | The SW shall close the sign-out dialog<br>The SW shall keep the user signed in<br>The SW shall delete no record and revoke no session |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the dialog "Đăng xuất?" displayed |
| | Data | 3 sessions owned by the account; 1 Auth session |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), dialog closed |
| | Data | 1 Auth session kept; 0 records deleted; 0 requests sent |
| Acceptance Criteria | | 1. The dialog shall be closed and S12 shall remain displayed after "Hủy" is selected.<br>2. The device shall still hold 1 Auth session and the cached Pro entitlement.<br>3. The SW shall delete 0 records and send 0 revocation requests. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hủy hộp thoại chỉ đóng giao diện, không gọi mạng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A3: nút "Hủy" của hộp thoại đăng xuất (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH |

#### 3.2.6.3 Edge Scenario
##### 3.2.6.3.1 Warn About Unsynchronized Changes Before Deleting the Data on the Device

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the sign-out dialog is displayed <br>AND local changes are pending upload |
| | When | The user selects "Đăng xuất" with the option "Xóa dữ liệu trên máy" selected |
| | Then | The SW shall display a warning with the number N of records pending upload, for example "Có 1 thay đổi chưa đồng bộ sẽ bị mất", with the buttons "Đăng xuất" and "Hủy"<br>The SW shall delete no record and revoke no session until the user selects "Đăng xuất" in the warning |
| Input Data | State | Auth state = signed in<br>Dialog option = "Xóa dữ liệu trên máy"<br>Sync state = SYNC_PENDING |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the dialog "Đăng xuất?" displayed |
| | Data | 1 record marked pending upload (N = 1); 3 sessions owned by the account |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | The warning "Có 1 thay đổi chưa đồng bộ sẽ bị mất" with the buttons "Đăng xuất" and "Hủy" |
| | Data | 0 records deleted yet; 1 Auth session still on the device |
| Acceptance Criteria | | 1. The warning shall show the exact number of records pending upload: with 1 pending record the text shall be "Có 1 thay đổi chưa đồng bộ sẽ bị mất".<br>2. The SW shall delete 0 records and revoke 0 sessions until the user selects "Đăng xuất" in the warning.<br>3. When 0 records are pending upload, the warning shall be displayed 0 times. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số bản ghi chờ tải lên đọc được từ Room trước khi xóa |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>PROP-01/A3: còn thay đổi chưa đồng bộ mà chọn "Xóa dữ liệu trên máy" thì cảnh báo mất N thay đổi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB |

Business Rule: Chuỗi cảnh báo "Có N thay đổi chưa đồng bộ sẽ bị mất" là chuỗi giao diện mới do function này đặt (N là số bản ghi chờ tải lên); các nút dùng lại "Đăng xuất" và "Hủy" của hộp thoại (PROP-01/A3).

##### 3.2.6.3.2 Disable the Sign-Out While a Session Is in LIVE State

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND no session is in LIVE state |
| | When | A session enters LIVE state |
| | Then | The SW shall disable the sign-out entry of the Account section<br>The SW shall offer no entry to S12 on S10 (Live Mode)<br>The SW shall keep the Supabase Auth session unchanged |
| Input Data | State | Auth state = signed in<br>Session state = PRECHECK before the event |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | 1 Auth session |
| Output Data | State | Session state = LIVE<br>Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) with 0 entries to S12; the sign-out entry unavailable until the session leaves LIVE state |
| | Data | 1 Auth session kept; 0 sign-outs |
| Acceptance Criteria | | 1. While a session is in LIVE state the SW shall offer 0 entries to S12 on S10 and the sign-out entry shall be unavailable (0 sign-outs possible).<br>2. The device shall still hold 1 Auth session during the LIVE session.<br>3. After the session leaves LIVE state the sign-out entry shall be available again. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái phiên LIVE đọc được qua IF-SYNC-SESSION-STATE; S10 không có lối vào S12 (giả định như Q13) |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>S10: Live Mode<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/A3: đăng xuất không khả dụng khi có phiên đang LIVE (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SYNC-SESSION-STATE |

#### 3.2.6.4 Exception Scenario
##### 3.2.6.4.1 Complete the Sign-Out on the Device When the Session Cannot Be Revoked

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_006_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the sign-out dialog is displayed <br>AND the session revocation cannot be completed |
| | When | The user selects "Đăng xuất" with the option "Giữ dữ liệu trên máy" selected |
| | Then | The SW shall delete the Supabase Auth session from the device<br>The SW shall delete the cached Pro entitlement of the account from the device<br>The SW shall keep the records of the account on the device and hide them<br>The SW shall display S02<br>The SW shall not keep the user signed in because the revocation failed |
| Input Data | State | Auth state = signed in<br>Dialog option = "Giữ dữ liệu trên máy" (default) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the dialog "Đăng xuất?" displayed |
| | Data | Network unavailable or Supabase Auth failing; 1 Auth session stored |
| Output Data | State | Auth state = signed out<br>Mode = SIGNED_OUT |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) |
| | Data | 0 Auth sessions on the device although the revocation request failed or was not sent; 0 records of the account deleted |
| Acceptance Criteria | | 1. The device shall hold 0 Auth sessions after the sign-out although the revocation request failed or was not sent.<br>2. S02 shall be displayed after the sign-out (the user is kept signed in 0 times).<br>3. The SW shall delete 0 records of the account when the option "Giữ dữ liệu trên máy" is selected. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — xóa phiên và bộ nhớ đệm là thao tác cục bộ; phiên phía máy chủ không thu hồi được sẽ tự hết hạn theo cấu hình Supabase (kiến thức nền, chưa đối chiếu tài liệu chính thức) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>FR-PAY-002: Entitlement được cache offline tối đa 7 ngày<br>PROP-01/A3: đăng xuất cục bộ luôn thành công kể cả offline; lỗi thu hồi phiên không giữ người dùng ở trạng thái đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB, IF-NETWORK-STATE |

### 3.2.7 AccountAuth – View the Account Section in S12
ID: LD_AccountAuth_UC_007<br>
Description: The SW shall show the "Tài khoản" section as the first section of S12 with the email address or the sign-in method, the current plan and the account entries to a signed-in user, and the text "Bạn đang dùng chế độ khách" with the button "Đăng nhập" to a guest.

#### 3.2.7.1 Main Scenario
##### 3.2.7.1.1 Show the Account Section to a Signed-In User

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_007_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in |
| | When | The user opens S12 |
| | Then | The SW shall display the section "Tài khoản" as the first section of S12<br>The SW shall display the email address of the account or the sign-in method (email one-time code or Google)<br>The SW shall display the current plan: Free or Pro<br>The SW shall display 4 entries in the section: sign out (opens the dialog "Đăng xuất?"), "Xóa tài khoản", "Xin xóa tài khoản qua web" and the entry to manage the consent items |
| Input Data | State | Auth state = signed in<br>Plan = Free or Pro |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) opened |
| | Data | 1 Auth session with the email address and the sign-in method; the plan read from the entitlement of BillingEntitlement |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | S12 shows the section "Tài khoản" first, with the identity line, the plan line and 4 entries |
| | Data | 0 records changed; 0 requests sent |
| Acceptance Criteria | | 1. S12 shall display the section "Tài khoản" as its first section.<br>2. The section shall display exactly 1 identity line (the email address of the account or the sign-in method) and exactly 1 plan line (Free or Pro).<br>3. The section shall contain exactly 4 entries: sign out, "Xóa tài khoản", "Xin xóa tài khoản qua web" and the entry to manage the consent items.<br>4. Selecting the sign-out entry shall open the dialog titled "Đăng xuất?". |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — email và phương thức đọc từ phiên Auth trên máy; gói đọc từ bộ nhớ đệm quyền lợi (BillingEntitlement) |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>BR-003: Quota (Free/Pro)<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/A3: mục "Tài khoản" của S12: email hoặc phương thức đăng nhập, gói, đăng xuất, xóa tài khoản, quản lý đồng ý (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH, IF-LOCALDB |

⚠️ Not yet confirmed (Q34): Then/Output UI — PROP-01/A3 liệt kê bốn mục của mục "Tài khoản" nhưng không nêu nhãn của mục đăng xuất và mục quản lý đồng ý; PROP-01/A4 cho đặt liên kết "Xin xóa tài khoản qua web" ở mục "Dữ liệu của tôi" hoặc mục "Tài khoản": chọn mục "Tài khoản", cùng chỗ với "Xóa tài khoản"; người chưa đăng nhập không thấy liên kết trong app nhưng vẫn tới được trang web công khai; vị trí và thứ tự các mục trong S12 do AppSettings quyết định (ASSUMPTION A-F01-040, Q-beh-F01-20).

#### 3.2.7.2 Alternate Scenario
##### 3.2.7.2.1 Show the Guest Section in S12

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_007_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) |
| | When | The guest opens S12 |
| | Then | The SW shall display the section "Tài khoản" as the first section of S12<br>The SW shall display the text "Bạn đang dùng chế độ khách" and the button "Đăng nhập" in the section<br>The SW shall display the plan Free<br>The SW shall display no sign-out entry, no "Xóa tài khoản" entry and no "Xin xóa tài khoản qua web" entry |
| Input Data | State | Auth state = guest mode (no Auth session)<br>Plan = Free |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) opened |
| | Data | 0 Auth sessions |
| Output Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | S12 shows the section "Tài khoản" first, with the text "Bạn đang dùng chế độ khách", the button "Đăng nhập" and the plan Free; 0 account entries |
| | Data | 0 records changed; 0 requests sent |
| Acceptance Criteria | | 1. The section "Tài khoản" shall be the first section of S12 and shall show the text "Bạn đang dùng chế độ khách" and exactly 1 button "Đăng nhập".<br>2. The plan shown shall be Free.<br>3. The section shall show 0 sign-out entries, 0 "Xóa tài khoản" entries and 0 "Xin xóa tài khoản qua web" entries. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái khách đọc từ cờ cục bộ; không cần mạng |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>BR-003: Quota (Free/Pro)<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/A3: mục S12 cho khách: "Bạn đang dùng chế độ khách" và nút "Đăng nhập", gói Free (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.2.7.2.2 Go to Sign-In From the Guest Section and Remember S12 to Return To

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_007_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the account section is displayed |
| | When | The guest selects "Đăng nhập" in the section "Tài khoản" |
| | Then | The SW shall display S02<br>The SW shall keep S12 as the screen to return to after a successful sign-in |
| Input Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Tài khoản" with the button "Đăng nhập" |
| | Data | 0 Auth sessions |
| Output Data | State | Auth state = guest mode (no Auth session), sign-in in progress |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập); the screen to return to = S12 |
| | Data | 1 screen to return to kept in memory; 0 Auth sessions yet |
| Acceptance Criteria | | 1. S02 shall be displayed once "Đăng nhập" is selected.<br>2. After a successful sign-in the SW shall display S12 once the sign-in steps (consent screen if needed, merge dialog if needed) are done. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_007_SC_ALTERNATE_001 (State) — the account section is displayed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — màn hình cần quay lại được giữ trong bộ nhớ; không cần mạng để mở S02 |
| Source reference | | FR-ACC-001: Đăng nhập bằng email OTP hoặc Google qua Supabase Auth<br>S02: Đăng nhập<br>PROP-01/A3: khách chạm "Đăng nhập" ở mục Tài khoản thì sau đăng nhập quay lại S12 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

#### 3.2.7.3 Edge Scenario
None. Nguồn không nêu ngưỡng nào cho mục Tài khoản; số mục và nhãn xem Q34.

#### 3.2.7.4 Exception Scenario
None. Đã rà lần lượt: SW (mục chỉ đọc trạng thái cục bộ, không có thao tác lỗi riêng); trạng thái (S12 không mở được khi phiên LIVE, xem LD_AccountAuth_UC_006_SC_EDGE_002); dịch vụ ngoài (không gọi mạng); phần cứng (không dùng).

### 3.2.8 AccountAuth – Open the Web Page to Request Account Deletion
ID: LD_AccountAuth_UC_008<br>
Description: The SW shall open the web page to request account deletion at the address ACCOUNT_DELETION_URL in the browser of the device when the user selects "Xin xóa tài khoản qua web", and shall state the content that the page must provide.

#### 3.2.8.1 Main Scenario
##### 3.2.8.1.1 Open the Deletion-Request Web Page in the Browser

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_008_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the account section is displayed <br>AND The device is online |
| | When | The user selects "Xin xóa tài khoản qua web" |
| | Then | The SW shall open the address ACCOUNT_DELETION_URL in the browser of the device<br>The SW shall send no account-deletion request itself<br>The SW shall keep the user signed in and keep all data of the account on the device |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Tài khoản" with the entry "Xin xóa tài khoản qua web" |
| | Data | ACCOUNT_DELETION_URL = the address supplied by the project owner before release; network available |
| Output Data | State | Auth state = signed in<br>Account = active |
| | Audio | Any |
| | UI | The browser of the device shows the web page at ACCOUNT_DELETION_URL; the app stays in the background on S12 |
| | Data | 1 browser open request with the address ACCOUNT_DELETION_URL; 0 deletion requests sent by the app; 0 records deleted |
| Acceptance Criteria | | 1. The SW shall ask the browser to open exactly 1 address, ACCOUNT_DELETION_URL, per selection.<br>2. The SW shall send 0 deletion requests (IF-ACCOUNT-DELETE) and delete 0 records on the device.<br>3. The user shall remain signed in (1 Auth session) when the user returns to the app. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_007_SC_MAIN_001 (State) — the account section is displayed |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android mở một địa chỉ web bằng trình duyệt của máy (kiến thức nền); địa chỉ là tham số ACCOUNT_DELETION_URL do chủ dự án cung cấp trước khi phát hành (xem Q35) |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/A4: liên kết "Xin xóa tài khoản qua web" mở trang web xin xóa tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-BROWSER, IF-NETWORK-STATE |

Business Rule: Liên kết nằm trong mục "Tài khoản" (xem Q34); app chỉ mở trang web, không tự gửi yêu cầu xóa; xóa ngay trong app vẫn là LD_AccountAuth_UC_003_SC_MAIN_001. Địa chỉ trang là tham số ACCOUNT_DELETION_URL do chủ dự án cung cấp trước khi phát hành, không chặn việc.

#### 3.2.8.2 Alternate Scenario
##### 3.2.8.2.1 Check the Content of the Deletion-Request Web Page

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_008_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the deletion-request web page is published |
| | When | A reviewer opens the web page at ACCOUNT_DELETION_URL without signing in to the app |
| | Then | The web page shall state the name of the app<br>The web page shall explain how to request the deletion of the account<br>The web page shall list the data that is deleted<br>The web page shall state that the data of the account on the server is removed within 30 days after the request<br>The web page shall explain that the request is verified by email through the mailbox DELETION_REQUEST_EMAIL |
| Input Data | State | Web page = published |
| | Audio | Any |
| | UI | The web page at ACCOUNT_DELETION_URL opened in a browser |
| | Data | ACCOUNT_DELETION_URL and DELETION_REQUEST_EMAIL supplied by the project owner before release |
| Output Data | State | Web page = published |
| | Audio | Any |
| | UI | The page shows 5 content items: the app name, how to request the deletion, the data that is deleted, the period of at most 30 days, and the email verification step |
| | Data | 5 content items present; 0 statements that the deletion process has been legally reviewed or complies with the law |
| Acceptance Criteria | | 1. The page shall contain all 5 content items: the app name, how to request the deletion, the data that is deleted, the period of at most 30 days (FR-ACC-002) and the email verification step.<br>2. The page shall be reachable without signing in to the app (0 sign-in prompts).<br>3. The page shall contain 0 statements that the deletion process has been legally reviewed or complies with the law. |
| Verification | | Inspection |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — điều kiện hiện hành của Google Play về xóa tài khoản và việc khai liên kết trong biểu mẫu Data safety chưa được kiểm chứng trong lần này (xem Q35); nội dung trang là FEASIBLE (trang web tĩnh do chủ dự án dựng) |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>PROP-01/A4: yêu cầu về nội dung trang web xin xóa tài khoản (sản phẩm ngoài app) (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-DELETION-WEB |

⚠️ Not yet confirmed (Q35): Then/Input Data — PROP-01/A4 chốt nội dung của trang web nhưng địa chỉ trang (tham số ACCOUNT_DELETION_URL) và hộp thư nhận yêu cầu (tham số DELETION_REQUEST_EMAIL) do chủ dự án cung cấp trước khi phát hành, không chặn việc (Q-spec-F01-20, Q-spec-F01-21); điều kiện hiện hành của Google Play về xóa tài khoản và việc khai liên kết trong biểu mẫu Data safety chưa kiểm chứng (UNKNOWN, Q-spec-F01-22); cách xác minh yêu cầu bằng email là giả định (ASSUMPTION A-F01-043, Q-spec-F01-20, Q-spec-F01-21, Q-spec-F01-22).

Business Rule: Trang web là sản phẩm ngoài app (EXT-DELETION-WEB, IF-DELETION-WEB); SRS này chỉ yêu cầu nội dung của trang và kiểm bằng Inspection. Việc khai liên kết trang trong biểu mẫu Data safety của Google Play là việc phát hành, không phải hành vi phần mềm (Out of Scope, mục 2.2). Không khẳng định "tuân thủ pháp luật" hay "đã rà soát pháp lý" (PD-05).

#### 3.2.8.3 Edge Scenario
None. Nguồn không nêu ngưỡng nào cho việc mở trang web xin xóa tài khoản.

#### 3.2.8.4 Exception Scenario
##### 3.2.8.4.1 Report That the Web Page Cannot Be Opened

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AccountAuth_UC_008_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the account section is displayed <br>AND the web page cannot be opened |
| | When | The user selects "Xin xóa tài khoản qua web" |
| | Then | The SW shall display 1 message stating that the web page cannot be opened and suggesting to try again with a network connection<br>The SW shall keep the app running on S12 without closing it<br>The SW shall keep the user signed in and keep all data of the account |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Tài khoản" with the entry "Xin xóa tài khoản qua web" |
| | Data | Network unavailable, or no application able to open a web address |
| Output Data | State | Auth state = signed in<br>Account = active |
| | Audio | Any |
| | UI | S12 shows 1 message that the web page cannot be opened; the entry "Xin xóa tài khoản qua web" stays available |
| | Data | 0 pages opened; 0 deletion requests; 0 records deleted |
| Acceptance Criteria | | 1. The SW shall display exactly 1 message that the web page cannot be opened.<br>2. The app shall keep running on S12 (0 crashes).<br>3. The entry "Xin xóa tài khoản qua web" shall remain available for a retry. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_AccountAuth_UC_007_SC_MAIN_001 (State) — the account section is displayed |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — ứng dụng kiểm tra trạng thái mạng trước khi mở và bắt lỗi khi không có ứng dụng mở được địa chỉ web (kiến thức nền) |
| Source reference | | FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày<br>PROP-01/A4: không có mạng thì thông báo, không crash (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-BROWSER, IF-NETWORK-STATE |

## 3.3 ConsentPrivacy
Description: Màn hình đồng ý riêng (không gộp với điều khoản chung) với ba mục (a) xử lý giọng nói trên thiết bị, (b) lưu transcript, (c) telemetry ẩn danh, hiện sau đăng nhập hoặc, ở chế độ khách, trước lần dùng micro đầu tiên (quyết định của khách chỉ lưu cục bộ); rút lại được từng mục trong S12; chế độ riêng tư mặc định BẬT; thông báo xử lý dữ liệu. Nội dung pháp lý của thông báo là `UNKNOWN` (PD-05); function này chỉ mô tả hành vi quan sát được.

### 3.3.1 ConsentPrivacy – Record Consent Choices
ID: LD_ConsentPrivacy_UC_001<br>
Description: The SW shall show a separate consent screen with the three consent items (a), (b) and (c) after sign-in, or to a guest before the first use of the microphone, and shall record the user's choice for each item independently.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Show the Separate Consent Screen After Sign-In

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the account has no stored consent decision |
| | When | The sign-in screen closes after a successful sign-in |
| | Then | The SW shall display the consent screen as a screen separate from the general terms<br>The SW shall display the 3 consent items (a), (b) and (c), each with its own switch<br>The SW shall display each of the 3 switches as not granted<br>The SW shall display an entry to open the data-processing notice<br>The SW shall not display S03 until the user confirms the consent choices |
| Input Data | State | Auth state = signed in<br>Consent decision = none |
| | Audio | Any |
| | UI | S02 (Đăng nhập) closes |
| | Data | 1 account without a consent record |
| Output Data | State | Mode = CONSENT_PENDING |
| | Audio | Any |
| | UI | Consent screen with 3 items: "Xử lý giọng nói trên thiết bị", "Lưu transcript", "Telemetry ẩn danh"; 3 switches, all off; 1 entry to the data-processing notice; the general terms are not shown on this screen |
| | Data | 0 consent records stored yet |
| Acceptance Criteria | | 1. The consent screen shall be separate from the general terms and shall show exactly 3 items, one switch per item.<br>2. The switches of items (b) and (c) shall be off when the screen is displayed (default off).<br>3. The switch of item (a) shall be off when the screen is displayed, so that every item requires the user's own action.<br>4. The consent screen shall show 1 entry to the data-processing notice.<br>5. S03 shall be displayed 0 times before the user confirms. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002; LD_AccountAuth_UC_001_SC_MAIN_003 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — màn hình giao diện thuần túy; trạng thái đồng ý đọc từ cơ sở dữ liệu cục bộ |
| Source reference | | FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; (a) xử lý giọng nói trên thiết bị; (b) lưu transcript — mặc định TẮT; (c) telemetry ẩn danh — mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>G9: Thiếu bảo mật/quyền riêng tư |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q9): Then/Output UI — SRS nguồn không gán mã S cho màn hình đồng ý và không nêu thời điểm hiển thị; giả định hiển thị ngay sau đăng nhập khi tài khoản chưa có quyết định, trước S03. Nguồn chỉ nêu mặc định TẮT cho (b) và (c); giả định (a) cũng ở trạng thái chưa đồng ý để người dùng tự bật, và việc có thể tiếp tục khi chưa bật (a) (chặn ở bước tiền kiểm, xem LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002). Mục vào thông báo xử lý dữ liệu đặt ở màn hình này và ở S12 (ASSUMPTION A-F01-009, Q-spec-F01-06).

Business Rule: Màn hình đồng ý tách khỏi điều khoản chung và mỗi mục tách riêng để từng mục rút lại được (FR-ACC-003). Không viết ở đây nội dung pháp lý của lời đồng ý: nội dung đó là `UNKNOWN` (xem LD_ConsentPrivacy_UC_004_SC_MAIN_001).

##### 3.3.1.1.2 Record the Consent Choices

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the consent screen is displayed |
| | When | The user confirms the consent choices with only the switch of item (a) turned on |
| | Then | The SW shall record the consent for voice processing on the device as granted<br>The SW shall record the consent for transcript storage as not granted<br>The SW shall record the consent for anonymous telemetry as not granted<br>The SW shall save the decision on the device with the decision time of each item<br>The SW shall display S03, or the screen from which the sign-in was started (the sign-in gate or the Account section of S12) |
| Input Data | State | Mode = CONSENT_PENDING |
| | Audio | Any |
| | UI | Consent screen with switch (a) on, switches (b) and (c) off |
| | Data | 3 switch positions: (a) on, (b) off, (c) off |
| Output Data | State | Mode = SIGNED_IN |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên), or the screen from which the sign-in was started |
| | Data | 3 consent records stored on the device: (a) = granted, (b) = not granted, (c) = not granted, each with its decision time; the records are marked pending upload |
| Acceptance Criteria | | 1. The SW shall store exactly 3 consent records, one per item (a), (b) and (c), after the confirmation.<br>2. The stored values shall be (a) granted, (b) not granted and (c) not granted, matching the 3 switch positions.<br>3. Turning on one switch shall change 0 other items.<br>4. The SW shall store 0 transcripts and queue 0 telemetry events while (b) and (c) are not granted.<br>5. S03, or the screen from which the sign-in was started, shall be displayed once the decision is saved. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi ba bản ghi vào Room; việc tải lên do đồng bộ offline-first đảm nhiệm |
| Source reference | | FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; rút lại được từng mục<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>BR-004: không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>PROP-01/A1: sau đăng nhập, quyết định chỉ ghi lên tài khoản khi người dùng xác nhận ở màn đồng ý của tài khoản; màn hình tiếp theo là màn hình đã mở đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q10): Output Data — §7.1 không có bảng hay cột nào lưu quyết định đồng ý, thời điểm quyết định, cờ onboarding hoặc ngành mặc định, và `users` chỉ có `id, email, display_name, locale, created_at`; giả định thêm một bản ghi đồng ý theo từng mục (mục, đã/chưa đồng ý, thời điểm) thuộc tài khoản; cấu trúc cụ thể do SWE.2 quyết định (ASSUMPTION A-F01-010, Q-spec-F01-07).

Business Rule: Mỗi mục là một quyết định độc lập; lưu cục bộ trước rồi đồng bộ (§7.2). Mục (b) và (c) luôn bắt đầu ở trạng thái chưa đồng ý (FR-ACC-003). Đã chốt (PROP-01/A1): màn hình tiếp theo là S03 hoặc màn hình đã mở đăng nhập (cổng đăng nhập hoặc mục Tài khoản); hộp thoại gộp dữ liệu (LD_AccountAuth_UC_005_SC_ALTERNATE_001) hiện sau bước này.

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Restore the Stored Consent Decision

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND the account has a stored consent decision |
| | When | The sign-in screen closes after a successful sign-in |
| | Then | The SW shall restore the stored value of each of the 3 consent items on the device<br>The SW shall not display the consent screen<br>The SW shall display S03, or the screen from which the sign-in was started (the sign-in gate or the Account section of S12) |
| Input Data | State | Auth state = signed in<br>Consent decision = stored on the server |
| | Audio | Any |
| | UI | S02 (Đăng nhập) closes |
| | Data | Server consent records: (a) = granted, (b) = granted, (c) = not granted |
| Output Data | State | Mode = SIGNED_IN |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên), or the screen from which the sign-in was started; consent screen not displayed |
| | Data | 3 consent records on the device: (a) = granted, (b) = granted, (c) = not granted |
| Acceptance Criteria | | 1. The device shall hold the same 3 values as the server after sign-in: (a) granted, (b) granted, (c) not granted.<br>2. The consent screen shall be displayed 0 times.<br>3. S03, or the screen from which the sign-in was started, shall be displayed after the values are restored. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tải bản ghi đồng ý về qua đồng bộ sau đăng nhập; có mạng vì đăng nhập đã cần mạng |
| Source reference | | FR-ACC-003: rút lại được từng mục; (b) và (c) mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: quyết định của tài khoản thắng; màn hình tiếp theo là màn hình đã mở đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-SYNC, IF-LOCALDB |

Business Rule: Khi tài khoản đã có quyết định đồng ý, quyết định của tài khoản thắng: quyết định khách đã lưu trên máy không được dùng để thay thế hay ghi đè (PROP-01/A1); quyết định của khách vẫn ở lại với chủ "khách".

##### 3.3.1.2.2 Show the Consent Screen to a Guest Before the First Use of the Microphone

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the guest has no stored consent decision |
| | When | The guest starts a feature that uses the microphone for the first time |
| | Then | The SW shall display the consent screen as a screen separate from the general terms<br>The SW shall display the 3 consent items (a), (b) and (c), each with its own switch<br>The SW shall display each of the 3 switches as not granted<br>The SW shall not turn on the microphone or start the ASR engine until the guest confirms the consent choices |
| Input Data | State | Auth state = guest mode (no Auth session)<br>Consent decision = none |
| | Audio | Microphone not yet turned on |
| | UI | A feature that uses the microphone is started (for example the pre-live check) |
| | Data | 0 consent records without an owner on the device |
| Output Data | State | Mode = GUEST, consent screen displayed |
| | Audio | Microphone off; ASR engine not started |
| | UI | Consent screen with 3 items: "Xử lý giọng nói trên thiết bị", "Lưu transcript", "Telemetry ẩn danh"; 3 switches, all off; 1 entry to the data-processing notice; the general terms are not shown on this screen |
| | Data | 0 consent records stored yet; 0 requests sent to any server |
| Acceptance Criteria | | 1. The consent screen shall be displayed 1 time before the first microphone use of the guest, separate from the general terms, with exactly 3 items and 1 switch per item, all 3 off.<br>2. The microphone shall stay off and the ASR engine shall be started 0 times until the guest confirms the consent choices.<br>3. The SW shall send 0 requests to any server when the consent screen is displayed. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — màn hình giao diện thuần túy; trạng thái đồng ý của khách đọc từ cơ sở dữ liệu cục bộ |
| Source reference | | FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; (a) xử lý giọng nói trên thiết bị; (b) lưu transcript — mặc định TẮT; (c) telemetry ẩn danh — mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: màn đồng ý riêng vẫn hiện trước lần dùng micro đầu tiên của khách (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

Đã chốt (PROP-01/A1): màn hình đồng ý riêng (FR-ACC-003) vẫn hiện cho khách trước lần dùng micro đầu tiên; quyết định chỉ lưu cục bộ, không gì gửi lên máy chủ.

##### 3.3.1.2.3 Record the Consent Choices of a Guest on the Device Only

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the consent screen is displayed |
| | When | The guest confirms the consent choices with only the switch of item (a) turned on |
| | Then | The SW shall record the consent for voice processing on the device as granted<br>The SW shall record the consent for transcript storage as not granted<br>The SW shall record the consent for anonymous telemetry as not granted<br>The SW shall save the decision on the device with the decision time of each item and without an account owner<br>The SW shall mark no consent record as pending upload and send no request to any server<br>The SW shall continue with the feature that was waiting for the decision |
| Input Data | State | Mode = GUEST, consent screen displayed |
| | Audio | Any |
| | UI | Consent screen with switch (a) on, switches (b) and (c) off |
| | Data | 3 switch positions: (a) on, (b) off, (c) off |
| Output Data | State | Mode = GUEST |
| | Audio | Any |
| | UI | Consent screen closed; the feature that was waiting for the decision continues |
| | Data | 3 consent records stored on the device without an account owner: (a) = granted, (b) = not granted, (c) = not granted, each with its decision time; 0 records marked pending upload; 0 requests sent |
| Acceptance Criteria | | 1. The SW shall store exactly 3 consent records without an account owner after the confirmation, matching the 3 switch positions.<br>2. The SW shall mark 0 consent records as pending upload and send 0 requests to any server.<br>3. The feature that was waiting shall continue once the decision is saved. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account); LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002 (State) — the consent screen is displayed |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi ba bản ghi không chủ vào Room; không có việc tải lên |
| Source reference | | FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; rút lại được từng mục<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>BR-004: không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>PROP-01/A1: quyết định của khách lưu cục bộ, không gì gửi lên máy chủ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q36): Then/Output Data — PROP-01/A1 chốt màn đồng ý của khách hiện trước lần dùng micro đầu tiên và quyết định lưu cục bộ, không gì gửi lên máy chủ; giả định bản ghi đồng ý của khách không có chủ tài khoản và không bị đánh dấu chờ tải lên, quyết định của khách không được chép sang tài khoản khi khách đăng nhập (xem LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004) và ở lại với chủ "khách"; rút lại ở S12 áp dụng như nhau cho khách (ASSUMPTION A-F01-032, Q-beh-F01-19).

##### 3.3.1.2.4 Show the Account Consent Screen Without Carrying Over the Decision of the Guest

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the account has no stored consent decision <br>AND the guest has a stored consent decision |
| | When | The sign-in screen closes after a successful sign-in |
| | Then | The SW shall display the consent screen as a screen separate from the general terms<br>The SW shall display each of the 3 switches as not granted<br>The SW shall keep the consent records of the guest unchanged and without an account owner<br>The SW shall create no consent record of the account until the user confirms the consent choices |
| Input Data | State | Auth state = signed in<br>Consent decision of the account = none<br>Consent decision of the guest = stored |
| | Audio | Any |
| | UI | S02 (Đăng nhập) closes |
| | Data | 1 account without a consent record; 3 consent records without an owner on the device: (a) = granted, (b) = not granted, (c) = not granted |
| Output Data | State | Mode = CONSENT_PENDING |
| | Audio | Any |
| | UI | Consent screen with 3 items; 3 switches, all off (the values of the guest are not copied); 1 entry to the data-processing notice |
| | Data | 0 consent records of the account stored yet; the 3 consent records of the guest unchanged |
| Acceptance Criteria | | 1. The 3 switches shall be off when the consent screen is displayed, although the guest granted (a): 0 values copied from the decision of the guest.<br>2. The device shall still hold the 3 consent records of the guest, unchanged and without an account owner.<br>3. The device shall hold 0 consent records of the account until the user confirms the consent choices.<br>4. No screen other than the consent screen shall be displayed (0 other screens) before the user confirms. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in; LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 (State) — the guest has a stored consent decision |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hai nhóm bản ghi đồng ý (của khách và của tài khoản) khác chủ nên không lẫn nhau trong Room |
| Source reference | | FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; (b) lưu transcript — mặc định TẮT; (c) telemetry ẩn danh — mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: quyết định chỉ ghi lên tài khoản khi người dùng xác nhận ở màn đồng ý của tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

#### 3.3.1.3 Edge Scenario
None. Mỗi mục đồng ý là công tắc nhị phân (đã/chưa đồng ý), nguồn không nêu ngưỡng hay giá trị biên nào.

#### 3.3.1.4 Exception Scenario
None. Đã rà lần lượt: SW (ghi ba bản ghi vào Room là thao tác cục bộ; lỗi ghi Room là lỗi hạ tầng chung, không có hành vi riêng của function); trạng thái (màn hình đồng ý hiện sau đăng nhập hoặc, ở chế độ khách, trước lần dùng micro đầu tiên); dịch vụ ngoài (lưu cục bộ trước, đồng bộ sau nên không phụ thuộc mạng; lỗi đồng bộ xem LD_UserDataSync_UC_001_SC_EXCEPTION_001); phần cứng (không dùng).

### 3.3.2 ConsentPrivacy – Withdraw a Consent Item
ID: LD_ConsentPrivacy_UC_002<br>
Description: The SW shall let the user withdraw each consent item separately in S12 and shall stop the processing that the item allowed.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Withdraw the Transcript Storage Consent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND the consent for transcript storage is granted <br>AND stored transcripts exist on the device |
| | When | The user turns off the switch of consent item (b) |
| | Then | The SW shall record the consent for transcript storage as not granted<br>The SW shall delete all stored transcripts from the device<br>The SW shall store no transcript in later sessions |
| Input Data | State | Auth state = signed in or guest mode<br>Consent (b) = granted<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (b) on |
| | Data | 2 stored transcripts on the device |
| Output Data | State | Consent (b) = not granted |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (b) off |
| | Data | Consent (b) = not granted with its decision time; stored transcripts = 0 (the 2 transcripts deleted) |
| Acceptance Criteria | | 1. The device shall hold 0 transcripts after the withdrawal (2 deleted of 2).<br>2. Consent (b) shall be recorded as not granted and S12 shall show switch (b) off.<br>3. The withdrawal shall change 0 other consent items and delete 0 violation events.<br>4. A session that runs after the withdrawal shall store 0 transcripts. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_002; LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001; LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa các hàng transcript trong Room là thao tác cục bộ |
| Source reference | | FR-ACC-003: rút lại được từng mục; (b) lưu transcript — mặc định TẮT<br>BR-004: không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: rút lại đồng ý áp dụng như nhau cho khách, chỉ ghi cục bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q11): Then — SRS nguồn nói "rút lại được từng mục" nhưng không nêu hậu quả với transcript đã lưu; giả định rút lại (b) xóa ngay mọi transcript đang lưu trên thiết bị (không chờ hết 30 ngày) vì lý do lưu đã mất (ASSUMPTION A-F01-011, Q-beh-F01-04).

Business Rule: Rút lại (b) có hiệu lực ngay cho cả dữ liệu đã lưu và phiên sau; sự kiện vi phạm không phải transcript nên được giữ (FR-SET-002). Quy tắc này áp dụng như nhau cho khách và cho người đã đăng nhập; ở chế độ khách việc rút lại chỉ ghi cục bộ (Đã chốt, PROP-01/A1).

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Withdraw the Anonymous Telemetry Consent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND the consent for anonymous telemetry is granted <br>AND queued telemetry events exist |
| | When | The user turns off the switch of consent item (c) |
| | Then | The SW shall record the consent for anonymous telemetry as not granted<br>The SW shall discard all queued telemetry events<br>The SW shall delete the anonymous install identifier<br>The SW shall send no telemetry event after the withdrawal |
| Input Data | State | Auth state = signed in or guest mode<br>Consent (c) = granted<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (c) on |
| | Data | 5 queued telemetry events; 1 anonymous install identifier |
| Output Data | State | Consent (c) = not granted |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (c) off |
| | Data | Consent (c) = not granted with its decision time; queued telemetry events = 0 (5 discarded); anonymous install identifier = 0 stored |
| Acceptance Criteria | | 1. The queue shall hold 0 telemetry events after the withdrawal (5 discarded of 5).<br>2. The device shall hold 0 anonymous install identifiers after the withdrawal.<br>3. The SW shall send 0 telemetry events after the withdrawal, in this and every later session, until (c) is granted again.<br>4. Consent (c) shall be recorded as not granted and S12 shall show switch (c) off. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_002; LD_UserDataSync_UC_003_SC_MAIN_001; LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hàng đợi và mã định danh cài đặt nằm trên thiết bị; xóa là thao tác cục bộ |
| Source reference | | FR-ACC-003: rút lại được từng mục; (c) telemetry ẩn danh — mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>§12: telemetry ẩn danh opt-in<br>PROP-01/A1: rút lại đồng ý áp dụng như nhau cho khách, chỉ ghi cục bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB, IF-TELEMETRY-EVENT |

⚠️ Not yet confirmed (Q12): Then/Output — giả định rút lại (c) hủy hàng đợi chưa gửi và xóa mã định danh cài đặt ẩn danh; dữ liệu ẩn danh đã gửi trước đó không thể gỡ vì không gắn với tài khoản; hiệu lực pháp lý của việc rút lại với dữ liệu đã gửi là `UNKNOWN` (PD-05) (ASSUMPTION A-F01-012, Q-beh-F01-05).

##### 3.3.2.2.2 Withdraw the Voice Processing Consent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND the consent for voice processing on the device is granted |
| | When | The user turns off the switch of consent item (a) |
| | Then | The SW shall record the consent for voice processing on the device as not granted<br>The SW shall start no ASR engine in later sessions<br>The SW shall keep the sessions, scripts and other data of the current owner (the signed-in account or the guest) |
| Input Data | State | Auth state = signed in or guest mode<br>Consent (a) = granted<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (a) on |
| | Data | 3 sessions with scripts on the device |
| Output Data | State | Consent (a) = not granted |
| | Audio | ASR engine start permitted = no |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), switch (a) off |
| | Data | Consent (a) = not granted with its decision time; 3 sessions remain on the device |
| Acceptance Criteria | | 1. The SW shall start 0 ASR engines in sessions started after the withdrawal, until (a) is granted again.<br>2. Consent (a) shall be recorded as not granted and S12 shall show switch (a) off.<br>3. The device shall still hold 3 of 3 sessions after the withdrawal. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_002; LD_LivePrecheck_UC_002_SC_MAIN_001; LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cổng trạng thái đồng ý đọc được trước khi khởi động ASR |
| Source reference | | FR-ACC-003: rút lại được từng mục; (a) xử lý giọng nói trên thiết bị<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/A1: rút lại đồng ý áp dụng như nhau cho khách, chỉ ghi cục bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE, IF-ASR-CONTROL |

⚠️ Not yet confirmed (Q13): Then — giả định S12 không mở được khi phiên đang LIVE nên rút lại (a) không xảy ra giữa phiên; khi (a) chưa đồng ý thì ASR không khởi động và lời nhắc đồng ý lại thuộc bước tiền kiểm (function LivePrecheck/LiveSessionLifecycle), không thuộc function này (ASSUMPTION A-F01-013, Q-beh-F01-06).

#### 3.3.2.3 Edge Scenario
None. Mỗi công tắc nhị phân; nguồn không nêu ngưỡng thời gian hay số lượng nào cho việc rút lại.

#### 3.3.2.4 Exception Scenario
None. Đã rà lần lượt: SW (rút lại chỉ ghi và xóa dữ liệu cục bộ); trạng thái (S12 không mở được khi phiên LIVE, xem Q13); dịch vụ ngoài (không gọi mạng; đồng bộ bản ghi đồng ý xem LD_UserDataSync_UC_001_SC_EXCEPTION_001); phần cứng (không dùng).

### 3.3.3 ConsentPrivacy – Apply Privacy Mode to Live Data
ID: LD_ConsentPrivacy_UC_003<br>
Description: The SW shall apply the privacy mode (default ON) and the consent for transcript storage to the data of a LIVE session so that no audio is ever stored and a transcript is stored only on the device when both conditions allow it.

#### 3.3.3.1 Main Scenario
##### 3.3.3.1.1 Store Only Violation Events While the Privacy Mode Is ON

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The privacy mode is ON <br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The live engine reports a violation of the term "trị dứt điểm" in the ASR text |
| | Then | The SW shall store one violation event holding the term, the time in seconds and the severity 3<br>The SW shall store no audio<br>The SW shall store no transcript |
| Input Data | State | Session state = LIVE<br>Privacy mode = ON |
| | Audio | Speech containing "trị dứt điểm" delivered to the ASR |
| | UI | Screen = S10 (Live Mode) |
| | Data | ASR final text containing "trị dứt điểm"; dictionary term severity 3 |
| Output Data | State | Session state = LIVE<br>Privacy mode = ON |
| | Audio | No audio stored; no audio file or recording created |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 violation event (term "trị dứt điểm", time in seconds, severity 3); stored transcripts = 0; stored audio files = 0 |
| Acceptance Criteria | | 1. The SW shall store exactly 1 violation event for the violation, containing the term, the time in seconds and severity 3.<br>2. The device shall hold 0 transcripts for the session after the violation.<br>3. The device shall hold 0 audio files for the session at any time.<br>4. The SW shall send 0 transcript bytes and 0 audio bytes to the server. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — sự kiện vi phạm đã có cấu trúc `violation_events`; chỉ cần không tạo hàng transcript và không ghi âm |
| Source reference | | FR-SET-002: Chế độ riêng tư mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ)<br>BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>§7.1 violation_events: id, session_id, term_id, severity, at_seconds, matched_text |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB, IF-ASR-TEXT |

⚠️ Not yet confirmed (Q14): Then/Output — SRS nguồn lưu `privacy_mode` theo phiên (§7.1 `live_sessions`) và cho phép tắt trong S12; giả định giá trị của phiên lấy từ cài đặt S12 lúc bắt đầu phiên, mặc định BẬT. Hai điều kiện lưu transcript (chế độ riêng tư TẮT và (b) đã đồng ý) là một cách đọc tổng hợp FR-SET-002, FR-ACC-003(b) và §7.2; câu "chỉ trên thiết bị" của §7.2 được hiểu là MVP không bao giờ tải transcript lên máy chủ, kể cả khi (b) bật (FR-RPT-002 là P2), nên BR-004 chỉ cấm gửi khi chưa có (b) vẫn được giữ nghiêm hơn (ASSUMPTION A-F01-014, Q-spec-F01-08).

Business Rule: Bản ghi sự kiện vi phạm do LiveGuardian tạo (xem LD_GuardianAlert_UC_001_SC_MAIN_001); scenario này cố định điều kiện quyền riêng tư của dữ liệu đó: chỉ cụm khớp, không có âm thanh, không có transcript.

#### 3.3.3.2 Alternate Scenario
##### 3.3.3.2.1 Store the Transcript on the Device When the Privacy Mode Is OFF and Consent (b) Is Granted

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The privacy mode is OFF <br>AND the consent for transcript storage is granted |
| | When | The ASR delivers a final text for the session |
| | Then | The SW shall store the final text in the transcript of the session on the device only<br>The SW shall store no audio<br>The SW shall send no transcript text to the server |
| Input Data | State | Session state = LIVE<br>Privacy mode = OFF<br>Consent (b) = granted |
| | Audio | Speech delivered to the ASR |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 ASR final text, for example "xin chào các bạn" |
| Output Data | State | Session state = LIVE<br>Privacy mode = OFF |
| | Audio | No audio stored |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 transcript segment "xin chào các bạn" stored on the device; transcript rows on the server = 0; stored audio files = 0 |
| Acceptance Criteria | | 1. The SW shall store exactly 1 transcript segment on the device for the 1 final text.<br>2. The SW shall send 0 requests carrying transcript text to the server.<br>3. The device shall hold 0 audio files for the session at any time. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_003_SC_MAIN_001; LD_ConsentPrivacy_UC_001_SC_MAIN_002; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — văn bản ASR đã có trong bộ nhớ khi chạy Live; chỉ ghi thêm một hàng cục bộ |
| Source reference | | FR-SET-002: Chế độ riêng tư mặc định BẬT: không lưu âm thanh, không lưu transcript<br>FR-ACC-003: (b) lưu transcript — mặc định TẮT<br>BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>§7.2: Transcript chỉ khi người dùng bật; tối đa 30 ngày; chỉ trên thiết bị |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB, IF-ASR-TEXT |

⚠️ Not yet confirmed (Q14): Then/Output Data — cách đọc điều kiện lưu transcript và việc không bao giờ tải transcript lên máy chủ trong MVP như ở LD_ConsentPrivacy_UC_003_SC_MAIN_001 (ASSUMPTION A-F01-014, Q-spec-F01-08).

#### 3.3.3.3 Edge Scenario
##### 3.3.3.3.1 Store No Transcript When the Privacy Mode Is OFF Without Consent (b)

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_003_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The privacy mode is OFF <br>AND the consent for transcript storage is not granted |
| | When | The ASR delivers a final text for the session |
| | Then | The SW shall store no transcript<br>The SW shall store no audio<br>The SW shall send no transcript text to the server |
| Input Data | State | Session state = LIVE<br>Privacy mode = OFF<br>Consent (b) = not granted |
| | Audio | Speech delivered to the ASR |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 ASR final text, for example "xin chào các bạn" |
| Output Data | State | Session state = LIVE<br>Privacy mode = OFF |
| | Audio | No audio stored |
| | UI | Screen = S10 (Live Mode) |
| | Data | stored transcript segments = 0; transcript rows on the server = 0; stored audio files = 0 |
| Acceptance Criteria | | 1. The device shall hold 0 transcript segments for the session after the final text.<br>2. The SW shall send 0 requests carrying transcript text to the server.<br>3. The device shall hold 0 audio files for the session at any time. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cổng đồng ý (b) đọc được tại thời điểm ghi |
| Source reference | | FR-ACC-003: (b) lưu transcript — mặc định TẮT<br>BR-004: không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>FR-SET-002: không lưu âm thanh, không lưu transcript |
| Interfaces | | IF-CONSENT-STATE, IF-LOCALDB, IF-ASR-TEXT |

Business Rule: Tắt chế độ riêng tư chưa đủ để lưu transcript; phải có thêm đồng ý riêng (b) (FR-ACC-003). Đây là ranh giới của hai điều kiện (xem Q14).

#### 3.3.3.4 Exception Scenario
None. Đã rà lần lượt: SW (cổng đồng ý đọc từ Room, không có luồng lỗi riêng); trạng thái (lỗi ASR, gián đoạn, checkpoint thuộc LiveSessionLifecycle); dịch vụ ngoài (không gọi mạng); phần cứng (không ghi âm nên không có lỗi lưu âm thanh).

### 3.3.4 ConsentPrivacy – View Data-Processing Notice
ID: LD_ConsentPrivacy_UC_004<br>
Description: The SW shall provide a data-processing notice screen reachable from S12 and the consent screen, together with separate switches to withdraw each consent item and, for a signed-in user, an entry to delete the account.

#### 3.3.4.1 Main Scenario
##### 3.3.4.1.1 Show the Data-Processing Notice From the Privacy Settings

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND the privacy settings screen is displayed |
| | When | The user selects the entry to open the data-processing notice |
| | Then | The SW shall display the data-processing notice screen<br>The SW shall keep the 3 consent switches and the "Xóa tài khoản" entry available on S12<br>The SW shall make no statement on the notice screen that the data processing has been legally reviewed or complies with the law |
| Input Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) |
| | Data | None |
| Output Data | State | Auth state = signed in |
| | Audio | Any |
| | UI | Data-processing notice screen displayed; S12 shows 3 consent switches (a), (b), (c), 1 privacy-mode switch and 1 "Xóa tài khoản" entry; the legal wording of the notice is `UNKNOWN` until a tier-1 source is verified |
| | Data | Notice text supplied by the project owner; 0 statements of legal review or compliance |
| Acceptance Criteria | | 1. S12 shall display 1 entry that opens the data-processing notice.<br>2. S12 shall display 3 consent switches, one per item (a), (b) and (c), and 1 "Xóa tài khoản" entry.<br>3. The notice screen shall contain 0 statements that the processing has been legally reviewed or complies with the law.<br>4. The legal wording of the notice shall not be written by the SW developer from memory; it shall be taken from a verified tier-1 source or remain `UNKNOWN`. |
| Verification | | Inspection |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_001; LD_ConsentPrivacy_UC_002_SC_MAIN_001; LD_AccountAuth_UC_003_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — nội dung pháp lý của thông báo xử lý dữ liệu theo PDPL 91/2025/QH15 và NĐ 356/2025/NĐ-CP chưa được xác minh từ nguồn bậc 1 (PD-05); phần hiển thị màn hình và các mục điều khiển là FEASIBLE |
| Source reference | | FR-ACC-003: rút lại được từng mục<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app<br>R3: PDPL 91/2025/QH15, NĐ 356/2025/NĐ-CP |
| Interfaces | | IF-CONSENT-STATE |

⚠️ Not yet confirmed (Q15): Then/Output UI — nội dung pháp lý cụ thể của thông báo (các điều khoản PDPL và NĐ 356/2025 áp dụng, thời hạn lưu giữ phải công bố, quyền của chủ thể dữ liệu) là `UNKNOWN`: agent tự tra nguồn bậc 1 ở bước sau, không tự viết (PD-05); chưa xác minh được việc dữ liệu giọng nói có là dữ liệu sinh trắc học theo PDPL hay không (`UNKNOWN`); SRS nguồn không nêu vị trí của thông báo, giả định đặt ở màn hình đồng ý và ở S12 (ASSUMPTION A-F01-015, Q-spec-F01-09).

Business Rule: Chỉ mô tả yêu cầu quan sát được: có màn hình thông báo, rút lại được từng mục, xóa được tài khoản. Không khẳng định "tuân thủ pháp luật" hay "đã rà soát pháp lý" (PD-05, BR-005).

#### 3.3.4.2 Alternate Scenario
##### 3.3.4.2.1 Show the Data-Processing Notice to a Guest

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the privacy settings screen is displayed |
| | When | The guest selects the entry to open the data-processing notice |
| | Then | The SW shall display the data-processing notice screen<br>The SW shall keep the 3 consent switches available on S12<br>The SW shall display no "Xóa tài khoản" entry on S12<br>The SW shall make no statement on the notice screen that the data processing has been legally reviewed or complies with the law |
| Input Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) |
| | Data | None |
| Output Data | State | Auth state = guest mode (no Auth session) |
| | Audio | Any |
| | UI | Data-processing notice screen displayed; S12 shows 3 consent switches (a), (b), (c), 1 privacy-mode switch and 0 "Xóa tài khoản" entries; the legal wording of the notice is `UNKNOWN` until a tier-1 source is verified |
| | Data | Notice text supplied by the project owner; 0 statements of legal review or compliance |
| Acceptance Criteria | | 1. S12 shall display 1 entry that opens the data-processing notice to a guest.<br>2. S12 shall display 3 consent switches, one per item (a), (b) and (c), and 0 "Xóa tài khoản" entries to a guest.<br>3. The notice screen shall contain 0 statements that the processing has been legally reviewed or complies with the law. |
| Verification | | Inspection |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — nội dung pháp lý của thông báo chưa được xác minh từ nguồn bậc 1 (PD-05), như ở LD_ConsentPrivacy_UC_004_SC_MAIN_001; phần hiển thị màn hình và các mục điều khiển là FEASIBLE |
| Source reference | | FR-ACC-003: rút lại được từng mục<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>PROP-01/A1: khách thấy thông báo và các công tắc đồng ý, không có mục xóa tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-CONSENT-STATE |

Business Rule: Ở chế độ khách S12 không có mục "Xóa tài khoản" vì khách không có tài khoản; thông báo xử lý dữ liệu và các công tắc đồng ý giống người đã đăng nhập (Đã chốt, PROP-01/A1). Không khẳng định "tuân thủ pháp luật" hay "đã rà soát pháp lý" (PD-05, BR-005).

#### 3.3.4.3 Edge Scenario
None. Không có ngưỡng hay giá trị biên nào gắn với việc xem thông báo.

#### 3.3.4.4 Exception Scenario
None. Đã rà lần lượt: SW (màn hình thông báo là nội dung tĩnh, đóng gói trong ứng dụng nên không có lỗi tải); trạng thái (xem thông báo không đổi trạng thái đồng ý); dịch vụ ngoài (không gọi mạng); phần cứng (không dùng).

## 3.4 Onboarding
Description: Màn hình S01 Onboarding (3 bước + chọn ngành) ở lần mở app đầu tiên: giới thiệu theo 3 bước, hiển thị tuyên bố miễn trừ nguyên văn của BR-005 và cho chọn ngành. Báo cáo sau live hiển thị cùng tuyên bố thuộc function PostLiveReport (FR-RPT-001); function này chỉ sở hữu phần onboarding.

### 3.4.1 Onboarding – Complete the Onboarding
ID: LD_Onboarding_UC_001<br>
Description: The SW shall show the 3-step onboarding with the disclaimer of BR-005 and the industry selection on the first launch, and shall not show it again once it is completed.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Start the Onboarding on the First Launch

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is not completed |
| | When | The user launches the app |
| | Then | The SW shall display S01 at step 1 of 3<br>The SW shall display a step indicator showing the current step out of 3<br>The SW shall not display S02 before the 3 steps and the industry selection are completed |
| Input Data | State | Mode = FIRST_LAUNCH<br>Onboarding-completed marker = absent |
| | Audio | Any |
| | UI | App launch |
| | Data | 0 default industries stored |
| Output Data | State | Mode = FIRST_LAUNCH |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), step 1 of 3, step indicator "1/3" |
| | Data | Onboarding-completed marker = absent; 0 Auth sessions |
| Acceptance Criteria | | 1. S01 shall be displayed at step 1 of 3 on the first launch.<br>2. The step indicator shall show the current step out of 3.<br>3. S02 shall be displayed 0 times before the industry selection is confirmed. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dấu hoàn tất onboarding đọc từ lưu trữ cục bộ khi khởi động; không cần mạng |
| Source reference | | S01: Onboarding (3 bước + chọn ngành)<br>BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo<br>A-4: Người dùng mục tiêu: người bán solo, KOC nhỏ, chủ shop truyền thống tại Việt Nam<br>PROP-01/A1: S01 rồi S02; từ S02 chọn chế độ khách hoặc đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then/Output UI — SRS nguồn chỉ nêu S01 là "3 bước + chọn ngành"; nội dung của bước 1 và bước 2, nút chuyển bước và vị trí của S01 trong luồng không được nêu. Thứ tự S01 → S02 ở lần chạy đầu (S01 xuất hiện trước đăng nhập) đã chốt ở PROP-01/A1: từ S02 người dùng chọn "Dùng thử không cần đăng nhập" (S03 ngay) hoặc đăng nhập (màn hình đồng ý rồi S03); chỉ cố định cấu trúc 3 bước và vị trí tuyên bố miễn trừ ở bước 3; nội dung bước 1 và 2 do chủ sản phẩm quyết định, không tự viết (ASSUMPTION A-F01-016, Q-spec-F01-10).

Business Rule: Đối tượng của onboarding là người dùng mục tiêu A-4 (người bán solo, KOC nhỏ, chủ shop truyền thống tại Việt Nam). S01 hiển thị khi chưa có dấu hoàn tất onboarding; thứ tự các màn hình sau đó xem LD_Onboarding_UC_001_SC_MAIN_003 và LD_AccountAuth_UC_001_SC_MAIN_001. Từ S02 người dùng có thể dùng chế độ khách (LD_AccountAuth_UC_004_SC_MAIN_001); khởi động lại khi đang ở chế độ khách hiển thị S03, không hiển thị lại S01 (LD_Onboarding_UC_001_SC_ALTERNATE_002).

##### 3.4.1.1.2 Show the Disclaimer on the Last Step

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is not completed |
| | When | The user moves to step 3 of 3 |
| | Then | The SW shall display the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." exactly as written<br>The SW shall display no statement that the app guarantees compliance with platform policy or law<br>The SW shall provide a control to continue to the industry selection |
| Input Data | State | Mode = FIRST_LAUNCH<br>Onboarding-completed marker = absent |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), move from step 2 to step 3 |
| | Data | Disclaimer text fixed by BR-005 |
| Output Data | State | Mode = FIRST_LAUNCH |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), step 3 of 3, step indicator "3/3", the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." and 1 control to continue |
| | Data | Disclaimer displayed 1 time on step 3 |
| Acceptance Criteria | | 1. Step 3 shall display the disclaimer text exactly as in BR-005, 1 time, with no word added, removed or changed.<br>2. S01 shall display 0 statements that the app guarantees compliance with platform policy or law.<br>3. Step 3 shall provide 1 control to continue to the industry selection. |
| Verification | | Test |
| Dependency | | LD_Onboarding_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chuỗi cố định hiển thị trên giao diện; không cần mạng |
| Source reference | | BR-005: Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."<br>S01: Onboarding (3 bước + chọn ngành) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then — vị trí tuyên bố ở bước 3 là giả định; BR-005 chỉ yêu cầu hiển thị trong onboarding và báo cáo (ASSUMPTION A-F01-016, Q-spec-F01-10).

Business Rule: Câu tuyên bố được dùng nguyên văn theo BR-005; không diễn giải lại, không thay bằng câu khác và không thêm lời khẳng định tuân thủ (PD-05). Phần tuyên bố trong báo cáo thuộc PostLiveReport (FR-RPT-001).

##### 3.4.1.1.3 Complete the Onboarding With the Industry Selection

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_MAIN_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is not completed <br>AND the industry selection is displayed |
| | When | The user confirms the selection of the industries "mỹ phẩm" and "TPBVSK" |
| | Then | The SW shall store the 2 selected industries as the default industries on the device<br>The SW shall store the onboarding-completed marker on the device<br>The SW shall display S02 |
| Input Data | State | Mode = FIRST_LAUNCH<br>Onboarding-completed marker = absent |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), industry selection with 2 industries selected |
| | Data | Industry options taken from the categories of the base dictionary (for example "mỹ phẩm", "TPBVSK", "thời trang"); selected = "mỹ phẩm", "TPBVSK" |
| Output Data | State | Mode = SIGNED_OUT<br>Onboarding state = completed |
| | Audio | Any |
| | UI | Screen = S02 (Đăng nhập) |
| | Data | Default industries stored = 2 ("mỹ phẩm", "TPBVSK"); onboarding-completed marker = stored |
| Acceptance Criteria | | 1. The device shall store exactly 2 default industries, matching the 2 selected industries.<br>2. The onboarding-completed marker shall be stored on the device before S02 is displayed.<br>3. S02 shall be displayed once the selection is confirmed. |
| Verification | | Test |
| Dependency | | LD_Onboarding_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi hai giá trị vào lưu trữ cục bộ; danh sách ngành lấy từ từ điển nền đóng gói sẵn trong APK (FR-DICT-001) |
| Source reference | | S01: Onboarding (3 bước + chọn ngành)<br>FR-DICT-001: APK đóng gói sẵn bản từ điển nền |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q17): Then/Input Data — SRS nguồn chỉ nêu "chọn ngành" ở S01; giả định danh sách ngành là các category của từ điển nền (phụ lục A nêu "mỹ phẩm", "TPBVSK", "thời trang"; giá trị "all" là ký tự đại diện, không phải ngành chọn được), cho chọn từ 1 đến n ngành như ngành hàng của phiên (FR-SES-001), lưu cục bộ làm ngành mặc định, không gắn tài khoản vì chưa đăng nhập; việc phiên mới có chọn sẵn ngành mặc định hay không thuộc SessionSetup, chưa được nêu (ASSUMPTION A-F01-017, Q-spec-F01-11).

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Skip the Onboarding on Later Launches

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is completed <br>AND The user is signed in <br>AND the account has a stored consent decision |
| | When | The user launches the app |
| | Then | The SW shall not display S01<br>The SW shall display S03 |
| Input Data | State | Mode = SIGNED_IN<br>Onboarding-completed marker = stored |
| | Audio | Any |
| | UI | App launch |
| | Data | 1 Auth session; 3 consent records on the device |
| Output Data | State | Mode = SIGNED_IN |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) |
| | Data | Onboarding-completed marker = stored; default industries unchanged |
| Acceptance Criteria | | 1. S01 shall be displayed 0 times after the onboarding is completed.<br>2. S03 shall be displayed on the launch with no sign-in prompt and no consent screen.<br>3. The SW shall make 0 network requests to show S03 (works offline). |
| Verification | | Test |
| Dependency | | LD_Onboarding_UC_001_SC_MAIN_003; LD_ConsentPrivacy_UC_001_SC_MAIN_002 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dấu hoàn tất onboarding, phiên đăng nhập và trạng thái đồng ý đều nằm trên thiết bị |
| Source reference | | S01: Onboarding (3 bước + chọn ngành)<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về |
| Interfaces | | IF-LOCALDB, IF-CONSENT-STATE |

##### 3.4.1.2.2 Skip the Onboarding and Open S03 for a Guest on Later Launches

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is completed <br>AND the user is in guest mode (no signed-in account) |
| | When | The user launches the app |
| | Then | The SW shall not display S01<br>The SW shall not display S02<br>The SW shall display S03 showing the records without an owner<br>The SW shall create no Auth session and send no request |
| Input Data | State | Mode = GUEST<br>Onboarding-completed marker = stored |
| | Audio | Any |
| | UI | App launch |
| | Data | 0 Auth sessions; guest-mode marker stored; local records without an owner |
| Output Data | State | Mode = GUEST |
| | Audio | Any |
| | UI | Screen = S03 (Danh sách phiên) listing only the sessions without an owner |
| | Data | Onboarding-completed marker = stored; default industries unchanged; 0 Auth sessions; 0 requests sent |
| Acceptance Criteria | | 1. S01 and S02 shall each be displayed 0 times on the launch.<br>2. S03 shall be displayed on the launch with no sign-in prompt and no consent screen.<br>3. The SW shall make 0 network requests to show S03 (works offline). |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account); LD_Onboarding_UC_001_SC_MAIN_003 (State) — the onboarding is completed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dấu hoàn tất onboarding và cờ chế độ khách đều nằm trên thiết bị |
| Source reference | | S01: Onboarding (3 bước + chọn ngành)<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>PROP-01/A1: khởi động lại khi đang ở chế độ khách hiển thị S03 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

#### 3.4.1.3 Edge Scenario
##### 3.4.1.3.1 Disable the Confirmation When the Last Industry Is Deselected

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Onboarding_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the onboarding is not completed <br>AND the industry selection is displayed |
| | When | The user deselects the only selected industry |
| | Then | The SW shall disable the control that confirms the industry selection<br>The SW shall store no default industry<br>The SW shall not store the onboarding-completed marker |
| Input Data | State | Mode = FIRST_LAUNCH<br>Onboarding-completed marker = absent |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), industry selection with 1 industry selected ("mỹ phẩm") |
| | Data | Selected industries = 1 before the action |
| Output Data | State | Mode = FIRST_LAUNCH |
| | Audio | Any |
| | UI | Screen = S01 (Onboarding), industry selection with 0 industries selected and the confirm control disabled |
| | Data | Selected industries = 0; default industries stored = 0; onboarding-completed marker = absent |
| Acceptance Criteria | | 1. The confirm control shall be disabled when 0 industries are selected.<br>2. The device shall hold 0 default industries and 0 onboarding-completed markers after the deselection.<br>3. The confirm control shall be enabled again once 1 industry is selected. |
| Verification | | Test |
| Dependency | | LD_Onboarding_UC_001_SC_MAIN_003 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái nút chỉ phụ thuộc số ngành được chọn |
| Source reference | | S01: Onboarding (3 bước + chọn ngành) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q17): Then — giá trị biên "ít nhất 1 ngành" là giả định theo FR-SES-001 (ngành hàng 1..n); nguồn không nêu ràng buộc cho S01 (ASSUMPTION A-F01-017, Q-spec-F01-11).

#### 3.4.1.4 Exception Scenario
None. Đã rà lần lượt: SW (dấu hoàn tất đọc ghi cục bộ, không có luồng lỗi riêng); trạng thái (lần chạy đầu chưa có phiên đăng nhập hay phiên live); dịch vụ ngoài (onboarding không gọi mạng); phần cứng (không dùng).

## 3.5 UserDataSync
Description: Đồng bộ offline-first dữ liệu người dùng (ghi cục bộ trước, đồng bộ khi có mạng, last-write-wins theo `updated_at`, MVP đơn thiết bị), thời hạn lưu giữ dữ liệu (sự kiện vi phạm 12 tháng; transcript tối đa 30 ngày chỉ trên thiết bị; âm thanh không bao giờ lưu; log kỹ thuật 30 ngày) và telemetry ẩn danh opt-in (§12). Feature này được tách riêng theo quyết định A-006 và A-F01-027.

### 3.5.1 UserDataSync – Synchronize User Data Offline-First
ID: LD_UserDataSync_UC_001<br>
Description: The SW shall save every change of user data to the local database first and shall synchronize it with the server when the network is available and no session is in LIVE state, resolving conflicts by the later `updated_at`.

#### 3.5.1.1 Main Scenario
##### 3.5.1.1.1 Save a Change Locally and Mark It Pending

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is offline |
| | When | The user saves a change to a session title from "Live sáng" to "Live tối" |
| | Then | The SW shall write the change to the local database<br>The SW shall mark the record as pending upload with `updated_at` set to the write time<br>The SW shall send no request to the server |
| Input Data | State | Auth state = signed in<br>Network = none |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên), title edited |
| | Data | Session title "Live sáng" changed to "Live tối" |
| Output Data | State | Sync state = SYNC_PENDING |
| | Audio | Any |
| | UI | The saved title "Live tối" is displayed with no network-error message |
| | Data | Local row title = "Live tối"; 1 record marked pending upload; `updated_at` = write time; 0 requests sent |
| Acceptance Criteria | | 1. The local database shall hold the title "Live tối" when the save completes, with 0 network requests made.<br>2. The device shall hold exactly 1 record marked pending upload.<br>3. The save shall display 0 network-error messages while the device is offline. |
| Verification | | Test |
| Dependency | | LD_SessionManagement_UC_001_SC_ALTERNATE_003 |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — Room ghi cục bộ không cần mạng; đánh dấu chờ đồng bộ là một cột hoặc bảng phụ do SWE.2 quyết định |
| Source reference | | §7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng; xung đột giải theo last-write-wins dựa trên `updated_at` (MVP đơn thiết bị)<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>PROP-01/C2: từ khóa riêng và sự kiện vi phạm sinh từ chúng không vào đồng bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q18): Then/Output Data — §7.1 không có cột `updated_at` hay cờ chờ đồng bộ ở bảng nào, và không nêu bảng nào được đồng bộ; giả định phạm vi đồng bộ là các bảng người dùng ghi được cục bộ (`live_sessions`, `products`, `scripts`, `script_blocks`, `timeline_items`, `violation_events`, `mandatory_events`, `term_reports` và bản ghi đồng ý), loại trừ `subscriptions`/`usage_quotas` (máy chủ là nguồn đúng, thuộc BillingEntitlement), các bảng từ điển (đồng bộ delta theo FR-DICT-001), transcript, âm thanh, telemetry và log kỹ thuật; thêm `updated_at` cho các bảng được đồng bộ; cấu trúc do SWE.2 quyết định (ASSUMPTION A-F01-018, Q-spec-F01-12). PROP-01/C2 loại thêm khỏi phạm vi đồng bộ: danh sách từ khóa riêng và các hàng `violation_events` sinh từ từ khóa riêng (xem LD_UserDataSync_UC_001_SC_ALTERNATE_005).

Business Rule: Ghi cục bộ trước nên mọi chức năng dùng được khi không có mạng (PD-07, local-first); đồng bộ chỉ là bước sau.

#### 3.5.1.2 Alternate Scenario
##### 3.5.1.2.1 Synchronize Pending Changes When the Network Is Available

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND local changes are pending upload <br>AND no session is in LIVE state |
| | When | The device regains network connectivity |
| | Then | The SW shall upload the pending records to the server with the JWT of the user<br>The SW shall download the records of the user that are newer on the server<br>The SW shall clear the pending mark of each record the server accepted |
| Input Data | State | Auth state = signed in<br>Sync state = SYNC_PENDING<br>Network = restored |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 1 pending record (session title "Live tối"); the server holds the record "Live sáng" with an older `updated_at` |
| Output Data | State | Sync state = SYNC_IDLE |
| | Audio | Any |
| | UI | No sync error displayed |
| | Data | Server record title = "Live tối"; pending records = 0; every uploaded record has `user_id` = the user id |
| Acceptance Criteria | | 1. The server shall hold the title "Live tối" after the synchronization and the device shall hold 0 records pending upload.<br>2. Every request to the server shall carry the JWT of the signed-in user.<br>3. The server shall return 0 rows owned by another user to this user (RLS `user_id = auth.uid()`).<br>4. The SW shall make 0 sync requests while the device is offline. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Supabase Postgres với RLS và JWT (§6); Android báo khi mạng trở lại |
| Source reference | | §7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng<br>NFR-SEC-002: RLS mọi bảng người dùng `user_id = auth.uid()`<br>§6: Supabase qua HTTPS, JWT, RLS |
| Interfaces | | IF-SYNC, IF-NETWORK-STATE, IF-SYNC-SESSION-STATE |

⚠️ Not yet confirmed (Q19): When/Then — §7.2 chỉ nêu "đồng bộ khi có mạng"; giả định các lần kích hoạt đồng bộ là: khi mạng trở lại, khi mở app, và sau mỗi lần lưu cục bộ nếu có mạng; lần đồng bộ đầu sau đăng nhập tải về bản ghi của tài khoản chưa có trên thiết bị (gồm bản ghi đồng ý) (ASSUMPTION A-F01-019, Q-beh-F01-07).

##### 3.5.1.2.2 Keep the Newer Version on Conflict

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND local changes are pending upload <br>AND the server holds a newer version of a pending record <br>AND no session is in LIVE state |
| | When | The device regains network connectivity |
| | Then | The SW shall keep the version with the later `updated_at`<br>The SW shall replace the local copy with the server version<br>The SW shall discard the pending local change of that record |
| Input Data | State | Auth state = signed in<br>Sync state = SYNC_PENDING<br>Network = restored |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | Local record title "A" with `updated_at` 10:00; server record title "B" with `updated_at` 10:05 |
| Output Data | State | Sync state = SYNC_IDLE |
| | Audio | Any |
| | UI | The record shows the title "B" |
| | Data | Device title = "B"; server title = "B"; pending records = 0; 1 version of the record remains |
| Acceptance Criteria | | 1. The device and the server shall both hold the title "B" (the version with the later `updated_at`) after the synchronization.<br>2. The device shall hold 0 records pending upload after the synchronization.<br>3. Exactly 1 version of the record shall remain on the server. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh hai giá trị `updated_at`; MVP đơn thiết bị nên xung đột hiếm |
| Source reference | | §7.2: Xung đột giải theo last-write-wins dựa trên `updated_at` (MVP đơn thiết bị)<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về |
| Interfaces | | IF-SYNC, IF-LOCALDB, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q20): Then — nguồn không nêu mức chi tiết của last-write-wins và trường hợp `updated_at` bằng nhau; giả định so sánh theo từng bản ghi (không trộn từng trường) và khi bằng nhau thì giữ bản trên máy chủ (ASSUMPTION A-F01-020, Q-spec-F01-13).

##### 3.5.1.2.3 Defer Synchronization While a Session Is LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The user is signed in <br>AND local changes are pending upload |
| | When | The device regains network connectivity |
| | Then | The SW shall start no upload and no download<br>The SW shall keep the records marked pending<br>The SW shall start the synchronization after no session is in LIVE state |
| Input Data | State | Session state = LIVE<br>Auth state = signed in<br>Sync state = SYNC_PENDING |
| | Audio | ASR running |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 pending record; network restored during the session |
| Output Data | State | Session state = LIVE<br>Sync state = SYNC_PENDING |
| | Audio | ASR running and delivering partial/final text |
| | UI | Screen = S10 (Live Mode) with no sync message |
| | Data | 0 sync requests made during the session; 1 record still pending |
| Acceptance Criteria | | 1. The SW shall make 0 sync requests from the start of the LIVE state until the session leaves it.<br>2. The device shall hold 1 of 1 pending record still pending at the end of the LIVE session, before the next synchronization.<br>3. The synchronization shall run after the session leaves the LIVE state while the network is available. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_ALTERNATE_001; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cổng trạng thái phiên (IF-SYNC-SESSION-STATE) đọc được trước khi chạy đồng bộ |
| Source reference | | §7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>NFR-PERF-001: từ partial result đến cảnh báo từ cấm ≤300ms (p95) |
| Interfaces | | IF-SYNC-SESSION-STATE, IF-NETWORK-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q21): Then — nguồn không nêu việc đồng bộ khi đang LIVE; giả định không chạy đồng bộ, tải telemetry hay dọn dữ liệu khi phiên ở LIVE để không tranh CPU, mạng và pin với teleprompter và Guardian (NFR-PERF-001) (ASSUMPTION A-F01-021, Q-beh-F01-08).

##### 3.5.1.2.4 Exclude Audio and Transcript From the Upload

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND local changes are pending upload <br>AND stored transcripts exist on the device <br>AND no session is in LIVE state |
| | When | The device regains network connectivity |
| | Then | The SW shall upload the pending records without any transcript segment<br>The SW shall upload no audio<br>The SW shall keep the stored transcripts on the device only |
| Input Data | State | Auth state = signed in<br>Sync state = SYNC_PENDING |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 1 pending record; 2 stored transcripts on the device |
| Output Data | State | Sync state = SYNC_IDLE |
| | Audio | Any |
| | UI | No sync error displayed |
| | Data | Upload payload with 0 transcript segments and 0 audio files; 2 transcripts remain on the device; transcript rows on the server = 0 |
| Acceptance Criteria | | 1. The upload payload shall contain 0 transcript segments and 0 audio files.<br>2. The device shall still hold 2 of 2 transcripts after the synchronization.<br>3. The server shall hold 0 transcript rows of the user after the synchronization. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_ALTERNATE_001; LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — loại trừ transcript khỏi phạm vi đồng bộ là quy tắc của lớp đồng bộ |
| Source reference | | BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>§7.2: Transcript chỉ khi người dùng bật; tối đa 30 ngày; chỉ trên thiết bị; Âm thanh không bao giờ lưu |
| Interfaces | | IF-SYNC, IF-LOCALDB, IF-NETWORK-STATE |

##### 3.5.1.2.5 Exclude Personal Keywords and Their Violation Events From the Upload

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND local changes are pending upload <br>AND the device holds a personal keyword of the user <br>AND the device holds violation events produced by personal keywords <br>AND no session is in LIVE state |
| | When | The device regains network connectivity |
| | Then | The SW shall upload the pending records without any personal keyword<br>The SW shall upload no violation event produced by a personal keyword<br>The SW shall keep the personal keywords and the violation events produced by them on the device only |
| Input Data | State | Auth state = signed in<br>Sync state = SYNC_PENDING<br>Network = restored |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 1 pending session record; 1 personal keyword "shop đối thủ"; 3 violation events of that session: 2 produced by dictionary terms and 1 produced by the personal keyword (its term id is a local code) |
| Output Data | State | Sync state = SYNC_IDLE |
| | Audio | Any |
| | UI | No sync error displayed |
| | Data | Upload payload with 1 session record and 2 violation events; personal keywords in the payload = 0; violation events of personal keywords in the payload = 0; the device still holds 1 personal keyword and 3 violation events; rows on the server that carry the local term id = 0 |
| Acceptance Criteria | | 1. The upload payload shall contain 0 personal keywords and 0 phrases of personal keywords.<br>2. The upload payload shall contain 2 of the 3 violation events of the session and 0 of the 1 violation event produced by the personal keyword.<br>3. The device shall still hold 1 of 1 personal keyword and 3 of 3 violation events after the synchronization.<br>4. The upload selection shall return 0 personal keywords and 0 violation events produced by personal keywords for records that were moved to the account by the merge after sign-in, shown by the request log of a test run. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_MAIN_001 (Data) — local changes are pending upload |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — §7.1 không có bảng từ khóa riêng nên không có nơi nhận ở máy chủ; hàng violation_events của từ khóa riêng mang mã cục bộ không có trong từ điển máy chủ và kết quả khớp của TextMatcher mang nhãn nguồn của mục khớp, nên lớp đồng bộ loại được các hàng này; cách lưu dấu nguồn do SWE.2 quyết định |
| Source reference | | NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>§7.1 violation_events: id, session_id, term_id, severity, at_seconds, matched_text<br>§7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng<br>PROP-01/C2: từ khóa riêng chỉ lưu cục bộ, không bao giờ rời máy, kể cả khi đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SYNC, IF-LOCALDB, IF-NETWORK-STATE |

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Từ khóa riêng của người dùng và các sự kiện vi phạm sinh từ chúng chỉ ở trên máy: không bao giờ được chọn để tải lên, kể cả khi đã đăng nhập và kể cả bản ghi vừa được chuyển sang tài khoản ở LD_AccountAuth_UC_005_SC_MAIN_001 (Đã chốt, PROP-01/C2). Cách nhận biết hàng sinh từ từ khóa riêng do SWE.2 chọn (ASSUMPTION A-F01-045).

#### 3.5.1.3 Edge Scenario
##### 3.5.1.3.1 Send No User Record to the Server in Guest Mode

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND The device is online |
| | When | The guest saves a change to a session title from "Live sáng" to "Live tối" |
| | Then | The SW shall write the change to the local database<br>The SW shall mark no record as pending upload<br>The SW shall send no request that carries a user record to the server |
| Input Data | State | Auth state = guest mode (no Auth session)<br>Network = available |
| | Audio | Any |
| | UI | Screen = S04 (Tạo/sửa phiên), title edited |
| | Data | Session title "Live sáng" changed to "Live tối"; the session has no owner account |
| Output Data | State | Sync state = SYNC_IDLE |
| | Audio | Any |
| | UI | The saved title "Live tối" is displayed with no sync indicator and no network-error message |
| | Data | Local row title = "Live tối"; 0 records marked pending upload; 0 requests to the user tables (live_sessions, products, scripts, script_blocks, timeline_items, violation_events, mandatory_events, term_reports, consent records); 0 Auth sessions |
| Acceptance Criteria | | 1. The local database shall hold the title "Live tối" when the save completes.<br>2. The device shall hold 0 records marked pending upload after the save.<br>3. The upload selection of the synchronization shall return 0 records for a guest (a record without an owner account is never selected), shown by inspection of the upload query and of the request log of a test run: 0 requests to the user tables. |
| Verification | | Inspection |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khách không có JWT nên lớp đồng bộ chỉ chọn bản ghi của tài khoản đang đăng nhập; bản ghi không chủ không bao giờ được chọn |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>§7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng<br>S04: Tạo/sửa phiên<br>PROP-01/A1: khách không đồng bộ gì lên máy chủ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SYNC, IF-LOCALDB, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q37): Then/Output Data — PROP-01/A1 chốt khách không đồng bộ bản ghi người dùng nào lên máy chủ; telemetry ẩn danh không phải bản ghi người dùng và không cần tài khoản, nên giả định ở chế độ khách việc tải telemetry chỉ do mục đồng ý (c) quyết định (LD_UserDataSync_UC_003_SC_MAIN_001), không do chế độ khách (ASSUMPTION A-F01-035, Q-beh-F01-13).

Business Rule: Chỉ bản ghi có chủ là tài khoản đang đăng nhập mới được đồng bộ; bản ghi không chủ (khách) không bao giờ được chọn để tải lên (Đã chốt, PROP-01/A1).

#### 3.5.1.4 Exception Scenario
##### 3.5.1.4.1 Keep Changes Pending When the Synchronization Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND local changes are pending upload <br>AND no session is in LIVE state |
| | When | The server rejects or does not answer the upload request |
| | Then | The SW shall keep the records marked pending<br>The SW shall keep all local data unchanged<br>The SW shall write one technical log entry for the failure<br>The SW shall retry at the next synchronization trigger |
| Input Data | State | Auth state = signed in<br>Sync state = SYNC_RUNNING |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 2 pending records; upload request fails (no answer or error status) |
| Output Data | State | Sync state = SYNC_PENDING |
| | Audio | Any |
| | UI | No blocking error; the app stays usable |
| | Data | Pending records = 2 of 2; local data unchanged; technical log entries +1 |
| Acceptance Criteria | | 1. The device shall hold 2 of 2 records still pending after the failed upload.<br>2. The device shall lose 0 local records because of the failure.<br>3. The SW shall write exactly 1 technical log entry for the failure.<br>4. The SW shall display 0 error messages that block the use of the app. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_001_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — giữ cờ chờ đồng bộ cho tới khi máy chủ xác nhận là mẫu thông thường của offline-first |
| Source reference | | §7.2: Offline-first: ghi cục bộ trước, đồng bộ khi có mạng<br>§7.2: Log kỹ thuật 30 ngày<br>FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về |
| Interfaces | | IF-SYNC, IF-LOCALDB |

⚠️ Not yet confirmed (Q22): Then — nguồn không nêu cách xử lý lỗi đồng bộ; giả định giữ nguyên cờ chờ, ghi một mục log kỹ thuật (lưu 30 ngày theo §7.2) và thử lại ở lần kích hoạt sau; khi máy chủ từ chối vì token hết hạn thì thử làm mới phiên, nếu làm mới thất bại thì quay về S02 và giữ dữ liệu cục bộ (cùng giả định với LD_AccountAuth_UC_002_SC_ALTERNATE_001) (ASSUMPTION A-F01-022, Q-beh-F01-09).

### 3.5.2 UserDataSync – Apply Retention Periods
ID: LD_UserDataSync_UC_002<br>
Description: The SW shall delete violation events older than 12 months and transcripts and technical logs older than 30 days, and shall never store audio.

#### 3.5.2.1 Main Scenario
##### 3.5.2.1.1 Delete Violation Events Older Than 12 Months

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | no session is in LIVE state <br>AND violation events older than 12 months exist |
| | When | The app starts |
| | Then | The SW shall delete the violation events older than 12 months from the device<br>The SW shall keep the violation events of 12 months or less<br>The SW shall store no audio |
| Input Data | State | Session state = none in LIVE |
| | Audio | Any |
| | UI | App launch |
| | Data | 2 violation events on the device: 1 of a session that started 13 months ago, 1 of a session that started 2 months ago |
| Output Data | State | Session state = none in LIVE |
| | Audio | No audio stored |
| | UI | Any |
| | Data | Violation events on the device = 1 (the 2-month-old event kept, the 13-month-old event deleted); stored audio files = 0 |
| Acceptance Criteria | | 1. The device shall hold 0 violation events older than 12 months after the purge.<br>2. The device shall still hold 1 of 1 violation event of 12 months or less after the purge.<br>3. The server shall hold 0 violation events older than 12 months after the server purge runs.<br>4. The device shall hold 0 audio files at any time. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_003_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa theo tuổi là truy vấn đơn giản; phía máy chủ cần tác vụ định kỳ do SWE.2 chọn |
| Source reference | | §7.2: Sự kiện vi phạm 12 tháng; Âm thanh không bao giờ lưu<br>BR-004: Không lưu âm thanh dưới mọi hình thức |
| Interfaces | | IF-LOCALDB, IF-SYNC |

⚠️ Not yet confirmed (Q23): When/Then — §7.2 chỉ nêu thời hạn; giả định dọn dữ liệu chạy khi mở app và mỗi 24 giờ (khi không có phiên LIVE), tuổi của sự kiện vi phạm tính từ `started_at` của phiên chứa nó (bảng `violation_events` không có cột thời gian), biên bao gồm (đúng 12 tháng hoặc đúng 30 ngày thì vẫn giữ); máy chủ có tác vụ định kỳ riêng, cơ chế do SWE.2 chọn (ASSUMPTION A-F01-023, Q-beh-F01-10).

#### 3.5.2.2 Alternate Scenario
##### 3.5.2.2.1 Delete Transcripts and Technical Logs Older Than 30 Days

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | no session is in LIVE state <br>AND stored transcripts exist on the device |
| | When | The app starts |
| | Then | The SW shall delete the transcripts older than 30 days<br>The SW shall delete the technical log entries older than 30 days<br>The SW shall keep the transcripts and log entries of 30 days or less |
| Input Data | State | Session state = none in LIVE |
| | Audio | Any |
| | UI | App launch |
| | Data | 2 transcripts (1 of 31 days, 1 of 5 days); 5 technical log entries (2 of 31 days, 3 of 2 days) |
| Output Data | State | Session state = none in LIVE |
| | Audio | Any |
| | UI | Any |
| | Data | Transcripts = 1 (the 5-day transcript kept); technical log entries = 3 (the 2-day entries kept) |
| Acceptance Criteria | | 1. The device shall hold 1 transcript after the purge (the 31-day transcript deleted, the 5-day transcript kept).<br>2. The device shall hold 3 technical log entries after the purge (2 deleted of 5).<br>3. The device shall hold 0 transcripts and 0 log entries older than 30 days. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_002_SC_MAIN_001; LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa theo tuổi trên Room |
| Source reference | | §7.2: Transcript chỉ khi người dùng bật; tối đa 30 ngày; chỉ trên thiết bị; Log kỹ thuật 30 ngày<br>BR-004: Không lưu âm thanh dưới mọi hình thức |
| Interfaces | | IF-LOCALDB |

#### 3.5.2.3 Edge Scenario
##### 3.5.2.3.1 Keep a Transcript Exactly 30 Days Old

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | no session is in LIVE state <br>AND stored transcripts exist on the device |
| | When | The app starts |
| | Then | The SW shall keep the transcript that is exactly 30 days old<br>The SW shall delete the transcript that is 30 days and 1 minute old |
| Input Data | State | Session state = none in LIVE |
| | Audio | Any |
| | UI | App launch |
| | Data | 2 transcripts: 1 aged exactly 30 days, 1 aged 30 days and 1 minute |
| Output Data | State | Session state = none in LIVE |
| | Audio | Any |
| | UI | Any |
| | Data | Transcripts = 1 (the transcript aged exactly 30 days kept; the transcript aged 30 days and 1 minute deleted) |
| Acceptance Criteria | | 1. The device shall still hold the transcript aged exactly 30 days (1 of 1 kept).<br>2. The device shall hold 0 transcripts older than 30 days after the purge.<br>3. The device shall hold 1 transcript in total after the purge. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_002_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh tuổi với ngưỡng 30 ngày; biên bao gồm (Q23) |
| Source reference | | §7.2: Transcript chỉ khi người dùng bật; tối đa 30 ngày; chỉ trên thiết bị<br>FR-ACC-003: (b) lưu transcript — mặc định TẮT |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q23): Then — "tối đa 30 ngày" được hiểu là giữ bản đúng 30 ngày và xóa bản già hơn (ASSUMPTION A-F01-023, Q-beh-F01-10).

#### 3.5.2.4 Exception Scenario
None. Đã rà lần lượt: SW (xóa theo tuổi trên Room không có luồng lỗi riêng; lỗi ghi Room là lỗi hạ tầng chung); trạng thái (không chạy khi phiên LIVE, xem LD_UserDataSync_UC_001_SC_ALTERNATE_003); dịch vụ ngoài (phần dọn trên thiết bị không gọi mạng); phần cứng (không dùng).

### 3.5.3 UserDataSync – Record and Upload Anonymous Telemetry
ID: LD_UserDataSync_UC_003<br>
Description: The SW shall record the anonymous telemetry events of the §12 list only when consent item (c) is granted, and shall upload them when the network is available and no session is in LIVE state.

#### 3.5.3.1 Main Scenario
##### 3.5.3.1.1 Queue an Anonymous Telemetry Event With Consent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the consent for anonymous telemetry is granted |
| | When | The live engine reports a violation |
| | Then | The SW shall queue one telemetry event named `violation` with the event time, `dict_version` and `asr_engine`<br>The SW shall add the anonymous install identifier to the event<br>The SW shall include no user identifier, email, transcript, matched text or audio in the event |
| Input Data | State | Session state = LIVE<br>Consent (c) = granted |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 violation reported; `dict_version` = 3; `asr_engine` = "sherpa-onnx" (example values) |
| Output Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) with no telemetry message |
| | Data | Telemetry queue +1 event with exactly 5 fields: event name `violation`, event time, `dict_version`, `asr_engine`, anonymous install identifier; 0 user identifiers, 0 emails, 0 transcript texts, 0 matched texts, 0 audio |
| Acceptance Criteria | | 1. The SW shall queue exactly 1 event for the 1 reported violation.<br>2. The event shall contain exactly 5 fields: event name, event time, `dict_version`, `asr_engine` and the anonymous install identifier.<br>3. The event shall contain 0 user identifiers, 0 emails, 0 transcript texts, 0 matched texts and 0 audio.<br>4. The event name shall be one of the 5 names `session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_DirectorClock_UC_002_SC_MAIN_002; LD_ScrollFallback_UC_001_SC_ALTERNATE_001; LD_ScrollFallback_UC_001_SC_MAIN_001; LD_ConsentPrivacy_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi một hàng vào hàng đợi cục bộ khi live engine phát sự kiện; điểm nhận telemetry do SWE.2 chọn |
| Source reference | | §12: Sản phẩm — KPI BG-1…BG-5 đo bằng telemetry ẩn danh opt-in; các sự kiện `session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`, kèm `dict_version` và `asr_engine`<br>FR-ACC-003: (c) telemetry ẩn danh — mặc định TẮT<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/C2: telemetry không mang từ khóa riêng của người dùng (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TELEMETRY-EVENT, IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q24): Then/Output Data — §12 nêu tên 5 sự kiện kèm `dict_version` và `asr_engine` nhưng không nêu thời điểm phát từng sự kiện, trường dữ liệu khác, cách gom sự kiện của cùng một cài đặt, nơi lưu telemetry (không có trong §7.1 hay phụ lục E) và định dạng giá trị `asr_engine`; giả định mỗi sự kiện gồm đúng 5 trường (tên, thời điểm, `dict_version`, `asr_engine`, mã định danh cài đặt ẩn danh), không có thuộc tính riêng của sự kiện; sự kiện `session_started` phát khi vào LIVE, `violation` khi có cảnh báo, `milestone_done` khi mốc đạo diễn được đánh dấu xong, `asr_error` khi ASR báo lỗi, `fallback_entered` khi Live vào chế độ FALLBACK (ASSUMPTION A-F01-024, Q-spec-F01-14).

Business Rule: Chỉ ghi khi mục (c) đã đồng ý; không có định danh người dùng trong sự kiện nên dữ liệu ẩn danh theo cách mô tả của §12. Sự kiện `violation` chỉ dành cho vi phạm của mục từ điển; lần khớp từ khóa riêng của người dùng không tạo sự kiện nào (Đã chốt, PROP-01/C2; xem LD_UserDataSync_UC_003_SC_ALTERNATE_003).

#### 3.5.3.2 Alternate Scenario
##### 3.5.3.2.1 Queue No Telemetry Event Without Consent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the consent for anonymous telemetry is not granted |
| | When | The live engine reports a violation |
| | Then | The SW shall queue no telemetry event<br>The SW shall create no anonymous install identifier |
| Input Data | State | Session state = LIVE<br>Consent (c) = not granted (default) |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 violation reported |
| Output Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Telemetry queue = 0 events; anonymous install identifiers = 0; telemetry requests sent = 0 |
| Acceptance Criteria | | 1. The telemetry queue shall hold 0 events after the violation.<br>2. The device shall hold 0 anonymous install identifiers.<br>3. The SW shall send 0 telemetry requests while (c) is not granted. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_003_SC_MAIN_001 |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cổng đồng ý (c) đọc được trước khi ghi sự kiện |
| Source reference | | FR-ACC-003: (c) telemetry ẩn danh — mặc định TẮT<br>§12: telemetry ẩn danh opt-in<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu |
| Interfaces | | IF-TELEMETRY-EVENT, IF-CONSENT-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q25): Then — KPI BG-1 đến BG-5 của §12 đo bằng telemetry opt-in, nên chỉ phản ánh người dùng đã bật (c) (mặc định TẮT); không có sự kiện nào khi chưa đồng ý và không có định danh người dùng để gắn sự kiện với tài khoản; khả năng đo từng KPI chưa được kiểm chứng (ASSUMPTION A-F01-025, Q-spec-F01-15).

##### 3.5.3.2.2 Upload Queued Telemetry When the Network Is Available

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the consent for anonymous telemetry is granted <br>AND queued telemetry events exist <br>AND no session is in LIVE state |
| | When | The device regains network connectivity |
| | Then | The SW shall upload the queued telemetry events to the telemetry sink in one batch<br>The SW shall remove each event from the queue after the sink accepted it |
| Input Data | State | Consent (c) = granted<br>Session state = none in LIVE<br>Network = restored |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 5 queued telemetry events, each with 5 fields |
| Output Data | State | Consent (c) = granted |
| | Audio | Any |
| | UI | No telemetry message displayed |
| | Data | 1 batch with 5 events uploaded; queue = 0 events; uploaded events contain 0 user identifiers |
| Acceptance Criteria | | 1. The sink shall receive 5 events in 1 batch and the queue shall hold 0 events after the sink accepted them.<br>2. The uploaded events shall contain 0 user identifiers, 0 emails and 0 transcript texts.<br>3. The SW shall send 0 telemetry requests while a session is in LIVE state. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_003_SC_MAIN_001; LD_UserDataSync_UC_001_SC_ALTERNATE_003 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — gửi lô qua HTTPS khi có mạng; nơi nhận do SWE.2 chọn (Q24) |
| Source reference | | §12: telemetry ẩn danh opt-in<br>FR-ACC-003: (c) telemetry ẩn danh — mặc định TẮT |
| Interfaces | | IF-TELEMETRY, IF-NETWORK-STATE, IF-SYNC-SESSION-STATE, IF-LOCALDB |

##### 3.5.3.2.3 Queue No Violation Telemetry Event for a Personal Keyword

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_003_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the consent for anonymous telemetry is granted <br>AND the device holds a personal keyword of the user |
| | When | The live engine reports a violation of the personal keyword "shop đối thủ" |
| | Then | The SW shall queue no telemetry event for the violation of the personal keyword<br>The SW shall include no local term identifier and no matched phrase of a personal keyword in any telemetry event<br>The SW shall keep the violation event of the personal keyword in the local database only |
| Input Data | State | Session state = LIVE<br>Consent (c) = granted |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | 1 personal keyword "shop đối thủ" saved by the user; 1 violation of that personal keyword reported (example values) |
| Output Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) with no telemetry message |
| | Data | Telemetry queue +0 events; telemetry fields holding a local term id or the phrase "shop đối thủ" = 0; the violation event of the personal keyword stays in the local database |
| Acceptance Criteria | | 1. The telemetry queue shall hold 0 new events after the violation of the personal keyword.<br>2. The telemetry queue and every uploaded batch shall contain 0 events whose fields hold a local term id or a matched phrase of a personal keyword.<br>3. The SW shall send 0 telemetry requests that contain a personal keyword, whether the user is signed in or in guest mode. |
| Verification | | Test |
| Dependency | | LD_ConsentPrivacy_UC_001_SC_MAIN_002 (State) — the consent for anonymous telemetry is granted; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kết quả khớp của TextMatcher mang nhãn nguồn "từ do bạn thêm" của mục riêng nên điểm ghi hàng đợi telemetry nhận biết được và không tạo hàng cho mục đó |
| Source reference | | FR-ACC-003: (c) telemetry ẩn danh — mặc định TẮT<br>§12: Sản phẩm — KPI BG-1…BG-5 đo bằng telemetry ẩn danh opt-in; các sự kiện `session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`, kèm `dict_version` và `asr_engine`<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu<br>PROP-01/C2: từ khóa riêng chỉ lưu cục bộ, không bao giờ rời máy, kể cả khi đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-TELEMETRY-EVENT, IF-CONSENT-STATE, IF-LOCALDB |

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP. Telemetry không bao giờ mang từ khóa riêng của người dùng: không mã cục bộ, không cụm khớp (Đã chốt, PROP-01/C2). Giả định: lần khớp từ khóa riêng không tạo sự kiện `violation` nào, vì KPI của §12 chỉ đếm vi phạm của mục từ điển (ASSUMPTION A-F01-044).

#### 3.5.3.3 Edge Scenario
None. Nguồn không nêu ngưỡng kích thước lô hay độ dài hàng đợi cho telemetry.

#### 3.5.3.4 Exception Scenario
##### 3.5.3.4.1 Keep Queued Telemetry When the Upload Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_UserDataSync_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the consent for anonymous telemetry is granted <br>AND queued telemetry events exist <br>AND no session is in LIVE state |
| | When | The telemetry sink rejects or does not answer the upload request |
| | Then | The SW shall keep the queued telemetry events<br>The SW shall retry at the next synchronization trigger<br>The SW shall display no error to the user |
| Input Data | State | Consent (c) = granted<br>Session state = none in LIVE |
| | Audio | Any |
| | UI | Any screen except S10 (Live Mode) |
| | Data | 5 queued telemetry events; upload request fails |
| Output Data | State | Consent (c) = granted |
| | Audio | Any |
| | UI | No error displayed |
| | Data | Queue = 5 of 5 events kept; 1 retry scheduled |
| Acceptance Criteria | | 1. The queue shall hold 5 of 5 events after the failed upload.<br>2. The SW shall display 0 error messages to the user for a failed telemetry upload.<br>3. The SW shall retry the upload at the next synchronization trigger. |
| Verification | | Test |
| Dependency | | LD_UserDataSync_UC_003_SC_ALTERNATE_002 |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — hàng đợi cục bộ giữ sự kiện cho tới khi nơi nhận xác nhận |
| Source reference | | §12: telemetry ẩn danh opt-in<br>FR-ACC-003: (c) telemetry ẩn danh — mặc định TẮT |
| Interfaces | | IF-TELEMETRY, IF-LOCALDB |

## 3.6 LocalData
Description: Mục "Dữ liệu của tôi" của S12 (phát hành P2, PROP-01/B6): sao lưu dữ liệu của chủ hiện tại ra một tệp JSON do người dùng chọn nơi lưu, khôi phục từ tệp đó bằng cách thêm vào (không ghi đè), xuất dữ liệu cá nhân ra tệp JSON, xem dung lượng theo nhóm và dọn báo cáo cũ. Sao lưu, khôi phục và dọn chỉ dùng dữ liệu trên máy và không cần mạng; không cần quyền lưu trữ vì tệp do người dùng chọn qua bộ chọn tệp của Android; khách và tài khoản đều dùng được, mỗi chế độ chỉ thấy dữ liệu của chủ hiện tại; cả bốn mục không dùng được khi có phiên ở LIVE.

### 3.6.1 LocalData – Back Up the Data to a JSON File
ID: LD_LocalData_UC_001<br>
Description: The SW shall write the data of the current owner (sessions, products, scripts, reports and settings) to one JSON file at a place chosen by the user in the file picker of Android when the user selects "Sao lưu dữ liệu", and shall write no audio, no transcript, no sign-in token and no secret into the file.

Business Rule: Phát hành P2 (PROP-01/B6) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Chủ hiện tại là khách (bản ghi không chủ) hoặc tài khoản đang đăng nhập; tệp chỉ gồm bản ghi của chủ hiện tại. Tệp gồm một số phiên bản định dạng và 5 nhóm dữ liệu: phiên (kèm các mục timeline), sản phẩm, kịch bản (kèm các block), sự kiện vi phạm của báo cáo và cài đặt. Tệp không gồm âm thanh (BR-004), transcript (chỉ ở trên thiết bị và tối đa 30 ngày, §7.2), token đăng nhập, khóa hay chuỗi bí mật, quyết định đồng ý (chỉ đặt được ở màn hình đồng ý, FR-ACC-003), định danh tài khoản và từ khóa riêng (không thuộc danh sách của PROP-01/B6; PROP-01/C2 giữ chúng trên máy) (ASSUMPTION A-F01-046, A-F01-047). Mục này không đồng bộ và không gọi mạng; nơi lưu do người dùng chọn qua bộ chọn tệp nên app không cần quyền lưu trữ (IF-FILE-PICKER).

#### 3.6.1.1 Main Scenario
##### 3.6.1.1.1 Write the Backup File With the Data of the Current Owner

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND the current owner holds data to back up |
| | When | The user selects "Sao lưu dữ liệu" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall write 1 JSON file at the place chosen by the user<br>The SW shall write into the file 1 format version number and the sessions (with their timeline items), the products, the scripts (with their blocks), the violation events of the reports and the settings of the current owner<br>The SW shall write into the file no audio, no transcript, no sign-in token, no secret, no consent decision, no account identifier and no personal keyword<br>The SW shall display 1 message that the backup was saved, stating the number of sessions, products, scripts and violation events written<br>The SW shall change no record on the device and send no request to the network |
| Input Data | State | No session in LIVE state<br>Backup file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Sao lưu dữ liệu"; the file picker of Android |
| | Data | The current owner (the guest or the signed-in account) holds at least 1 session, product, script or violation event; no network needed |
| Output Data | State | Backup file = written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the backup was saved, with 4 counts: sessions, products, scripts and violation events |
| | Data | 1 JSON file written at the chosen place; 0 records changed on the device; 0 network requests |
| Acceptance Criteria | | 1. The SW shall write exactly 1 JSON file per selection of "Sao lưu dữ liệu", at the place chosen by the user, with 1 format version number and the 5 data groups of the current owner (sessions, products, scripts, violation events, settings).<br>2. The file shall contain 0 audio items, 0 transcripts, 0 sign-in tokens, 0 secrets, 0 consent decisions, 0 account identifiers and 0 personal keywords (BR-004).<br>3. The message shall state the number of sessions, products, scripts and violation events written, and the SW shall send 0 network requests. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ chọn tệp của Android (Storage Access Framework) cho ứng dụng ghi một tệp vào nơi người dùng chọn mà không cần quyền lưu trữ; ghi JSON từ dữ liệu Room là việc lập trình thông thường (kiến thức nền, chưa kiểm chứng trên máy thật); nội dung tệp là giả định (xem Q39) |
| Source reference | | BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: sao lưu dữ liệu ra một tệp JSON qua bộ chọn tệp, không gồm âm thanh, token đăng nhập, chuỗi bí mật và transcript (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

⚠️ Not yet confirmed (Q39): Then/Output Data — PROP-01/B6 liệt kê 5 nhóm dữ liệu của tệp sao lưu và các thứ bị loại (âm thanh, token đăng nhập, chuỗi bí mật, transcript) nhưng không nêu quyết định đồng ý, định danh tài khoản, từ khóa riêng và cách đánh số phiên bản định dạng; giả định: các mục đó không nằm trong tệp (quyết định đồng ý chỉ đặt được ở màn hình đồng ý; từ khóa riêng không rời máy), tệp mang một số phiên bản định dạng nguyên và tên trường do SWE.2 quyết định (ASSUMPTION A-F01-046, A-F01-047, Q-beh-F01-21).

#### 3.6.1.2 Alternate Scenario
##### 3.6.1.2.1 Cancel the Backup in the File Picker

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND the current owner holds data to back up |
| | When | The user selects "Sao lưu dữ liệu" and leaves the file picker without choosing a place |
| | Then | The SW shall write no file<br>The SW shall display no message that the backup was saved<br>The SW shall keep S12 displayed and change no record on the device |
| Input Data | State | No session in LIVE state<br>Backup file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Sao lưu dữ liệu"; the file picker of Android |
| | Data | The current owner holds at least 1 session, product, script or violation event |
| Output Data | State | Backup file = not written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 displayed; the file picker closed; 0 messages |
| | Data | 0 files written; 0 records changed on the device; 0 network requests |
| Acceptance Criteria | | 1. The SW shall write 0 files when the user leaves the file picker without choosing a place.<br>2. The SW shall display 0 messages that the backup was saved.<br>3. The records of the current owner shall be the same before and after (0 changes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ chọn tệp của Android trả về kết quả hủy khi người dùng rời đi mà không chọn (kiến thức nền) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: tệp sao lưu do người dùng chọn nơi lưu qua bộ chọn tệp (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER |

#### 3.6.1.3 Edge Scenario
##### 3.6.1.3.1 Write a Valid File When the Current Owner Holds No Data

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND the current owner holds no data to back up |
| | When | The user selects "Sao lưu dữ liệu" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall write 1 JSON file with 1 format version number, the settings of the current owner and 0 sessions, 0 products, 0 scripts and 0 violation events<br>The SW shall display 1 message that the backup was saved, stating 0 for each of the 4 counts<br>The SW shall change no record on the device |
| Input Data | State | No session in LIVE state<br>Backup file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Sao lưu dữ liệu"; the file picker of Android |
| | Data | The current owner holds 0 sessions, 0 products, 0 scripts and 0 violation events |
| Output Data | State | Backup file = written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the backup was saved, with 4 counts equal to 0 |
| | Data | 1 JSON file written with 0 records in the 4 data groups; 0 records changed on the device |
| Acceptance Criteria | | 1. The SW shall write exactly 1 file that is a valid backup file (accepted by LD_LocalData_UC_002_SC_MAIN_001) with 0 records in the 4 data groups.<br>2. The message shall state 0 sessions, 0 products, 0 scripts and 0 violation events.<br>3. The SW shall change 0 records on the device. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — như LD_LocalData_UC_001_SC_MAIN_001; tệp không có bản ghi vẫn là JSON hợp lệ (kiến thức nền) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: tệp sao lưu là một tệp JSON gồm phiên, sản phẩm, kịch bản, báo cáo và cài đặt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

Business Rule: Chủ hiện tại chưa có dữ liệu thì vẫn ghi một tệp hợp lệ với 0 bản ghi để tệp đó luôn khôi phục được mà không cần xử lý riêng (ASSUMPTION A-F01-046).

#### 3.6.1.4 Exception Scenario
##### 3.6.1.4.1 Report That the Backup File Cannot Be Written

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND the current owner holds data to back up <br>AND the file cannot be written |
| | When | The user selects "Sao lưu dữ liệu" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall display 1 message stating that the backup was not saved and suggesting to choose another place<br>The SW shall display no message that the backup was saved<br>The SW shall keep S12 displayed and change no record on the device |
| Input Data | State | No session in LIVE state<br>Backup file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Sao lưu dữ liệu"; the file picker of Android |
| | Data | The chosen place refuses the file or has no free space |
| Output Data | State | Backup file = not written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the backup was not saved; no success message |
| | Data | 0 files reported as saved; 0 records changed on the device; 0 network requests |
| Acceptance Criteria | | 1. The SW shall display exactly 1 message that the backup was not saved.<br>2. The SW shall display 0 messages that the backup was saved.<br>3. The records of the current owner shall be the same before and after (0 changes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — lỗi khi ghi vào nơi người dùng chọn là lỗi mà ứng dụng bắt được (kiến thức nền); việc xóa phần tệp ghi dở tùy nhà cung cấp lưu trữ nên SRS không yêu cầu |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: tệp sao lưu do người dùng chọn nơi lưu qua bộ chọn tệp (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

### 3.6.2 LocalData – Restore the Data From a JSON File
ID: LD_LocalData_UC_002<br>
Description: The SW shall add the records of a backup file chosen by the user in the file picker of Android to the data of the current owner when the user selects "Khôi phục dữ liệu", shall overwrite no existing record, and shall change nothing when the file is not valid, was made by a newer format version or cannot be applied completely.

Business Rule: Phát hành P2 (PROP-01/B6) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Khôi phục chỉ thêm, không ghi đè: mọi bản ghi trong tệp được thêm vào chủ hiện tại (khách hoặc tài khoản đang đăng nhập; tệp không mang định danh chủ) với định danh cục bộ mới, nên không bản ghi sẵn có nào bị ghi đè hay xóa; bản ghi trùng được giữ cả hai, cùng nguyên tắc như LD_AccountAuth_UC_005_SC_MAIN_001; sự kiện vi phạm đã quá thời hạn lưu giữ 12 tháng trong tệp vẫn được thêm và bị xóa ở lần dọn lưu giữ kế tiếp (LD_UserDataSync_UC_002_SC_MAIN_001). Mỗi cài đặt trong tệp chỉ áp dụng khi chủ hiện tại chưa tự đổi cài đặt đó; quyết định đồng ý không bao giờ đổi bởi khôi phục (FR-ACC-003). Khi chủ hiện tại là tài khoản đã đăng nhập, bản ghi vừa thêm là bản ghi chờ đồng bộ như bản ghi tạo mới (LD_UserDataSync_UC_001_SC_ALTERNATE_001); khi là khách, chúng chỉ ở trên máy (ASSUMPTION A-F01-048). Việc thêm là một giao dịch tất cả-hoặc-không: lỗi ở bất kỳ bước nào thì 0 thay đổi.

#### 3.6.2.1 Main Scenario
##### 3.6.2.1.1 Add the Records of the Backup File to the Data of the Current Owner

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND a valid backup file exists on the device |
| | When | The user selects "Khôi phục dữ liệu" and chooses that file in the file picker |
| | Then | The SW shall check the format version and the structure of the file before it changes any record<br>The SW shall add every session, product, script and violation event of the file to the data of the current owner without overwriting or deleting any existing record<br>The SW shall apply a setting of the file only when the current owner has not changed that setting<br>The SW shall change no consent decision<br>The SW shall mark each added record as pending upload when the current owner is a signed-in account, and keep it on the device only when the current owner is a guest<br>The SW shall display 1 message that the restore is complete, stating the number of sessions, products, scripts and violation events added |
| Input Data | State | No session in LIVE state<br>Backup file = valid |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Khôi phục dữ liệu"; the file picker of Android |
| | Data | A backup file whose format version is not newer than the installed app supports; the current owner may already hold records |
| Output Data | State | Restore = completed<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the restore is complete, with 4 counts: sessions, products, scripts and violation events added |
| | Data | Records added = records of the file; 0 existing records overwritten or deleted; 0 consent decisions changed; 0 network requests during the restore |
| Acceptance Criteria | | 1. The count of each data group of the current owner after the restore shall equal the count before plus the count in the file, with 0 existing records overwritten or deleted, while the Free limit of BR-003 is not reached.<br>2. The message shall state the number of sessions, products, scripts and violation events added.<br>3. The SW shall change 0 consent decisions and send 0 network requests during the restore. |
| Verification | | Test |
| Dependency | | LD_LocalData_UC_001_SC_MAIN_001 (Data) — a valid backup file exists on the device |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mở tệp qua bộ chọn tệp của Android, đọc và kiểm JSON rồi ghi vào Room trong một giao dịch (kiến thức nền, chưa kiểm chứng trên máy thật); cách xử lý bản ghi trùng, cài đặt và đồng ý là giả định (xem Q40) |
| Source reference | | FR-ACC-003: Màn hình đồng ý riêng, không gộp với điều khoản chung<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: khôi phục từ tệp JSON: thêm vào dữ liệu hiện có của chủ hiện tại, không ghi đè (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

⚠️ Not yet confirmed (Q40): Then/Output Data — PROP-01/B6 chốt khôi phục là thêm vào, không ghi đè, nhưng không nêu bản ghi trùng, cài đặt (giá trị đơn), quyết định đồng ý, chủ của bản ghi và việc chờ đồng bộ; giả định: bản ghi trùng giữ cả hai, cài đặt chỉ áp dụng khi chủ hiện tại chưa tự đổi, quyết định đồng ý không đổi, bản ghi thêm vào thuộc chủ hiện tại và chờ đồng bộ nếu là tài khoản (ASSUMPTION A-F01-048, A-F01-049, Q-beh-F01-22).

#### 3.6.2.2 Alternate Scenario
##### 3.6.2.2.1 Skip the Scripts Over the Free Limit and Count Them

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND a valid backup file exists on the device <br>AND the backup file holds more scripts than the owner may still save |
| | When | The user selects "Khôi phục dữ liệu" and chooses that file in the file picker |
| | Then | The SW shall add the scripts of the file in the order of the file until the current owner holds 3 saved scripts, the Free limit (BR-003)<br>The SW shall skip each further script of the file and shall not add it<br>The SW shall still add the sessions, the products and the violation events of the file<br>The SW shall display 1 message stating the number of scripts skipped because of the Free limit |
| Input Data | State | No session in LIVE state<br>Owner plan = Free<br>Backup file = valid |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Khôi phục dữ liệu"; the file picker of Android |
| | Data | Saved scripts of the current owner = 2; scripts in the file = 3; Free limit = 3 saved scripts |
| Output Data | State | Restore = completed with skipped scripts<br>Owner plan = Free |
| | Audio | Any |
| | UI | S12 shows 1 message that the restore is complete and that 2 scripts were skipped because of the Free limit |
| | Data | 1 script added; 2 scripts skipped; all sessions, products and violation events of the file added; 0 existing records overwritten |
| Acceptance Criteria | | 1. After the restore the current owner shall hold exactly 3 saved scripts, not more (Free limit of BR-003).<br>2. The message shall state 2 scripts skipped because of the Free limit.<br>3. The SW shall add 100% of the sessions, products and violation events of the file (0 of them skipped). |
| Verification | | Test |
| Dependency | | LD_LocalData_UC_001_SC_MAIN_001 (Data) — a valid backup file exists on the device |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số kịch bản đã lưu của chủ hiện tại đếm được trong Room; hành vi chặn tạo mới khi đủ giới hạn Free thuộc SessionSetup (kiến thức nền) |
| Source reference | | BR-003: Quota (Free: lưu kịch bản 3)<br>PROP-01/B6: mục vượt giới hạn Free bị bỏ qua và đếm lại cho người dùng (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

Business Rule: Giới hạn Free (BR-003) tính theo chủ hiện tại; chủ có gói Pro không bị giới hạn số kịch bản lưu. Chỉ kịch bản bị tính vào giới hạn: phiên, sản phẩm và sự kiện vi phạm của tệp vẫn được thêm; thứ tự thêm theo thứ tự trong tệp (ASSUMPTION A-F01-049).

#### 3.6.2.3 Edge Scenario
None. Nguồn không nêu ngưỡng nào cho số bản ghi hay kích thước của tệp sao lưu; tệp hợp lệ không có bản ghi được khôi phục như tệp bình thường (thêm 0 bản ghi, thông báo 0 cho từng nhóm).

#### 3.6.2.4 Exception Scenario
##### 3.6.2.4.1 Reject a File That Is Not a Valid Backup File

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND a file that is not a valid backup file exists on the device |
| | When | The user selects "Khôi phục dữ liệu" and chooses that file in the file picker |
| | Then | The SW shall display 1 message stating that the file is not a valid backup file<br>The SW shall add 0 records and change 0 existing records and 0 settings<br>The SW shall keep S12 displayed |
| Input Data | State | No session in LIVE state<br>Backup file = not valid |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Khôi phục dữ liệu"; the file picker of Android |
| | Data | A file that cannot be read as JSON, or that lacks a required group or field of the backup format, or that carries no format version |
| Output Data | State | Restore = rejected<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the file is not a valid backup file |
| | Data | 0 records added; 0 records changed; 0 settings changed; 0 network requests |
| Acceptance Criteria | | 1. The SW shall display exactly 1 message that the file is not a valid backup file.<br>2. The SW shall add 0 records and change 0 existing records and 0 settings.<br>3. The app shall keep running on S12 (0 crashes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — ứng dụng đọc và kiểm toàn bộ cấu trúc tệp trước khi ghi nên tệp hỏng không để lại thay đổi nào (kiến thức nền) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: tệp hỏng thì báo lỗi và không thay đổi gì (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER |

##### 3.6.2.4.2 Reject a Backup File Made by a Newer Version of the App

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_002_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND a backup file with a newer format version exists on the device |
| | When | The user selects "Khôi phục dữ liệu" and chooses that file in the file picker |
| | Then | The SW shall display 1 message stating that the file was made by a newer version of the app and suggesting to update the app<br>The SW shall add 0 records and change 0 existing records and 0 settings<br>The SW shall keep S12 displayed |
| Input Data | State | No session in LIVE state<br>Backup file = newer format version |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Khôi phục dữ liệu"; the file picker of Android |
| | Data | A readable backup file whose format version is greater than the highest version that the installed app supports |
| Output Data | State | Restore = rejected<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the file was made by a newer version of the app |
| | Data | 0 records added; 0 records changed; 0 settings changed; 0 network requests |
| Acceptance Criteria | | 1. The SW shall display exactly 1 message that the file was made by a newer version of the app.<br>2. The SW shall add 0 records and change 0 existing records and 0 settings.<br>3. The app shall keep running on S12 (0 crashes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — số phiên bản định dạng nằm trong tệp và được so với số lớn nhất mà bản cài đặt hỗ trợ trước khi ghi (kiến thức nền; quy tắc đánh số là giả định, xem Q39) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: tệp có phiên bản mới hơn app thì báo lỗi và không thay đổi gì (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER |

##### 3.6.2.4.3 Add Nothing When the Restore Cannot Be Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_002_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND a valid backup file exists on the device <br>AND the restore cannot be completed |
| | When | The user selects "Khôi phục dữ liệu" and chooses that file in the file picker |
| | Then | The SW shall undo every addition of this restore so that the current owner holds exactly the records held before the restore<br>The SW shall display 1 message stating that the restore was not completed and that nothing was added<br>The SW shall keep S12 displayed |
| Input Data | State | No session in LIVE state<br>Backup file = valid |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Khôi phục dữ liệu"; the file picker of Android |
| | Data | The local database cannot add all records of the file (for example the storage is full) |
| Output Data | State | Restore = not completed<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the restore was not completed and that nothing was added |
| | Data | 0 records added; the records of the current owner equal the records before the restore; 0 network requests |
| Acceptance Criteria | | 1. The count of every data group of the current owner after the failed restore shall equal the count before (0 records added).<br>2. The SW shall display exactly 1 message that the restore was not completed.<br>3. The app shall keep running on S12 (0 crashes). |
| Verification | | Test |
| Dependency | | LD_LocalData_UC_001_SC_MAIN_001 (Data) — a valid backup file exists on the device |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — ghi tất cả bản ghi trong một giao dịch Room, lỗi thì hoàn tác toàn bộ (kiến thức nền) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: khi khôi phục không thành công thì không thay đổi gì (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

### 3.6.3 LocalData – Export the Personal Data
ID: LD_LocalData_UC_003<br>
Description: The SW shall write one JSON file that lists the data the app holds about the current user to a place chosen by the user in the file picker of Android when the user selects "Xuất dữ liệu cá nhân", and shall write no audio, no sign-in token and no secret into the file.

Business Rule: Phát hành P2 (PROP-01/B6) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Tệp xuất liệt kê các nhóm dữ liệu mà app đang giữ về chủ hiện tại: thông tin tài khoản (email hoặc phương thức đăng nhập; không có ở chế độ khách), quyết định đồng ý, phiên, sản phẩm, kịch bản, sự kiện vi phạm, cài đặt, từ khóa riêng và transcript (chỉ khi đang được lưu). Tệp không gồm âm thanh (không bao giờ lưu, BR-004), token đăng nhập và chuỗi bí mật. Đã đăng nhập thì app đồng bộ một lần trước khi ghi tệp để tệp phản ánh cả dữ liệu của tài khoản trên máy chủ; không đồng bộ được thì ghi dữ liệu có trên máy kèm thông báo (ASSUMPTION A-F01-050). Đây là tiện ích cho người dùng: SRS này không khẳng định tính năng thực hiện nghĩa vụ pháp lý nào, và căn cứ pháp lý của việc xuất dữ liệu cá nhân là UNKNOWN (PD-05, Q-spec-F01-23).

#### 3.6.3.1 Main Scenario
##### 3.6.3.1.1 Export the Personal Data of a Guest From the Device

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the privacy settings screen is displayed <br>AND no session is in LIVE state |
| | When | The user selects "Xuất dữ liệu cá nhân" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall write 1 JSON file at the place chosen by the user, listing the data groups that the app holds about the guest on the device: the consent decisions, the sessions, the products, the scripts, the violation events, the settings, the personal keywords and the stored transcripts<br>The SW shall write into the file no account details (the guest has no account), no audio, no sign-in token and no secret<br>The SW shall display 1 message that the file was saved, stating the number of records written per data group<br>The SW shall change no record on the device and send no request to the network |
| Input Data | State | No session in LIVE state<br>Export file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Xuất dữ liệu cá nhân"; the file picker of Android |
| | Data | Records without an owner on the device (guest); no account; no network needed |
| Output Data | State | Export file = written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the file was saved, with the number of records per data group |
| | Data | 1 JSON file written; 0 account details in the file; 0 records changed on the device; 0 network requests |
| Acceptance Criteria | | 1. The SW shall write exactly 1 JSON file per selection of "Xuất dữ liệu cá nhân", listing the data groups of the guest that exist on the device (consent decisions, sessions, products, scripts, violation events, settings, personal keywords, stored transcripts).<br>2. The file shall contain 0 audio items, 0 sign-in tokens, 0 secrets and 0 account details.<br>3. The SW shall send 0 network requests and change 0 records. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ghi JSON qua bộ chọn tệp như LD_LocalData_UC_001_SC_MAIN_001 (kiến thức nền); căn cứ pháp lý của việc xuất dữ liệu cá nhân là UNKNOWN và không ảnh hưởng tính khả thi (xem Q41) |
| Source reference | | NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: xuất dữ liệu cá nhân: tệp JSON liệt kê dữ liệu app đang giữ về người dùng (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

⚠️ Not yet confirmed (Q41): Then/Business Rule — PROP-01/B6 nêu tệp JSON liệt kê dữ liệu app đang giữ về người dùng nhưng không nêu các nhóm cụ thể; căn cứ pháp lý của việc xuất dữ liệu cá nhân chưa kiểm chứng (UNKNOWN, PD-05) nên SRS không khẳng định nghĩa vụ pháp lý; giả định: tệp gồm các nhóm của tệp sao lưu cùng thông tin tài khoản, quyết định đồng ý, từ khóa riêng và transcript đang được lưu, và chủ đã đăng nhập thì đồng bộ một lần trước khi ghi tệp (ASSUMPTION A-F01-050, Q-beh-F01-23, Q-spec-F01-23).

Business Rule: Đây là tiện ích cho người dùng, không phải bằng chứng tuân thủ: SRS này không khẳng định tính năng thực hiện một nghĩa vụ pháp lý và không trích điều luật nào (PD-05). Khác với tệp sao lưu, tệp xuất là ảnh chụp những gì app đang giữ nên gồm cả transcript đang được lưu (chỉ khi chế độ riêng tư TẮT và mục (b) đã đồng ý, FR-SET-002), quyết định đồng ý và từ khóa riêng.

#### 3.6.3.2 Alternate Scenario
##### 3.6.3.2.1 Export the Data of the Account After a Synchronization

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the privacy settings screen is displayed <br>AND The device is online <br>AND no session is in LIVE state |
| | When | The user selects "Xuất dữ liệu cá nhân" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall run 1 synchronization of the data of the account before it writes the file, so that pending local changes are uploaded and newer records of the server are downloaded<br>The SW shall write 1 JSON file at the place chosen by the user, listing the account details (the email or the sign-in method) and the data groups of the account on the device after that synchronization<br>The SW shall write into the file no audio, no sign-in token and no secret<br>The SW shall display 1 message that the file was saved, stating the number of records written per data group |
| Input Data | State | Auth state = signed in<br>No session in LIVE state<br>Export file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Xuất dữ liệu cá nhân"; the file picker of Android |
| | Data | 1 Auth session; network available; pending local changes may exist |
| Output Data | State | Auth state = signed in<br>Export file = written |
| | Audio | Any |
| | UI | S12 shows 1 message that the file was saved, with the number of records per data group |
| | Data | 1 synchronization run; 1 JSON file written with the account details and the data groups; 0 audio items, 0 tokens and 0 secrets in the file |
| Acceptance Criteria | | 1. The SW shall run exactly 1 synchronization (the one of LD_UserDataSync_UC_001_SC_MAIN_001) before it writes the file.<br>2. The file shall list the account details (the email or the sign-in method) and the data groups of the account present on the device after that synchronization.<br>3. The file shall contain 0 audio items, 0 sign-in tokens and 0 secrets. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dùng lại đồng bộ của LD_UserDataSync_UC_001_SC_MAIN_001 trước khi ghi tệp (kiến thức nền) |
| Source reference | | NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>PROP-01/B6: xuất dữ liệu cá nhân: đã đăng nhập thì sau khi đồng bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-SYNC, IF-NETWORK-STATE, IF-LOCALDB |

#### 3.6.3.3 Edge Scenario
None. Nguồn không nêu ngưỡng nào cho số bản ghi hay kích thước của tệp xuất; nhóm dữ liệu không có bản ghi được ghi với 0 bản ghi.

#### 3.6.3.4 Exception Scenario
##### 3.6.3.4.1 Export the Data on the Device When the Synchronization Cannot Be Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the user is signed in <br>AND the privacy settings screen is displayed <br>AND the synchronization before the export cannot be completed <br>AND no session is in LIVE state |
| | When | The user selects "Xuất dữ liệu cá nhân" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall write 1 JSON file at the place chosen by the user, listing the account details and the data groups of the account as stored on the device<br>The SW shall display 1 message stating that the file contains only the data on the device and may lack newer data of the server<br>The SW shall keep the user signed in and change no record on the device |
| Input Data | State | Auth state = signed in<br>No session in LIVE state<br>Export file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Xuất dữ liệu cá nhân"; the file picker of Android |
| | Data | 1 Auth session; the device is offline or the synchronization request fails |
| Output Data | State | Auth state = signed in<br>Export file = written |
| | Audio | Any |
| | UI | S12 shows 1 message that the file contains only the data on the device |
| | Data | 1 JSON file written from the data on the device; 0 records changed; 0 sign-outs |
| Acceptance Criteria | | 1. The SW shall write exactly 1 JSON file with the account details and the data groups of the account as stored on the device.<br>2. The SW shall display exactly 1 message that the file may lack newer data of the server.<br>3. The SW shall keep the user signed in (1 Auth session) and change 0 records. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — the user is signed in |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — ứng dụng nhận biết đồng bộ thất bại hoặc không có mạng rồi vẫn ghi dữ liệu đang có trên máy (kiến thức nền) |
| Source reference | | NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>PROP-01/B6: xuất dữ liệu cá nhân: cục bộ; đã đăng nhập thì sau khi đồng bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-SYNC, IF-NETWORK-STATE, IF-LOCALDB |

##### 3.6.3.4.2 Report That the Export File Cannot Be Written

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_003_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state <br>AND the file cannot be written |
| | When | The user selects "Xuất dữ liệu cá nhân" and then chooses a place and a name for the file in the file picker |
| | Then | The SW shall display 1 message stating that the file was not saved and suggesting to choose another place<br>The SW shall display no message that the file was saved<br>The SW shall keep S12 displayed and change no record on the device |
| Input Data | State | No session in LIVE state<br>Export file = not written |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Xuất dữ liệu cá nhân"; the file picker of Android |
| | Data | The chosen place refuses the file or has no free space |
| Output Data | State | Export file = not written<br>No session in LIVE state |
| | Audio | Any |
| | UI | S12 shows 1 message that the file was not saved; no success message |
| | Data | 0 files reported as saved; 0 records changed on the device |
| Acceptance Criteria | | 1. The SW shall display exactly 1 message that the file was not saved.<br>2. The SW shall display 0 messages that the file was saved.<br>3. The records of the current owner shall be the same before and after (0 changes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — như LD_LocalData_UC_001_SC_EXCEPTION_001 (kiến thức nền) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: xuất dữ liệu cá nhân ra tệp JSON do người dùng chọn nơi lưu (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-FILE-PICKER, IF-LOCALDB |

### 3.6.4 LocalData – View the Storage Size and Clean Old Data
ID: LD_LocalData_UC_004<br>
Description: The SW shall display the storage size of the data groups sessions, reports and dictionary cache when the user selects "Dung lượng và dọn dữ liệu", shall delete the reports older than a threshold chosen by the user after the user confirms, and shall delete no script and no session in that cleaning.

Business Rule: Phát hành P2 (PROP-01/B6) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Việc dọn chỉ xóa báo cáo, tức sự kiện vi phạm của các phiên đã kết thúc quá ngưỡng người dùng chọn (30, 90 hoặc 180 ngày; tuổi tính từ lúc phiên kết thúc; báo cáo đúng bằng ngưỡng được giữ). Việc dọn không bao giờ xóa kịch bản hay phiên; xóa một phiên hay một kịch bản chỉ làm từng mục sau khi người dùng xác nhận mục đó (PROP-01/B6). Bộ nhớ đệm từ điển chỉ để xem, không dọn, vì Live Mode offline cần nó (FR-ACC-001). Khi chủ hiện tại là tài khoản đã đăng nhập, việc xóa báo cáo cũng được đồng bộ lên máy chủ ở lần đồng bộ sau (ASSUMPTION A-F01-051, A-F01-052). Cả bốn mục của "Dữ liệu của tôi" không dùng được khi có phiên ở LIVE (ASSUMPTION A-F01-053; xem LD_LocalData_UC_004_SC_EDGE_002).

#### 3.6.4.1 Main Scenario
##### 3.6.4.1.1 Show the Storage Size of Each Data Group

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the privacy settings screen is displayed <br>AND no session is in LIVE state |
| | When | The user selects "Dung lượng và dọn dữ liệu" |
| | Then | The SW shall display the size of each of the 3 data groups: the sessions (with their products, scripts and timeline items), the reports (violation events) and the dictionary cache<br>The SW shall offer 1 action to clean the reports older than a threshold and shall offer no action to clean the sessions, the scripts or the dictionary cache<br>The SW shall change no record on the device and send no request to the network |
| Input Data | State | No session in LIVE state<br>Storage screen = not displayed |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Dữ liệu của tôi" with the entry "Dung lượng và dọn dữ liệu" |
| | Data | Local data of the current owner and the dictionary cache stored on the device |
| Output Data | State | Storage screen = displayed<br>No session in LIVE state |
| | Audio | Any |
| | UI | The screen "Dung lượng và dọn dữ liệu" showing 3 groups, each with its size in KB or MB, and the cleaning action for reports |
| | Data | 3 sizes computed from the data on the device; 0 records changed; 0 network requests |
| Acceptance Criteria | | 1. The screen shall display exactly 3 sizes, one per data group (sessions, reports, dictionary cache).<br>2. The screen shall offer the cleaning for reports only (0 cleaning actions for sessions, scripts or the dictionary cache).<br>3. The SW shall change 0 records and send 0 network requests. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kích thước mỗi nhóm tính từ dữ liệu cục bộ (số byte lưu của nhóm, làm tròn khi hiển thị); cách tính do SWE.2 chọn (kiến thức nền; xem Q42) |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: xem dung lượng theo nhóm: phiên, báo cáo, bộ nhớ đệm từ điển (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

#### 3.6.4.2 Alternate Scenario
##### 3.6.4.2.1 Clean the Reports Older Than the Chosen Threshold After Confirmation

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_004_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the storage screen is displayed <br>AND the current owner holds reports older than 90 days <br>AND no session is in LIVE state |
| | When | The user chooses the threshold of 90 days, selects the cleaning of reports and confirms it in the confirmation dialog |
| | Then | The SW shall display 1 confirmation dialog stating the number of reports to delete, the size to free and that the deletion cannot be undone, before it deletes anything<br>After the user confirms, the SW shall delete the violation events of every session that ended more than 90 days ago<br>The SW shall keep every session, product and script, the reports of the sessions that ended 90 days ago or less, and the dictionary cache<br>The SW shall display 1 message stating the number of reports deleted and the size freed, and shall refresh the 3 sizes |
| Input Data | State | Storage screen = displayed<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the screen "Dung lượng và dọn dữ liệu" showing 3 sizes and the cleaning action for reports |
| | Data | At least 1 session of the current owner ended more than 90 days ago and has stored violation events; threshold = 90 days (one of 30, 90 and 180 days) |
| Output Data | State | Storage screen = displayed<br>Reports older than the threshold = deleted |
| | Audio | Any |
| | UI | The screen shows 1 message with the number of reports deleted and the size freed, and the 3 sizes refreshed |
| | Data | 0 violation events of sessions ended more than 90 days ago; sessions, products and scripts unchanged; 0 sessions and 0 scripts deleted; the deletion pending upload when the owner is a signed-in account |
| Acceptance Criteria | | 1. The SW shall delete 0 records before the user confirms in the dialog.<br>2. After the confirmation the device shall hold 0 violation events of sessions that ended more than 90 days ago and the same numbers of sessions, products and scripts as before (0 sessions and 0 scripts deleted).<br>3. The message shall state the number of reports deleted and the size freed. |
| Verification | | Test |
| Dependency | | LD_LocalData_UC_004_SC_MAIN_001 (State) — the storage screen is displayed |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa các hàng sự kiện vi phạm theo thời điểm kết thúc của phiên bằng một truy vấn Room (kiến thức nền); mức ngưỡng và việc đồng bộ phần đã xóa là giả định (xem Q42) |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>PROP-01/B6: dọn báo cáo cũ hơn ngưỡng người dùng chọn; không xóa kịch bản hay phiên khi chưa xác nhận từng mục (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

⚠️ Not yet confirmed (Q42): Then/Output Data — PROP-01/B6 chốt việc dọn báo cáo cũ hơn ngưỡng người dùng chọn nhưng không nêu các mức ngưỡng, cách tính tuổi báo cáo, việc đồng bộ phần đã xóa và cách đo dung lượng; giả định: ba mức 30, 90 hoặc 180 ngày, tuổi tính từ lúc phiên kết thúc, báo cáo đúng bằng ngưỡng được giữ, phần đã xóa cũng bị xóa trên máy chủ ở lần đồng bộ sau khi đã đăng nhập, kích thước là số byte lưu của từng nhóm làm tròn khi hiển thị (ASSUMPTION A-F01-051, A-F01-052, Q-beh-F01-24).

Business Rule: Xóa báo cáo làm lịch sử và xu hướng vi phạm qua các phiên (FR-RPT-003) mất các điểm dữ liệu đã xóa; vì vậy hộp thoại xác nhận nêu số báo cáo, dung lượng giải phóng và việc không hoàn tác được. Chủ đã đăng nhập thì việc xóa được đưa vào đồng bộ để bản trên máy chủ cũng bị xóa ở lần đồng bộ sau (ASSUMPTION A-F01-052).

#### 3.6.4.3 Edge Scenario
##### 3.6.4.3.1 Keep the Report Whose Age Equals the Threshold

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_004_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | the storage screen is displayed <br>AND the current owner holds reports at the 90-day boundary <br>AND no session is in LIVE state |
| | When | The user chooses the threshold of 90 days, selects the cleaning of reports and confirms it in the confirmation dialog |
| | Then | The SW shall delete the violation events of the session that ended 91 days ago<br>The SW shall keep the violation events of the session that ended 90 days ago<br>The SW shall display 1 message stating that 1 report was deleted |
| Input Data | State | Storage screen = displayed<br>No session in LIVE state |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), the screen "Dung lượng và dọn dữ liệu" showing 3 sizes and the cleaning action for reports |
| | Data | 1 report of a session ended 90 days ago and 1 report of a session ended 91 days ago; threshold = 90 days |
| Output Data | State | Storage screen = displayed<br>Reports older than the threshold = deleted |
| | Audio | Any |
| | UI | The screen shows 1 message that 1 report was deleted |
| | Data | 1 report deleted (91 days); 1 report kept (90 days); 0 sessions and 0 scripts deleted |
| Acceptance Criteria | | 1. The SW shall delete exactly 1 report, the one of the session that ended 91 days ago.<br>2. The report of the session that ended 90 days ago shall remain on the device.<br>3. The message shall state that 1 report was deleted. |
| Verification | | Test |
| Dependency | | LD_LocalData_UC_004_SC_MAIN_001 (State) — the storage screen is displayed |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh tuổi báo cáo với ngưỡng bằng một truy vấn Room (kiến thức nền) |
| Source reference | | FR-RPT-003: Lịch sử phiên và xu hướng vi phạm qua các phiên<br>PROP-01/B6: dọn báo cáo cũ hơn ngưỡng người dùng chọn (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-LOCALDB |

##### 3.6.4.3.2 Disable the Data Entries While a Session Is in LIVE State

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_LocalData_UC_004_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | no session is in LIVE state |
| | When | A session enters LIVE state |
| | Then | The SW shall display S10 (Live Mode) with 0 entries to S12<br>The SW shall keep the 4 entries "Sao lưu dữ liệu", "Khôi phục dữ liệu", "Xuất dữ liệu cá nhân" and "Dung lượng và dọn dữ liệu" unavailable while the session is in LIVE state, so that no backup, restore, export or cleaning can start<br>The SW shall make the 4 entries available again after the session leaves LIVE state |
| Input Data | State | Session state = PRECHECK before the event |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Local data of the current owner |
| Output Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) with 0 entries to S12; the 4 entries of the section "Dữ liệu của tôi" unavailable until the session leaves LIVE state |
| | Data | 0 backups, 0 restores, 0 exports and 0 cleanings started during the LIVE session; 0 records changed |
| Acceptance Criteria | | 1. While a session is in LIVE state the SW shall offer 0 entries to S12 on S10, and the 4 entries of the section "Dữ liệu của tôi" shall be unavailable (0 operations can start).<br>2. The local data of the current owner shall be unchanged by this event (0 records changed).<br>3. After the session leaves LIVE state the 4 entries shall be available again. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái phiên LIVE đọc được qua IF-SYNC-SESSION-STATE; S10 không có lối vào S12 (giả định như Q13) |
| Source reference | | FR-ACC-001: Live Mode PHẢI dùng được khi offline với các phiên đã tải về<br>S10: Live Mode<br>S12: Cài đặt/Quyền riêng tư<br>PROP-01/B6: mục dung lượng và dọn dữ liệu không khả dụng khi có phiên ở LIVE (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SYNC-SESSION-STATE |

Business Rule: PROP-01/B6 chỉ nêu việc không khả dụng khi LIVE cho mục dọn dữ liệu; SRS này áp dụng cho cả bốn mục vì S12 không mở được từ Live và cả bốn mục đọc hoặc ghi nhiều dữ liệu cục bộ trong khi Live Mode phải chạy offline ổn định (ASSUMPTION A-F01-053).

#### 3.6.4.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — người dùng chỉ chọn một trong 3 mức ngưỡng cố định nên không có đầu vào sai; (2) dịch vụ ngoài — việc xem dung lượng và dọn dùng dữ liệu cục bộ, không dùng mạng; (3) phần cứng — không dùng micro, loa hay rung. Nguồn không nêu hành vi khi ghi cục bộ thất bại nên không viết scenario cho trường hợp đó.

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001 (độ trễ cảnh báo từ cấm) thuộc LiveGuardian theo registry; AC-ACC-001 chỉ trích AC-LIVE-002 và NFR-PERF-001 trong Acceptance Criteria của LD_AccountAuth_UC_002_SC_MAIN_001 để chứng tỏ Live offline không kém Live online. Nguồn không nêu ngân sách thời gian cho đăng nhập, đồng bộ, dọn dữ liệu hay tải telemetry nên không viết NFR hiệu năng và không đặt ngưỡng thay nguồn.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Cách xử lý lỗi của function này nằm ở scenario: lỗi đồng bộ (LD_UserDataSync_UC_001_SC_EXCEPTION_001), lỗi tải telemetry (LD_UserDataSync_UC_003_SC_EXCEPTION_001) và xóa tài khoản không hoàn tất (LD_AccountAuth_UC_003_SC_EXCEPTION_001).

## 4.3 Security & Privacy Requirements

### 4.3.1 User Table Row-Level Security

| ID | LD_NFR_SECURITY_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall enforce Row-Level Security on every table that holds user data in the Supabase Postgres database, so that a request made with the JWT of a user reads and writes only the rows that belong to that user (`user_id = auth.uid()`, directly or through the parent `live_sessions` row). |
| Acceptance Criteria | 1. Row-Level Security shall be enabled on 13 of 13 user tables: `users` (by `id`), `subscriptions`, `usage_quotas`, `live_sessions`, `term_reports` and the consent records (by `user_id`), `panic_templates` (by `owner`), and `products`, `scripts`, `script_blocks`, `timeline_items`, `violation_events`, `mandatory_events` (through the parent `live_sessions` row).<br>2. With 2 test users A and B who each own 3 sessions, a query made with the JWT of A on each user table shall return 0 rows owned by B.<br>3. A request made without a JWT shall return 0 rows from each user table and shall write 0 rows.<br>4. A write made with the JWT of A that sets the owner to B shall be rejected, leaving 0 rows inserted or changed. |
| Verification | Test |
| Source reference | NFR-SEC-002: RLS cho mọi bảng người dùng (`user_id = auth.uid()`)<br>G9: Thiếu bảo mật/quyền riêng tư<br>§6: Supabase qua HTTPS, JWT, RLS |
| Priority | High |

⚠️ Not yet confirmed (Q26): Acceptance Criteria 1 — §7.1 chỉ có cột `user_id` ở `subscriptions`, `usage_quotas`, `live_sessions`, `term_reports`; `users` dùng `id`, `panic_templates` dùng `owner` (null là mẫu hệ thống), các bảng con (`products`, `scripts`, `script_blocks`, `timeline_items`, `violation_events`, `mandatory_events`) không có `user_id` và không có bảng đồng ý; giả định chính sách đi qua bảng cha `live_sessions` và thêm bảng bản ghi đồng ý có `user_id` (ASSUMPTION A-F01-026, Q-spec-F01-16).

Business Rule: Chỉ phần "bảng người dùng" của NFR-SEC-002 thuộc function này; phần "từ điển chỉ admin ghi" là LD_NFR_SECURITY_004 thuộc DictionarySync theo registry. Thử nghiệm chính sách là bước "Test policy" của nguồn.

### 4.3.2 Consent, Withdrawal, Deletion and Notice

| ID | LD_NFR_PRIVACY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall provide the data-subject controls of NFR-PRIV-001, namely separate consent, withdrawal of each consent item, deletion of the account with its data and a data-processing notice, and shall make no statement that the data processing complies with the law or has been legally reviewed. |
| Acceptance Criteria | 1. The consent screen shall be separate from the general terms and shall give 1 switch for each of the 3 consent items, with items (b) and (c) off by default (LD_ConsentPrivacy_UC_001_SC_MAIN_001).<br>2. S12 shall let the user withdraw each of the 3 consent items separately with 1 action, after which the processing of that item shall stop: 0 transcripts stored after (b), 0 telemetry events sent after (c) and 0 ASR starts after (a) (LD_ConsentPrivacy_UC_002_SC_MAIN_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002).<br>3. S12 shall let the user delete the account and all its data inside the app with 2 actions (select "Xóa tài khoản", confirm), with the result defined in LD_AccountAuth_UC_003_SC_MAIN_001.<br>4. The consent screen and S12 shall each give 1 entry that opens the data-processing notice (LD_ConsentPrivacy_UC_004_SC_MAIN_001).<br>5. The app shall contain 0 user-visible statements that the data processing has been legally reviewed or complies with a law or decree. |
| Verification | Inspection |
| Source reference | NFR-PRIV-001: Tuân thủ PDPL 91/2025 và NĐ 356/2025: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>FR-ACC-003: màn hình đồng ý riêng, không gộp điều khoản chung; rút lại được từng mục<br>FR-ACC-002: Xóa tài khoản và toàn bộ dữ liệu ngay trong app<br>R3: PDPL 91/2025/QH15, NĐ 356/2025/NĐ-CP<br>G9: Thiếu bảo mật/quyền riêng tư |
| Priority | Critical |

⚠️ Not yet confirmed (Q15): Description/Verification — nguồn ghi cách đo là "Review pháp lý" nhưng dự án không có luật sư (PD-05) nên Verification là Inspection và chỉ kiểm các hành vi quan sát được ở Acceptance Criteria; điều khoản cụ thể của PDPL 91/2025/QH15 và NĐ 356/2025/NĐ-CP chưa được xác minh từ nguồn bậc 1 nên là `UNKNOWN`; tài liệu này không khẳng định đã tuân thủ hay đã rà soát pháp lý (ASSUMPTION A-F01-015, Q-spec-F01-09).

Business Rule: Yêu cầu này là tập hợp hành vi quan sát được do function sở hữu; mốc thời hạn và nội dung công bố theo luật là `UNKNOWN` cho tới khi tra được nguồn bậc 1.

### 4.3.3 No Voiceprint and No Speaker Identification

| ID | LD_NFR_PRIVACY_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall not create a voiceprint and shall not identify the speaker: no speaker embedding, no speaker identifier and no voice feature vector shall be computed, stored or sent. |
| Acceptance Criteria | 1. The review of the source code shall find 0 calls that compute a voiceprint, a speaker embedding or a speaker identity from audio or ASR output.<br>2. The local database and the server schema shall contain 0 tables or columns that hold a voiceprint, a speaker identifier or a voice feature vector.<br>3. The telemetry event (5 fields) and the synchronization payload shall contain 0 speaker identifiers. |
| Verification | Inspection |
| Source reference | NFR-PRIV-002: Không tạo voiceprint hay định danh người nói<br>BR-004: Không lưu âm thanh dưới mọi hình thức |
| Priority | High |

Business Rule: Không có voiceprint thì ứng dụng không tự tạo dữ liệu nhận dạng người nói; nguồn nêu rủi ro dữ liệu sinh trắc học ở §9.2 và xử lý bằng BR-004 (không lưu âm thanh). Việc giọng nói có là dữ liệu sinh trắc học theo luật hay không là `UNKNOWN` (xem Q15).

### 4.3.4 No Audio Stored and No Transcript Sent Without Consent

| ID | LD_NFR_PRIVACY_111 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall store no audio in any form on the device or on the server and shall send no transcript to the server without the consent for transcript storage. |
| Acceptance Criteria | 1. After a LIVE session of any length, the app-private storage and the cache shall contain 0 audio files and 0 persisted audio buffers.<br>2. The server shall hold 0 audio files and 0 transcript rows of the user after a LIVE session.<br>3. A capture of the app network traffic during and after a LIVE session with consent (b) not granted shall show 0 requests carrying transcript text. |
| Verification | Test |
| Source reference | BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>FR-SET-002: Chế độ riêng tư mặc định BẬT: không lưu âm thanh, không lưu transcript<br>§7.2: Âm thanh không bao giờ lưu |
| Priority | Critical |

Business Rule: BR-004 là ràng buộc không hoãn. Các scenario thực hiện: LD_ConsentPrivacy_UC_003_SC_MAIN_001, LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_003_SC_EDGE_001, LD_UserDataSync_UC_001_SC_ALTERNATE_004 và LD_UserDataSync_UC_002_SC_MAIN_001; LiveGuardian ghi sự kiện vi phạm chỉ gồm cụm khớp (LD_GuardianAlert_UC_001_SC_MAIN_001).

Ghi chú phạm vi (không có requirement): NFR-SEC-001 (không có secret trong APK) và NFR-SEC-003 (giới hạn Edge Function) thuộc F03 theo registry; phần "từ điển chỉ admin ghi" của NFR-SEC-002 là LD_NFR_SECURITY_004 thuộc DictionarySync.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-USE-001, NFR-A11Y-001 và NFR-MAINT-001 thuộc AppSettings theo registry. S01, S02 và màn hình đồng ý chỉ có chuỗi giao diện; function này không đặt màu, cỡ chữ hay bố cục.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Việc không đồng bộ, không tải telemetry và không dọn dữ liệu khi phiên ở LIVE (LD_UserDataSync_UC_001_SC_ALTERNATE_003) giữ CPU, mạng và pin cho Live.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. The function reads and writes only local and server data and draws only app UI; the microphone, speaker, vibration and screen use of a LIVE session belong to LiveSessionLifecycle, LiveGuardian and LiveTeleprompter (Out of Scope in section 2.2).

## 5.2 Operating System Impact

### 5.2.1 Background task scheduling (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_UserDataSync_UC_001_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_003,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_004,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_005,<br>LD_UserDataSync_UC_001_SC_EXCEPTION_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_003_SC_EXCEPTION_001 |
| Resource Type | Background task scheduling |
| Impact Type | Constraint |
| Impact Description | The SW shall use Background task scheduling to run the synchronization and the telemetry upload only while no session is in LIVE state and to retry them at the next trigger. |
| Severity | High |
| Risk | Synchronization or upload may run late - because the platform can delay deferred background work while the device is idle. |

### 5.2.2 Credential Manager (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_003,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_004 |
| Resource Type | Credential Manager |
| Impact Type | Usage |
| Impact Description | The SW shall use the Android Credential Manager to show the system account picker and to obtain the Google identity of the account the user selects, which Supabase Auth turns into a session. |
| Severity | Low |
| Risk | Google sign-in may be unavailable - because the Credential Manager needs Google Play services and a Google account on the device, which some devices lack. |

### 5.2.3 Browser (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_008_SC_MAIN_001,<br>LD_AccountAuth_UC_008_SC_EXCEPTION_001 |
| Resource Type | Browser (web link handler) |
| Impact Type | Usage |
| Impact Description | The SW shall use the browser of the device to open the account-deletion web page at ACCOUNT_DELETION_URL when the user selects "Xin xóa tài khoản qua web". |
| Severity | Low |
| Risk | The page may not open - because the device can be offline or can have no application able to open a web address. |

### 5.2.4 Document picker (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_LocalData_UC_001_SC_MAIN_001,<br>LD_LocalData_UC_001_SC_ALTERNATE_001,<br>LD_LocalData_UC_001_SC_EDGE_001,<br>LD_LocalData_UC_001_SC_EXCEPTION_001,<br>LD_LocalData_UC_002_SC_MAIN_001,<br>LD_LocalData_UC_002_SC_ALTERNATE_001,<br>LD_LocalData_UC_002_SC_EXCEPTION_001,<br>LD_LocalData_UC_002_SC_EXCEPTION_002,<br>LD_LocalData_UC_002_SC_EXCEPTION_003,<br>LD_LocalData_UC_003_SC_MAIN_001,<br>LD_LocalData_UC_003_SC_ALTERNATE_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_002 |
| Resource Type | Document picker (file picker of Android) |
| Impact Type | Usage |
| Impact Description | The SW shall use the file picker of Android to let the user choose the place and the name of the backup file and of the personal-data export file and to choose the backup file to restore, without a storage permission and without access to any other file. |
| Severity | Low |
| Risk | A chosen place may refuse the file or disappear - because the file provider behind it (a cloud-storage application, a memory card) is outside the control of the app and can fail or be unavailable. |

## 5.3 Communication Impact

### 5.3.1 HTTPS network (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_001,<br>LD_AccountAuth_UC_001_SC_MAIN_002,<br>LD_AccountAuth_UC_001_SC_MAIN_003,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_003,<br>LD_AccountAuth_UC_003_SC_MAIN_001,<br>LD_AccountAuth_UC_003_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_006_SC_MAIN_001,<br>LD_AccountAuth_UC_006_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_006_SC_EXCEPTION_001,<hr>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001,<hr>LD_LocalData_UC_003_SC_ALTERNATE_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_001,<hr>LD_UserDataSync_UC_001_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_001_SC_EXCEPTION_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_003_SC_EXCEPTION_001 |
| Resource Type | HTTPS network |
| Impact Type | Usage |
| Impact Description | The SW shall use the HTTPS network to send the sign-in, sign-out, account-deletion, synchronization and telemetry-upload requests to Supabase and to the telemetry sink and to receive their responses. |
| Severity | Low |
| Risk | A request may fail or time out - because the Wi-Fi or cellular link can drop while the request is in flight. |

### 5.3.2 HTTPS network (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_002_SC_MAIN_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_002,<br>LD_AccountAuth_UC_004_SC_MAIN_001,<br>LD_AccountAuth_UC_004_SC_ALTERNATE_001,<hr>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003,<br>LD_ConsentPrivacy_UC_003_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_003_SC_EDGE_001,<hr>LD_UserDataSync_UC_001_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_003,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_004,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_005,<br>LD_UserDataSync_UC_001_SC_EDGE_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_003 |
| Resource Type | HTTPS network |
| Impact Type | Constraint |
| Impact Description | The SW shall use the HTTPS network to send only the records of the signed-in user under the JWT of that user, with no audio, no transcript text and no user identifier in telemetry, to send no request while a session is in LIVE state, to send no request that carries a user record or a consent record while the user is in guest mode, and to send no personal keyword and no violation event produced by a personal keyword in any synchronization or telemetry request. |
| Severity | High |
| Risk | Data that must stay on the device may leave it - because the upload payload is built from local data that can contain transcripts and a wrong filter would send them. |

### 5.3.3 Network connectivity state (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_001,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_002,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_003,<br>LD_AccountAuth_UC_002_SC_MAIN_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_002,<br>LD_AccountAuth_UC_003_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_006_SC_MAIN_001,<br>LD_AccountAuth_UC_006_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_006_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_008_SC_MAIN_001,<br>LD_AccountAuth_UC_008_SC_EXCEPTION_001,<hr>LD_LocalData_UC_003_SC_ALTERNATE_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_001,<hr>LD_UserDataSync_UC_001_SC_MAIN_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_003,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_004,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_005,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_002 |
| Resource Type | Network connectivity state |
| Impact Type | Usage |
| Impact Description | The SW shall use the network connectivity state to decide whether sign-in, the revocation of the session at sign-out, account deletion and the opening of the account-deletion web page can start, to decide whether the synchronization before an export of personal data can run, and to start the synchronization and the upload when the connection is regained. |
| Severity | Low |
| Risk | A request may start on a link without internet access - because the connectivity state can report a connected network that cannot reach the server. |

### 5.3.4 Email delivery through SMTP (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_001,<br>LD_AccountAuth_UC_001_SC_EXCEPTION_003 |
| Resource Type | Email delivery through SMTP |
| Impact Type | Constraint |
| Impact Description | The SW shall rely on the project's own SMTP service (SMTP_PROVIDER), through Supabase Auth, to deliver each email one-time code, within a limit on the number of emails sent in one hour that is shared by all users of the project and whose value is UNKNOWN until verified. |
| Severity | Medium |
| Risk | Email sign-in may be refused for every user - because the hourly sending limit is shared by the whole project and a burst of requests can reach it, while the value of the limit is not verified. |

## 5.4 Memory / Storage Impact

### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_002,<br>LD_AccountAuth_UC_001_SC_MAIN_003,<br>LD_AccountAuth_UC_002_SC_MAIN_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_002,<br>LD_AccountAuth_UC_004_SC_MAIN_001,<br>LD_AccountAuth_UC_004_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_005_SC_MAIN_001,<br>LD_AccountAuth_UC_005_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_005_SC_ALTERNATE_002,<br>LD_AccountAuth_UC_005_SC_ALTERNATE_003,<br>LD_AccountAuth_UC_005_SC_ALTERNATE_004,<br>LD_AccountAuth_UC_005_SC_EDGE_001,<br>LD_AccountAuth_UC_005_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_006_SC_MAIN_001,<br>LD_AccountAuth_UC_006_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_006_SC_EDGE_001,<br>LD_AccountAuth_UC_006_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_007_SC_ALTERNATE_001,<hr>LD_ConsentPrivacy_UC_001_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_001_SC_MAIN_002,<br>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002,<br>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003,<br>LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004,<br>LD_ConsentPrivacy_UC_002_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002,<br>LD_ConsentPrivacy_UC_003_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_003_SC_EDGE_001,<hr>LD_LocalData_UC_001_SC_MAIN_001,<br>LD_LocalData_UC_001_SC_EDGE_001,<br>LD_LocalData_UC_001_SC_EXCEPTION_001,<br>LD_LocalData_UC_002_SC_MAIN_001,<br>LD_LocalData_UC_002_SC_ALTERNATE_001,<br>LD_LocalData_UC_002_SC_EXCEPTION_003,<br>LD_LocalData_UC_003_SC_MAIN_001,<br>LD_LocalData_UC_003_SC_ALTERNATE_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_001,<br>LD_LocalData_UC_003_SC_EXCEPTION_002,<br>LD_LocalData_UC_004_SC_MAIN_001,<br>LD_LocalData_UC_004_SC_ALTERNATE_001,<br>LD_LocalData_UC_004_SC_EDGE_001,<hr>LD_Onboarding_UC_001_SC_MAIN_001,<br>LD_Onboarding_UC_001_SC_MAIN_002,<br>LD_Onboarding_UC_001_SC_MAIN_003,<br>LD_Onboarding_UC_001_SC_ALTERNATE_001,<br>LD_Onboarding_UC_001_SC_ALTERNATE_002,<br>LD_Onboarding_UC_001_SC_EDGE_001,<hr>LD_UserDataSync_UC_001_SC_MAIN_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_003,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_004,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_005,<br>LD_UserDataSync_UC_001_SC_EDGE_001,<br>LD_UserDataSync_UC_001_SC_EXCEPTION_001,<br>LD_UserDataSync_UC_003_SC_MAIN_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_002,<br>LD_UserDataSync_UC_003_SC_EXCEPTION_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to store and read the owner of each record (an account or the guest), the guest-mode marker, the consent records, the onboarding-completed marker, the default industries, the pending-upload marks, the stored sessions and scripts, the violation events, the transcripts, the telemetry queue and the anonymous install identifier, to read the data of the current owner that goes into a backup file or an export file, to add the records of a backup file that the user restores, and to read the size of each data group and delete the reports that the user cleans. |
| Severity | Low |
| Risk | A saved change may be lost - because the process can be killed before the write completes. |

### 5.4.2 Room (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_003_SC_MAIN_001,<br>LD_AccountAuth_UC_003_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_005_SC_MAIN_001,<br>LD_AccountAuth_UC_005_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_006_SC_ALTERNATE_001,<hr>LD_ConsentPrivacy_UC_002_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_003_SC_MAIN_001,<br>LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001,<br>LD_ConsentPrivacy_UC_003_SC_EDGE_001,<hr>LD_LocalData_UC_002_SC_MAIN_001,<br>LD_LocalData_UC_002_SC_EXCEPTION_003,<br>LD_LocalData_UC_004_SC_ALTERNATE_001,<br>LD_LocalData_UC_004_SC_EDGE_001,<hr>LD_UserDataSync_UC_001_SC_ALTERNATE_004,<br>LD_UserDataSync_UC_001_SC_ALTERNATE_005,<br>LD_UserDataSync_UC_002_SC_MAIN_001,<br>LD_UserDataSync_UC_002_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_002_SC_EDGE_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_001,<br>LD_UserDataSync_UC_003_SC_ALTERNATE_003 |
| Resource Type | Room |
| Impact Type | Constraint |
| Impact Description | The SW shall use the Room database to keep each kind of user data on the device only while its rule allows: violation events for 12 months, transcripts for 30 days and only while the privacy mode is OFF and consent (b) is granted, telemetry events only while consent (c) is granted, all rows of the account until the user deletes the account after the backend accepted the request or signs out with the option "Xóa dữ liệu trên máy", and the records without an owner until the user moves them to an account in one all-or-nothing transaction; the personal keywords and the violation events produced by them stay in the database only, with no copy in the telemetry queue or in an upload; the records of a restored backup file are added in one all-or-nothing transaction without overwriting any record; the cleaning of reports deletes only the violation events older than the threshold chosen by the user and never a script or a session; the database holds no audio. |
| Severity | High |
| Risk | Data may stay on the device longer than its rule allows - because the purge runs only when the app starts or on a 24-hour schedule and a withdrawal or a deletion must remove rows from several tables, and a change of owner that stops half-way could separate a session from its scripts, and a restore that stops half-way could add a session without its scripts. |

### 5.4.3 Encrypted key-value storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_001_SC_MAIN_002,<br>LD_AccountAuth_UC_001_SC_MAIN_003,<br>LD_AccountAuth_UC_002_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_003_SC_MAIN_001,<br>LD_AccountAuth_UC_006_SC_MAIN_001,<br>LD_AccountAuth_UC_006_SC_ALTERNATE_001,<br>LD_AccountAuth_UC_006_SC_EXCEPTION_001,<br>LD_AccountAuth_UC_007_SC_MAIN_001 |
| Resource Type | Encrypted key-value storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the Encrypted key-value storage to keep the Supabase Auth session and the cached Pro entitlement on the device so that the user stays signed in while offline, and to delete both when the user signs out. |
| Severity | Low |
| Risk | The stored session may be lost or unreadable - because the support status of the encrypted key-value library is UNKNOWN at this stage. |

### 5.4.4 Internal storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AccountAuth_UC_003_SC_MAIN_001,<hr>LD_UserDataSync_UC_001_SC_EXCEPTION_001,<br>LD_UserDataSync_UC_002_SC_ALTERNATE_001 |
| Resource Type | Internal storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the internal storage (app-private files) to keep the technical log entries for 30 days and to delete the app-private files of the account when the account is deleted. |
| Severity | Low |
| Risk | None identified. The files only hold the technical log entries described in these scenarios and are removed with the account. |

⚠️ Not yet confirmed (Q4): 5.4.3 — thư viện kho khóa-giá trị mã hóa có được hỗ trợ ở phiên bản Android mục tiêu hay không là `UNKNOWN`; SWE.1 chỉ ghi nhu cầu lưu phiên đăng nhập trên thiết bị (ASSUMPTION A-F01-004, Q-spec-F01-03).

Note: Các scenario không có mục nào ở section 5 vì không dùng thêm tài nguyên (chỉ đóng hộp thoại hoặc hiển thị màn hình tĩnh): LD_AccountAuth_UC_003_SC_ALTERNATE_001, LD_AccountAuth_UC_004_SC_ALTERNATE_002, LD_AccountAuth_UC_004_SC_ALTERNATE_003, LD_AccountAuth_UC_006_SC_ALTERNATE_002, LD_AccountAuth_UC_006_SC_EDGE_002, LD_AccountAuth_UC_007_SC_ALTERNATE_002, LD_AccountAuth_UC_008_SC_ALTERNATE_001 (nội dung trang web ngoài app, kiểm bằng Inspection), LD_ConsentPrivacy_UC_004_SC_MAIN_001, LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001, LD_LocalData_UC_004_SC_EDGE_002 (lý do ghi ở Q&A part của function; EDGE_002 chỉ vô hiệu điều khiển trên giao diện).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-ACC-001 | LD_AccountAuth_UC_001_SC_MAIN_001, LD_AccountAuth_UC_001_SC_MAIN_002, LD_AccountAuth_UC_001_SC_MAIN_003, LD_AccountAuth_UC_001_SC_EXCEPTION_001, LD_AccountAuth_UC_001_SC_EXCEPTION_002, LD_AccountAuth_UC_002_SC_MAIN_001, LD_AccountAuth_UC_002_SC_ALTERNATE_001, LD_Onboarding_UC_001_SC_ALTERNATE_001, LD_UserDataSync_UC_001_SC_MAIN_001, LD_UserDataSync_UC_001_SC_ALTERNATE_002, LD_UserDataSync_UC_001_SC_ALTERNATE_003, LD_UserDataSync_UC_001_SC_EXCEPTION_001, LD_AccountAuth_UC_001_SC_EXCEPTION_003, LD_AccountAuth_UC_001_SC_EXCEPTION_004, LD_AccountAuth_UC_002_SC_ALTERNATE_002, LD_AccountAuth_UC_004_SC_MAIN_001, LD_AccountAuth_UC_004_SC_ALTERNATE_001, LD_AccountAuth_UC_004_SC_ALTERNATE_002, LD_AccountAuth_UC_004_SC_ALTERNATE_003, LD_AccountAuth_UC_005_SC_MAIN_001, LD_AccountAuth_UC_005_SC_ALTERNATE_001, LD_AccountAuth_UC_005_SC_ALTERNATE_002, LD_AccountAuth_UC_005_SC_ALTERNATE_003, LD_AccountAuth_UC_005_SC_ALTERNATE_004, LD_AccountAuth_UC_005_SC_EDGE_001, LD_AccountAuth_UC_005_SC_EXCEPTION_001, LD_AccountAuth_UC_006_SC_MAIN_001, LD_AccountAuth_UC_006_SC_ALTERNATE_001, LD_AccountAuth_UC_006_SC_ALTERNATE_002, LD_AccountAuth_UC_006_SC_EDGE_001, LD_AccountAuth_UC_006_SC_EDGE_002, LD_AccountAuth_UC_006_SC_EXCEPTION_001, LD_AccountAuth_UC_007_SC_MAIN_001, LD_AccountAuth_UC_007_SC_ALTERNATE_001, LD_AccountAuth_UC_007_SC_ALTERNATE_002, LD_Onboarding_UC_001_SC_ALTERNATE_002, LD_UserDataSync_UC_001_SC_EDGE_001, LD_LocalData_UC_004_SC_MAIN_001, LD_LocalData_UC_004_SC_EDGE_002 |
| FR-ACC-002 | LD_NFR_PRIVACY_001, LD_AccountAuth_UC_003_SC_MAIN_001, LD_AccountAuth_UC_003_SC_ALTERNATE_001, LD_AccountAuth_UC_003_SC_EXCEPTION_001, LD_ConsentPrivacy_UC_004_SC_MAIN_001, LD_AccountAuth_UC_007_SC_MAIN_001, LD_AccountAuth_UC_008_SC_MAIN_001, LD_AccountAuth_UC_008_SC_ALTERNATE_001, LD_AccountAuth_UC_008_SC_EXCEPTION_001 |
| FR-ACC-003 | LD_NFR_PRIVACY_001, LD_NFR_PRIVACY_111, LD_ConsentPrivacy_UC_001_SC_MAIN_001, LD_ConsentPrivacy_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_MAIN_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_003_SC_MAIN_001, LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_003_SC_EDGE_001, LD_ConsentPrivacy_UC_004_SC_MAIN_001, LD_UserDataSync_UC_001_SC_ALTERNATE_004, LD_UserDataSync_UC_002_SC_EDGE_001, LD_UserDataSync_UC_003_SC_MAIN_001, LD_UserDataSync_UC_003_SC_ALTERNATE_001, LD_UserDataSync_UC_003_SC_ALTERNATE_002, LD_UserDataSync_UC_003_SC_EXCEPTION_001, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004, LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001, LD_UserDataSync_UC_003_SC_ALTERNATE_003, LD_LocalData_UC_002_SC_MAIN_001 |
| FR-SET-002 | LD_NFR_PRIVACY_111, LD_ConsentPrivacy_UC_003_SC_MAIN_001, LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_003_SC_EDGE_001 |
| BR-004 | LD_NFR_PRIVACY_002, LD_NFR_PRIVACY_111, LD_ConsentPrivacy_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_002_SC_MAIN_001, LD_ConsentPrivacy_UC_003_SC_MAIN_001, LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_003_SC_EDGE_001, LD_UserDataSync_UC_001_SC_ALTERNATE_004, LD_UserDataSync_UC_002_SC_MAIN_001, LD_UserDataSync_UC_002_SC_ALTERNATE_001, LD_AccountAuth_UC_005_SC_MAIN_001, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003, LD_LocalData_UC_001_SC_MAIN_001 |
| BR-005 | LD_Onboarding_UC_001_SC_MAIN_001, LD_Onboarding_UC_001_SC_MAIN_002 |
| AC-ACC-001 | LD_AccountAuth_UC_002_SC_MAIN_001, LD_AccountAuth_UC_002_SC_ALTERNATE_001, LD_AccountAuth_UC_002_SC_ALTERNATE_002 |
| AC-ACC-002 | LD_AccountAuth_UC_003_SC_MAIN_001, LD_AccountAuth_UC_003_SC_ALTERNATE_001, LD_AccountAuth_UC_003_SC_EXCEPTION_001 |
| NFR-PRIV-001 | LD_NFR_PRIVACY_001, LD_AccountAuth_UC_003_SC_MAIN_001, LD_ConsentPrivacy_UC_001_SC_MAIN_001, LD_ConsentPrivacy_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_MAIN_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_004_SC_MAIN_001, LD_UserDataSync_UC_003_SC_MAIN_001, LD_UserDataSync_UC_003_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004, LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001, LD_UserDataSync_UC_001_SC_ALTERNATE_005, LD_UserDataSync_UC_003_SC_ALTERNATE_003, LD_LocalData_UC_003_SC_MAIN_001, LD_LocalData_UC_003_SC_ALTERNATE_001 |
| NFR-PRIV-002 | LD_NFR_PRIVACY_002 |
| NFR-SEC-002 | LD_NFR_SECURITY_002, LD_UserDataSync_UC_001_SC_ALTERNATE_001 |
| PROP-01/A1 (Đổi nguồn) | LD_AccountAuth_UC_002_SC_ALTERNATE_002, LD_AccountAuth_UC_004_SC_MAIN_001, LD_AccountAuth_UC_004_SC_ALTERNATE_001, LD_AccountAuth_UC_004_SC_ALTERNATE_002, LD_AccountAuth_UC_004_SC_ALTERNATE_003, LD_AccountAuth_UC_005_SC_MAIN_001, LD_AccountAuth_UC_005_SC_ALTERNATE_001, LD_AccountAuth_UC_005_SC_ALTERNATE_002, LD_AccountAuth_UC_005_SC_ALTERNATE_003, LD_AccountAuth_UC_005_SC_ALTERNATE_004, LD_AccountAuth_UC_005_SC_EDGE_001, LD_AccountAuth_UC_005_SC_EXCEPTION_001, LD_ConsentPrivacy_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003, LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004, LD_ConsentPrivacy_UC_002_SC_MAIN_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001, LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002, LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001, LD_Onboarding_UC_001_SC_ALTERNATE_002, LD_UserDataSync_UC_001_SC_EDGE_001, LD_AccountAuth_UC_001_SC_MAIN_002, LD_AccountAuth_UC_002_SC_MAIN_001, LD_AccountAuth_UC_003_SC_MAIN_001, LD_Onboarding_UC_001_SC_MAIN_001 |
| PROP-01/A2 | LD_AccountAuth_UC_001_SC_MAIN_001, LD_AccountAuth_UC_001_SC_MAIN_003, LD_AccountAuth_UC_001_SC_EXCEPTION_003, LD_AccountAuth_UC_001_SC_EXCEPTION_004 |
| PROP-01/A3 | LD_AccountAuth_UC_006_SC_MAIN_001, LD_AccountAuth_UC_006_SC_ALTERNATE_001, LD_AccountAuth_UC_006_SC_ALTERNATE_002, LD_AccountAuth_UC_006_SC_EDGE_001, LD_AccountAuth_UC_006_SC_EDGE_002, LD_AccountAuth_UC_006_SC_EXCEPTION_001, LD_AccountAuth_UC_007_SC_MAIN_001, LD_AccountAuth_UC_007_SC_ALTERNATE_001, LD_AccountAuth_UC_007_SC_ALTERNATE_002 |
| PROP-01/A4 | LD_AccountAuth_UC_008_SC_MAIN_001, LD_AccountAuth_UC_008_SC_ALTERNATE_001, LD_AccountAuth_UC_008_SC_EXCEPTION_001 |
| PROP-01/C2 (Từ khóa riêng không rời máy) | LD_AccountAuth_UC_005_SC_MAIN_001, LD_UserDataSync_UC_001_SC_MAIN_001, LD_UserDataSync_UC_001_SC_ALTERNATE_005, LD_UserDataSync_UC_003_SC_MAIN_001, LD_UserDataSync_UC_003_SC_ALTERNATE_003 |
| PROP-01/B6 (Release P2) | LD_LocalData_UC_001_SC_MAIN_001, LD_LocalData_UC_001_SC_ALTERNATE_001, LD_LocalData_UC_001_SC_EDGE_001, LD_LocalData_UC_001_SC_EXCEPTION_001, LD_LocalData_UC_002_SC_MAIN_001, LD_LocalData_UC_002_SC_ALTERNATE_001, LD_LocalData_UC_002_SC_EXCEPTION_001, LD_LocalData_UC_002_SC_EXCEPTION_002, LD_LocalData_UC_002_SC_EXCEPTION_003, LD_LocalData_UC_003_SC_MAIN_001, LD_LocalData_UC_003_SC_ALTERNATE_001, LD_LocalData_UC_003_SC_EXCEPTION_001, LD_LocalData_UC_003_SC_EXCEPTION_002, LD_LocalData_UC_004_SC_MAIN_001, LD_LocalData_UC_004_SC_ALTERNATE_001, LD_LocalData_UC_004_SC_EDGE_001, LD_LocalData_UC_004_SC_EDGE_002 |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu (xem LD_Onboarding_UC_001_SC_MAIN_002 và LD_ConsentPrivacy_UC_004_SC_MAIN_001); không viết scenario riêng cho rủi ro |
