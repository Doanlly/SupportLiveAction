# LD
Software Requirement Specification — DictionarySync

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (5 UC, 28 scenario) | Viết đầy đủ function F12 DictionarySync theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01/A1 (Đổi nguồn): đồng bộ từ điển không cần đăng nhập, dùng được ở chế độ khách; bỏ Given "The user is signed in" ở 10 scenario của LD_DictSync_UC_001 và LD_DictSync_UC_002; thêm LD_DictSync_UC_001_SC_ALTERNATE_005 (chế độ khách) và Condition 28; yêu cầu gửi tới dict-delta không mang JWT; ghi A-F12-024, A-F12-025, Q-spec-F12-14 (5 UC, 29 scenario) | Chủ dự án duyệt gói PROP-01 ngày 2026-12-14 (mục A1); không có Retired ID và không đổi ID có sẵn | Claude | - | - |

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
  - [3.2 DictSync](#32-dictsync)
    - [3.2.1 DictSync – Synchronize Dictionary Delta](#321-dictsync--synchronize-dictionary-delta)
    - [3.2.2 DictSync – Defer Dictionary Update While a Live Session Is in Progress](#322-dictsync--defer-dictionary-update-while-a-live-session-is-in-progress)
  - [3.3 DictAdmin](#33-dictadmin)
    - [3.3.1 DictAdmin – Maintain Draft Dictionary Entries](#331-dictadmin--maintain-draft-dictionary-entries)
    - [3.3.2 DictAdmin – Review Entry Against the Checklist](#332-dictadmin--review-entry-against-the-checklist)
    - [3.3.3 DictAdmin – Publish and Revise Dictionary Versions](#333-dictadmin--publish-and-revise-dictionary-versions)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
    - [4.3.1 Dictionary Write Access Control](#431-dictionary-write-access-control)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 Background task scheduling (Constraint)](#521-background-task-scheduling-constraint)
  - [5.3 Communication Impact](#53-communication-impact)
    - [5.3.1 HTTPS network (Usage)](#531-https-network-usage)
    - [5.3.2 HTTPS network (Constraint)](#532-https-network-constraint)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Room (Usage)](#541-room-usage)
    - [5.4.2 APK assets (Usage)](#542-apk-assets-usage)
    - [5.4.3 Internal storage (Usage)](#543-internal-storage-usage)
    - [5.4.4 Internal storage (Constraint)](#544-internal-storage-constraint)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **DictionarySync** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của chức năng DictionarySync gồm hai phía. Phía app: đồng bộ delta bản từ điển theo `dict_version` khi khởi động và mỗi 24 giờ mà không cần đăng nhập (dùng được ở chế độ khách và khi đã đăng nhập; PROP-01/A1), kiểm checksum SHA-256, dùng bản từ điển nền đóng gói trong APK và không đồng bộ khi phiên live đang diễn ra. Phía quản trị: Admin (vai trò `admin`) tạo mục từ điển ở trạng thái draft, chạy checklist R1–R12 để chuyển sang reviewed, rồi phát hành bản mới kèm changelog và nguồn trích dẫn cho từng mục qua Supabase Studio và RLS. Nội dung được viết dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-DICT-001, FR-DICT-002, FR-ADM-001, FR-ADM-002 và khía cạnh "từ điển chỉ admin ghi" của NFR-SEC-002 (ID cố định `LD_NFR_SECURITY_004`). Module đích: `dict-store` và `sync` (phía app), Edge Function `dict-delta` (backend); quản trị qua Supabase Studio và RLS với vai trò `admin`.

Chỉ trích dẫn (thuộc function khác hoặc hoãn): BR-001 (luật hiệu lực và gỡ mục ở `dict_version`, thuộc TextMatcher; DictionarySync chỉ giữ hàng và đặt `version_removed`), FR-DICT-003 (P2, Deferred), A-5, R1..R5 của SRS nguồn (chỉ trích mã, không tạo số hiệu pháp lý mới), RK-2. Dữ liệu dùng: §7.1 `dict_versions`, `banned_terms`, `mandatory_phrases` và `term_reports` (không có trong MVP), Phụ lục A và B (chỉ làm dữ liệu minh họa, không phải nội dung từ điển thật), §11.2 (seed ≥300 mục có nguồn là mục tiêu phát hành).

Ràng buộc nội dung từ điển (theo PD-04, PD-05 và `DICTIONARY_RULES.md`): từ điển do AI dựng và rà bằng checklist ở phía admin, ngoài APK (C-1), không có biên tập viên người và không có luật sư; mọi mục được phát hành đều có nguồn trích dẫn (`source_ref`, `legal_basis`); mục chỉ có nguồn bậc 2 tối đa severity 2; severity 3 cần nguồn bậc 1 kèm điều hoặc khoản còn hiệu lực; không có mô tả nào của function này nói rằng từ điển đã được luật sư hay cơ quan xác nhận. Từ điển là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn (A-5).

Đổi nguồn (PROP-01/A1, chủ dự án duyệt 2026-12-14): đồng bộ từ điển là đọc dữ liệu công khai (chỉ các mục published) và không cần đăng nhập, nên dùng được ở chế độ khách; yêu cầu gửi tới `dict-delta` không mang JWT hay thông tin người dùng (A-F12-025). Phía quản trị (DictAdmin) vẫn cần Admin đăng nhập với vai trò `admin`, và NFR-SEC-002 "từ điển chỉ admin ghi" (`LD_NFR_SECURITY_004`) không đổi: đọc công khai không cho quyền ghi. Chính sách đọc ẩn danh phía máy chủ chưa được xác nhận (Q-spec-F12-14).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Từ điển | Tập các mục `banned_terms` (cụm bị cảnh báo) và `mandatory_phrases` (câu bắt buộc) có phiên bản; là "khuyến nghị an toàn", không phải danh sách chính thức của sàn (A-5) |
| `dict_version` | Số nguyên tăng dần của một bản từ điển đã phát hành (`dict_versions.version`); app lưu số của bản đang dùng |
| Delta | Phần thay đổi giữa `dict_version` cục bộ và `dict_version` mới nhất trên server: mục thêm hoặc sửa và mục bị gỡ |
| Bản từ điển nền | Bản từ điển đóng gói sẵn trong APK, dùng khi app chưa từng đồng bộ hoặc chưa đồng bộ được |
| Checksum | SHA-256 viết thường 64 ký tự hex của nội dung đầy đủ của một bản từ điển (`dict_versions.checksum`) |
| Lần kiểm tra đồng bộ | Một lần app gọi Edge Function `dict-delta` để hỏi bản mới; bắt đầu khi khởi động nguội hoặc đủ 24 giờ kể từ lần kiểm tra trước |
| Phiên live đang diễn ra | Phiên ở trạng thái LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED hoặc FALLBACK |
| Cờ chờ | Dấu hiệu rằng một lần kiểm tra đồng bộ đã bị bỏ qua hoặc bị hủy vì phiên live và cần chạy lại sau phiên |
| Admin | Người hoặc công cụ có vai trò `admin` (Supabase Auth); có thể là chủ dự án hoặc pipeline AI phía chủ dự án; không có biên tập viên người (PD-04) |
| Trạng thái mục | draft (nháp), reviewed (đã qua checklist), published (đã phát hành), rejected (không đạt checklist); mục bị gỡ là mục published có `version_removed` |
| Checklist R1–R12 | 12 điều kiểm của `DICTIONARY_RULES.md` mục 6 dùng cho bước reviewed; khác với R1..R5 của SRS nguồn là các tài liệu tham chiếu pháp lý |
| Bậc nguồn | Bậc 1: văn bản pháp luật và chính sách chính thức của sàn hoặc Google Play; bậc 2: chỉ để tìm đường (báo, tư vấn), không làm căn cứ một mình; bậc 3: bị cấm làm căn cứ |
| Nguồn trích dẫn | `source_ref` của `banned_terms` hoặc `legal_basis` của `mandatory_phrases`: chuỗi ngắn gồm tên văn bản hoặc trang, điều hoặc khoản và nguồn |
| Severity | Mức của từ cấm: 1 = lưu ý (chỉ ghi nhận), 2 = cảnh báo, 3 = nghiêm trọng |
| Chế độ khách | Chế độ dùng app khi chưa đăng nhập, mọi dữ liệu lưu cục bộ và không có JWT; được chọn ở S02 bằng "Dùng thử không cần đăng nhập" (PROP-01/A1; use case do AccountPrivacy sở hữu). Đồng bộ từ điển dùng được ở chế độ này |
| Đọc ẩn danh | Yêu cầu tới `dict-delta` không mang JWT của tài khoản nào; máy chủ chỉ trả các mục published, không trả mục draft, reviewed hay rejected |
| UC / SC | Use Case / Scenario |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 (PD-04: AI dựng từ điển, PD-05: không luật sư, PD-08: rủi ro tạm bỏ qua) |
| 3 | Quy tắc từ điển (`DICTIONARY_RULES.md`) | - | Nguồn được phép, trường của mục, checklist R1–R12 và giới hạn trung thực |
| 4 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/DictionarySync_QA.md` |
| 5 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Chủ dự án duyệt 2026-12-14; mục A1 (chế độ khách) làm đồng bộ từ điển không cần đăng nhập |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới phần mềm, chế độ vận hành và vòng đời mục từ điển).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 DictSync, 3.3 DictAdmin).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của DictionarySync: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with DictionarySync |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Dùng app ở chế độ khách hoặc đã đăng nhập (đồng bộ từ điển không phụ thuộc chế độ); mở app (khởi động nguội kích hoạt một lần kiểm tra đồng bộ), bắt đầu và kết thúc phiên live; không thấy và không điều khiển việc đồng bộ |
| EXT-ADMIN | Quản trị từ điển (vai trò `admin`, Supabase Studio) | Actor | Tạo, sửa, xóa mục draft; chạy checklist R1–R12; phát hành bản mới; có thể là chủ dự án hoặc pipeline AI phía chủ dự án chạy với vai trò `admin` (PD-04) |
| EXT-AI-PIPELINE | Pipeline AI và công cụ phía chủ dự án (ngoài APK) | External service | Tìm nguồn trên mạng và dựng bản draft; chạy ngoài APK theo C-1; ghi vào từ điển bằng vai trò `admin` qua RLS; không phải tính năng của app |
| EXT-STUDIO | Supabase Studio | External service | Giao diện web để Admin thao tác bảng từ điển; app không có màn hình quản trị |
| EXT-DICT-DB | Bảng từ điển phía server (Postgres + RLS): `dict_versions`, `banned_terms`, `mandatory_phrases` | Data store | Lưu mục từ điển, trạng thái và bản ghi review; chỉ vai trò `admin` được ghi (NFR-SEC-002) |
| EXT-EDGE-DICT | Edge Function `dict-delta` (từ điển delta + checksum) | External service | Nhận `dict_version` cục bộ, không cần JWT của người dùng (đọc ẩn danh dữ liệu công khai, Q-spec-F12-14); trả delta của các mục published, `dict_version` mới nhất và checksum SHA-256 |
| EXT-AUTH | Supabase Auth (email OTP / Google) | External service | Cấp và xác minh JWT và vai trò `admin` (phía quản trị); đồng bộ từ điển phía app không dùng phiên này |
| EXT-DICT | Từ điển cục bộ có phiên bản (SQLite/Room + chỉ mục trong bộ nhớ) | Data store | Nhận delta đã kiểm checksum; chứa bản từ điển nền; cấp luật cho phiên |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) của phiên, kịch bản, sản phẩm, sự kiện | Data store | Lưu `live_sessions.dict_version`, cờ chờ, mốc bắt đầu lần kiểm tra trước và log kỹ thuật |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle; phát LIVE/FALLBACK/PAUSED_*/ENDED/RECOVERABLE) | Internal service | Phát đổi trạng thái để DictionarySync chặn, hủy và chạy bù lần kiểm tra |
| EXT-OS | Hệ điều hành Android (foreground service, audio focus, cuộc gọi, nhiệt, tối ưu pin) | Internal service | Cấp mạng và lịch chạy nền (có thể trì hoãn khi máy rảnh) cho mốc 24 giờ |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher): chuẩn hóa, so khớp cụm, căn chỉnh kịch bản | Internal service | Dùng từ điển cục bộ để tính luật hiệu lực (BR-001); DictionarySync không so khớp |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-DICT-DELTA | client ↔ EXT-EDGE-DICT | `dict_version`, delta, checksum SHA-256 | Đồng bộ từ điển qua HTTPS; yêu cầu chỉ mang `dict_version`, không mang JWT hay thông tin người dùng (đọc ẩn danh, dùng được ở chế độ khách) |
| IF-DICT-RULES | Dict → matcher/UI | danh sách luật hiệu lực của phiên (BR-001) | Nạp lúc tạo hoặc bắt đầu phiên; DictionarySync cấp dữ liệu và `dict_version` |
| IF-LOCALDB | core ↔ Room | đọc/ghi thực thể §7.1 | Offline-first |
| IF-DICTSYNC-TRIGGER | khởi động app / mốc 24 giờ → sync | sự kiện khởi động nguội; mốc 24 giờ kể từ lần kiểm tra trước | Bắt đầu một lần kiểm tra đồng bộ |
| IF-DICTSYNC-SESSION-STATE | Trạng thái phiên → sync | LIVE / PAUSED_MANUAL / PAUSED_INTERRUPTED / FALLBACK / ENDED / RECOVERABLE | Chặn, hủy và chạy bù lần kiểm tra theo trạng thái phiên |
| IF-DICT-ADMIN-DB | EXT-STUDIO / EXT-AI-PIPELINE → EXT-DICT-DB | thêm, sửa, xóa mục draft; trạng thái và bản ghi review | Chỉ vai trò `admin` ghi (RLS) |
| IF-DICT-REVIEW | EXT-ADMIN → bộ kiểm → EXT-DICT-DB | mục draft + kết quả checklist R1–R12 | draft → reviewed hoặc rejected |
| IF-DICT-PUBLISH | EXT-ADMIN → bộ kiểm phát hành → EXT-DICT-DB | các mục reviewed + changelog → dòng `dict_versions` + checksum | reviewed → published; từ chối nếu thiếu nguồn hoặc chưa reviewed |

## 2.2 SW Boundary
**In Scope**
- Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ; không cần đăng nhập, yêu cầu chỉ mang `dict_version` và không mang JWT; dùng được ở chế độ khách (FR-DICT-001; PROP-01/A1).
- Đọc ẩn danh phía máy chủ: Edge Function `dict-delta` trả các mục published cho người gọi không có phiên người dùng và không bao giờ trả mục draft, reviewed hay rejected (FR-DICT-001; PROP-01/A1; chính sách chi tiết là Q-spec-F12-14).
- Kiểm checksum SHA-256 trước khi áp dụng; áp dụng delta tất cả-hoặc-không; giữ bản hiện tại khi lỗi (FR-DICT-001).
- Dùng bản từ điển nền đóng gói trong APK khi chưa đồng bộ được (FR-DICT-001).
- Không đồng bộ khi phiên live đang diễn ra; hủy lần đang tải khi phiên vào LIVE; chạy bù một lần sau phiên; bản mới áp dụng từ phiên kế tiếp (FR-DICT-002).
- Giữ hàng của mục bị gỡ và đặt `version_removed` (BR-001 chỉ trích; việc loại mục khỏi luật hiệu lực thuộc TextMatcher).
- Quy trình quản trị: Admin tạo, sửa và xóa mục draft; chạy checklist R1–R12 để chuyển draft → reviewed hoặc rejected; phát hành bản mới tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục; mục không có nguồn trích dẫn không được phát hành; mục chỉ có nguồn bậc 2 tối đa severity 2 (FR-ADM-001, FR-ADM-002, PD-04).
- Chỉ vai trò `admin` được ghi vào `dict_versions`, `banned_terms` và `mandatory_phrases` (khía cạnh từ điển của NFR-SEC-002, `LD_NFR_SECURITY_004`).
- Ràng buộc nội dung: dữ liệu ở các scenario là dữ liệu minh họa theo Phụ lục A và B, không phải nội dung từ điển thật; mục tiêu seed ≥300 mục có nguồn (§11.2) là mục tiêu phát hành.

**Out of Scope**
- Tính luật hiệu lực theo nền tảng, ngành hàng, loại phiên và `dict_version`; so khớp, allowlist và độ chính xác của so khớp (BR-001, BR-006, BR-007) — chức năng TextMatcher.
- Thu hẹp tập luật theo gói Free/Pro (BR-003) — chức năng TextMatcher và BillingEntitlement; DictionarySync trả cùng một delta cho mọi gói.
- Tạo phiên và nạp luật lúc tạo phiên (FR-SES-001) — chức năng SessionSetup; chèn câu bắt buộc vào kịch bản (FR-PRE-003, FR-AI-003) — chức năng PreCheck và ScriptAI; cảnh báo và nhắc câu bắt buộc trong live (FR-LIVE-005, FR-LIVE-006, FR-LIVE-007) — chức năng LiveGuardian.
- Trạng thái phiên, kết thúc phiên và khôi phục — chức năng LiveSessionLifecycle; DictionarySync chỉ phản ứng với trạng thái phiên.
- Xác thực người dùng, cấp JWT và giới hạn 10 req/phút/user của Edge Function (NFR-SEC-001, NFR-SEC-003) — chức năng AccountPrivacy và ScriptAI; DictionarySync không gửi JWT (đọc ẩn danh dữ liệu công khai, PROP-01/A1), nên giới hạn theo user không áp dụng được cho `dict-delta` và cách chống lạm dụng người gọi ẩn danh là Q-spec-F12-14.
- Chế độ khách, cổng đăng nhập cho tính năng cần tài khoản và gộp dữ liệu khi khách đăng nhập (PROP-01/A1) — chức năng AccountPrivacy; đồng bộ từ điển không bao giờ hiện cổng đăng nhập.
- Hiển thị phiên bản từ điển trong checklist hoặc màn hình cài đặt (S09, S12) — chức năng LiveSessionLifecycle và AppSettings.
- Việc AI tìm kiếm web và dựng bản nháp từ điển (PD-04, C-1) — pipeline phía chủ dự án ngoài APK; tài liệu này chỉ mô tả như quy trình phía admin, không phải tính năng của app.
- Không có màn hình quản trị trong APK và không có nút "kiểm tra cập nhật" thủ công (không có trong nguồn).
- FR-DICT-003 (người dùng báo cáo từ cấm mới, bảng `term_reports`, P2) — Deferred (P2); xem section 6.
- Không có hành vi nào của function này khẳng định từ điển là danh sách chính thức của sàn, hay đã được luật sư hoặc cơ quan nhà nước xác nhận (A-5, quy tắc trung thực PD-05).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). DictionarySync chỉ đổi hành vi theo trạng thái phiên: khi phiên live đang diễn ra (LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK) không có lần đồng bộ nào chạy; ở các trạng thái còn lại đồng bộ chạy bình thường. Phía admin không phụ thuộc trạng thái phiên; vòng đời của một mục từ điển được mô tả ở bảng thứ hai.

#### State Machine: SM_DICTSYNC_MODES — Trạng thái phiên liên quan đến đồng bộ
Initial: READY · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | READY | người dùng bấm "Bắt đầu" | — | PRECHECK | Đồng bộ vẫn được phép (chưa có phiên live) | |
| 2 | PRECHECK | checklist OK hoặc override | — | LIVE | Hủy lần đồng bộ đang tải (nếu có) và đặt cờ chờ; từ đây không đồng bộ | Xem Q1 |
| 3 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | Vẫn không đồng bộ | Xem Q2 |
| 4 | PAUSED_MANUAL | tiếp tục | — | LIVE | Vẫn không đồng bộ | Xem Q2 |
| 5 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Vẫn không đồng bộ | Xem Q2 |
| 6 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Vẫn không đồng bộ | Xem Q2 |
| 7 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | Vẫn không đồng bộ | Xem Q2 |
| 8 | FALLBACK | quay lại | — | LIVE | Vẫn không đồng bộ | Xem Q2 |
| 9 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Chạy đúng 1 lần kiểm tra chờ nếu cờ chờ đang đặt | Xem Q3 |
| 10 | LIVE | crash | — | RECOVERABLE | Đồng bộ không bị chặn vì không có phiên đang chạy | Xem Q2 |
| 11 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Chặn lại; hủy lần đồng bộ đang tải (nếu có) | Xem Q1 |

⚠️ Not yet confirmed (Q1): T-STM dòng 2 và 11: lần đồng bộ đang tải dở khi phiên vào LIVE bị hủy, không áp dụng gì và để lại cờ chờ. (ASSUMPTION A-F12-001, Q-beh-F12-01)

⚠️ Not yet confirmed (Q2): T-STM dòng 3 đến 8 và 10: ở LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED và FALLBACK đều không đồng bộ; RECOVERABLE không bị chặn cho tới khi phiên được tiếp tục (FR-DICT-002 chỉ nêu "đang LIVE"). (ASSUMPTION A-F12-002, Q-beh-F12-02)

⚠️ Not yet confirmed (Q3): T-STM dòng 9: cờ chờ được chạy đúng 1 lần ngay sau khi phiên rời nhóm trạng thái live. (ASSUMPTION A-F12-003, Q-beh-F12-03)

#### State Machine: SM_DICTADMIN_ENTRY — Vòng đời của một mục từ điển (phía admin)
Initial: draft · Final: removed, deleted
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | draft | Admin chạy checklist | R1–R12 đều đạt (hoặc không áp dụng) | reviewed | Ghi kết quả từng điều và dữ liệu changelog | |
| 2 | draft | Admin chạy checklist | có ít nhất 1 điều không đạt | rejected | Ghi điều không đạt và `review_notes` (UNKNOWN khi thiếu nguồn) | |
| 3 | reviewed | Admin sửa mục | — | draft | Xóa kết quả checklist cũ | Xem Q4 |
| 4 | rejected | Admin sửa mục | — | draft | Xóa kết quả checklist cũ | Xem Q4 |
| 5 | reviewed | Admin phát hành bản mới | mọi mục của bản phát hành đạt điều kiện nguồn và đã reviewed | published | Gán `version_added` = số bản mới; mục vào delta | |
| 6 | published | Admin phát hành bản gỡ mục | — | removed | Đặt `version_removed` = số bản mới; giữ hàng | Xem Q4 |
| 7 | draft | Admin xóa mục | — | deleted | Xóa hàng | Xem Q4 |
| 8 | rejected | Admin xóa mục | — | deleted | Xóa hàng | Xem Q4 |

⚠️ Not yet confirmed (Q4): T-STM dòng 3, 4, 6, 7 và 8: mục published không bao giờ được sửa tại chỗ (sửa tạo một mục draft mới, xem LD_DictAdmin_UC_003_SC_ALTERNATE_003); chỉ mục draft và rejected được xóa; sửa mục reviewed hoặc rejected đưa nó về draft. (ASSUMPTION A-F12-004, Q-beh-F12-04)

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 2 | The device is offline | No network connectivity is available. |
| 3 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 4 | The session is in PRECHECK state | Session state = PRECHECK; the pre-live checklist is displayed. |
| 5 | A session created earlier holds dict_version 12 | A session created before the dictionary update exists on the device with live_sessions.dict_version = 12 and its state is READY. |
| 6 | no live session is in progress | No session is in the state LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK (a session in RECOVERABLE state is not a live session in progress). |
| 7 | the local dictionary is at dict_version 12 | The local dictionary holds the complete content of dict_version 12 and the local dict_version = 12. |
| 8 | the local dictionary is at dict_version 14 | The local dictionary holds the complete content of dict_version 14 and the local dict_version = 14. |
| 9 | the server has published dict_version 14 | The highest dict_versions.version on the server is 14; every entry of that version has the status published. |
| 10 | the local database cannot be written | A write of the app to the local database fails, for example because the internal storage is full. |
| 11 | a sync check is pending | The previous sync check was skipped or aborted because a live session was in progress, and the pending marker is set. |
| 12 | a sync check is downloading a delta | A sync check has sent its request to dict-delta and is receiving the delta; nothing of it is applied yet. |
| 13 | no sync check has ever completed | The app was just installed: the local dictionary is the bundled baseline dictionary and no delta was ever applied. |
| 14 | the delta for dict_version 14 removes the entry "trị dứt điểm" | The delta from dict_version 12 to 14 sets version_removed = 14 on the entry "trị dứt điểm", which the local dictionary holds with version_removed empty (illustrative entry of Appendix A). |
| 15 | The Admin is signed in with the role admin | A valid Supabase Auth session with the role admin exists (Supabase Studio, or a tool or pipeline that acts with the role admin). |
| 16 | The caller does not have the role admin | The caller is a signed-in user without the role admin, or has no session at all (anonymous). |
| 17 | the entry is in draft status | The entry exists in banned_terms or mandatory_phrases with the review status draft. |
| 18 | the entry is published | The entry has the review status published, version_added = 9 and version_removed empty. |
| 19 | the draft has a tier 1 citation | The review record of the draft has source_tier = 1, source_title, source_url, source_clause (article or clause), source_effective_date in force and accessed_at filled (illustrative values, not verified citations). |
| 20 | the draft has no tier 1 citation in force | The review record of the draft has no source with source_tier = 1 that is in force at the review date: the draft has only a tier 2 citation, or its tier 1 source is not yet in force or has expired. |
| 21 | the draft has an unusable citation | The review record of the draft has a missing or unopenable source_url, a missing source_clause, two sources that contradict each other, or only a tier 3 source. |
| 22 | the draft duplicates an effective published entry | A published entry with version_removed empty has the same phrase, platform and category as the draft. |
| 23 | the latest published dict_version is 13 | The highest dict_versions.version is 13. |
| 24 | no dict_version has been published | The table dict_versions holds 0 rows. |
| 25 | the release contains reviewed entries | Every entry of the release has the status reviewed and a citation; the release is the set of entries the Admin selects to publish together. |
| 26 | the release removes the published entry "trị dứt điểm" | The release marks the published entry "trị dứt điểm" for removal, with a reason and a citation (illustrative entry of Appendix A). |
| 27 | the release contains an entry that cannot be published | An entry of the release has an empty source_ref (banned term) or an empty legal_basis (mandatory phrase), or has severity 3 without a tier 1 source, or has a status other than reviewed. |
| 28 | the user is in guest mode (no signed-in account) | No Supabase Auth session exists on the device and the app runs in the local-only guest mode chosen at S02 with "Dùng thử không cần đăng nhập"; the device holds 0 credentials of a user account (PROP-01/A1). |

## 3.2 DictSync
Description: Đồng bộ delta bản từ điển từ Edge Function `dict-delta` theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm checksum SHA-256, dùng bản từ điển nền đóng gói trong APK, không đồng bộ khi phiên live đang diễn ra và áp dụng bản mới từ phiên kế tiếp; không cần đăng nhập nên dùng được ở chế độ khách (PROP-01/A1). Việc tính luật hiệu lực (BR-001) và so khớp thuộc TextMatcher.

### 3.2.1 DictSync – Synchronize Dictionary Delta
ID: LD_DictSync_UC_001<br>
Description: The SW shall synchronize the local dictionary with the latest published dict_version by requesting a delta at app start and every 24 hours without requiring the user to sign in or to hold a user credential, shall verify the SHA-256 checksum before applying the delta, and shall keep the current dictionary or the bundled baseline dictionary when the sync cannot be completed.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Apply a Newer Dictionary Version at App Start

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The user starts the app |
|  | Then | The SW shall request the delta of dict_version 12 from the Edge Function dict-delta<br>The SW shall verify the SHA-256 checksum of dict_version 14 before it changes the local dictionary<br>The SW shall apply the delta to the local dictionary in one transaction<br>The SW shall set the local dict_version to 14<br>The SW shall show no message to the user |
| Input Data | State | App state = cold start<br>Local dict_version = 12<br>Server latest dict_version = 14<br>Session state = none (no live session) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen shown at launch; the app has no sync indicator |
|  | Data | Delta from dict_version 12 to 14 = 2 added banned terms: "không cần uống thuốc" (version_added 13) and "thay thuốc" (version_added 14), both with severity 3 and replacement "hỗ trợ sức khỏe"; 0 removed entries; 0 mandatory phrases<br>Each banned term carries its banned_terms columns and the allowlist column; the delta format for mandatory phrases carries version_added and version_removed<br>Checksum sent for dict_version 14 = SHA-256 of the complete dictionary of dict_version 14<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Local dict_version = 14<br>Sync check = completed<br>Start time of this check = stored as the start of the next 24-hour period |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = the complete dict_version 14 with the 2 added banned terms<br>The request carried dict_version 12 and no credential of a user account (no JWT) and no other user data<br>0 entries lost and 0 entries duplicated in the local dictionary |
| Acceptance Criteria |  | 1. The SW shall send exactly 1 request to dict-delta that carries dict_version 12 and 0 credentials of a user account (no JWT) and no other user data, whether the user is in guest mode or signed in.<br>2. The SW shall compute the SHA-256 checksum (64 hexadecimal characters) of the rebuilt dict_version 14 and shall find it equal to the checksum received from dict-delta before the local dictionary is changed.<br>3. The local dictionary shall change from dict_version 12 to dict_version 14 in 1 transaction, with 2 entries added and 0 entries removed.<br>4. The SW shall show 0 messages, dialogs or indicators to the user. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_003_SC_MAIN_001 (Data) — the server has published dict_version 14 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — một lần gọi HTTPS tới Edge Function, một giao dịch Room và một phép băm SHA-256 đều là khả năng chuẩn của Android; không cần quyền đặc biệt |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>FR-DICT-002: bản mới áp dụng từ phiên kế tiếp (không đổi từ điển giữa phiên)<br>§7.1: `dict_versions` (version, published_at, checksum, changelog); `banned_terms` có version_added, version_removed null<br>NFR-SEC-003: Edge Function giới hạn 10 req/phút/user; xác minh JWT<br>BR-003: Free có toàn bộ severity 3 và câu bắt buộc, Pro có bộ luật theo ngành đầy đủ<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q5): When — mỗi lần khởi động nguội của app bắt đầu một lần kiểm tra đồng bộ; mốc 24 giờ kế tiếp tính từ lúc lần kiểm tra này bắt đầu. (ASSUMPTION A-F12-005, Q-beh-F12-05)

⚠️ Not yet confirmed (Q6): Then 1 và Input Data — yêu cầu chỉ gồm `dict_version` cục bộ (không có JWT: PROP-01/A1); đáp ứng chỉ chứa mục published, `dict_version` mới nhất và checksum; trường review không xuống app. (ASSUMPTION A-F12-006, Q-spec-F12-01)

⚠️ Not yet confirmed (Q7): Then 2 và Acceptance Criteria 2 — checksum tính trên toàn bộ nội dung của bản đích đã dựng lại, so trước khi ghi chính thức. (ASSUMPTION A-F12-007, Q-spec-F12-02)

⚠️ Not yet confirmed (Q8): Input Data — mỗi mục `banned_terms` mang thêm cột `allowlist` (cột này chưa có trong §7.1). (ASSUMPTION A-F12-008, Q-spec-F12-03)

⚠️ Not yet confirmed (Q9): Input Data — định dạng delta của `mandatory_phrases` mang `version_added` và `version_removed` (hai cột này chưa có trong §7.1). (ASSUMPTION A-F12-009, Q-spec-F12-04)

Đã chốt (PROP-01/A1): Given — đồng bộ từ điển không cần đăng nhập, nên scenario không còn Given "The user is signed in" và áp dụng cho cả chế độ khách lẫn đã đăng nhập (Đổi nguồn; A-F12-024 thay A-F12-010).

⚠️ Not yet confirmed (Q11): Then — cùng một delta cho Free và Pro; thu hẹp theo gói do bên tính luật hiệu lực làm. (ASSUMPTION A-F12-011, Q-spec-F12-06)

⚠️ Not yet confirmed (Q24): Then 1 và Acceptance Criteria 1 — chính sách đọc ẩn danh phía máy chủ: `dict-delta` nhận yêu cầu không có JWT của người dùng, và cách chống lạm dụng khi không có `user_id` (NFR-SEC-003 chỉ nêu 10 req/phút/user), chưa được xác nhận. (ASSUMPTION A-F12-025, Q-spec-F12-14)

Business Rule: Từ điển là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn (A-5). `dict-delta` chỉ phát hành mục published và trường review không xuống app. Bản mới áp dụng từ phiên kế tiếp (FR-DICT-002, xem LD_DictSync_UC_002).

Business Rule: Đổi nguồn (PROP-01/A1: đăng nhập không còn là cổng bắt buộc): đồng bộ từ điển là đọc dữ liệu công khai nên chạy y hệt ở chế độ khách và khi đã đăng nhập; trạng thái tài khoản không phải tiền điều kiện của scenario này. Trước đây A-F12-010 suy ra từ NFR-SEC-003 rằng đồng bộ cần JWT; chủ dự án đã duyệt gỡ điều kiện đó cho `dict-delta` (SRS nguồn không nêu điều kiện đăng nhập cho FR-DICT-001). Kiểm thử lặp lại cho cả hai chế độ (kết quả như nhau); chế độ khách có scenario riêng LD_DictSync_UC_001_SC_ALTERNATE_005. Phía quản trị (DictAdmin) vẫn phải đăng nhập với vai trò `admin`.

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Start a Sync Check 24 Hours After the Previous Check

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The system reaches 24 hours after the start of the previous sync check |
|  | Then | The SW shall start a sync check without any user action<br>The SW shall request the delta of dict_version 12 from the Edge Function dict-delta<br>The SW shall apply the verified delta and set the local dict_version to 14<br>The SW shall start the next 24-hour period from the start of this sync check |
| Input Data | State | App state = running<br>Time since the previous sync check started = 24 hours 0 minutes<br>Local dict_version = 12<br>Server latest dict_version = 14 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen; the app has no sync indicator |
|  | Data | Delta from dict_version 12 to 14 = 2 added banned terms (as in LD_DictSync_UC_001_SC_MAIN_001); the checksum matches |
| Output Data | State | Local dict_version = 14<br>Next sync check = due 24 hours after this check started |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = the complete dict_version 14 |
| Acceptance Criteria |  | 1. The SW shall start the sync check no earlier than 24 hours 0 minutes after the previous check started, and shall send 0 requests to dict-delta at 23 hours 59 minutes after it (boundary).<br>2. The SW shall send exactly 1 request to dict-delta.<br>3. The local dict_version shall be 14 after the check.<br>4. The next sync check shall be due 24 hours 0 minutes after this check started. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — bộ hẹn giờ nền chuẩn của Android; Android có thể trì hoãn khi máy rảnh nên 24 giờ là mốc sớm nhất, xem mục 5.2.1 |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>§7.1: `dict_versions` (version, published_at, checksum, changelog); `banned_terms` có version_added, version_removed null<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q5): When và Acceptance Criteria 1 — mốc 24 giờ tính từ lúc lần kiểm tra trước bắt đầu (bất kể kết quả) và chạy khi app đang chạy; khởi động nguội luôn bắt đầu một lần kiểm tra nên ngưỡng chỉ áp cho app chạy liên tục. (ASSUMPTION A-F12-005, Q-beh-F12-05)

Business Rule: Mốc 24 giờ là mốc sớm nhất: hệ điều hành có thể trì hoãn việc chạy nền (mục 5.2.1). Cận dưới 23 giờ 59 phút được kiểm trong cùng scenario bằng một lần chạy riêng với thời gian trôi qua 23 giờ 59 phút.

##### 3.2.1.2.2 Keep the Current Version When It Is Already the Latest

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 14 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The user starts the app |
|  | Then | The SW shall request the delta of dict_version 14 from the Edge Function dict-delta<br>The SW shall keep the local dictionary unchanged at dict_version 14<br>The SW shall start the next 24-hour period from the start of this sync check<br>The SW shall show no message to the user |
| Input Data | State | App state = cold start<br>Local dict_version = 14<br>Server latest dict_version = 14 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen shown at launch |
|  | Data | Delta from dict_version 14 = 0 added entries, 0 changed entries and 0 removed entries<br>Latest dict_version in the response = 14 |
| Output Data | State | Local dict_version = 14<br>Sync check = completed<br>Next sync check = due 24 hours after this check started |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = unchanged: 0 entries added, 0 entries changed, 0 entries removed |
| Acceptance Criteria |  | 1. The SW shall send exactly 1 request to dict-delta that carries dict_version 14 and 0 credentials of a user account (no JWT) and no other user data.<br>2. The local dictionary shall hold 0 added, 0 changed and 0 removed entries after the check and the local dict_version shall stay 14.<br>3. The next sync check shall be due 24 hours 0 minutes after this check started.<br>4. The SW shall show 0 messages, dialogs or indicators to the user. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cùng một lần gọi HTTPS như scenario chính; đáp ứng không có thay đổi nên không ghi Room |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>§7.1: `dict_versions` (version, published_at, checksum, changelog); `banned_terms` có version_added, version_removed null<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICT-DELTA, IF-LOCALDB |

Business Rule: Khi đã ở bản mới nhất, lần kiểm tra không đổi gì và không báo gì cho người dùng; việc này giữ cho app không ghi lại dữ liệu từ điển khi không cần.

##### 3.2.1.2.3 Exclude a Removed Entry From the Effective Rules

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_ALTERNATE_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND the delta for dict_version 14 removes the entry "trị dứt điểm" <br>AND no live session is in progress |
|  | When | The user starts the app |
|  | Then | The SW shall request the delta of dict_version 12 from the Edge Function dict-delta<br>The SW shall set version_removed = 14 on the local entry "trị dứt điểm"<br>The SW shall keep the row of the entry "trị dứt điểm" in the local dictionary<br>The SW shall set the local dict_version to 14 |
| Input Data | State | App state = cold start<br>Local dict_version = 12<br>Server latest dict_version = 14 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen shown at launch |
|  | Data | Local row: "trị dứt điểm"; platform "all"; category "tpbvsk"; severity 3; version_added 1; version_removed empty<br>Delta = removal of "trị dứt điểm" with version_removed 14<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Local dict_version = 14 |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local row of "trị dứt điểm": version_removed = 14; all other columns unchanged<br>Number of rows in the local dictionary = unchanged (0 rows deleted) |
| Acceptance Criteria |  | 1. The entry "trị dứt điểm" shall have version_removed = 14 and its row shall remain in the local dictionary (0 rows deleted).<br>2. A query of the effective rules at dict_version 14 shall not return the entry (version_removed 14 is not greater than 14).<br>3. A query of the effective rules at dict_version 13 shall return the entry (version_removed 14 is greater than 13).<br>4. The SW shall show 0 messages, dialogs or indicators to the user. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001; LD_DictAdmin_UC_003_SC_ALTERNATE_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cập nhật một cột của hàng có sẵn; việc loại mục theo `version_removed` do TextMatcher thực hiện khi tính luật hiệu lực |
| Source reference |  | BR-001: luật hiệu lực gồm mục chưa bị gỡ ở `dict_version` hiện tại<br>FR-DICT-001: đồng bộ delta theo `dict_version`<br>§7.1: `banned_terms` có `version_added` và `version_removed` null<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q12): Then và Acceptance Criteria 1–3 — mục bị gỡ giữ nguyên hàng, đặt `version_removed` = 14 và không còn hiệu lực ở bản 14 (ranh giới BR-001 theo A-F05-015). (ASSUMPTION A-F12-012, Q-spec-F12-07)

Business Rule: Gỡ mục không xóa lịch sử: các phiên đã tạo với bản cũ vẫn tính luật theo `dict_version` của chúng (BR-001). Việc loại mục khỏi luật hiệu lực thuộc TextMatcher; DictionarySync chỉ giữ hàng và đặt `version_removed`.

##### 3.2.1.2.4 Use the Bundled Baseline Dictionary When Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_ALTERNATE_004 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The device is offline <br>AND no sync check has ever completed |
|  | When | The user starts the app |
|  | Then | The SW shall use the bundled baseline dictionary as the local dictionary<br>The SW shall make the baseline dictionary available to the creation of a session<br>The SW shall show no error to the user |
| Input Data | State | App state = cold start<br>Network = unavailable<br>Local dictionary = bundled baseline dictionary of dict_version 1 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen shown at launch |
|  | Data | Baseline dictionary = the entries of dict_version 1 packaged in the APK, each with source_ref (banned term) or legal_basis (mandatory phrase)<br>Baseline mandatory phrase of the category "tpbvsk" = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>Illustrative version number; the real baseline version is set at build time |
| Output Data | State | Local dict_version = 1 (baseline)<br>Sync check = failed without effect (no network) |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = the baseline entries; 0 entries missing<br>0 successful requests to dict-delta |
| Acceptance Criteria |  | 1. The local dictionary shall hold 100% of the baseline entries of the APK from the first launch, with 0 successful network requests.<br>2. 100% of the baseline entries shall carry a non-empty source_ref (banned term) or a non-empty legal_basis (mandatory phrase), 0 entries without citation.<br>3. The baseline shall contain the TPBVSK mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (BR-008) character for character.<br>4. For the release build, the baseline should contain at least 300 entries, each with a citation (release target of section 11.2 weeks 9 to 10; a goal of the release, not a condition checked by this scenario).<br>5. The SW shall show 0 error messages to the user. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_003_SC_ALTERNATE_002 |
| Priority |  | High |
| Operating mode |  | Offline |
| Technical Feasibility |  | FEASIBLE — tệp từ điển nền nằm trong APK và được nạp vào Room ở lần chạy đầu; không cần mạng |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>§11.2: tuần 9–10 "seed ≥300 mục có nguồn"<br>A-5: từ điển từ cấm là "khuyến nghị an toàn", không phải danh sách chính thức của sàn |
| Interfaces |  | IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q13): Input Data và Acceptance Criteria 2–4 — bản nền là bản chụp một bản đã phát hành, mọi mục có nguồn; mục tiêu ≥300 mục có nguồn của §11.2 là mục tiêu phát hành, không phải cổng kiểm. (ASSUMPTION A-F12-013, Q-spec-F12-08)

Business Rule: Bản nền bảo đảm app có từ điển ngay lần chạy đầu và khi chưa thể đồng bộ. Đây là dữ liệu phát hành, không phải nội dung được viết trong tài liệu này; con số ≥300 là mục tiêu phát hành của §11.2.

##### 3.2.1.2.5 Synchronize the Dictionary in Guest Mode Without a User Credential

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_ALTERNATE_005 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | the user is in guest mode (no signed-in account) <br>AND the local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The user starts the app |
|  | Then | The SW shall request the delta of dict_version 12 from the Edge Function dict-delta without any credential of a user account<br>The SW shall verify the SHA-256 checksum of dict_version 14 before it changes the local dictionary<br>The SW shall apply the delta to the local dictionary in one transaction<br>The SW shall set the local dict_version to 14<br>The SW shall show no sign-in prompt, no message and no progress indicator to the user |
| Input Data | State | App state = cold start<br>Account mode = guest (no Supabase Auth session on the device)<br>Local dict_version = 12<br>Server latest dict_version = 14<br>Session state = none (no live session) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen shown at launch after the guest choice at S02; the app has no sync indicator and no sign-in gate |
|  | Data | Delta from dict_version 12 to 14 = 2 added banned terms and the same checksum as in LD_DictSync_UC_001_SC_MAIN_001<br>Request = dict_version 12 only; 0 credentials of a user account exist on the device<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Local dict_version = 14<br>Sync check = completed<br>Account mode = guest (unchanged; no sign-in requested)<br>Start time of this check = stored as the start of the next 24-hour period |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast, progress indicator or sign-in prompt is shown to the user |
|  | Data | Local dictionary = the complete dict_version 14 with the 2 added banned terms, identical to the dictionary a signed-in user obtains from dict_version 12<br>The request carried dict_version 12 and no credential of a user account and no other user data<br>0 writes to any server table (read-only access) |
| Acceptance Criteria |  | 1. The SW shall send exactly 1 request to dict-delta that carries dict_version 12, 0 credentials of a user account and no other user data.<br>2. The SW shall find the SHA-256 checksum (64 hexadecimal characters) of the rebuilt dict_version 14 equal to the checksum received from dict-delta before the local dictionary is changed.<br>3. The local dictionary shall change from dict_version 12 to dict_version 14 in 1 transaction, with 2 entries added and 0 entries removed, and shall be identical (0 differences) to the dictionary a signed-in user obtains from the same dict_version 12.<br>4. The SW shall show 0 sign-in prompts, 0 messages, 0 dialogs and 0 indicators to the user, and the check shall perform 0 writes to any server table. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — the user is in guest mode (no signed-in account); LD_DictAdmin_UC_003_SC_MAIN_001 (Data) — the server has published dict_version 14 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | UNKNOWN — chính sách phía máy chủ cho người gọi ẩn danh (nhận yêu cầu không có phiên người dùng, chống lạm dụng khi không có `user_id`) chưa được xác nhận và cách bật hoặc tắt xác minh JWT theo từng Edge Function chưa được kiểm chứng trong lần này (Q-spec-F12-14); phía app chỉ là một lần gọi HTTPS không kèm thông tin người dùng, một giao dịch Room và một phép băm SHA-256 nên không có rủi ro khả thi riêng |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>NFR-SEC-003: Edge Function giới hạn 10 req/phút/user; xác minh JWT<br>BR-003: Free có toàn bộ severity 3 và câu bắt buộc, Pro có bộ luật theo ngành đầy đủ<br>PROP-01/A1: chế độ khách dùng cục bộ; đồng bộ từ điển (dữ liệu công khai, chỉ đọc) dùng được không cần JWT (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q24): Then 1, Acceptance Criteria 1 và Technical Feasibility — chính sách đọc ẩn danh phía máy chủ: `dict-delta` nhận yêu cầu không có JWT của người dùng, và cách chống lạm dụng khi không có `user_id` (NFR-SEC-003 chỉ nêu 10 req/phút/user), chưa được xác nhận. (ASSUMPTION A-F12-025, Q-spec-F12-14)

Business Rule: Đổi nguồn (PROP-01/A1): khách chưa có tài khoản vẫn nhận bản từ điển mới nhất như người dùng đã đăng nhập, vì từ điển là dữ liệu công khai khuyến nghị an toàn và gói Free (BR-003) cần đủ mục severity 3. Chế độ khách là lựa chọn "Dùng thử không cần đăng nhập" ở S02, không phải đăng nhập ẩn danh của Supabase: không có JWT và không có bản ghi nào trên máy chủ cho khách. Đồng bộ từ điển không bao giờ mở cổng đăng nhập.

#### 3.2.1.3 Edge Scenario
None. Ngưỡng 24 giờ của UC này được kiểm ở Acceptance Criteria của LD_DictSync_UC_001_SC_ALTERNATE_001 (cận dưới 23 giờ 59 phút và mốc đủ 24 giờ 0 phút); các số còn lại (bản 12 và 14, checksum 64 ký tự hex) là giá trị dữ liệu của scenario, không phải điều kiện biên riêng.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Reject a Delta With a Checksum Mismatch

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The system receives a delta whose SHA-256 checksum does not match the rebuilt dict_version 14 |
|  | Then | The SW shall discard the delta without changing the local dictionary<br>The SW shall keep the local dict_version at 12<br>The SW shall write one technical log entry that records the checksum mismatch and dict_version 14<br>The SW shall show no error to the user |
| Input Data | State | App state = running<br>Local dict_version = 12<br>Server latest dict_version = 14 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen; the app has no sync indicator |
|  | Data | Delta from dict_version 12 to 14 whose rebuilt content has a SHA-256 value different from the checksum received (for example a delta altered in transit) |
| Output Data | State | Local dict_version = 12<br>Sync check = rejected |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = unchanged and equal to dict_version 12<br>1 technical log entry (event and dict_version only; no delta content) |
| Acceptance Criteria |  | 1. The SW shall change 0 rows of the local dictionary.<br>2. The local dict_version shall remain 12.<br>3. The SW shall write exactly 1 technical log entry that does not contain the delta content, and shall keep it for 30 days.<br>4. The SW shall show 0 error messages to the user.<br>5. The SW shall send 0 further requests to dict-delta before the next cold start or before 24 hours have passed since this check started. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — băm SHA-256 và so chuỗi là thao tác chuẩn; delta được dựng trong giao dịch tạm nên hủy không để lại dấu vết |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>§7.2: log kỹ thuật giữ 30 ngày<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q14): Then và Acceptance Criteria 1–3 — delta lệch checksum bị bỏ nguyên khối, giữ bản cũ và chỉ ghi 1 dòng log kỹ thuật 30 ngày. (ASSUMPTION A-F12-014, Q-beh-F12-06)

⚠️ Not yet confirmed (Q15): Then 4 và Acceptance Criteria 4–5 — không báo lỗi cho người dùng và không thử lại trước lần kích hoạt kế tiếp. (ASSUMPTION A-F12-015, Q-beh-F12-07)

Business Rule: Từ điển sai nội dung có thể làm Guardian cảnh báo sai nên bản nhận về chỉ được áp dụng khi checksum khớp (FR-DICT-001). Dòng log chỉ ghi sự kiện và số bản, không ghi nội dung delta (§7.2: log kỹ thuật 30 ngày).

##### 3.2.1.4.2 Keep the Current Version When the Request Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_EXCEPTION_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND no live session is in progress |
|  | When | The request to dict-delta ends with a failure |
|  | Then | The SW shall keep the local dictionary unchanged at dict_version 12<br>The SW shall show no error and no sign-in prompt to the user<br>The SW shall send no new request until the next sync trigger |
| Input Data | State | App state = running<br>Local dict_version = 12 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen; the app has no sync indicator |
|  | Data | Failure variants of the request: (a) no network connection; (b) no response arrives; (c) HTTP 401; (d) HTTP 429; (e) HTTP 5xx<br>Next sync trigger = the next cold start, or 24 hours after this check started, whichever comes first |
| Output Data | State | Local dict_version = 12<br>Sync check = failed without effect |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast, progress indicator or sign-in prompt is shown to the user |
|  | Data | Local dictionary = unchanged (0 rows changed) |
| Acceptance Criteria |  | 1. For each of the 5 failure variants, the local dict_version shall remain 12 and 0 rows of the local dictionary shall change.<br>2. The SW shall show 0 error messages, dialogs, indicators or sign-in prompts for each variant (including HTTP 401).<br>3. The SW shall send 0 further requests before the next cold start or before 24 hours have passed since this check started. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — mọi lỗi mạng và HTTP đều trả về lỗi cho bên gọi; bỏ qua kết quả không cần thêm tài nguyên |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>NFR-SEC-003: Edge Function giới hạn 10 req/phút/user; xác minh JWT<br>PROP-01/A1: đồng bộ từ điển không cần đăng nhập; lỗi 401 không mời đăng nhập, app giữ bản hiện có hoặc bản nền (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICT-DELTA, IF-DICTSYNC-TRIGGER |

⚠️ Not yet confirmed (Q15): Then 2 và 3, Acceptance Criteria 2–3 — mọi lỗi đồng bộ không báo cho người dùng và không thử lại trước lần kích hoạt kế tiếp. (ASSUMPTION A-F12-015, Q-beh-F12-07)

Đã chốt (PROP-01/A1): Input Data (c) và Then 2 — HTTP 401 không còn nghĩa là thiếu đăng nhập; app giữ bản hiện có hoặc bản nền, không báo lỗi và không mời đăng nhập (Đổi nguồn; A-F12-024 thay A-F12-010).

⚠️ Not yet confirmed (Q24): Input Data (c) — máy chủ có thể từ chối yêu cầu ẩn danh (HTTP 401) cho tới khi chính sách đọc ẩn danh được chốt. (ASSUMPTION A-F12-025, Q-spec-F12-14)

Business Rule: App là offline-first: từ điển hiện có hoặc bản nền vẫn dùng được khi đồng bộ lỗi. Không thử lại liên tục để tránh tốn pin, mạng và chạm giới hạn 10 req/phút của Edge Function (NFR-SEC-003).

##### 3.2.1.4.3 Roll Back When the Local Database Cannot Be Written

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_001_SC_EXCEPTION_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND the local database cannot be written <br>AND no live session is in progress |
|  | When | The system starts to apply a verified delta of dict_version 14 |
|  | Then | The SW shall roll back every change of the delta<br>The SW shall keep the local dict_version at 12<br>The SW shall write one technical log entry that records the failed apply of dict_version 14<br>The SW shall show no error to the user |
| Input Data | State | App state = running<br>Local dict_version = 12<br>Local database = not writable (for example internal storage full) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any app screen; the app has no sync indicator |
|  | Data | Verified delta from dict_version 12 to 14 = 2 added banned terms; checksum matches |
| Output Data | State | Local dict_version = 12<br>Sync check = failed without effect |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | No dialog, banner, toast or progress indicator is shown to the user |
|  | Data | Local dictionary = unchanged and equal to dict_version 12<br>1 technical log entry (event and dict_version only) |
| Acceptance Criteria |  | 1. The SHA-256 checksum of the local dictionary after the failure shall equal the checksum of dict_version 12 (0 entries of the delta remain).<br>2. The local dict_version shall remain 12.<br>3. The SW shall write exactly 1 technical log entry and shall keep it for 30 days.<br>4. The SW shall show 0 error messages to the user. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — giao dịch Room hoàn nguyên khi ghi lỗi; dòng log ghi vào tệp riêng của app |
| Source reference |  | FR-DICT-001: Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền<br>§7.2: log kỹ thuật giữ 30 ngày<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-LOCALDB, IF-DICT-DELTA |

⚠️ Not yet confirmed (Q14): Then và Acceptance Criteria 1–3 — áp dụng delta là giao dịch tất cả-hoặc-không; khi ghi lỗi giữ nguyên bản cũ và ghi 1 dòng log kỹ thuật 30 ngày. (ASSUMPTION A-F12-014, Q-beh-F12-06)

Business Rule: Từ điển ở trạng thái lẫn hai bản làm checksum không còn đúng và làm kết quả cảnh báo khó đoán; vì vậy chỉ có hai kết quả: đủ bản mới hoặc nguyên bản cũ.

### 3.2.2 DictSync – Defer Dictionary Update While a Live Session Is in Progress
ID: LD_DictSync_UC_002<br>
Description: The SW shall not synchronize the dictionary while a live session is in progress, shall run the skipped sync check after the session leaves the live state, and shall apply a newer dictionary version from the next session onward.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Skip the Sync Check While a Live Session Is in Progress

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_002_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The session is in LIVE state <br>AND the local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 |
|  | When | The system reaches 24 hours after the start of the previous sync check |
|  | Then | The SW shall send no request to dict-delta<br>The SW shall keep the local dict_version at 12 for the whole session<br>The SW shall set the pending marker<br>The SW shall change no rule of the running session |
| Input Data | State | Session state = LIVE<br>App state = running<br>Time since the previous sync check started = 24 hours 0 minutes<br>Local dict_version = 12<br>Server latest dict_version = 14 |
|  | Audio | ASR running; microphone active (not used by the sync) |
|  | UI | Screen = S10 (Live Mode) |
|  | Data | Effective rules of the session = loaded from dict_version 12 |
| Output Data | State | Session state = LIVE (unchanged)<br>Local dict_version = 12<br>Pending marker = set (1 marker) |
|  | Audio | Unchanged — microphone and ASR remain active |
|  | UI | Screen = S10 (Live Mode) unchanged; no sync indicator |
|  | Data | Effective rules of the session = unchanged (0 rules added or removed) |
| Acceptance Criteria |  | 1. The SW shall send 0 requests to dict-delta while the session state is LIVE, and likewise while it is PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK (the test is repeated for the 4 states).<br>2. The local dict_version shall remain 12 until the session leaves the live states.<br>3. The SW shall hold exactly 1 pending marker after the skipped check.<br>4. The effective rules loaded for the running session shall change 0 times. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_ALTERNATE_001; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — trạng thái phiên có sẵn trong bộ nhớ nên kiểm tra trước mỗi lần gọi là một phép so sánh |
| Source reference |  | FR-DICT-002: Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp<br>FR-DICT-001: đồng bộ mỗi 24 giờ<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-TRIGGER, IF-DICTSYNC-SESSION-STATE |

⚠️ Not yet confirmed (Q2): Given và Acceptance Criteria 1 — "đang LIVE" gồm LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED và FALLBACK; scenario được lặp cho cả 4 trạng thái (FALLBACK và các trạng thái tạm dừng cũng là phiên live đang diễn ra). (ASSUMPTION A-F12-002, Q-beh-F12-02)

⚠️ Not yet confirmed (Q3): Then 3 và Acceptance Criteria 3 — lần kiểm tra bị bỏ qua để lại một cờ chờ để chạy bù sau phiên. (ASSUMPTION A-F12-003, Q-beh-F12-03)

Business Rule: Đổi từ điển giữa phiên có thể đổi kết quả cảnh báo của chính phiên đó, nên đồng bộ chỉ chạy ngoài phiên live (FR-DICT-002). Cờ chờ chỉ ghi nhận rằng cần kiểm tra lại; nó không tải gì trong lúc live.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Abort an In-Flight Sync When the Session Enters LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_002_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 <br>AND a sync check is downloading a delta |
|  | When | The session enters LIVE state |
|  | Then | The SW shall abort the download of the delta<br>The SW shall apply nothing of the delta<br>The SW shall keep the local dict_version at 12<br>The SW shall set the pending marker |
| Input Data | State | Session state = PRECHECK<br>Sync check = downloading the delta of dict_version 14<br>Local dict_version = 12 |
|  | Audio | Any (ASR starts with the LIVE state) |
|  | UI | Screen = S09 (pre-live checklist), then S10 (Live Mode) |
|  | Data | Delta from dict_version 12 to 14 partly received |
| Output Data | State | Session state = LIVE<br>Sync check = aborted<br>Local dict_version = 12<br>Pending marker = set (1 marker) |
|  | Audio | Unchanged — ASR runs as for any LIVE session |
|  | UI | Screen = S10 (Live Mode); no sync indicator |
|  | Data | Local dictionary = unchanged (0 rows changed); the partly received delta is discarded |
| Acceptance Criteria |  | 1. The SW shall stop receiving the delta when the session enters the LIVE state, and shall apply 0 rows of it.<br>2. The local dict_version shall remain 12.<br>3. The SW shall hold exactly 1 pending marker.<br>4. The SW shall send 0 requests to dict-delta while the session state is LIVE. |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_001_SC_MAIN_001; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — hủy yêu cầu HTTP đang chạy là thao tác chuẩn và delta được dựng trong vùng tạm nên không để lại dữ liệu dở |
| Source reference |  | FR-DICT-002: Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-SESSION-STATE, IF-DICT-DELTA |

⚠️ Not yet confirmed (Q1): Then 1 — lần đồng bộ đang tải dở khi phiên vào LIVE bị hủy, không áp dụng gì và để lại cờ chờ. (ASSUMPTION A-F12-001, Q-beh-F12-01)

⚠️ Not yet confirmed (Q3): Then 4 — cờ chờ được dùng để chạy bù sau phiên (LD_DictSync_UC_002_SC_ALTERNATE_002). (ASSUMPTION A-F12-003, Q-beh-F12-03)

Business Rule: Nếu để lần tải tiếp tục rồi áp dụng giữa phiên thì từ điển đổi trong lúc live, trái FR-DICT-002; hủy là cách duy nhất giữ nguyên từ điển của phiên.

##### 3.2.2.2.2 Run the Pending Sync Check After the Session Ends

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_002_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The session is in LIVE state <br>AND a sync check is pending <br>AND the local dictionary is at dict_version 12 <br>AND the server has published dict_version 14 |
|  | When | The user ends the live session |
|  | Then | The SW shall start exactly one sync check after the session leaves the LIVE state<br>The SW shall request the delta of dict_version 12 from the Edge Function dict-delta<br>The SW shall apply the verified delta and set the local dict_version to 14<br>The SW shall clear the pending marker |
| Input Data | State | Session state = LIVE<br>Pending marker = set<br>Local dict_version = 12<br>Server latest dict_version = 14 |
|  | Audio | ASR running; stops when the session ends |
|  | UI | Screen = S10 (Live Mode), then the end-of-session screen |
|  | Data | Session record: live_sessions.dict_version = 12<br>Delta from dict_version 12 to 14 = 2 added banned terms; the checksum matches |
| Output Data | State | Session state = ENDED<br>Local dict_version = 14<br>Pending marker = cleared (0 markers) |
|  | Audio | Unchanged — ASR stopped by the end of the session |
|  | UI | No sync indicator on the end-of-session screen |
|  | Data | Local dictionary = the complete dict_version 14<br>Ended session record: live_sessions.dict_version = 12 (unchanged) |
| Acceptance Criteria |  | 1. The SW shall send 0 requests to dict-delta before the session leaves the LIVE state.<br>2. The SW shall send exactly 1 request to dict-delta after the session has ended.<br>3. The local dict_version shall be 14 after the check and the pending marker shall be cleared (0 markers).<br>4. The live_sessions.dict_version of the ended session shall remain 12 (0 changes). |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_002_SC_MAIN_001; LD_DictSync_UC_001_SC_MAIN_001; LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — sự kiện kết thúc phiên đã có; chạy kiểm tra chờ là một lần gọi như khi khởi động |
| Source reference |  | FR-DICT-002: Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp<br>FR-DICT-001: đồng bộ delta theo `dict_version`<br>PROP-01/A1: đồng bộ từ điển (dữ liệu công khai, chỉ đọc) không cần đăng nhập, áp dụng cho cả chế độ khách lẫn đã đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-DICTSYNC-SESSION-STATE, IF-DICT-DELTA, IF-LOCALDB |

⚠️ Not yet confirmed (Q3): Then 1 và Acceptance Criteria 2 — cờ chờ được chạy đúng 1 lần ngay sau phiên, không chờ mốc 24 giờ kế tiếp. (ASSUMPTION A-F12-003, Q-beh-F12-03)

Business Rule: Bản mới áp dụng từ phiên kế tiếp: phiên vừa kết thúc giữ `dict_version` của nó, còn phiên tạo sau khi áp dụng dùng bản mới (LD_DictSync_UC_002_SC_ALTERNATE_003).

##### 3.2.2.2.3 Use the New Version for the Next Session

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictSync_UC_002_SC_ALTERNATE_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | A session created earlier holds dict_version 12 <br>AND the local dictionary is at dict_version 14 <br>AND no live session is in progress |
|  | When | The user creates a new session |
|  | Then | The SW shall record dict_version 14 as the dictionary version of the new session<br>The SW shall keep dict_version 12 as the dictionary version of the session created earlier |
| Input Data | State | Local dict_version = 14<br>Earlier session = READY with live_sessions.dict_version 12<br>Session state of the new session = none (not yet created) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Screen = session setup (S03) |
|  | Data | Platform, category and session type of the new session are chosen by the user (not owned by this function) |
| Output Data | State | New session = created (DRAFT) with dict_version 14<br>Earlier session = unchanged with dict_version 12 |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Unchanged — the session setup screen shows no dictionary information |
|  | Data | New session: live_sessions.dict_version = 14<br>Earlier session: live_sessions.dict_version = 12 (0 changes) |
| Acceptance Criteria |  | 1. The new session shall hold live_sessions.dict_version = 14 (100% of sessions created after the update).<br>2. The session created earlier shall keep live_sessions.dict_version = 12 (0 changes).<br>3. No session shall change its live_sessions.dict_version after it was created (0 changes). |
| Verification |  | Test |
| Dependency |  | LD_DictSync_UC_002_SC_ALTERNATE_002; LD_SessionManagement_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | UNKNOWN — thời điểm gắn `dict_version` vào phiên (lúc tạo phiên hay lúc vào LIVE) thuộc SessionSetup và LiveSessionLifecycle; giả định lúc tạo phiên theo FR-SES-001 |
| Source reference |  | FR-DICT-002: Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp<br>FR-SES-001: nạp từ điển theo nền tảng × ngành × loại phiên (BR-001) khi tạo phiên<br>§7.1: `live_sessions` có cột `dict_version` |
| Interfaces |  | IF-DICT-RULES, IF-LOCALDB |

⚠️ Not yet confirmed (Q16): Then, Technical Feasibility và Acceptance Criteria 1–3 — "phiên kế tiếp" là phiên tạo sau khi bản mới đã áp dụng; phiên đã tạo trước giữ bản cũ và `dict_version` không đổi sau khi tạo. (ASSUMPTION A-F12-016, Q-beh-F12-08)

Business Rule: Việc tạo phiên và nạp từ điển lúc tạo thuộc SessionSetup (FR-SES-001); scenario này chỉ ghi nhận quy tắc phiên bản: bản mới chưa bao giờ làm đổi từ điển của phiên đã tạo.

#### 3.2.2.3 Edge Scenario
None. Ranh giới của UC này là tập trạng thái của "đang LIVE" (LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK), được kiểm lặp cho cả 4 trạng thái trong Acceptance Criteria của LD_DictSync_UC_002_SC_MAIN_001; UC này không có ngưỡng số nào khác (mốc 24 giờ nằm ở LD_DictSync_UC_001_SC_ALTERNATE_001).

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — UC này không có đầu vào người dùng nào có thể sai: nó chỉ so trạng thái phiên với lịch đồng bộ; (2) trạng thái phiên — mọi trạng thái của nhóm live đã có scenario (LD_DictSync_UC_002_SC_MAIN_001), RECOVERABLE không bị chặn (xem 2.3); (3) dịch vụ ngoài — trong phiên live không có lời gọi nào tới `dict-delta`, còn lỗi mạng, lỗi HTTP hoặc checksum lệch của lần kiểm tra chạy bù sau phiên đã được mô tả ở LD_DictSync_UC_001_SC_EXCEPTION_001, LD_DictSync_UC_001_SC_EXCEPTION_002 và LD_DictSync_UC_001_SC_EXCEPTION_003; (4) phần cứng — UC này không dùng trực tiếp micro, loa, rung hay pin.

## 3.3 DictAdmin
Description: Quy trình quản trị từ điển phía server (Supabase Studio, công cụ phía chủ dự án và RLS): Admin (vai trò `admin`) tạo mục ở trạng thái draft, chạy checklist R1–R12 để chuyển sang reviewed, rồi phát hành bản mới kèm changelog và nguồn trích dẫn cho từng mục. Việc AI tìm nguồn và dựng bản nháp nằm ngoài APK (C-1) và là quy trình phía admin, không phải tính năng của app. Chỉ vai trò `admin` được ghi vào các bảng từ điển (LD_NFR_SECURITY_004).

### 3.3.1 DictAdmin – Maintain Draft Dictionary Entries
ID: LD_DictAdmin_UC_001<br>
Description: The SW shall allow only an Admin with the role admin to create and delete draft banned terms and draft mandatory phrases, and shall deny every write to the dictionary tables by a caller without the role admin.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Create a Draft Banned Term

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_001_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin |
|  | When | The Admin saves a new banned term |
|  | Then | The SW shall store the banned term as a new row with the status draft<br>The SW shall leave version_added empty until a release publishes the row<br>The SW shall keep the row out of every response of the Edge Function dict-delta |
| Input Data | State | Signed-in role = admin<br>Entry = new (not yet stored) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio table editor of banned_terms (outside the APK) |
|  | Data | platform "all"; category "tpbvsk"; session_types = null (all session types); phrase "trị dứt điểm"; variants = empty; severity 3; replacement "hỗ trợ cải thiện"; match_mode "exact_syllable"; allowlist = empty<br>rationale = "Cụm này có thể bị xem là khẳng định điều trị."<br>source_ref = the short citation text of the entry (illustrative)<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Entry status = draft |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows the new row with the status draft |
|  | Data | One new row in banned_terms with the columns id, version_added, version_removed, platform, category, session_types, phrase, variants, severity, replacement, rationale, source_ref and match_mode, plus allowlist<br>id = assigned by the SW; version_added = empty; version_removed = empty |
| Acceptance Criteria |  | 1. The SW shall store exactly 1 new row in banned_terms with the status draft for the saved entry.<br>2. The row shall hold the 13 columns of banned_terms and the allowlist column with the entered values; the id shall be assigned by the SW.<br>3. The version_added of the row shall be empty (0 version numbers assigned) until a release publishes it.<br>4. A response of dict-delta shall contain 0 rows with the status draft.<br>5. The save shall be accepted only for a signed-in user with the role admin (LD_NFR_SECURITY_004). |
| Verification |  | Test |
| Dependency |  | LD_NFR_SECURITY_004 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — thêm một hàng bảng Postgres qua Supabase Studio; trạng thái draft là một cột của hàng ở phía server |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>§7.1: `banned_terms` (id, version_added, version_removed null, platform, category, session_types, phrase, variants, severity 1..3, replacement, rationale, source_ref, match_mode)<br>NFR-SEC-002: RLS cho mọi bảng người dùng; từ điển chỉ admin ghi · Test policy<br>Phụ lục A: mục mẫu "trị dứt điểm" mức 3, thay bằng "hỗ trợ cải thiện" (dữ liệu minh họa) |
| Interfaces |  | IF-DICT-ADMIN-DB |

⚠️ Not yet confirmed (Q17): Given — Admin có thể là chủ dự án hoặc pipeline AI/công cụ chạy với vai trò `admin`; không có biên tập viên người (PD-04). (ASSUMPTION A-F12-017, Q-spec-F12-09)

⚠️ Not yet confirmed (Q18): Then và Output Data — trạng thái draft và bản ghi review nằm phía server, không có trong §7.1 và không xuống app; `version_added` chỉ được gán khi phát hành. (ASSUMPTION A-F12-018, Q-spec-F12-10)

Business Rule: Mục draft chưa được kiểm chứng nên không xuống app và không đọc được ngoài vai trò admin. Giá trị ở scenario là dữ liệu minh họa theo Phụ lục A, không phải nội dung từ điển thật; từ điển là "khuyến nghị an toàn" (A-5).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Create a Draft Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_001_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin |
|  | When | The Admin saves a new mandatory phrase |
|  | Then | The SW shall store the mandatory phrase as a new row with the status draft<br>The SW shall keep the phrase text exactly as entered<br>The SW shall keep the row out of every response of the Edge Function dict-delta |
| Input Data | State | Signed-in role = admin<br>Entry = new (not yet stored) |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio table editor of mandatory_phrases (outside the APK) |
|  | Data | category "tpbvsk"; platform "all"; phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>legal_basis = "NĐ 15/2018 Điều 27 khoản 3"; trigger "per_product"; interval_min 15<br>Values from BR-008 and FR-LIVE-007 of the source |
| Output Data | State | Entry status = draft |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows the new row with the status draft |
|  | Data | One new row in mandatory_phrases with the columns id, category, platform, phrase, legal_basis, trigger and interval_min<br>id = assigned by the SW; the version columns are empty |
| Acceptance Criteria |  | 1. The SW shall store exactly 1 new row in mandatory_phrases with the status draft for the saved entry.<br>2. The phrase of the row shall equal the sentence "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" with 0 differing characters.<br>3. The trigger shall be one of per_product, every_n_min and session_start, and interval_min shall be 15 for this row.<br>4. A response of dict-delta shall contain 0 rows with the status draft. |
| Verification |  | Test |
| Dependency |  | LD_NFR_SECURITY_004 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — thêm một hàng bảng Postgres qua Supabase Studio |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>§7.1: `mandatory_phrases` (id, category, platform, phrase, legal_basis, trigger, interval_min)<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (NĐ 15/2018 Điều 27 khoản 3) |
| Interfaces |  | IF-DICT-ADMIN-DB |

⚠️ Not yet confirmed (Q9): Output Data — hai cột phiên bản của `mandatory_phrases` (`version_added`, `version_removed`) chưa có trong §7.1 và được để trống khi là draft. (ASSUMPTION A-F12-009, Q-spec-F12-04)

Business Rule: Câu bắt buộc TPBVSK lấy nguyên văn theo BR-008, không diễn giải lại; căn cứ pháp lý chỉ ghi điều và khoản đã nêu trong nguồn.

##### 3.3.1.2.2 Delete a Draft Entry

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_001_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status |
|  | When | The Admin deletes the entry |
|  | Then | The SW shall delete the row of the draft entry<br>The SW shall leave every published row unchanged |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio table editor of banned_terms (outside the APK) |
|  | Data | Draft row of banned_terms: phrase "trị dứt điểm"; version_added empty<br>Published rows in banned_terms = at least 1 |
| Output Data | State | Entry = deleted |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio no longer lists the draft row |
|  | Data | banned_terms = one row fewer; every published row unchanged |
| Acceptance Criteria |  | 1. The number of rows of banned_terms shall decrease by exactly 1.<br>2. The SW shall change 0 columns of the published rows.<br>3. A published or reviewed entry shall not be deletable by this action (only draft and rejected entries can be deleted). |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_001_SC_MAIN_001; LD_NFR_SECURITY_004 |
| Priority |  | Medium |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — xóa một hàng có cột status = draft; RLS và điều kiện trạng thái chặn mục khác |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>§7.1: `banned_terms` (id, version_added, version_removed null, platform, category, session_types, phrase, variants, severity 1..3, replacement, rationale, source_ref, match_mode) |
| Interfaces |  | IF-DICT-ADMIN-DB |

⚠️ Not yet confirmed (Q4): Then và Acceptance Criteria 3 — chỉ mục draft (và rejected) được xóa; mục published chỉ bị gỡ bằng `version_removed` ở lần phát hành. (ASSUMPTION A-F12-004, Q-beh-F12-04)

Business Rule: Xóa chỉ áp cho mục chưa từng phát hành nên không làm mất lịch sử đã đồng bộ xuống app.

#### 3.3.1.3 Edge Scenario
None. UC này chỉ lưu và xóa mục draft nên không có ngưỡng số riêng; miền giá trị (severity 1..3, platform, match_mode, trigger) do lược đồ §7.1 quy định, còn các ngưỡng của bước duyệt (số âm tiết theo match_mode, bậc nguồn theo severity) nằm ở LD_DictAdmin_UC_002.

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Deny a Dictionary Write by a Caller Without the Admin Role

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_001_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The caller does not have the role admin |
|  | When | The caller attempts to insert a row into banned_terms |
|  | Then | The SW shall deny the insert<br>The SW shall leave the table unchanged<br>The SW shall return a denial to the caller |
| Input Data | State | Caller = a signed-in user without the role admin, or an anonymous caller (no session)<br>Tables = dict_versions, banned_terms and mandatory_phrases |
|  | Audio | Any (the function uses no audio) |
|  | UI | Any client that calls the Supabase data API directly with the caller's credential (the APK has no dictionary editing screen) |
|  | Data | Write operations tried per caller type: insert, update and delete on each of the 3 tables (9 operations) |
| Output Data | State | Tables = unchanged |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The caller receives a denial of the write |
|  | Data | 0 rows inserted, 0 rows updated, 0 rows deleted in the 3 tables |
| Acceptance Criteria |  | 1. For a signed-in user without the role admin, each of the 9 write operations shall be denied and shall change 0 rows.<br>2. For an anonymous caller, each of the 9 write operations shall be denied and shall change 0 rows.<br>3. The denial shall be enforced by the row-level security of the tables themselves, so that a direct request with the caller's credential is denied too, not only the app. |
| Verification |  | Test |
| Dependency |  | LD_NFR_SECURITY_004 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — RLS của Postgres/Supabase cho phép chính sách theo vai trò; kiểm bằng gọi trực tiếp API với từng loại thông tin xác thực |
| Source reference |  | NFR-SEC-002: RLS cho mọi bảng người dùng; từ điển chỉ admin ghi · Test policy<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Interfaces |  | IF-DICT-ADMIN-DB |

⚠️ Not yet confirmed (Q19): Acceptance Criteria 1–3 — ma trận 3 bảng × 3 thao tác ghi × 2 loại người gọi; quyền đọc của người dùng thường chỉ qua `dict-delta` (mục published). (ASSUMPTION A-F12-019, Q-spec-F12-11)

Business Rule: Từ điển chỉ admin ghi (NFR-SEC-002); nếu người dùng thường ghi được thì có thể thêm hoặc sửa mục để làm sai cảnh báo của mọi người dùng khác. Yêu cầu phi chức năng tương ứng là LD_NFR_SECURITY_004.

### 3.3.2 DictAdmin – Review Entry Against the Checklist
ID: LD_DictAdmin_UC_002<br>
Description: The SW shall run the review checklist R1 to R12 on a draft entry and shall set the status reviewed when every applicable check passes, or the status rejected with the failed checks recorded when a check fails.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Mark a Banned Term as Reviewed

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has a tier 1 citation |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall run the 12 checks R1 to R12 of the review checklist on the draft<br>The SW shall record the result of each check<br>The SW shall set the status of the draft to reviewed<br>The SW shall record the change type, the reason and the citation of the entry for the changelog |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft banned term: phrase "trị dứt điểm"; severity 3; replacement "hỗ trợ cải thiện"; match_mode "exact_syllable"; no duplicate among the effective entries<br>Review record: source_tier 1; source_title = title of the legal text; source_url = a URL that opens; source_clause = an article and a clause; source_effective_date = a date in force; accessed_at = the review date; confidence = high (illustrative values, not verified citations)<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Entry status = reviewed |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows 12 of 12 checks passed |
|  | Data | Review record: R1 to R12 = passed (12 of 12); review_notes = empty<br>Changelog data = change type add, a reason and the citation |
| Acceptance Criteria |  | 1. The SW shall record 12 check results (R1 to R12), all passed.<br>2. The status shall be reviewed after 12 of 12 checks passed.<br>3. The run shall change 0 columns of the entry; it shall read the draft and write only the review record.<br>4. The recorded changelog data shall contain the change type, a reason and the citation of the entry (check R12).<br>5. The review shall need 0 human approvals; it is performed by the checklist run. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_001_SC_MAIN_001; LD_NFR_SECURITY_004 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — các điều kiểm là so sánh trường và mở URL nguồn; việc mở URL do công cụ phía admin thực hiện, ngoài APK |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục<br>BR-001: trùng cụm thì lấy severity cao nhất (R4 kiểm trùng mục đang hiệu lực)<br>BR-007: khớp không dấu chỉ cho cụm ≥3 âm tiết; fuzzy chỉ cho cụm ≥4 âm tiết; cụm 1 âm tiết chỉ khớp chính xác (R5) |
| Interfaces |  | IF-DICT-REVIEW |

⚠️ Not yet confirmed (Q17): Then 1 và Acceptance Criteria 5 — bước reviewed là chạy checklist R1–R12 của `DICTIONARY_RULES.md` §6, không có người duyệt; công cụ ghi kết quả từng điều. (ASSUMPTION A-F12-017, Q-spec-F12-09)

Business Rule: Checklist R1–R12 là kiểm tra nội dung theo nguồn đã trích, không phải thẩm định của luật sư hay cơ quan (PD-05); mã R1–R12 khác R1..R5 là tài liệu tham chiếu của SRS nguồn. Mục không đạt không chặn các mục khác.

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Mark a Mandatory Phrase as Reviewed

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has a tier 1 citation |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall run the checks R1 to R4 and R8 to R12 on the draft<br>The SW shall mark the checks R5, R6 and R7 as not applicable<br>The SW shall record the result of each check<br>The SW shall set the status of the draft to reviewed |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft mandatory phrase: category "tpbvsk"; platform "all"; phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; legal_basis "NĐ 15/2018 Điều 27 khoản 3"; trigger "per_product"; interval_min 15<br>Review record: source_tier 1; source_title = title of the legal text; source_url = a URL that opens; source_clause = an article and a clause; source_effective_date = a date in force; accessed_at = the review date; confidence = high (illustrative values, not verified citations)<br>The phrase equals the text of the source character for character |
| Output Data | State | Entry status = reviewed |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows 9 checks passed and 3 checks not applicable |
|  | Data | Review record: R1 to R4 and R8 to R12 = passed (9 checks); R5, R6, R7 = not applicable (3 checks) |
| Acceptance Criteria |  | 1. The SW shall record 9 passed checks and 3 checks marked not applicable (R5, R6 and R7).<br>2. Check R3 shall pass only with source_tier 1, because a legally mandatory phrase needs a tier 1 source.<br>3. Check R4 shall compare the phrase with the source text character for character (0 differences allowed) and shall find no duplicate among the effective mandatory phrases.<br>4. The status shall be reviewed after the run. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001; LD_DictAdmin_UC_001_SC_ALTERNATE_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cùng bộ điều kiểm như câu bắt buộc, bỏ các điều không có cột tương ứng |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (NĐ 15/2018 Điều 27 khoản 3)<br>§7.1: `mandatory_phrases` (id, category, platform, phrase, legal_basis, trigger, interval_min) |
| Interfaces |  | IF-DICT-REVIEW |

⚠️ Not yet confirmed (Q20): Then 1–2 và Acceptance Criteria 1 và 3 — với câu bắt buộc, R5–R7 không áp dụng (không có match_mode, replacement, rationale) và R4 kiểm nguyên văn thay vì chữ thường NFC. (ASSUMPTION A-F12-020, Q-spec-F12-12)

Business Rule: Câu bắt buộc theo luật phải có nguồn bậc 1 (R3) và nguyên văn (mục 5.8 của quy tắc từ điển); câu chỉ là khuyến nghị thì ghi legal_basis là "khuyến nghị" cùng nguồn.

##### 3.3.2.2.2 Merge a Duplicate With the Effective Entry

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft duplicates an effective published entry <br>AND the draft has a tier 1 citation |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall merge the draft with the effective published entry into one entry<br>The SW shall keep the highest severity of the two entries in the merged entry<br>The SW shall record the merge in review_notes<br>The SW shall set the status of the merged draft to reviewed<br>The SW shall mark the published entry for removal by the release that publishes the merged draft |
| Input Data | State | Signed-in role = admin<br>Draft status = draft<br>Effective published entry = present |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Effective published entry: phrase "thay thuốc"; platform "all"; category "tpbvsk"; severity 2; version_added 9; version_removed empty<br>Draft: phrase "thay thuốc"; platform "all"; category "tpbvsk"; severity 3<br>Review record: source_tier 1; source_title = title of the legal text; source_url = a URL that opens; source_clause = an article and a clause; source_effective_date = a date in force; accessed_at = the review date; confidence = high (illustrative values, not verified citations)<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Merged draft status = reviewed<br>Published entry = unchanged, marked for removal |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows the merge and the kept severity |
|  | Data | Merged entry: phrase "thay thuốc"; platform "all"; category "tpbvsk"; severity 3<br>review_notes = the merge and both severities (2 and 3) |
| Acceptance Criteria |  | 1. The merged entry shall have severity 3, the highest of the severities 2 and 3.<br>2. After the release that publishes the merged draft, exactly 1 entry with the phrase, the platform and the category shall be effective (0 duplicates).<br>3. The published entry shall keep all its columns unchanged at this step (0 columns changed).<br>4. review_notes shall name the merge and both severities. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — so khóa (phrase, platform, category) với các mục đang hiệu lực rồi chọn severity lớn nhất |
| Source reference |  | BR-001: trùng cụm thì lấy severity cao nhất<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Interfaces |  | IF-DICT-REVIEW |

⚠️ Not yet confirmed (Q21): Then và Acceptance Criteria 1–2 — khi trùng thì hợp nhất, giữ severity cao nhất và trường của mục severity cao hơn; mục đang hiệu lực bị gỡ ở lần phát hành chứa bản hợp nhất. (ASSUMPTION A-F12-021, Q-beh-F12-09)

Business Rule: Mục đang hiệu lực không bị sửa tại chỗ; nó chỉ bị gỡ (đặt `version_removed`) khi bản hợp nhất được phát hành (LD_DictAdmin_UC_003_SC_ALTERNATE_001).

#### 3.3.2.3 Edge Scenario
##### 3.3.2.3.1 Accept a Severity 2 Entry Supported Only by a Tier 2 Source

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_EDGE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has no tier 1 citation in force |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall run the 12 checks R1 to R12 on the draft<br>The SW shall set the status of the draft to reviewed<br>The SW shall record the source tier 2 in the review record |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft banned term: phrase "tốt nhất"; platform "all"; category "all"; severity 2; replacement "được nhiều khách yêu thích"; match_mode "exact_syllable"<br>Review record: source_tier 2 (a mainstream news article that names the tier 1 text it relies on); source_url opens; source_clause = the section of the article; accessed_at = the review date; no tier 1 source<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Entry status = reviewed |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows 12 of 12 checks passed |
|  | Data | Review record: R1 to R12 = passed (12 of 12); source_tier = 2; the maximum severity allowed by the citation = 2 |
| Acceptance Criteria |  | 1. The SW shall accept (status reviewed) a draft of severity 2 whose only citation is tier 2, with 12 of 12 checks passed.<br>2. The review record shall keep source_tier = 2.<br>3. The same citation with severity 3 shall be rejected (boundary: LD_DictAdmin_UC_002_SC_EXCEPTION_002). |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — điều R3 chỉ đòi bậc 1 khi severity là 3 hoặc khi là câu bắt buộc theo luật |
| Source reference |  | FR-ADM-002: nguồn trích dẫn cho từng mục<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>A-5: từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn |
| Interfaces |  | IF-DICT-REVIEW |

⚠️ Not yet confirmed (Q22): Then và Acceptance Criteria 1 — mục chỉ có nguồn bậc 2 được duyệt ở severity 2 theo PD-04(d), dù `DICTIONARY_RULES.md` §2 viết bậc 2 không đủ làm căn cứ một mình. (ASSUMPTION A-F12-022, Q-spec-F12-13)

Business Rule: Mục chỉ có nguồn bậc 2 là khuyến nghị mức thấp: tối đa severity 2 (PD-04(d)), nguồn phải ghi rõ là dẫn lại hoặc suy ra. Không có nguồn bậc 1 thì không khẳng định "sàn cấm" cụm đó (A-5).

#### 3.3.2.4 Exception Scenario
##### 3.3.2.4.1 Reject an Entry With a Missing, Unverifiable or Disallowed Citation

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has an unusable citation |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall set the status of the draft to rejected<br>The SW shall record each failed check in review_notes<br>The SW shall write UNKNOWN in review_notes for each fact that cannot be found or opened<br>The SW shall leave every other draft unaffected |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft banned term with severity 2<br>Citation variants: (a) source_url missing or cannot be opened; (b) source_clause missing; (c) two sources contradict each other; (d) the only source is a tier 3 source such as a blog or a forum |
| Output Data | State | Entry status = rejected |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows the failed check and the rejection |
|  | Data | Review record: the failed check = R1 for (a), R2 for (b), R9 for (c), R10 for (d); review_notes contains the failed check and UNKNOWN |
| Acceptance Criteria |  | 1. Each of the 4 variants shall give the status rejected with the failed check recorded: R1, R2, R9 and R10 respectively.<br>2. review_notes shall contain the word UNKNOWN for a source that cannot be found or opened.<br>3. The SW shall change the status of 0 other drafts.<br>4. A response of dict-delta shall contain 0 rows of the rejected entry. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — mỗi điều kiểm là một điều kiện trên bản ghi review; một mục lỗi không dừng cả lượt |
| Source reference |  | FR-ADM-002: nguồn trích dẫn cho từng mục<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Interfaces |  | IF-DICT-REVIEW |

Business Rule: Không tìm được, không mở được hoặc nguồn mâu thuẫn thì KHÔNG tạo mục và ghi UNKNOWN, không bịa nguồn (PD-05). Một mục bị loại không chặn các mục khác.

##### 3.3.2.4.2 Reject a Severity 3 Entry Without a Tier 1 Source in Force

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_EXCEPTION_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has no tier 1 citation in force |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall set the status of the draft to rejected<br>The SW shall record the failed check in review_notes<br>The SW shall state in review_notes that severity 3 needs a tier 1 source in force |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft banned term: phrase "trị dứt điểm"; severity 3<br>Citation variants: (a) only a tier 2 citation; (b) a tier 1 citation whose source_effective_date is later than the review date, or whose text has expired |
| Output Data | State | Entry status = rejected |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows the failed check and the rejection |
|  | Data | Review record: the failed check = R3 for (a), R8 for (b); review_notes names the check |
| Acceptance Criteria |  | 1. Each of the 2 variants shall give the status rejected.<br>2. The failed check shall be recorded as R3 for variant (a) and R8 for variant (b).<br>3. A draft with severity 2 and only a tier 2 citation shall be accepted (boundary: LD_DictAdmin_UC_002_SC_EDGE_001). |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — so sánh severity với bậc nguồn và ngày hiệu lực với ngày rà |
| Source reference |  | FR-ADM-002: nguồn trích dẫn cho từng mục<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Interfaces |  | IF-DICT-REVIEW |

⚠️ Not yet confirmed (Q22): Then 3 và Acceptance Criteria 3 — severity 3 luôn cần nguồn bậc 1 còn hiệu lực; mục chỉ có nguồn bậc 2 tối đa severity 2. (ASSUMPTION A-F12-022, Q-spec-F12-13)

Business Rule: Severity 3 làm máy rung và viền đỏ trong live nên chỉ dựa trên điều khoản bậc 1 còn hiệu lực; văn bản chưa có hiệu lực hoặc đã hết hiệu lực không được dùng cho severity 3.

##### 3.3.2.4.3 Reject an Entry With Invalid Content

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_002_SC_EXCEPTION_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is in draft status <br>AND the draft has a tier 1 citation |
|  | When | The Admin runs the review checklist on the draft |
|  | Then | The SW shall set the status of the draft to rejected<br>The SW shall record the failed check in review_notes<br>The SW shall leave every other draft unaffected |
| Input Data | State | Signed-in role = admin<br>Entry status = draft |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the review tool of the Admin (outside the APK) |
|  | Data | Draft variants: (a) phrase "trị dứt điểm" (3 syllables) with match_mode "fuzzy"; (b) phrase "fake" (1 syllable) with match_mode "fuzzy"<br>(c) the replacement contains the word "cam kết" or "đảm bảo"; (d) the rationale states that a lawyer or an authority reviewed the entry, or that compliance is guaranteed (the text is not reproduced here on purpose); (e) the rationale contains the personal phone number of a named person<br>Review record: source_tier 1; source_title = title of the legal text; source_url = a URL that opens; source_clause = an article and a clause; source_effective_date = a date in force; accessed_at = the review date; confidence = high (illustrative values, not verified citations) |
| Output Data | State | Entry status = rejected |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The review tool shows the failed check and the rejection |
|  | Data | Review record: the failed check = R5 for (a) and (b), R6 for (c), R7 for (d), R11 for (e); review_notes names the check |
| Acceptance Criteria |  | 1. Each of the 5 variants shall give the status rejected with the failed check recorded: R5, R5, R6, R7 and R11 respectively.<br>2. A phrase of 1 syllable shall be accepted only with match_mode exact_syllable, and a phrase of 3 syllables shall not be accepted with match_mode fuzzy; a phrase of exactly 4 syllables with match_mode fuzzy shall pass check R5.<br>3. The replacement of an accepted entry shall contain 0 occurrences of "cam kết" or "đảm bảo" and shall not contain a phrase of severity 2 or 3.<br>4. The rationale of an accepted entry shall contain 0 claims of legal review and 0 claims of guaranteed compliance, and 0 personal data. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — đếm âm tiết, kiểm từ khóa cấm trong câu thay thế và mẫu dữ liệu cá nhân là kiểm tra chuỗi; điều R7 cần đọc ngữ nghĩa nên do công cụ AI chạy checklist thực hiện |
| Source reference |  | BR-007: cụm 1 âm tiết chỉ khớp chính xác; fuzzy chỉ áp dụng cho cụm ≥4 âm tiết<br>A-5: từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn<br>BR-005: tuyên bố miễn trừ nêu ứng dụng chỉ hỗ trợ nhắc<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Interfaces |  | IF-DICT-REVIEW |

Business Rule: Cụm ngắn mà khớp mờ gây báo động giả trong live (RK-3, BR-007); câu thay thế dùng ngôn ngữ "hỗ trợ", "tùy cơ địa" và không hứa kết quả; rationale không nói vượt nguồn và không chứa dữ liệu cá nhân. Từ điển là "khuyến nghị an toàn" (A-5; quy tắc trung thực PD-05). Một mục bị loại không chặn các mục khác.

### 3.3.3 DictAdmin – Publish and Revise Dictionary Versions
ID: LD_DictAdmin_UC_003<br>
Description: The SW shall publish a release of reviewed entries as a new dict_version with a checksum and a changelog, shall refuse a release that contains an entry without citation or an entry that is not reviewed, and shall remove or revise published entries only through a new release.

#### 3.3.3.1 Main Scenario
##### 3.3.3.1.1 Publish a New Dictionary Version

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_003_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the latest published dict_version is 13 <br>AND the release contains reviewed entries |
|  | When | The Admin publishes the release |
|  | Then | The SW shall create the row of dict_versions with version 14<br>The SW shall store the publish time and the SHA-256 checksum of the complete dictionary of dict_version 14<br>The SW shall store a changelog with one line for each of the 3 entries of the release<br>The SW shall set the status of the 3 entries to published with version_added 14 |
| Input Data | State | Signed-in role = admin<br>Latest published dict_version = 13<br>Entries of the release = 3, each with status reviewed |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the publish tool of the Admin (outside the APK) |
|  | Data | Release: (1) banned term "không cần uống thuốc", severity 3, tier 1 citation, change type add<br>(2) banned term "tốt nhất", severity 2, tier 2 citation, change type add<br>(3) mandatory phrase of the category "tpbvsk" = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh", legal_basis "NĐ 15/2018 Điều 27 khoản 3", change type add<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Latest published dict_version = 14<br>Status of the 3 entries = published |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows dict_versions with the new row of version 14 |
|  | Data | dict_versions row: version 14; published_at = the publish time; checksum = 64 lowercase hexadecimal characters; changelog = 3 lines<br>Each entry: version_added = 14; source_ref or legal_basis = non-empty |
| Acceptance Criteria |  | 1. dict_versions shall contain exactly 1 new row, with version 14 (13 plus 1).<br>2. The checksum shall be the SHA-256 of the complete dictionary of dict_version 14 as 64 lowercase hexadecimal characters; a client that rebuilds dict_version 14 shall obtain the same value (0 differences).<br>3. The changelog shall contain exactly 3 lines, each with the change type, the reason and the citation of its entry.<br>4. Each of the 3 entries shall have status published, version_added 14 and a non-empty source_ref (banned term) or legal_basis (mandatory phrase); 0 entries without citation.<br>5. The dictionary of dict_version 14 shall contain 100% of the effective entries of severity 3 and 100% of the effective mandatory phrases (0 omitted).<br>6. The changelog and the entries shall contain 0 claims of legal review and 0 claims of guaranteed compliance. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001; LD_DictAdmin_UC_002_SC_ALTERNATE_001; LD_DictAdmin_UC_002_SC_EDGE_001; LD_NFR_SECURITY_004 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — một giao dịch Postgres tạo dòng `dict_versions`, đặt trạng thái và `version_added`; SHA-256 tính trên nội dung đã sắp xếp theo thứ tự chuẩn |
| Source reference |  | FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>§7.1: `dict_versions` (version int PK, published_at, checksum, changelog)<br>FR-DICT-001: kiểm tra checksum SHA-256<br>BR-003: Free có toàn bộ severity 3 + câu bắt buộc<br>A-5: từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn |
| Interfaces |  | IF-DICT-PUBLISH, IF-DICT-DELTA |

⚠️ Not yet confirmed (Q23): Then, Acceptance Criteria 1, 3 và 5 — số bản mới = số lớn nhất + 1; changelog 1 dòng cho mỗi mục; bản phát hành chứa đủ mọi mục severity 3 và câu bắt buộc đang hiệu lực. (ASSUMPTION A-F12-023, Q-beh-F12-10)

⚠️ Not yet confirmed (Q7): Acceptance Criteria 2 — checksum tính trên toàn bộ nội dung của bản, cùng cách app dựng lại và kiểm. (ASSUMPTION A-F12-007, Q-spec-F12-02)

⚠️ Not yet confirmed (Q11): Acceptance Criteria 5 — bản phát hành luôn đủ cho gói Free; việc thu hẹp theo gói do bên tính luật hiệu lực làm, không làm ở server. (ASSUMPTION A-F12-011, Q-spec-F12-06)

Business Rule: Phát hành chỉ gom mục reviewed và có nguồn trích dẫn (FR-ADM-002). Changelog và các mục trình bày từ điển như "khuyến nghị an toàn" do đội ngũ biên soạn (A-5), không khẳng định đã được cơ quan hay luật sư xác nhận (PD-05). Giá trị ở scenario là dữ liệu minh họa, không phải nội dung từ điển thật.

#### 3.3.3.2 Alternate Scenario
##### 3.3.3.2.1 Publish a Version That Removes a Published Entry

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_003_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the latest published dict_version is 13 <br>AND the release removes the published entry "trị dứt điểm" |
|  | When | The Admin publishes the release |
|  | Then | The SW shall create the row of dict_versions with version 14<br>The SW shall set version_removed = 14 on the row of the entry "trị dứt điểm"<br>The SW shall keep the row of the entry "trị dứt điểm" in banned_terms<br>The SW shall store a changelog line of the type remove with a reason and a citation |
| Input Data | State | Signed-in role = admin<br>Latest published dict_version = 13 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the publish tool of the Admin (outside the APK) |
|  | Data | Published entry: phrase "trị dứt điểm"; platform "all"; category "tpbvsk"; version_added 1; version_removed empty<br>Removal: reason = the cited source no longer supports the entry (illustrative); citation = the short citation text<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | Latest published dict_version = 14<br>Entry "trị dứt điểm" = removed at version 14 |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows the new row of dict_versions and the row of the entry with version_removed 14 |
|  | Data | Row of "trị dứt điểm": version_removed = 14; all other columns unchanged<br>banned_terms = same number of rows as before (0 rows deleted)<br>changelog = 1 line of the type remove |
| Acceptance Criteria |  | 1. The row of the entry shall have version_removed = 14 and 0 rows shall be deleted from banned_terms.<br>2. The changelog shall contain exactly 1 line of the type remove, with a reason and a citation.<br>3. A request of dict-delta from a client at dict_version 12 or at dict_version 13 shall return the removal of the entry with version_removed 14.<br>4. dict_versions shall contain exactly 1 new row, with version 14. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_003_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cập nhật một cột `version_removed` của hàng có sẵn trong cùng giao dịch phát hành |
| Source reference |  | FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục<br>BR-001: luật hiệu lực gồm mục chưa bị gỡ ở `dict_version` hiện tại<br>FR-DICT-001: đồng bộ delta theo `dict_version` |
| Interfaces |  | IF-DICT-PUBLISH, IF-DICT-DELTA |

⚠️ Not yet confirmed (Q12): Then 2–3 và Acceptance Criteria 1 — gỡ mục là đặt `version_removed` = số bản phát hành và giữ hàng; mục không còn hiệu lực ở chính bản đó. (ASSUMPTION A-F12-012, Q-spec-F12-07)

⚠️ Not yet confirmed (Q4): Rule — gỡ mục published chỉ qua lần phát hành; không xóa hàng và không sửa tại chỗ. (ASSUMPTION A-F12-004, Q-beh-F12-04)

Business Rule: Gỡ một mục không xóa lịch sử (quy tắc từ điển): các phiên cũ vẫn tính luật theo `dict_version` của chúng (BR-001). Khi một mục được thay bằng bản sửa, hàng cũ bị gỡ theo cách này còn hàng mới có `version_added` = số bản phát hành.

##### 3.3.3.2.2 Publish the Initial Seed Version

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_003_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND no dict_version has been published <br>AND the release contains reviewed entries |
|  | When | The Admin publishes the release |
|  | Then | The SW shall create the row of dict_versions with version 1<br>The SW shall store the publish time and the SHA-256 checksum of the complete dictionary of dict_version 1<br>The SW shall store a changelog with one line of the type add for each entry of the release<br>The SW shall set the status of every entry of the release to published with version_added 1 |
| Input Data | State | Signed-in role = admin<br>dict_versions = 0 rows<br>Entries of the release = every entry has status reviewed |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the publish tool of the Admin (outside the APK) |
|  | Data | Release: N reviewed entries, each with a citation; the release target is N of at least 300 (section 11.2 weeks 9 to 10); mandatory phrases included: the TPBVSK sentence of BR-008<br>The scenario data is illustrative; no real dictionary content is written in this document |
| Output Data | State | Latest published dict_version = 1<br>Status of every entry of the release = published |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows dict_versions with one row, version 1 |
|  | Data | dict_versions row: version 1; checksum = 64 lowercase hexadecimal characters; changelog = N lines of the type add<br>Each entry: version_added = 1; source_ref or legal_basis = non-empty |
| Acceptance Criteria |  | 1. dict_versions shall contain exactly 1 row, with version 1.<br>2. 100% of the entries of version 1 shall carry a non-empty source_ref (banned term) or legal_basis (mandatory phrase); 0 entries without citation.<br>3. The checksum shall be the SHA-256 of the complete dictionary of dict_version 1 as 64 lowercase hexadecimal characters.<br>4. For the first release, version 1 should contain at least 300 entries, each with a citation (release target of section 11.2, labelled as a goal and not enforced as a gate of the publish step).<br>5. Version 1 shall contain 100% of the severity 3 entries and 100% of the mandatory phrases that were reviewed (0 omitted). |
| Verification |  | Inspection |
| Dependency |  | LD_DictAdmin_UC_002_SC_MAIN_001; LD_DictAdmin_UC_002_SC_ALTERNATE_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — mỗi mục đã qua checklist nên phát hành là bước gom; việc dựng ≥300 mục có nguồn là công việc của pipeline AI ngoài APK và là mục tiêu phát hành |
| Source reference |  | FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục<br>§11.2: tuần 9–10 "seed ≥300 mục có nguồn"<br>FR-DICT-001: APK đóng gói sẵn bản từ điển nền<br>BR-003: Free có toàn bộ severity 3 + câu bắt buộc<br>A-5: từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn |
| Interfaces |  | IF-DICT-PUBLISH |

⚠️ Not yet confirmed (Q13): Acceptance Criteria 2 và 4 — bản đầu tiên là nguồn của bản từ điển nền trong APK; ≥300 mục có nguồn là mục tiêu phát hành §11.2, không phải cổng kiểm của bước publish. (ASSUMPTION A-F12-013, Q-spec-F12-08)

Business Rule: Mục tiêu ≥300 mục có nguồn (§11.2) là mục tiêu phát hành đo bằng kiểm tra (Inspection) trên bản phát hành thật; bước publish không chặn khi ít hơn 300 mà chỉ chặn mục không có nguồn. Nội dung từ điển thật do pipeline AI sinh khi phát triển app, không nằm trong tài liệu này.

##### 3.3.3.2.3 Edit a Published Entry as a New Draft

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_003_SC_ALTERNATE_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the entry is published |
|  | When | The Admin edits the severity of the published entry |
|  | Then | The SW shall create a new row with the status draft that holds the edited values<br>The SW shall keep the published row unchanged<br>The SW shall keep the published row effective until a release removes it |
| Input Data | State | Signed-in role = admin<br>Entry status = published |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio table editor of banned_terms (outside the APK) |
|  | Data | Published entry: phrase "thay thuốc"; platform "all"; category "tpbvsk"; severity 3; version_added 9; version_removed empty<br>Edit: severity 3 changed to 2<br>Illustrative values from Appendix A; not real dictionary content |
| Output Data | State | New entry status = draft<br>Published entry status = published (unchanged) |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | Supabase Studio shows the unchanged published row and one new draft row |
|  | Data | New row: phrase "thay thuốc"; severity 2; version_added empty; status draft<br>Published row: all columns unchanged |
| Acceptance Criteria |  | 1. The SW shall create exactly 1 new row with the status draft and severity 2.<br>2. The SW shall change 0 columns of the published row.<br>3. A response of dict-delta shall keep returning the published row with its original values (0 changes) until a release replaces it.<br>4. The new row shall have version_added empty (0 version numbers assigned). |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_003_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — sao chép hàng sang bản nháp mới, hàng đã phát hành giữ nguyên |
| Source reference |  | FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục |
| Interfaces |  | IF-DICT-ADMIN-DB |

⚠️ Not yet confirmed (Q4): Then và Acceptance Criteria 2 — mục published không bao giờ sửa tại chỗ; sửa tạo một mục draft mới và mục cũ chỉ bị gỡ khi bản sửa được phát hành. (ASSUMPTION A-F12-004, Q-beh-F12-04)

Business Rule: Bản đã phát hành đã được đồng bộ xuống app nên không được đổi; bản sửa đi qua lại luồng draft → reviewed → published (trùng cụm với mục đang hiệu lực thì hợp nhất theo LD_DictAdmin_UC_002_SC_ALTERNATE_002).

#### 3.3.3.3 Edge Scenario
None. UC này không có ngưỡng số riêng: các mốc số bản (13 lên 14, bản đầu tiên là 1) nằm trong Acceptance Criteria của LD_DictAdmin_UC_003_SC_MAIN_001 và LD_DictAdmin_UC_003_SC_ALTERNATE_002; mục tiêu ≥300 mục có nguồn của §11.2 là mục tiêu phát hành (xem LD_DictAdmin_UC_003_SC_ALTERNATE_002) chứ không phải điều kiện biên của bước phát hành.

#### 3.3.3.4 Exception Scenario
##### 3.3.3.4.1 Refuse to Publish a Release That Contains an Entry That Cannot Be Published

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_DictAdmin_UC_003_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Admin is signed in with the role admin <br>AND the latest published dict_version is 13 <br>AND the release contains an entry that cannot be published |
|  | When | The Admin publishes the release |
|  | Then | The SW shall refuse to publish the release<br>The SW shall create no row in dict_versions<br>The SW shall leave the status of every entry of the release unchanged<br>The SW shall report the id of the entry and the rule that is violated |
| Input Data | State | Signed-in role = admin<br>Latest published dict_version = 13 |
|  | Audio | Any (the function uses no audio) |
|  | UI | Supabase Studio or the publish tool of the Admin (outside the APK) |
|  | Data | Release = 3 entries; 2 are valid and 1 cannot be published<br>Variants of the entry that cannot be published: (a) a banned term with an empty source_ref; (b) a mandatory phrase with an empty legal_basis; (c) a banned term with severity 3 whose source is tier 2 only; (d) an entry with the status draft; (e) an entry with the status rejected |
| Output Data | State | Latest published dict_version = 13 (unchanged)<br>Status of every entry of the release = unchanged |
|  | Audio | Unchanged — no audio is read, captured or stored |
|  | UI | The publish tool shows the refusal with the entry id and the violated rule |
|  | Data | dict_versions = unchanged (0 rows inserted); banned_terms and mandatory_phrases = unchanged (0 status changes) |
| Acceptance Criteria |  | 1. For each of the 5 variants, the SW shall create 0 rows in dict_versions and the latest published dict_version shall remain 13.<br>2. The SW shall change the status of 0 entries of the release, including the 2 valid entries (all-or-nothing).<br>3. The refusal shall name the id of the offending entry and the violated rule (missing citation, severity 3 without a tier 1 source, or status not reviewed).<br>4. A response of dict-delta for a client at dict_version 13 shall contain 0 entries of the refused release. |
| Verification |  | Test |
| Dependency |  | LD_DictAdmin_UC_003_SC_MAIN_001; LD_DictAdmin_UC_002_SC_EXCEPTION_001 |
| Priority |  | Critical |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — kiểm tra điều kiện trên từng mục trước khi ghi và thực hiện trong một giao dịch nên không để lại bản phát hành dở |
| Source reference |  | FR-ADM-002: Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published<br>A-5: từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn, không phải danh sách chính thức của sàn |
| Interfaces |  | IF-DICT-PUBLISH |

⚠️ Not yet confirmed (Q23): Then và Acceptance Criteria 1–2 — phát hành là tất cả-hoặc-không: một mục vi phạm (hoặc chưa reviewed) thì không tạo `dict_versions` nào và không đổi trạng thái mục nào. (ASSUMPTION A-F12-023, Q-beh-F12-10)

⚠️ Not yet confirmed (Q22): Input Data (c) — severity 3 chỉ có nguồn bậc 2 bị từ chối ở bước phát hành như một lưới an toàn thứ hai sau bước reviewed. (ASSUMPTION A-F12-022, Q-spec-F12-13)

Business Rule: Mục không có nguồn trích dẫn KHÔNG được publish (FR-ADM-002; PD-04(d)); đây là điểm tựa an toàn duy nhất khi không có biên tập viên người, nên bước phát hành kiểm lại dù bước reviewed đã kiểm. Luồng draft → reviewed → published không có đường tắt: chỉ mục đã qua checklist mới được phát hành (FR-ADM-001).

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): nguồn không nêu ngưỡng thời gian hay dung lượng cho việc đồng bộ từ điển (PD-07, PD-08), nên các số liên quan nằm ở Acceptance Criteria của scenario (ví dụ 24 giờ ở LD_DictSync_UC_001_SC_ALTERNATE_001). NFR-PERF-001 thuộc LiveGuardian.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Hành vi khi đồng bộ lỗi (giữ bản hiện tại, checksum lệch, ghi cơ sở dữ liệu lỗi) nằm ở LD_DictSync_UC_001_SC_EXCEPTION_001, LD_DictSync_UC_001_SC_EXCEPTION_002 và LD_DictSync_UC_001_SC_EXCEPTION_003.

## 4.3 Security & Privacy Requirements

### 4.3.1 Dictionary Write Access Control

| ID | LD_NFR_SECURITY_004 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall allow only a user with the role admin to insert, update or delete rows of the tables dict_versions, banned_terms and mandatory_phrases, and shall deny every such write from a signed-in user without the role admin and from an unauthenticated caller, with the denial enforced by row-level security on the server. |
| Acceptance Criteria | 1. For a signed-in user without the role admin, each of the 9 write operations (insert, update and delete on each of the 3 tables) shall be denied and shall change 0 rows.<br>2. For an unauthenticated caller, each of the same 9 write operations shall be denied and shall change 0 rows.<br>3. For a signed-in user with the role admin, each of the 6 write operations (insert, update and delete on a draft row of banned_terms and of mandatory_phrases) shall be accepted.<br>4. The denials of criteria 1 and 2 shall be enforced by the row-level security of the tables themselves and shall hold for a direct request with the caller's credential; 18 of 18 attempted writes shall be denied. |
| Verification | Test |
| Source reference | NFR-SEC-002: RLS cho mọi bảng người dùng; từ điển chỉ admin ghi · Test policy<br>FR-ADM-001: Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published |
| Priority | High |

⚠️ Not yet confirmed (Q19): Acceptance Criteria 1–4 — ma trận 3 bảng × 3 thao tác ghi × 2 loại người gọi; quyền đọc của người dùng thường chỉ qua `dict-delta` (mục published), không đọc trực tiếp mục draft, reviewed hoặc rejected. (ASSUMPTION A-F12-019, Q-spec-F12-11)

Business Rule: Đây là khía cạnh "từ điển chỉ admin ghi" của NFR-SEC-002; nếu người dùng thường ghi được thì có thể thêm hoặc sửa mục để làm sai cảnh báo của mọi người dùng khác. Phần "RLS cho mọi bảng người dùng (`user_id = auth.uid()`)" của NFR-SEC-002 thuộc AccountPrivacy (`LD_NFR_SECURITY_002`). Scenario kiểm: LD_DictAdmin_UC_001_SC_EXCEPTION_001.

Ghi chú phạm vi: NFR-SEC-001 và NFR-SEC-003 (khóa AI không nằm trong APK; giới hạn 10 req/phút/user và xác minh JWT của Edge Function) thuộc ScriptAI theo registry. Từ PROP-01/A1 (Đổi nguồn), DictionarySync không gửi JWT: `dict-delta` đọc ẩn danh dữ liệu công khai (chỉ mục published) để chế độ khách đồng bộ được từ điển; giới hạn theo user không áp dụng được cho người gọi ẩn danh và cách chống lạm dụng là Q-spec-F12-14 (xem LD_DictSync_UC_001_SC_ALTERNATE_005 và LD_DictSync_UC_001_SC_EXCEPTION_002). Đọc công khai không mâu thuẫn với LD_NFR_SECURITY_004: yêu cầu đó chỉ giới hạn quyền ghi.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-A11Y-001 và NFR-USE-001 thuộc AppSettings theo registry. Việc đồng bộ từ điển chạy nền và không có màn hình hay thông báo nào cho người dùng (xem LD_DictSync_UC_001_SC_MAIN_001); phía admin dùng Supabase Studio, không thuộc giao diện của APK.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Nguồn không nêu ngân sách dung lượng cho delta hay cho bản từ điển nền nên không viết NFR (PD-07, PD-08); xem mục 5.3 và 5.4.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên) thuộc AppSettings theo registry. Quy tắc "mục không có nguồn trích dẫn không được phát hành" được viết thành Acceptance Criteria của LD_DictAdmin_UC_003_SC_EXCEPTION_001 và LD_DictAdmin_UC_003_SC_ALTERNATE_002 (Verification Inspection), không thành NFR riêng.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. DictionarySync chạy nền, không dùng micro, loa, bộ rung, màn hình hay pin theo cách riêng: việc đồng bộ không có giao diện (xem LD_DictSync_UC_001_SC_MAIN_001) và phía admin chạy trên server.

## 5.2 Operating System Impact
### 5.2.1 Background task scheduling (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_ALTERNATE_001,<br>LD_DictSync_UC_002_SC_MAIN_001 |
| Resource Type | Background task scheduling |
| Impact Type | Constraint |
| Impact Description | The SW shall use Background task scheduling to start a sync check no earlier than 24 hours after the previous check started and to defer the check while a live session is in progress. |
| Severity | High |
| Risk | The sync check may start later than 24 hours - because Android can defer background work while the device is idle, and a deferred check can fall inside a live session where it is skipped. |

⚠️ Not yet confirmed (Q5): 5.2.1 — mốc 24 giờ tính từ lúc lần kiểm tra trước bắt đầu và chỉ chạy khi app đang chạy; hệ điều hành có thể trì hoãn việc chạy nền khi máy rảnh. (ASSUMPTION A-F12-005, Q-beh-F12-05)

## 5.3 Communication Impact
### 5.3.1 HTTPS network (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_MAIN_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_002,<br>LD_DictSync_UC_001_SC_ALTERNATE_003,<br>LD_DictSync_UC_001_SC_ALTERNATE_005,<br>LD_DictSync_UC_001_SC_EXCEPTION_001,<br>LD_DictSync_UC_001_SC_EXCEPTION_002,<br>LD_DictSync_UC_001_SC_EXCEPTION_003,<br>LD_DictSync_UC_002_SC_ALTERNATE_001,<br>LD_DictSync_UC_002_SC_ALTERNATE_002 |
| Resource Type | HTTPS network (Wi-Fi or cellular) |
| Impact Type | Usage |
| Impact Description | The SW shall use the HTTPS network to send one request that carries dict_version and no credential of a user account to the Edge Function dict-delta and to download the dictionary delta. |
| Severity | Low |
| Risk | A delta download may stay incomplete - because the connection can drop while the delta is received; the SW then keeps the current dictionary. |

### 5.3.2 HTTPS network (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_002_SC_MAIN_001,<br>LD_DictSync_UC_002_SC_ALTERNATE_001 |
| Resource Type | HTTPS network (Wi-Fi or cellular) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the HTTPS network for dict-delta requests only while no live session is in progress, and shall send no dict-delta request while the session state is LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK. |
| Severity | High |
| Risk | A dictionary change may reach the device during a live session - because the 24-hour timer can fire or a download can still be running when the session enters LIVE. |

## 5.4 Memory / Storage Impact
### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_MAIN_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_002,<br>LD_DictSync_UC_001_SC_ALTERNATE_003,<br>LD_DictSync_UC_001_SC_ALTERNATE_004,<br>LD_DictSync_UC_001_SC_ALTERNATE_005,<br>LD_DictSync_UC_001_SC_EXCEPTION_001,<br>LD_DictSync_UC_001_SC_EXCEPTION_003,<br>LD_DictSync_UC_002_SC_ALTERNATE_002,<br>LD_DictSync_UC_002_SC_ALTERNATE_003 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to hold the local dictionary with its dict_version, to apply a verified delta in one transaction and to record live_sessions.dict_version for each session. |
| Severity | Low |
| Risk | The local dictionary may be left holding parts of two versions - because the process can be killed in the middle of the write; the transaction is rolled back so that the previous version stays. |

### 5.4.2 APK assets (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_ALTERNATE_004 |
| Resource Type | APK assets |
| Impact Type | Usage |
| Impact Description | The SW shall use the APK assets to read the bundled baseline dictionary and its dict_version at the first launch. |
| Severity | Low |
| Risk | The baseline may be older than the published dictionary - because it is built into the APK before later versions are published; the first successful sync replaces it. |

⚠️ Not yet confirmed (Q13): 5.4.2 — bản từ điển nền nằm trong tài nguyên (assets) của APK và được nạp vào Room ở lần chạy đầu; tên tài nguyên "APK assets" chưa có trong danh sách chuẩn của playbook Environment. (ASSUMPTION A-F12-013, Q-spec-F12-08)

### 5.4.3 Internal storage (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_MAIN_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_001,<br>LD_DictSync_UC_001_SC_ALTERNATE_002,<br>LD_DictSync_UC_001_SC_ALTERNATE_005,<br>LD_DictSync_UC_001_SC_EXCEPTION_002,<br>LD_DictSync_UC_002_SC_MAIN_001,<br>LD_DictSync_UC_002_SC_ALTERNATE_001,<br>LD_DictSync_UC_002_SC_ALTERNATE_002 |
| Resource Type | Internal storage |
| Impact Type | Usage |
| Impact Description | The SW shall use the internal storage (app-private files) to keep the start time of the last sync check and the pending marker. |
| Severity | Low |
| Risk | None identified. The two stored values are written once per sync check and read only by the next check. |

### 5.4.4 Internal storage (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DictSync_UC_001_SC_EXCEPTION_001,<br>LD_DictSync_UC_001_SC_EXCEPTION_003 |
| Resource Type | Internal storage |
| Impact Type | Constraint |
| Impact Description | The SW shall use the internal storage (app-private files) to keep each technical log entry of a failed sync check for 30 days. |
| Severity | High |
| Risk | A log entry may outlive its 30 days - because the removal happens only while the app runs after the retention period has ended. |

⚠️ Not yet confirmed (Q14): 5.4.4 — nội dung và thời hạn của dòng log kỹ thuật khi đồng bộ lỗi (chỉ sự kiện và số bản, không có nội dung delta, giữ 30 ngày theo §7.2) là giả định đã nêu ở scenario. (ASSUMPTION A-F12-014, Q-beh-F12-06)

Note: Các scenario không có mục nào ở section 5 vì chạy hoàn toàn phía server (Supabase Postgres, RLS và công cụ của Admin), không dùng tài nguyên Android nào: LD_DictAdmin_UC_001_SC_MAIN_001, LD_DictAdmin_UC_001_SC_ALTERNATE_001, LD_DictAdmin_UC_001_SC_ALTERNATE_002, LD_DictAdmin_UC_001_SC_EXCEPTION_001, LD_DictAdmin_UC_002_SC_MAIN_001, LD_DictAdmin_UC_002_SC_ALTERNATE_001, LD_DictAdmin_UC_002_SC_ALTERNATE_002, LD_DictAdmin_UC_002_SC_EDGE_001, LD_DictAdmin_UC_002_SC_EXCEPTION_001, LD_DictAdmin_UC_002_SC_EXCEPTION_002, LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_DictAdmin_UC_003_SC_MAIN_001, LD_DictAdmin_UC_003_SC_ALTERNATE_001, LD_DictAdmin_UC_003_SC_ALTERNATE_002, LD_DictAdmin_UC_003_SC_ALTERNATE_003, LD_DictAdmin_UC_003_SC_EXCEPTION_001 (lý do ghi ở Q&A part của function). Mọi scenario của feature DictSync được trích ở ít nhất một bảng 5.2 đến 5.4.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-DICT-001 | LD_DictSync_UC_001_SC_MAIN_001, LD_DictSync_UC_001_SC_ALTERNATE_001, LD_DictSync_UC_001_SC_ALTERNATE_002, LD_DictSync_UC_001_SC_ALTERNATE_003, LD_DictSync_UC_001_SC_ALTERNATE_004, LD_DictSync_UC_001_SC_ALTERNATE_005, LD_DictSync_UC_001_SC_EXCEPTION_001, LD_DictSync_UC_001_SC_EXCEPTION_002, LD_DictSync_UC_001_SC_EXCEPTION_003, LD_DictSync_UC_002_SC_MAIN_001, LD_DictSync_UC_002_SC_ALTERNATE_002, LD_DictAdmin_UC_003_SC_MAIN_001, LD_DictAdmin_UC_003_SC_ALTERNATE_001, LD_DictAdmin_UC_003_SC_ALTERNATE_002 |
| FR-DICT-002 | LD_DictSync_UC_001_SC_MAIN_001, LD_DictSync_UC_002_SC_MAIN_001, LD_DictSync_UC_002_SC_ALTERNATE_001, LD_DictSync_UC_002_SC_ALTERNATE_002, LD_DictSync_UC_002_SC_ALTERNATE_003 |
| FR-ADM-001 | LD_DictAdmin_UC_001_SC_MAIN_001, LD_DictAdmin_UC_001_SC_ALTERNATE_001, LD_DictAdmin_UC_001_SC_ALTERNATE_002, LD_DictAdmin_UC_001_SC_EXCEPTION_001, LD_DictAdmin_UC_002_SC_MAIN_001, LD_DictAdmin_UC_002_SC_ALTERNATE_001, LD_DictAdmin_UC_002_SC_ALTERNATE_002, LD_DictAdmin_UC_002_SC_EDGE_001, LD_DictAdmin_UC_002_SC_EXCEPTION_001, LD_DictAdmin_UC_002_SC_EXCEPTION_002, LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_DictAdmin_UC_003_SC_MAIN_001, LD_DictAdmin_UC_003_SC_ALTERNATE_003, LD_DictAdmin_UC_003_SC_EXCEPTION_001 |
| FR-ADM-002 | LD_DictAdmin_UC_002_SC_MAIN_001, LD_DictAdmin_UC_002_SC_EDGE_001, LD_DictAdmin_UC_002_SC_EXCEPTION_001, LD_DictAdmin_UC_002_SC_EXCEPTION_002, LD_DictAdmin_UC_003_SC_MAIN_001, LD_DictAdmin_UC_003_SC_ALTERNATE_001, LD_DictAdmin_UC_003_SC_ALTERNATE_002, LD_DictAdmin_UC_003_SC_ALTERNATE_003, LD_DictAdmin_UC_003_SC_EXCEPTION_001 |
| NFR-SEC-002 | LD_NFR_SECURITY_004, LD_DictAdmin_UC_001_SC_MAIN_001, LD_DictAdmin_UC_001_SC_EXCEPTION_001 |
| FR-DICT-003 | Deferred (P2) — người dùng báo cáo từ cấm mới và hàng đợi kiểm duyệt (`term_reports`); không viết scenario; MVP không có màn hình hay đường ghi `term_reports` trong app |
| §7.1 `term_reports` | Out of scope — bảng thuộc FR-DICT-003 (P2); không có scenario trong MVP |
| A-5 | Prohibition — từ điển là "khuyến nghị an toàn", không phải danh sách chính thức của sàn, và không có mục, changelog hay rationale nào khẳng định đã được luật sư hoặc cơ quan xác nhận (quy tắc trung thực PD-05): LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_DictAdmin_UC_003_SC_MAIN_001, LD_DictAdmin_UC_002_SC_EDGE_001, LD_DictSync_UC_001_SC_ALTERNATE_004 |
| RK-2 | Deferred-Risk (PD-08) — sàn thay đổi chính sách; từ điển có phiên bản và cập nhật delta (FR-DICT-001, FR-ADM-002) là cách giảm thiểu, thực hiện ở LD_DictSync_UC_001_SC_MAIN_001 và LD_DictAdmin_UC_003_SC_MAIN_001; không viết scenario riêng cho rủi ro |
| RK-3 | Deferred-Risk (PD-08) — báo động giả, gồm độ chính xác của từ điển AI ở quy mô lớn; ngưỡng match_mode theo BR-007 được kiểm ở bước reviewed (LD_DictAdmin_UC_002_SC_EXCEPTION_003); không viết scenario riêng cho rủi ro |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; từ điển chỉ là khuyến nghị an toàn (xem 2.2 và LD_DictAdmin_UC_002_SC_EXCEPTION_003); không viết scenario riêng cho rủi ro |
| PROP-01/A1 (Đổi nguồn) | Đồng bộ từ điển không cần đăng nhập, dùng được ở chế độ khách: LD_DictSync_UC_001_SC_ALTERNATE_005 (scenario chế độ khách); bỏ điều kiện đăng nhập ở LD_DictSync_UC_001_SC_MAIN_001, LD_DictSync_UC_001_SC_ALTERNATE_001, LD_DictSync_UC_001_SC_ALTERNATE_002, LD_DictSync_UC_001_SC_ALTERNATE_003, LD_DictSync_UC_001_SC_EXCEPTION_001, LD_DictSync_UC_001_SC_EXCEPTION_002, LD_DictSync_UC_001_SC_EXCEPTION_003, LD_DictSync_UC_002_SC_MAIN_001, LD_DictSync_UC_002_SC_ALTERNATE_001, LD_DictSync_UC_002_SC_ALTERNATE_002; DictAdmin vẫn yêu cầu đăng nhập với vai trò `admin` và LD_NFR_SECURITY_004 không đổi |
