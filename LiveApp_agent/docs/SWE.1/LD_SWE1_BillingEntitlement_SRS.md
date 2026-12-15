# LD
Software Requirement Specification — BillingEntitlement

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (5 UC, 21 scenario); không có Retired ID | Viết đầy đủ function F13 BillingEntitlement theo registry chốt 2026-12-13 | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 mục A1 (chủ dự án duyệt 2026-12-14): thêm scenario LD_PlayBilling_UC_001_SC_EXCEPTION_004 (cổng đăng nhập khi khách chạm nút mua), LD_Quota_UC_001_SC_ALTERNATE_003 (entitlement Free của khách), LD_Quota_UC_001_SC_ALTERNATE_004 (đăng xuất xóa bộ nhớ đệm entitlement), LD_Quota_UC_001_SC_ALTERNATE_005 (khôi phục Pro sau khi đăng nhập) và LD_Quota_UC_002_SC_ALTERNATE_002 (S13 cho khách); tổng 26 scenario; thêm Condition 16–17, entity EXT-ACCOUNT, interface IF-AUTH-STATE, dòng 11–15 của SM_BILLINGENTITLEMENT_MODES; ghi chú Q1 chuyển thành dòng Đã chốt; cập nhật Section 1, 2, 5, 6 | Áp dụng gói đề xuất PROP-01 đã duyệt; không đổi ID có sẵn | Claude | - | - |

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
  - [3.2 PlayBilling](#32-playbilling)
    - [3.2.1 PlayBilling – Purchase Pro Subscription](#321-playbilling--purchase-pro-subscription)
    - [3.2.2 PlayBilling – Verify Purchase and Activate Pro](#322-playbilling--verify-purchase-and-activate-pro)
    - [3.2.3 PlayBilling – Apply Subscription Changes from RTDN](#323-playbilling--apply-subscription-changes-from-rtdn)
  - [3.3 Quota](#33-quota)
    - [3.3.1 Quota – Resolve Entitlement](#331-quota--resolve-entitlement)
    - [3.3.2 Quota – Show Plan Benefits and Limits](#332-quota--show-plan-benefits-and-limits)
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
    - [5.3.1 Google Play Billing (Usage)](#531-google-play-billing-usage)
    - [5.3.2 Google Play Billing (Constraint)](#532-google-play-billing-constraint)
    - [5.3.3 HTTPS network (Usage)](#533-https-network-usage)
    - [5.3.4 Network connectivity state (Usage)](#534-network-connectivity-state-usage)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Encrypted key-value storage (EncryptedSharedPreferences) (Constraint)](#541-encrypted-key-value-storage-encryptedsharedpreferences-constraint)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **BillingEntitlement** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của việc mua gói Pro qua Google Play Billing, xác minh phía server, cập nhật theo Real-time Developer Notifications (RTDN), quyền lợi (entitlement) Free/Pro dùng được offline tối đa 7 ngày, và cách bảng quyền lợi BR-003 hiển thị ra người dùng ở màn hình S13 (Nâng cấp Pro), dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

## 1.2 Scope
Phạm vi (function sở hữu): FR-PAY-001, FR-PAY-002, FR-PAY-003 (Won't trong app, viết thành ràng buộc cấm), BR-003 (bảng quyền lợi Free/Pro: F13 là chủ sở hữu) và C-2 (thanh toán nội dung số chỉ qua Play Billing). Module đích: `billing`, Edge Function `verify-purchase`, Edge Function `rtdn-webhook`; màn hình S13. Dữ liệu dùng: §7.1 `subscriptions` và `usage_quotas`.

Giá là tham số (PD-01): `PRICE_X1` = Pro tháng, `PRICE_X2` = Pro năm; SRS này không ghi số tiền. Giá hiển thị lấy từ `ProductDetails` của Play Billing. Các số 49k/69k/99k/590k và phép thử A/B ở §10.1–§10.2 của nguồn chỉ là đề xuất tham khảo, không phải yêu cầu. Entitlement chỉ phân biệt Free và Pro; mã SKU là cấu hình.

Chỉ trích dẫn (thuộc function khác): FR-AI-004 (quota AI 3/tuần và 100/tháng, ghi `usage_quotas` nguyên tử — ScriptAI); từng quyền lợi của BR-003 do function khác thực thi (lưu 3 kịch bản — SessionSetup; 30 phút/phiên và chấm điểm Rehearsal — LiveSessionLifecycle; panic tự soạn — LiveDirectorClock; luật theo ngành — TextMatcher, LiveGuardian, DictionarySync); FR-ACC-001 và NFR-SEC-002 (đăng nhập, RLS — AccountPrivacy); NFR-SEC-003 (giới hạn Edge Function — ScriptAI). Tham chiếu thông tin: §9.3 (chính sách Google Play), G1, PD-03.

Bổ sung theo gói đề xuất PROP-01 (chủ dự án duyệt 2026-12-14), mục A1: mua và khôi phục gói Pro vẫn cần tài khoản vì quyền lợi gắn với tài khoản (`subscriptions` gắn `user_id`, `verify-purchase` kiểm JWT). Người dùng ở chế độ khách (chưa đăng nhập) luôn có entitlement Free và không đọc máy chủ; khi khách chạm nút mua thì thấy cổng đăng nhập và không có luồng mua nào của Google Play được mở (scenario LD_PlayBilling_UC_001_SC_EXCEPTION_004); khi khách đăng nhập xong thì entitlement của tài khoản được đọc lại từ máy chủ, đó là việc khôi phục Pro (scenario LD_Quota_UC_001_SC_ALTERNATE_005); khi người dùng đăng xuất thì bộ nhớ đệm entitlement của tài khoản bị xóa khỏi máy (scenario LD_Quota_UC_001_SC_ALTERNATE_004). Giá vẫn là tham số `PRICE_X1` và `PRICE_X2` (PD-01), SRS không ghi số tiền, và lối thanh toán duy nhất vẫn là Google Play Billing (C-2). Cơ chế chế độ khách, màn hình đăng nhập và đăng xuất thuộc AccountPrivacy; mọi scenario còn lại của function này mô tả người dùng đã đăng nhập (xem ghi chú sau bảng ở 3.1).

SRS này không khẳng định ứng dụng "tuân thủ chính sách Google Play" (PD-05); chỉ nêu ràng buộc C-2 và ràng buộc cấm FR-PAY-003 của nguồn.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Entitlement | Quyền lợi của người dùng, chỉ có hai giá trị Free hoặc Pro (PD-01); quyết định các giới hạn của BR-003 |
| Pro tháng / Pro năm | Hai sản phẩm đăng ký Pro; giá là tham số `PRICE_X1` (tháng) và `PRICE_X2` (năm), mã SKU là cấu hình |
| `ProductDetails` | Thông tin sản phẩm do Google Play Billing trả về, gồm chuỗi giá đã định dạng; nguồn duy nhất của giá hiển thị |
| Purchase token | Mã mua hàng do Google Play cấp; gửi lên `verify-purchase` để xác minh |
| `verify-purchase` | Edge Function xác minh purchase token phía server |
| RTDN | Real-time Developer Notifications: thông báo của Google Play về thay đổi đăng ký, nhận bởi Edge Function `rtdn-webhook` |
| Bộ nhớ đệm entitlement | Bản sao entitlement lưu trên thiết bị (gói, thời điểm xác minh `verified_at`, `expires_at`), dùng khi offline tối đa 7 ngày (FR-PAY-002) |
| `subscriptions` | Bảng server: gói {free, pro_month, pro_year}, trạng thái, purchase token, `expires_at`, `verified_at` (§7.1) |
| `usage_quotas` | Bảng server: kỳ, `ai_scripts_used`, `live_minutes_used` (§7.1) |
| S13 | Màn hình "Nâng cấp Pro" (§5.1) |
| Phiên LIVE | Phiên ở trạng thái LIVE (§5.2); "không gián đoạn phiên đang live" nghĩa là phiên không bị dừng bởi thay đổi entitlement |
| p90 / p95 | Phân vị thứ 90 / 95 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| Chế độ khách | Dùng app khi chưa đăng nhập (nút "Dùng thử không cần đăng nhập" ở S02): không có phiên Supabase Auth, không có JWT và không có bản ghi nào trên máy chủ; entitlement luôn là Free; mua và khôi phục gói Pro cần đăng nhập (PROP-01/A1; chức năng AccountPrivacy sở hữu chế độ này) |
| Cổng đăng nhập | Thông báo "Cần đăng nhập để dùng tính năng này" với nút "Đăng nhập" và "Để sau", hiện khi khách chạm tính năng cần tài khoản; sau khi đăng nhập xong app quay lại màn trước đó (PROP-01/A1) |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01 (giá là tham số), PD-03 (không kênh web/mã kích hoạt), PD-05, PD-08 và ràng buộc cứng C-2 |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Q-prod-01 (số tiền PRICE_X1/PRICE_X2), Q-prod-02 (không kênh web); phần của function này nằm ở `QA/_parts/BillingEntitlement_QA.md` |
| 4 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Mục A1 (chế độ khách và cổng đăng nhập) do chủ dự án duyệt 2026-12-14; nguồn của dòng `PROP-01/A1` ở Source reference |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành của entitlement).
- Section 3 liệt kê Use Case và Scenario theo feature (3.2 PlayBilling, 3.3 Quota).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của BillingEntitlement: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with BillingEntitlement |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Mở S13, chọn gói Pro tháng hoặc năm, hoàn tất hoặc hủy luồng mua của Google Play; ở chế độ khách chạm nút mua chỉ thấy cổng đăng nhập (PROP-01/A1) |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S13: bảng quyền lợi, giá, gói hiện tại, nút mua |
| EXT-PLAY-BILLING | Google Play Billing | External service | Cấp `ProductDetails` (giá), chạy luồng mua, trả kết quả mua và purchase token; nhận xác nhận mua (acknowledge) |
| EXT-EDGE-VERIFY | Edge Function `verify-purchase` | External service | Xác minh purchase token phía server, ghi `subscriptions`, trả kết quả xác minh |
| EXT-RTDN | Real-time Developer Notifications của Google Play, nhận bởi Edge Function `rtdn-webhook` | External service | Gửi thông báo gia hạn, hủy, hết hạn, hoàn tiền của đăng ký |
| EXT-SUBS-DB | Bảng server `subscriptions` và `usage_quotas` (Postgres, RLS) | Data store | Giữ trạng thái đăng ký và lượng dùng quota của người dùng |
| EXT-ENTITLEMENT-CACHE | Bộ nhớ đệm entitlement mã hóa trên thiết bị | Data store | Giữ gói, `verified_at`, `expires_at` để dùng offline tối đa 7 ngày; bị xóa khỏi máy khi người dùng đăng xuất (PROP-01/A1) |
| EXT-AUTH | Supabase Auth (chức năng AccountPrivacy) | External service | Cấp phiên đăng nhập; mua và xác minh gắn với tài khoản (chỉ trích); chế độ khách không có phiên Supabase Auth nên không có JWT và không mua được (PROP-01/A1) |
| EXT-ACCOUNT | Trạng thái đăng nhập của app (chức năng AccountPrivacy) | Internal service | Cho biết người dùng đã đăng nhập hay đang ở chế độ khách; báo sự kiện đăng nhập xong và đăng xuất để F13 đọc lại hoặc xóa bộ nhớ đệm entitlement; mở màn hình đăng nhập khi người dùng chọn "Đăng nhập" ở cổng đăng nhập (PROP-01/A1) |
| EXT-OS | Hệ điều hành Android | Internal service | Cho biết trạng thái kết nối mạng |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Cho biết phiên đang ở LIVE hay đã kết thúc để quyết định lúc áp dụng thay đổi entitlement |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-BILLING | App ↔ Google Play Billing | `ProductDetails`, yêu cầu mua, kết quả mua, purchase token, acknowledge | Chỉ Play Billing cho thanh toán số trong app (C-2) |
| IF-BILLING-VERIFY | App → `verify-purchase` | purchase token + JWT → kết quả xác minh (gói, `expires_at`) | HTTPS; xác minh phía server |
| IF-RTDN | Google Play → `rtdn-webhook` | thông báo đăng ký (loại thông báo, purchase token) | Cập nhật `subscriptions` phía server |
| IF-SYNC | App ↔ Supabase | đọc `subscriptions` và `usage_quotas` của chính người dùng (RLS) | Làm mới entitlement và lượng dùng quota khi có mạng |
| IF-ENTITLEMENT | BillingEntitlement → các chức năng và UI | entitlement Free/Pro, gói, `expires_at` | Nguồn duy nhất của giới hạn BR-003 cho function khác; với người dùng ở chế độ khách giá trị luôn là Free (PROP-01/A1) |
| IF-ENTITLEMENT-CACHE | BillingEntitlement ↔ bộ nhớ đệm | gói, `verified_at`, `expires_at` | Ghi và đọc bộ nhớ đệm offline; xóa khi người dùng đăng xuất (PROP-01/A1) |
| IF-BILLING-SESSION-STATE | Trạng thái phiên → BillingEntitlement | LIVE / ENDED | Không áp dụng entitlement thấp hơn khi phiên còn LIVE |
| IF-AUTH-STATE | EXT-ACCOUNT → BillingEntitlement | trạng thái đăng nhập: đã đăng nhập hoặc chế độ khách; sự kiện đăng nhập xong và đăng xuất | Client đọc khi người dùng chạm nút mua và khi quyết định có đọc máy chủ hay không; ở chế độ khách không đọc máy chủ và không mở luồng mua; đăng nhập xong thì đọc lại entitlement, đăng xuất thì xóa bộ nhớ đệm entitlement (PROP-01/A1) |

## 2.2 SW Boundary
**In Scope**
- Mua gói Pro tháng/năm chỉ qua Google Play Billing; giá hiển thị lấy từ `ProductDetails` (FR-PAY-001, C-2, PD-01).
- Xác minh purchase token phía server bằng `verify-purchase`; entitlement chỉ thành Pro sau khi server xác nhận (FR-PAY-001).
- Cập nhật `subscriptions` theo RTDN do `rtdn-webhook` nhận: gia hạn, hủy, hết hạn hoặc thu hồi (FR-PAY-001, §7.1 `subscriptions`).
- Entitlement Free/Pro, bộ nhớ đệm offline tối đa 7 ngày, về Free khi quá hạn nhưng không gián đoạn phiên đang live (FR-PAY-002).
- Màn hình S13: bảng quyền lợi Free/Pro, gói hiện tại, giá, lượng dùng quota kỳ hiện tại (BR-003, §7.1 `usage_quotas`).
- Ràng buộc cấm: không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app (FR-PAY-003).
- Chế độ khách: entitlement luôn là Free và không đọc máy chủ; khi khách chạm nút mua thì hiện cổng đăng nhập và không mở luồng mua của Google Play (BR-003, FR-PAY-001, PROP-01/A1).
- Khôi phục Pro bằng cách đọc lại entitlement ngay khi người dùng đăng nhập xong, và xóa bộ nhớ đệm entitlement của tài khoản khỏi máy khi người dùng đăng xuất (FR-PAY-002, PROP-01/A1).

**Out of Scope**
- Thực thi quota AI (3 kịch bản/tuần, 100/tháng), ghi `usage_quotas` nguyên tử, tạo lại block 0,25 lượt (FR-AI-004, FR-AI-005, BR-003) — chức năng ScriptAI; F13 chỉ hiển thị lượng dùng.
- Giới hạn lưu 3 kịch bản của gói Free (BR-003) — chức năng SessionSetup.
- Giới hạn 30 phút/phiên của gói Free, chuyển LIVE → ENDED khi hết hạn mức, chấm điểm Rehearsal của gói Pro (BR-003, FR-LIVE-017) — chức năng LiveSessionLifecycle.
- Panic tự soạn của gói Pro (BR-003, FR-LIVE-010) — chức năng LiveDirectorClock.
- Bộ luật theo ngành đầy đủ của gói Pro và toàn bộ severity 3 của gói Free (BR-003) — chức năng TextMatcher, LiveGuardian và DictionarySync.
- Đăng nhập, JWT, xóa tài khoản, cơ chế chế độ khách, màn hình đăng nhập, việc quay lại màn trước sau khi đăng nhập và câu hỏi giữ hay xóa dữ liệu khi đăng xuất (FR-ACC-001, FR-ACC-002, NFR-SEC-002, PROP-01/A1) — chức năng AccountPrivacy; F13 giả định người dùng đã đăng nhập khi mua và xác minh, và chỉ nêu cổng đăng nhập ở nút mua, entitlement Free của khách và việc xóa bộ nhớ đệm entitlement khi đăng xuất.
- Mọi lối thanh toán ngoài Google Play Billing trong app: VietQR, PayOS, SePay (FR-PAY-003, G1) — Prohibition, xem LD_PlayBilling_UC_001_SC_EXCEPTION_003.
- Kênh bán qua web và mã kích hoạt (§9.3, G1): ngoài phạm vi theo mặc định PD-03; chỉ truyền thông ngoài app là được phép theo §9.3 và nằm ngoài phần mềm này.
- Số tiền của `PRICE_X1` và `PRICE_X2`, phép thử giá 49k/69k/99k, phí dịch vụ Google Play, chi phí AI (§10.1–§10.3) — đề xuất tham khảo, không phải yêu cầu (PD-01).
- Thanh toán trên iOS (A-2: MVP chỉ Android).

## 2.3 Operating Modes
Entitlement là trạng thái dài hạn của tài khoản, không phải trạng thái phiên. Chế độ vận hành liên quan: entitlement Free, đã mua nhưng chưa được server xác minh, Pro đã xác minh (online), Pro dùng bộ nhớ đệm khi offline. Trạng thái phiên (§5.2, do LiveSessionLifecycle sở hữu) chỉ ảnh hưởng lúc áp dụng: thay đổi entitlement không bao giờ làm gián đoạn phiên LIVE (FR-PAY-002). Người dùng ở chế độ khách luôn ở trạng thái FREE vì không có tài khoản nên không có bộ nhớ đệm entitlement; khi người dùng đăng nhập xong thì entitlement được đọc lại từ máy chủ (dòng 12), và khi đăng xuất thì bộ nhớ đệm bị xóa và entitlement về FREE (dòng 13–15) (PROP-01/A1).

#### State Machine: SM_BILLINGENTITLEMENT_MODES — Chế độ entitlement
Initial: FREE · Final: FREE
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | FREE | Google Play trả kết quả mua của gói Pro | — | PURCHASE_UNVERIFIED | Gửi purchase token lên `verify-purchase`; entitlement vẫn là Free | Xem Q2 |
| 2 | PURCHASE_UNVERIFIED | server xác nhận purchase token | — | PRO_VERIFIED | Entitlement = Pro; ghi bộ nhớ đệm; acknowledge | |
| 3 | PURCHASE_UNVERIFIED | server từ chối purchase token | — | FREE | Giữ Free; không acknowledge | |
| 4 | FREE | mở app, server có đăng ký active | thiết bị online | PRO_VERIFIED | Entitlement = Pro; làm mới bộ nhớ đệm | Khôi phục Pro trên thiết bị khác hoặc sau cài lại |
| 5 | PRO_VERIFIED | thiết bị mất mạng | — | PRO_OFFLINE_CACHE | Dùng bộ nhớ đệm, tối đa 7 ngày kể từ `verified_at` | Xem Q3 |
| 6 | PRO_OFFLINE_CACHE | có mạng và server có đăng ký active | — | PRO_VERIFIED | Làm mới `verified_at` | |
| 7 | PRO_OFFLINE_CACHE | tuổi bộ nhớ đệm vượt 7 ngày | phiên không ở LIVE | FREE | Entitlement = Free | |
| 8 | PRO_OFFLINE_CACHE | tuổi bộ nhớ đệm vượt 7 ngày | phiên đang LIVE | PRO_OFFLINE_CACHE | Giữ nguyên Pro cho phiên đang chạy; không dừng phiên | Xem Q4 |
| 9 | PRO_OFFLINE_CACHE | phiên rời LIVE | tuổi bộ nhớ đệm đã vượt 7 ngày | FREE | Áp dụng Free từ lúc này | Xem Q4 |
| 10 | PRO_VERIFIED | mở app, server không còn đăng ký active | phiên không ở LIVE | FREE | Xóa entitlement Pro trong bộ nhớ đệm | Xem Q4 |
| 11 | FREE | chạm nút mua gói Pro ở S13 | chế độ khách (chưa đăng nhập) | FREE | Hiện cổng đăng nhập; không mở luồng mua của Google Play; không gửi yêu cầu xác minh | PROP-01/A1; xem LD_PlayBilling_UC_001_SC_EXCEPTION_004 |
| 12 | FREE | đăng nhập xong | thiết bị online; server có đăng ký active | PRO_VERIFIED | Entitlement = Pro; ghi bộ nhớ đệm | Khôi phục Pro sau khi đăng nhập (PROP-01/A1); xem Q23 |
| 13 | PRO_VERIFIED | đăng xuất | — | FREE | Entitlement = Free; xóa bộ nhớ đệm entitlement của tài khoản khỏi thiết bị | PROP-01/A1; xem LD_Quota_UC_001_SC_ALTERNATE_004 |
| 14 | PRO_OFFLINE_CACHE | đăng xuất | — | FREE | Entitlement = Free; xóa bộ nhớ đệm entitlement của tài khoản khỏi thiết bị | PROP-01/A1; xem LD_Quota_UC_001_SC_ALTERNATE_004 |
| 15 | PURCHASE_UNVERIFIED | đăng xuất | — | FREE | Entitlement = Free; dừng thử xác minh; không acknowledge | Xem Q24 |

Đã chốt (PROP-01/A1, chủ dự án duyệt 2026-12-14): mua và khôi phục gói Pro cần đăng nhập vì quyền lợi gắn với tài khoản (`subscriptions` gắn `user_id`, `verify-purchase` kiểm JWT); người dùng ở chế độ khách luôn có entitlement Free và chỉ thấy cổng đăng nhập khi chạm nút mua (dòng 11); đăng xuất xóa bộ nhớ đệm entitlement của tài khoản khỏi máy (dòng 13–15). Số Q1 bỏ trống, không đánh số lại.

⚠️ Not yet confirmed (Q2): T-STM dòng 1–3 — entitlement chỉ thành Pro sau khi server xác nhận; giữa lúc Google Play báo đã mua và lúc server xác nhận, entitlement vẫn là Free, không cấp Pro tạm thời (ASSUMPTION A-F13-002, Q-beh-F13-01).

⚠️ Not yet confirmed (Q3): T-STM dòng 5 — hạn 7 ngày tính từ thời điểm xác minh thành công gần nhất (`verified_at`); đúng 7 ngày vẫn còn Pro, vượt 7 ngày thì về Free; khi offline không xét `expires_at` của đăng ký (ASSUMPTION A-F13-003, Q-spec-F13-02).

⚠️ Not yet confirmed (Q4): T-STM dòng 8–10 — nguồn nêu "quá hạn thì về Free nhưng không gián đoạn phiên đang live"; áp dụng như sau: phiên đang LIVE giữ Pro đến khi rời LIVE, và quy tắc này cũng áp cho mọi lần hạ về Free (hết hạn hoặc thu hồi phía server) (ASSUMPTION A-F13-004, Q-beh-F13-02).

⚠️ Not yet confirmed (Q24): T-STM dòng 15 — khi người dùng đăng xuất lúc có mua hàng chưa được server xác minh, app dừng thử xác minh và entitlement vẫn là Free; PROP-01 không nêu trường hợp này; cách ràng buộc mua hàng đó với đúng tài khoản đã mua, để tài khoản khác đăng nhập sau không nhận nhầm, chưa xác minh được (UNKNOWN) (ASSUMPTION A-F13-025, Q-beh-F13-16).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 2 | The device is online | Network connectivity is available. |
| 3 | The device is offline | No network connectivity is available. |
| 4 | The user has the Free plan | Entitlement = Free (BR-003). |
| 5 | The user has the Pro plan | Entitlement = Pro (BR-003), valid or within the 7-day offline cache. |
| 6 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 7 | S13 is displayed | Screen = S13 (Nâng cấp Pro) is displayed to the user. |
| 8 | Google Play Billing is available | The Google Play Billing service is connected and returned the product details of the Pro monthly product and the Pro yearly product. |
| 9 | The Google Play purchase flow is displayed | The Google Play purchase flow of a Pro product is displayed over S13. |
| 10 | The user has no active Pro subscription on the server | The server holds no subscription with status active for the user (never purchased, expired or revoked). |
| 11 | The user has an active Pro subscription on the server | The server holds a subscription with status active for the user (plan pro_month or pro_year, expires_at in the future). |
| 12 | A purchase of a Pro product is not yet verified | A purchase of a Pro product was completed on Google Play and the server has not yet confirmed its purchase token. |
| 13 | the entitlement cache was last verified by the server 3 days ago | The device holds a Pro entitlement cache whose verification time (verified_at) is 3 days before now. |
| 14 | the entitlement cache was last verified by the server exactly 7 days ago | The device holds a Pro entitlement cache whose verification time (verified_at) is exactly 7 days (604,800 seconds) before now. |
| 15 | the entitlement cache was last verified by the server 8 days ago | The device holds a Pro entitlement cache whose verification time (verified_at) is 8 days before now. |
| 16 | The user is in guest mode (no signed-in account) | No Supabase Auth session exists on the device, so there is no account and no JWT; the user entered the app with "Dùng thử không cần đăng nhập" (PROP-01/A1). The entitlement is Free (BR-003) and the Free limits are applied on the device. |
| 17 | The device holds the Pro entitlement cache of the signed-in account | An entitlement cache entry of the signed-in account (plan = pro_month or pro_year, expires_at, verified_at) written by the last server verification exists on the device (FR-PAY-002). |

Ghi chú (PROP-01/A1): Condition 1 mô tả người dùng đã đăng nhập; mọi scenario có sẵn của function này (mua, xác minh, RTDN, làm mới entitlement, bảng quyền lợi) mô tả người dùng đã đăng nhập. Người dùng ở chế độ khách (Condition 16) có entitlement Free, không có phiên Supabase Auth nên không mua và không xác minh được; chạm nút mua chỉ dẫn tới cổng đăng nhập (LD_PlayBilling_UC_001_SC_EXCEPTION_004). Hai scenario LD_PlayBilling_UC_001_SC_EXCEPTION_001 (vô hiệu nút mua khi Play Billing không trả được sản phẩm) và LD_PlayBilling_UC_001_SC_EXCEPTION_003 (ràng buộc cấm của C-2 và FR-PAY-003) không phụ thuộc phiên đăng nhập nên cũng áp dụng cho khách ở S13.

## 3.2 PlayBilling
Description: Mua gói Pro tháng/năm chỉ qua Google Play Billing (C-2), xác minh purchase token phía server bằng `verify-purchase`, cập nhật đăng ký theo RTDN qua `rtdn-webhook`, và ràng buộc cấm mọi lối thanh toán khác trong app (FR-PAY-003). Giá hiển thị lấy từ `ProductDetails`; `PRICE_X1` (Pro tháng) và `PRICE_X2` (Pro năm) là tham số, SRS không ghi số tiền (PD-01). Việc hủy đăng ký diễn ra trong Google Play bên ngoài app và đến hệ thống qua RTDN. Người dùng ở chế độ khách (chưa đăng nhập) chạm nút mua thì thấy cổng đăng nhập và không mở luồng mua (PROP-01/A1).

### 3.2.1 PlayBilling – Purchase Pro Subscription
ID: LD_PlayBilling_UC_001<br>
Description: The SW shall let a signed-in Free user purchase the Pro monthly plan or the Pro yearly plan on S13 through Google Play Billing only, shall show no price that does not come from Google Play Billing, shall offer no other payment method in the app, and shall display the sign-in gate instead of launching a purchase when the user is in guest mode.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Start Purchase of the Pro Monthly Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND Google Play Billing is available <br>AND S13 is displayed |
| | When | The user taps the purchase button of the Pro monthly plan |
| | Then | The SW shall launch the Google Play purchase flow for the Pro monthly product<br>The SW shall keep the entitlement as Free until the server verifies the purchase |
| Input Data | State | Entitlement = Free<br>Purchase flow = Not started |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro); the Pro monthly plan shows the price returned by `ProductDetails` (parameter PRICE_X1) |
| | Data | Selected product = Pro monthly; no purchase token yet |
| Output Data | State | Purchase flow = Launched, awaiting result<br>Entitlement = Free |
| | Audio | Any |
| | UI | Google Play purchase flow of the Pro monthly product displayed over S13 |
| | Data | Selected product = Pro monthly; 0 subscription records changed |
| Acceptance Criteria | | 1. The SW shall launch exactly 1 Google Play purchase flow per tap, for the Pro monthly product only.<br>2. The entitlement shall remain Free (0 changes) while the purchase flow is displayed. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — user signed in with a valid session |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Google Play Billing Library chạy luồng mua đăng ký từ `ProductDetails` và trả kết quả mua cho app |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3) |
| Interfaces | | IF-BILLING |

Business Rule: Giá của gói Pro tháng là tham số `PRICE_X1` (PD-01); số tiền thật điền sau (Q-prod-01 trong Q&A Log chung), SRS không ghi số tiền. Mã SKU là cấu hình.

##### 3.2.1.1.2 Start Purchase of the Pro Yearly Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND Google Play Billing is available <br>AND S13 is displayed |
| | When | The user taps the purchase button of the Pro yearly plan |
| | Then | The SW shall launch the Google Play purchase flow for the Pro yearly product<br>The SW shall keep the entitlement as Free until the server verifies the purchase |
| Input Data | State | Entitlement = Free<br>Purchase flow = Not started |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro); the Pro yearly plan shows the price returned by `ProductDetails` (parameter PRICE_X2) |
| | Data | Selected product = Pro yearly; no purchase token yet |
| Output Data | State | Purchase flow = Launched, awaiting result<br>Entitlement = Free |
| | Audio | Any |
| | UI | Google Play purchase flow of the Pro yearly product displayed over S13 |
| | Data | Selected product = Pro yearly; 0 subscription records changed |
| Acceptance Criteria | | 1. The SW shall launch exactly 1 Google Play purchase flow per tap, for the Pro yearly product only.<br>2. The entitlement shall remain Free (0 changes) while the purchase flow is displayed. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — user signed in with a valid session |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng luồng mua đăng ký như gói tháng, chỉ khác sản phẩm |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3) |
| Interfaces | | IF-BILLING |

Business Rule: Giá của gói Pro năm là tham số `PRICE_X2` (PD-01); không ghi số tiền.

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Return to S13 When the User Cancels the Purchase Flow

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND The Google Play purchase flow is displayed |
| | When | The user cancels the Google Play purchase flow |
| | Then | The SW shall close the purchase flow and return to S13<br>The SW shall keep the entitlement as Free<br>The SW shall send no verification request |
| Input Data | State | Entitlement = Free<br>Purchase flow = Launched, awaiting result |
| | Audio | Any |
| | UI | Google Play purchase flow displayed over S13 |
| | Data | No purchase token |
| Output Data | State | Purchase flow = Closed (canceled)<br>Entitlement = Free |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) with the 2 purchase buttons enabled; no error message |
| | Data | 0 purchase tokens; 0 verification requests sent |
| Acceptance Criteria | | 1. The SW shall return to S13 with 2 purchase buttons enabled and display 0 error messages after the cancellation.<br>2. The entitlement shall remain Free (0 changes).<br>3. The SW shall send 0 verification requests for the canceled purchase. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Google Play Billing báo kết quả "người dùng hủy" cho app; app chỉ đóng luồng và quay lại S13 |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server |
| Interfaces | | IF-BILLING |

⚠️ Not yet confirmed (Q5): Then/Output UI — hủy luồng mua là lựa chọn hợp lệ của người dùng: quay lại S13, không hiện thông báo lỗi, không gửi yêu cầu xác minh; nguồn không nêu (ASSUMPTION A-F13-005, Q-beh-F13-03).

#### 3.2.1.3 Edge Scenario
None. Hai gói Pro (tháng, năm) là hai MAIN ngang hàng chứ không phải ngưỡng biên; nguồn không nêu giới hạn số lần mua hay ngưỡng số liệu cho việc mua.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Disable Purchase When Google Play Billing Cannot Return Product Details

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND S13 is displayed |
| | When | The system detects that Google Play Billing cannot return the product details |
| | Then | The SW shall disable both purchase buttons<br>The SW shall not display a price for the Pro plans<br>The SW shall display a message that the purchase is currently unavailable<br>The SW shall keep the benefits table displayed<br>The SW shall not offer any other payment method |
| Input Data | State | Entitlement = Free<br>Google Play Billing = unavailable (service not connected, no network, or no product details returned) |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) |
| | Data | Product details = none |
| Output Data | State | Purchase buttons = Disabled<br>Entitlement = Free |
| | Audio | Any |
| | UI | 2 purchase buttons disabled; no price label; 1 unavailability message; benefits table of 6 rows still displayed |
| | Data | 0 purchase flows launched; 0 alternative payment entries |
| Acceptance Criteria | | 1. The SW shall disable 2 of 2 purchase buttons.<br>2. The SW shall display 0 price labels for the Pro plans.<br>3. The SW shall display exactly 1 message that the purchase is unavailable.<br>4. The SW shall keep the benefits table displayed with 6 rows.<br>5. The SW shall display 0 alternative payment entries (VietQR, PayOS, SePay, activation code, web link). |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — user signed in with a valid session |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Google Play Billing Library báo lỗi kết nối hoặc không có sản phẩm; app vô hiệu hóa nút mua theo sự kiện này |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing<br>FR-PAY-003: không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app |
| Interfaces | | IF-BILLING |

⚠️ Not yet confirmed (Q6): Then/Output UI — khi Play Billing không khả dụng: nút mua bị vô hiệu, giá bị ẩn, có 1 thông báo, bảng quyền lợi vẫn hiện, không có lối thanh toán thay thế; nội dung thông báo không được nêu trong nguồn (ASSUMPTION A-F13-006, Q-beh-F13-04).

##### 3.2.1.4.2 Keep Free Plan When the Purchase Flow Returns an Error

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND The Google Play purchase flow is displayed |
| | When | The system receives an error result from Google Play Billing for the purchase |
| | Then | The SW shall close the purchase flow and return to S13<br>The SW shall keep the entitlement as Free<br>The SW shall display a message that the purchase failed<br>The SW shall send no verification request |
| Input Data | State | Entitlement = Free<br>Purchase flow = Launched, awaiting result |
| | Audio | Any |
| | UI | Google Play purchase flow displayed over S13 |
| | Data | Result = error (not a user cancellation); no purchase token |
| Output Data | State | Purchase flow = Closed (error)<br>Entitlement = Free |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) with 1 failure message and the 2 purchase buttons enabled |
| | Data | 0 purchase tokens; 0 verification requests sent |
| Acceptance Criteria | | 1. The SW shall return to S13 with 2 purchase buttons enabled after the error.<br>2. The entitlement shall remain Free (0 changes).<br>3. The SW shall display exactly 1 message that the purchase failed.<br>4. The SW shall send 0 verification requests for the failed purchase. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Google Play Billing trả mã lỗi riêng cho thanh toán thất bại; app giữ Free và cho phép thử lại |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing |
| Interfaces | | IF-BILLING |

⚠️ Not yet confirmed (Q6): Then/Output UI — lỗi từ luồng mua: quay lại S13, giữ Free, 1 thông báo, nút mua bật lại để thử lại; nội dung thông báo không được nêu trong nguồn (ASSUMPTION A-F13-006, Q-beh-F13-04).

##### 3.2.1.4.3 Prohibit Payment Entries Other Than Google Play Billing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_EXCEPTION_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user is signed in |
| | When | The user opens S13 |
| | Then | The SW shall not display any button, link or QR code that leads to VietQR, PayOS or SePay on S13<br>The SW shall not display any activation-code entry or link to a web purchase page on S13<br>The SW shall offer only Google Play purchase buttons as payment entries on S13<br>The SW shall not display any element that leads to VietQR, PayOS or SePay on any other screen of the app |
| Input Data | State | Entitlement = any |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro); the 14 screens S01–S14 under inspection |
| | Data | Any |
| Output Data | State | Payment entries = Google Play purchase buttons only |
| | Audio | Any |
| | UI | S13 shows 2 payment entries (Pro monthly, Pro yearly), each starting the Google Play purchase flow; 0 external payment elements on S13 and on S01–S14 |
| | Data | 0 navigation targets that lead to VietQR, PayOS or SePay |
| Acceptance Criteria | | 1. S13 shall contain 0 buttons, links or QR codes that lead to VietQR, PayOS or SePay.<br>2. S13 shall contain 0 activation-code fields and 0 links to web purchase pages.<br>3. S13 shall contain exactly 2 payment entries, both Google Play purchase buttons.<br>4. The 14 screens S01–S14 shall contain 0 elements that lead to VietQR, PayOS or SePay. |
| Verification | | Inspection |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — user signed in with a valid session |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ràng buộc cấm kiểm tĩnh bằng cách rà các thành phần và đích điều hướng của S01–S14 |
| Source reference | | FR-PAY-003: Won't trong app — không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3)<br>§9.3: "Within an app, developers may not lead users to a payment method other than Google Play's billing system."<br>G1: VietQR song song với Play Billing là vi phạm chính sách Google Play tại Việt Nam |
| Interfaces | | IF-BILLING |

Business Rule: FR-PAY-003 là ràng buộc cấm (Prohibition), không phải tính năng. Phần "không có mã kích hoạt, không có link trang bán web" áp dụng mặc định PD-03 (chủ dự án chưa trả lời; Q-prod-02 trong Q&A Log chung). Truyền thông về lựa chọn mua khác chỉ được phép ngoài app (§9.3) và không thuộc phần mềm này.

##### 3.2.1.4.4 Show the Sign-in Gate When a Guest Taps a Pro Purchase Button

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_001_SC_EXCEPTION_004 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is in guest mode (no signed-in account) <br>AND Google Play Billing is available <br>AND S13 is displayed |
| | When | The user taps the purchase button of a Pro plan |
| | Then | The SW shall display the notice "Cần đăng nhập để dùng tính năng này" with the buttons "Đăng nhập" and "Để sau"<br>The SW shall not launch the Google Play purchase flow<br>The SW shall send no verification request to the Edge Function `verify-purchase`<br>The SW shall keep the entitlement as Free |
| Input Data | State | Sign-in state = guest mode (no Supabase Auth session)<br>Entitlement = Free<br>Purchase flow = Not started |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) with the 2 purchase buttons enabled; the Pro monthly plan shows the price returned by `ProductDetails` (parameter PRICE_X1) and the Pro yearly plan shows the price returned by `ProductDetails` (parameter PRICE_X2) |
| | Data | Selected product = Pro monthly or Pro yearly; JWT on the device = none; no purchase token yet |
| Output Data | State | Purchase flow = Not started<br>Entitlement = Free |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) with the notice "Cần đăng nhập để dùng tính năng này" and the buttons "Đăng nhập" and "Để sau"; the benefits table stays displayed |
| | Data | 0 Google Play purchase flows launched; 0 purchase tokens; 0 verification requests sent; 0 subscription records changed |
| Acceptance Criteria | | 1. The SW shall launch 0 Google Play purchase flows and send 0 requests to the Edge Function `verify-purchase` while the user is in guest mode.<br>2. Exactly 1 notice "Cần đăng nhập để dùng tính năng này" shall be displayed, with exactly 2 buttons "Đăng nhập" and "Để sau" and 0 payment entries other than the Google Play purchase buttons.<br>3. The entitlement shall remain Free (0 changes).<br>4. When the user presses "Để sau", the notice shall close, S13 shall remain displayed with the 2 purchase buttons enabled and 0 purchase flows shall be launched.<br>5. When the user presses "Đăng nhập" and completes the sign-in, the app shall return to S13 (the screen before the notice) and shall launch 0 purchase flows by itself; the user shall tap a purchase button again to buy. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account) |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái đăng nhập đọc được trên thiết bị trước khi yêu cầu luồng mua; không có tài khoản thì app không gọi luồng mua của Google Play Billing và không gọi Edge Function |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3)<br>S13: Nâng cấp Pro<br>PROP-01/A1: khách cần đăng nhập để mua/khôi phục gói Pro; cổng "Cần đăng nhập để dùng tính năng này" với nút "Đăng nhập" và "Để sau" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH-STATE, IF-BILLING |

⚠️ Not yet confirmed (Q21): Description/When và Acceptance Criteria 4–5 — khách vẫn mở được S13 để xem bảng quyền lợi và giá, cổng đăng nhập hiện khi khách chạm nút mua; "Để sau" đóng thông báo và giữ S13; sau khi đăng nhập xong app quay lại S13 và không tự mở luồng mua (người dùng chạm nút mua lần nữa); PROP-01 chốt cổng và việc quay lại màn trước nhưng không nêu thời điểm hiện cổng ở S13 hay việc có tự mua tiếp không (ASSUMPTION A-F13-022, Q-beh-F13-13).

Business Rule: Đổi nguồn (PROP-01/A1: đăng nhập không còn là cổng bắt buộc; chế độ khách không có JWT). SRS nguồn coi đăng nhập là cổng bắt buộc của app nên mọi người dùng ở S13 đều có tài khoản; PROP-01/A1 (chủ dự án duyệt 2026-12-14) cho dùng app ở chế độ khách và thắng nguồn, nên khách có thể ở S13 và việc chạm nút mua phải dẫn tới cổng đăng nhập chứ không tới luồng mua của Google Play. Mua và khôi phục gói Pro vẫn cần tài khoản vì quyền lợi gắn với tài khoản (`subscriptions` gắn `user_id`, `verify-purchase` kiểm JWT; FR-PAY-001). Giá vẫn là tham số `PRICE_X1` và `PRICE_X2` (PD-01), SRS không ghi số tiền, và lối thanh toán duy nhất vẫn là Google Play Billing (C-2). Không có nút "Khôi phục" riêng: khôi phục Pro là việc đọc lại entitlement của tài khoản sau khi đăng nhập (LD_Quota_UC_001_SC_ALTERNATE_005).

### 3.2.2 PlayBilling – Verify Purchase and Activate Pro
ID: LD_PlayBilling_UC_002<br>
Description: The SW shall send each completed Google Play purchase of a Pro product to the verify-purchase Edge Function and shall activate the Pro entitlement only after the server confirms the purchase.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Activate Pro After Server Verification

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan |
| | When | The system receives a purchased result from Google Play Billing for a Pro product |
| | Then | The SW shall send the purchase token to the verify-purchase Edge Function<br>The SW shall record the subscription as active on the server with its plan, expiry and verification time<br>The SW shall set the entitlement to Pro after the server confirms the purchase<br>The SW shall store the verification time and the 7-day validity in the offline entitlement cache<br>The SW shall acknowledge the purchase to Google Play<br>The SW shall display the current plan as Pro on S13 |
| Input Data | State | Entitlement = Free<br>Purchase = completed on Google Play, not yet verified |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro); the Google Play purchase flow has just closed |
| | Data | Purchase token present; product = Pro monthly or Pro yearly as purchased |
| Output Data | State | Entitlement = Pro<br>Purchase = verified and acknowledged |
| | Audio | Any |
| | UI | S13 shows the current plan = Pro and the 2 purchase buttons disabled |
| | Data | `subscriptions`: plan = pro_month for the monthly product or pro_year for the yearly product, status = active, purchase token, expires_at, verified_at = verification time<br>Entitlement cache: plan, expires_at, verified_at = verification time, validity 7 days |
| Acceptance Criteria | | 1. The SW shall send exactly 1 verification request containing the purchase token per purchased result.<br>2. The subscription record shall hold plan = pro_month for the monthly product and plan = pro_year for the yearly product, with status = active.<br>3. The entitlement shall be Pro only after the server confirms the purchase (0 Pro states before the confirmation).<br>4. The entitlement cache shall hold verified_at = the verification time and a validity of 7 days (604,800 seconds).<br>5. The SW shall acknowledge the purchase to Google Play exactly 1 time.<br>6. S13 shall show the current plan as Pro within 10 seconds after the purchased result is received, with the device online. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_001_SC_MAIN_001; LD_AccountAuth_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Edge Function có thể kiểm purchase token với Google Play và ghi `subscriptions`; Google Play Billing Library cho phép app acknowledge sau khi server xác nhận |
| Source reference | | FR-PAY-001: Google Play Billing cho gói Pro tháng/năm; xác minh phía server qua Edge Function và RTDN<br>FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing<br>BR-003: gói Pro (Free/Pro) quyết định quota |
| Interfaces | | IF-BILLING, IF-BILLING-VERIFY, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q7): Then/Acceptance Criteria 5 — acknowledge mua hàng với Google Play sau khi server xác nhận (Google Play có thể hoàn tiền mua hàng không được acknowledge trong 3 ngày; chưa xác minh theo tài liệu chính thức); nguồn không nêu bước này và không nêu bên nào thực hiện (ASSUMPTION A-F13-007, Q-beh-F13-05).

⚠️ Not yet confirmed (Q8): Acceptance Criteria 6 — mốc 10 giây từ lúc nhận kết quả mua đến lúc S13 hiện Pro khi online là giả định; nguồn không nêu thời hạn xác minh (ASSUMPTION A-F13-008, Q-spec-F13-03).

⚠️ Not yet confirmed (Q9): Output Data — các giá trị `status` {active, canceled, expired} của `subscriptions` và quy tắc gói = pro_month/pro_year theo sản phẩm là giả định; §7.1 chỉ nêu "status" và `plan` {free, pro_month, pro_year} (ASSUMPTION A-F13-009, Q-spec-F13-04).

Business Rule: Entitlement chỉ phân biệt Free và Pro (PD-01); hai gói Pro (tháng, năm) cho cùng quyền lợi BR-003. Giá không nằm trong dữ liệu xác minh.

#### 3.2.2.2 Alternate Scenario
None. Gói Pro tháng và Pro năm cùng đi qua một luồng xác minh; khác biệt chỉ là giá trị `plan` nên được nêu trong Acceptance Criteria 2 của LD_PlayBilling_UC_002_SC_MAIN_001. Việc khôi phục Pro trên thiết bị khác thuộc LD_Quota_UC_001_SC_MAIN_001.

#### 3.2.2.3 Edge Scenario
None. Nguồn không nêu ngưỡng số liệu cho bước xác minh; giới hạn 10 yêu cầu/phút của Edge Function (NFR-SEC-003, thuộc ScriptAI) được nêu ở Acceptance Criteria của LD_PlayBilling_UC_002_SC_EXCEPTION_002.

#### 3.2.2.4 Exception Scenario
##### 3.2.2.4.1 Keep Free Plan When the Server Rejects the Purchase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND A purchase of a Pro product is not yet verified |
| | When | The system receives a rejection of the purchase token from the verify-purchase Edge Function |
| | Then | The SW shall keep the entitlement as Free<br>The SW shall not record the subscription as active<br>The SW shall not acknowledge the purchase<br>The SW shall display a message that the purchase could not be verified |
| Input Data | State | Entitlement = Free<br>Purchase = completed on Google Play, not yet verified |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) |
| | Data | Purchase token rejected by the server |
| Output Data | State | Entitlement = Free<br>Purchase = rejected |
| | Audio | Any |
| | UI | S13 shows 1 message that the purchase could not be verified |
| | Data | 0 subscription records with status active for the purchase token; 0 acknowledgments sent |
| Acceptance Criteria | | 1. The entitlement shall remain Free (0 Pro states).<br>2. The SW shall store 0 subscription records with status active for the rejected purchase token.<br>3. The SW shall send 0 acknowledgments for the rejected purchase.<br>4. The SW shall display exactly 1 message that the purchase could not be verified. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_001_SC_MAIN_001; LD_AccountAuth_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — server từ chối purchase token không hợp lệ và app giữ Free theo kết quả đó |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function và RTDN<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing |
| Interfaces | | IF-BILLING-VERIFY, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q7): Then/Acceptance Criteria 3 — khi server từ chối, app không acknowledge mua hàng; xem Q7 (ASSUMPTION A-F13-007, Q-beh-F13-05).

##### 3.2.2.4.2 Keep Free Plan Pending When the Verification Cannot Be Completed

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_002_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND A purchase of a Pro product is not yet verified |
| | When | The system detects that the verification request cannot be completed |
| | Then | The SW shall keep the entitlement as Free<br>The SW shall display a message that the verification will continue when a connection is available<br>The SW shall retry the verification each time network connectivity returns and at each app start until the server answers<br>The SW shall send at most 10 verification requests per minute for the user |
| Input Data | State | Entitlement = Free<br>Purchase = completed on Google Play, verification pending |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) |
| | Data | Network unavailable, or `verify-purchase` returns an error; purchase token not yet confirmed |
| Output Data | State | Entitlement = Free<br>Purchase = verification pending |
| | Audio | Any |
| | UI | S13 shows 1 message that the verification will continue |
| | Data | Purchase kept unverified; 0 subscription records with status active for the purchase token; 0 to 10 verification requests per minute |
| Acceptance Criteria | | 1. The entitlement shall remain Free (0 Pro states) until the server confirms the purchase.<br>2. The SW shall display exactly 1 message that the verification will continue.<br>3. The SW shall send exactly 1 verification retry each time network connectivity returns, until the server answers.<br>4. The SW shall send at most 10 verification requests per minute per user. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_001_SC_MAIN_001; LD_AccountAuth_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Google Play Billing cho truy vấn lại các mua hàng chưa acknowledge nên app có thể xác minh lại khi có mạng |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function<br>FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>NFR-SEC-003: Edge Function giới hạn 10 req/phút/user |
| Interfaces | | IF-BILLING, IF-BILLING-VERIFY, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q10): Then/Acceptance Criteria 3 — khi xác minh không hoàn tất, entitlement vẫn là Free (không cấp Pro tạm thời, xem Q2); xác minh lại khi có mạng trở lại và mỗi lần mở app; tốc độ gửi không vượt NFR-SEC-003 (ASSUMPTION A-F13-010, Q-beh-F13-06).

### 3.2.3 PlayBilling – Apply Subscription Changes from RTDN
ID: LD_PlayBilling_UC_003<br>
Description: The SW shall update the subscription record on the server from each authentic RTDN message of Google Play so that renewal, cancellation, expiry and revocation of a subscription are reflected in the entitlement without a new purchase.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Extend the Subscription on a Renewal Notification

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user has an active Pro subscription on the server |
| | When | The system receives an RTDN message reporting that the subscription was renewed |
| | Then | The SW shall obtain the current subscription state from Google Play<br>The SW shall extend the expiry of the subscription record to the new period end<br>The SW shall keep the status of the subscription record as active |
| Input Data | State | Subscription status = active |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | RTDN type = renewed; purchase token matches the subscription record; expires_at = previous period end |
| Output Data | State | Subscription status = active |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | expires_at = new period end returned by Google Play; verified_at = time of the update |
| Acceptance Criteria | | 1. The SW shall obtain the subscription state from Google Play exactly 1 time per RTDN message.<br>2. Exactly 1 subscription record shall be updated, with expires_at equal to the period end returned by Google Play.<br>3. The status of the subscription record shall remain active (0 status changes). |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — RTDN của Google Play được phát qua Google Cloud Pub/Sub tới một endpoint HTTPS (Edge Function); chưa xác minh cấu hình topic và hạn mức miễn phí (Q-beh-F13-07) |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN)<br>FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>BR-003: gói Pro quyết định quota |
| Interfaces | | IF-RTDN, IF-SYNC |

⚠️ Not yet confirmed (Q11): Then — thông báo RTDN chỉ cho biết có thay đổi; server truy vấn trạng thái đăng ký hiện tại từ Google Play rồi cập nhật `subscriptions` (ASSUMPTION A-F13-011, Q-beh-F13-07).

Business Rule: Client thấy thay đổi ở lần làm mới entitlement kế tiếp (xem LD_Quota_UC_001_SC_MAIN_001); RTDN không đẩy trực tiếp xuống thiết bị.

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Keep Pro Until Expiry After a Cancellation Notification

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user has an active Pro subscription on the server |
| | When | The system receives an RTDN message reporting that the subscription was canceled |
| | Then | The SW shall obtain the current subscription state from Google Play<br>The SW shall set the status of the subscription record to canceled<br>The SW shall keep expires_at unchanged<br>The SW shall keep the entitlement as Pro until expires_at |
| Input Data | State | Subscription status = active |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | RTDN type = canceled; expires_at = end of the paid period |
| Output Data | State | Subscription status = canceled |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | expires_at = unchanged; entitlement derived from the record = Pro until expires_at |
| Acceptance Criteria | | 1. The SW shall obtain the subscription state from Google Play exactly 1 time per RTDN message.<br>2. The status of the subscription record shall be canceled.<br>3. expires_at shall remain unchanged (0 changes).<br>4. The entitlement derived from the record shall be Pro for 100% of the remaining paid period until expires_at (0 early downgrades). |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — cấu hình RTDN chưa xác minh (Q-beh-F13-07) |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN) |
| Interfaces | | IF-RTDN, IF-SYNC |

⚠️ Not yet confirmed (Q12): Then — hủy đăng ký dừng gia hạn nhưng người dùng giữ Pro đến hết kỳ đã trả (`expires_at`); nguồn chỉ nêu RTDN và không nêu ngữ nghĩa hủy (ASSUMPTION A-F13-012, Q-spec-F13-05).

Business Rule: Việc hủy đăng ký do người dùng thực hiện trong Google Play bên ngoài app; app không có nút hủy mua và RTDN là đường duy nhất báo việc hủy về hệ thống.

##### 3.2.3.2.2 End Pro on an Expiry or Revocation Notification

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_003_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user has an active Pro subscription on the server |
| | When | The system receives an RTDN message reporting that the subscription expired or was revoked |
| | Then | The SW shall obtain the current subscription state from Google Play<br>The SW shall set the status of the subscription record to expired<br>The SW shall return the entitlement Free at the next entitlement refresh of the user |
| Input Data | State | Subscription status = active or canceled |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | RTDN type = expired or revoked |
| Output Data | State | Subscription status = expired |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | status = expired; the next entitlement refresh of the user returns no active subscription |
| Acceptance Criteria | | 1. The SW shall obtain the subscription state from Google Play exactly 1 time per RTDN message.<br>2. The status of the subscription record shall be expired.<br>3. The next entitlement refresh of the user shall return Free (1 refresh, 0 active subscriptions). |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — cấu hình RTDN chưa xác minh (Q-beh-F13-07) |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN)<br>FR-PAY-002: quá hạn thì về Free nhưng không gián đoạn phiên đang live |
| Interfaces | | IF-RTDN, IF-SYNC |

⚠️ Not yet confirmed (Q13): Then — hết hạn và thu hồi/hoàn tiền cùng dẫn tới status = expired và về Free ở lần làm mới kế tiếp; phiên đang LIVE không bị gián đoạn (xem Q4); nguồn không nêu (ASSUMPTION A-F13-013, Q-spec-F13-06).

#### 3.2.3.3 Edge Scenario
None. Nguồn không nêu ngưỡng số liệu cho RTDN; thời hạn 7 ngày của FR-PAY-002 là của bộ nhớ đệm trên thiết bị và được nêu ở LD_Quota_UC_001_SC_EDGE_001.

#### 3.2.3.4 Exception Scenario
##### 3.2.3.4.1 Reject an RTDN Message That Cannot Be Authenticated

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PlayBilling_UC_003_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The user has an active Pro subscription on the server |
| | When | The system receives an RTDN message whose authenticity cannot be verified |
| | Then | The SW shall reject the message<br>The SW shall leave the subscription record unchanged<br>The SW shall write one entry to the technical log |
| Input Data | State | Subscription status = active |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | RTDN message without a valid sender authentication |
| Output Data | State | Subscription status = active (value unchanged by the message) |
| | Audio | Any |
| | UI | Any (server-side processing) |
| | Data | Message rejected; 0 subscription records changed; 1 technical log entry |
| Acceptance Criteria | | 1. The SW shall reject 100% of RTDN messages whose authenticity cannot be verified.<br>2. The SW shall change 0 subscription records for a rejected message.<br>3. The SW shall write exactly 1 technical log entry per rejected message. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_002_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — cách xác thực người gửi của thông báo Pub/Sub tới endpoint Edge Function chưa xác minh (Q-beh-F13-08) |
| Source reference | | FR-PAY-001: xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN)<br>C-2: thanh toán nội dung số trong app chỉ dùng Google Play Billing |
| Interfaces | | IF-RTDN |

⚠️ Not yet confirmed (Q14): Technical Feasibility/Then — việc từ chối thông báo không xác thực và ghi 1 dòng log kỹ thuật là giả định; cơ chế xác thực chưa xác minh (ASSUMPTION A-F13-014, Q-beh-F13-08).

## 3.3 Quota
Description: Xác định entitlement Free/Pro của người dùng đã đăng nhập (online từ server, offline từ bộ nhớ đệm tối đa 7 ngày, về Free khi quá hạn mà không gián đoạn phiên đang live) và hiển thị ra người dùng bảng quyền lợi BR-003, gói hiện tại và lượng dùng quota ở S13. Việc thực thi từng giới hạn (quota AI, lưu 3 kịch bản, 30 phút/phiên, panic, luật, chấm điểm Rehearsal) do function khác làm; chúng đọc entitlement qua IF-ENTITLEMENT. Người dùng ở chế độ khách luôn có entitlement Free và không đọc máy chủ; khi người dùng đăng nhập xong thì entitlement được đọc lại từ máy chủ, và khi đăng xuất thì bộ nhớ đệm entitlement của tài khoản bị xóa khỏi máy (PROP-01/A1).

### 3.3.1 Quota – Resolve Entitlement
ID: LD_Quota_UC_001<br>
Description: The SW shall determine the entitlement of the signed-in user as Free or Pro, from the server when the device is online and from an offline cache of at most 7 days when the device is offline, shall not interrupt a LIVE session when the entitlement falls back to Free, shall keep the entitlement of a user in guest mode as Free without reading the server, shall read the entitlement again from the server when a user completes the sign-in, and shall delete the entitlement cache of the account from the device when the user signs out.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Refresh the Entitlement as Pro When the Device Is Online

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has an active Pro subscription on the server |
| | When | The user opens the app |
| | Then | The SW shall read the subscription state of the user from the server<br>The SW shall set the entitlement to Pro<br>The SW shall store the verification time and the 7-day validity in the offline entitlement cache<br>The SW shall provide the entitlement Pro to the functions that apply the limits of BR-003 |
| Input Data | State | Entitlement = not yet determined (app starting) |
| | Audio | Any |
| | UI | Any |
| | Data | Subscription: plan = pro_month or pro_year, status = active, expires_at in the future |
| Output Data | State | Entitlement = Pro |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache: plan, expires_at, verified_at = time of this refresh, validity 7 days |
| Acceptance Criteria | | 1. The SW shall send exactly 1 subscription read request per app start.<br>2. The entitlement shall be Pro (1 value) once the server returns an active subscription.<br>3. The entitlement cache shall hold verified_at = the time of this refresh and a validity of 7 days (604,800 seconds).<br>4. The SW shall provide the value Pro through IF-ENTITLEMENT, and the limits of the Free plan shall be applied 0 times. |
| Verification | | Test |
| Dependency | | LD_PlayBilling_UC_002_SC_MAIN_001; LD_AccountAuth_UC_001_SC_MAIN_002 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — app đọc `subscriptions` của chính người dùng qua kết nối được bảo vệ bằng RLS và ghi lại bộ nhớ đệm |
| Source reference | | FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>FR-PAY-001: xác minh phía server<br>BR-003: bảng quyền lợi Free/Pro |
| Interfaces | | IF-SYNC, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q15): When — entitlement được làm mới khi mở app và khi kết nối mạng trở lại lúc phiên không ở LIVE; không làm mới trong lúc phiên LIVE; nguồn không nêu thời điểm làm mới (ASSUMPTION A-F13-015, Q-beh-F13-09).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Resolve the Entitlement as Free When No Active Subscription Exists

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has no active Pro subscription on the server |
| | When | The user opens the app |
| | Then | The SW shall read the subscription state of the user from the server<br>The SW shall set the entitlement to Free<br>The SW shall remove any Pro entitlement from the offline entitlement cache<br>The SW shall provide the entitlement Free to the functions that apply the limits of BR-003 |
| Input Data | State | Entitlement = not yet determined (app starting) |
| | Audio | Any |
| | UI | Any |
| | Data | Subscription: none, or status = expired |
| Output Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache: no Pro entry |
| Acceptance Criteria | | 1. The SW shall send exactly 1 subscription read request per app start.<br>2. The entitlement shall be Free (1 value) when the server returns no active subscription.<br>3. The offline entitlement cache shall hold 0 Pro entries after this refresh.<br>4. The SW shall provide the value Free through IF-ENTITLEMENT, and the Pro limits shall be applied 0 times. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — user signed in with a valid session |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái "không có đăng ký active" đọc được từ `subscriptions` hoặc từ việc không có hàng nào |
| Source reference | | FR-PAY-002: quá hạn thì về Free nhưng không gián đoạn phiên đang live<br>BR-003: bảng quyền lợi Free/Pro |
| Interfaces | | IF-SYNC, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

Business Rule: Free là entitlement mặc định của mọi tài khoản mới (BR-003: Free 30 phút/phiên, 3 kịch bản AI/tuần, lưu 3 kịch bản). Hạ về Free khi mở app xảy ra khi phiên không ở LIVE nên không gián đoạn phiên nào.

##### 3.3.1.2.2 Keep Pro From the Offline Cache Within 7 Days

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The device is offline <br>AND the entitlement cache was last verified by the server 3 days ago |
| | When | The user opens the app |
| | Then | The SW shall set the entitlement to Pro from the offline entitlement cache<br>The SW shall send no entitlement request to the server |
| Input Data | State | Entitlement = not yet determined (app starting) |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache: plan = pro_month or pro_year, verified_at = 3 days before now; network = unavailable |
| Output Data | State | Entitlement = Pro (from cache) |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache unchanged; 0 entitlement requests sent |
| Acceptance Criteria | | 1. The entitlement shall be Pro when the cache age is 3 days (less than or equal to 7 days).<br>2. The SW shall send 0 entitlement requests to the server while the device is offline. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — bộ nhớ đệm nằm trên thiết bị và đọc được khi không có mạng |
| Source reference | | FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>AC-ACC-001: tắt mạng và mở Live Mode, phiên chạy đầy đủ |
| Interfaces | | IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

Business Rule: Live Mode chạy hoàn toàn offline (nguồn §6; AC-ACC-001), nên entitlement Pro của phiên Live phải đọc được từ bộ nhớ đệm không cần mạng.

##### 3.3.1.2.3 Resolve the Entitlement as Free for a Guest Without Reading the Server

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is in guest mode (no signed-in account) |
| | When | The user opens the app |
| | Then | The SW shall set the entitlement to Free<br>The SW shall send no subscription read request to the server<br>The SW shall keep no Pro entry in the offline entitlement cache<br>The SW shall provide the entitlement Free to the functions that apply the limits of BR-003 |
| Input Data | State | Entitlement = not yet determined (app starting)<br>Sign-in state = guest mode (no Supabase Auth session) |
| | Audio | Any |
| | UI | Any |
| | Data | JWT on the device = none; entitlement cache of an account = none |
| Output Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | Any |
| | Data | 0 subscription read requests sent; entitlement cache: no Pro entry |
| Acceptance Criteria | | 1. The entitlement shall be Free (1 value) for 100% of the app starts in guest mode.<br>2. The SW shall send 0 subscription read requests to the server per app start in guest mode.<br>3. The offline entitlement cache shall hold 0 Pro entries while the user is in guest mode.<br>4. The SW shall provide the value Free through IF-ENTITLEMENT, and the Pro limits shall be applied 0 times; the Free limits of BR-003 shall be applied on the device for the guest. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account) |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trạng thái đăng nhập đọc được trên thiết bị; không có phiên thì app không có JWT để đọc `subscriptions` nên gán Free cục bộ |
| Source reference | | BR-003: bảng quyền lợi Free/Pro — Free là gói mặc định<br>FR-PAY-002: entitlement được cache offline tối đa 7 ngày; quá hạn thì về Free<br>PROP-01/A1: quyền lợi của khách là Free, không đọc máy chủ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH-STATE, IF-ENTITLEMENT |

Business Rule: Khách không có tài khoản nên không có hàng `subscriptions` và không có JWT để đọc bảng này (RLS, NFR-SEC-002); Free là entitlement mặc định (BR-003). Giới hạn Free (30 phút/phiên, lưu 3 kịch bản, luật Free) do các function khác áp dụng cục bộ theo chủ bản ghi "khách" qua IF-ENTITLEMENT (PROP-01/A1). Khách không mua được gói Pro (LD_PlayBilling_UC_001_SC_EXCEPTION_004).

##### 3.3.1.2.4 Delete the Entitlement Cache of the Account When the User Signs Out

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The user has the Pro plan <br>AND The device holds the Pro entitlement cache of the signed-in account |
| | When | The user confirms the sign-out with the button "Đăng xuất" |
| | Then | The SW shall delete the entitlement cache of the account from the device<br>The SW shall set the entitlement to Free<br>The SW shall keep the subscription record of the account on the server unchanged |
| Input Data | State | Entitlement = Pro<br>Sign-in state = signed in |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt) with the sign-out confirmation "Đăng xuất?" displayed and the choice "Giữ dữ liệu trên máy" or "Xóa dữ liệu trên máy" selected |
| | Data | Entitlement cache: plan = pro_month or pro_year, expires_at, verified_at; the server holds 1 active subscription of the account |
| Output Data | State | Entitlement = Free<br>Sign-in state = signed out |
| | Audio | Any |
| | UI | Any (the screen after the sign-out is shown by the sign-out flow of AccountPrivacy) |
| | Data | Entitlement cache: 0 entries of the account (0 plan, 0 expires_at, 0 verified_at values); `subscriptions`: 0 records changed |
| Acceptance Criteria | | 1. The entitlement cache of the account shall hold 0 entries on the device once the sign-out has completed.<br>2. The SW shall delete the entitlement cache in 2 of 2 choices of the sign-out confirmation ("Giữ dữ liệu trên máy" and "Xóa dữ liệu trên máy") and with the device online or offline.<br>3. The entitlement shall be Free (1 value) after the sign-out, and the Pro limits shall be applied 0 times.<br>4. The SW shall change 0 records of `subscriptions` because of the sign-out.<br>5. The next sign-in on the device shall resolve the entitlement from the server (1 subscription read request), because 0 cache entries remain. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — The user is signed in; LD_Quota_UC_001_SC_MAIN_001 (Data) — The user has the Pro plan AND The device holds the Pro entitlement cache of the signed-in account |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ nhớ đệm entitlement là các khóa trong kho lưu trữ của chính app nên app xóa được khi đăng xuất hoàn tất, kể cả khi thiết bị offline |
| Source reference | | FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>BR-003: bảng quyền lợi Free/Pro<br>PROP-01/A1: đăng xuất xóa bộ nhớ đệm quyền lợi Pro của tài khoản khỏi máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH-STATE, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

Business Rule: Việc đăng xuất do AccountPrivacy thực hiện (LD_AccountAuth_UC_006_SC_MAIN_001: xác nhận "Đăng xuất?", chọn giữ hoặc xóa dữ liệu trên máy, thu hồi phiên); scenario này chỉ nêu phần bộ nhớ đệm entitlement của F13. PROP-01/A1: đăng xuất xóa bộ nhớ đệm quyền lợi Pro của tài khoản khỏi máy dù người dùng chọn "Giữ dữ liệu trên máy" hay "Xóa dữ liệu trên máy", để người khác dùng chung máy không thừa hưởng Pro của tài khoản vừa đăng xuất. Đăng ký trên máy chủ không đổi nên đăng nhập lại là khôi phục được (LD_Quota_UC_001_SC_ALTERNATE_005). Đăng xuất không khả dụng khi phiên đang LIVE (AccountPrivacy) nên việc về Free do đăng xuất không bao giờ cắt một phiên đang phát (FR-PAY-002).

##### 3.3.1.2.5 Restore Pro When a Guest Signs In to an Account With an Active Subscription

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user is in guest mode (no signed-in account) <br>AND The device is online <br>AND The user has an active Pro subscription on the server |
| | When | The user completes the sign-in with the account that holds the subscription |
| | Then | The SW shall read the subscription state of the account from the server<br>The SW shall set the entitlement to Pro<br>The SW shall store the verification time and the 7-day validity in the offline entitlement cache<br>The SW shall provide the entitlement Pro to the functions that apply the limits of BR-003 |
| Input Data | State | Entitlement = Free (guest mode)<br>Sign-in state = guest mode (no Supabase Auth session) |
| | Audio | Any |
| | UI | Any (the app returns to the screen before the sign-in gate after the sign-in) |
| | Data | Subscription of the account: plan = pro_month or pro_year, status = active, expires_at in the future |
| Output Data | State | Entitlement = Pro<br>Sign-in state = signed in |
| | Audio | Any |
| | UI | Any (S13 shows the current plan = Pro with the 2 purchase buttons disabled when S13 is the screen the app returns to) |
| | Data | Entitlement cache: plan, expires_at, verified_at = time of this refresh, validity 7 days |
| Acceptance Criteria | | 1. The SW shall send exactly 1 subscription read request after the sign-in completes.<br>2. The entitlement shall be Pro (1 value) once the server returns an active subscription, without restarting the app (0 restarts).<br>3. The entitlement cache shall hold verified_at = the time of this refresh and a validity of 7 days (604,800 seconds).<br>4. The SW shall provide the value Pro through IF-ENTITLEMENT, and the limits of the Free plan shall be applied 0 times after the refresh. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account); LD_PlayBilling_UC_002_SC_MAIN_001 (Data) — The user has an active Pro subscription on the server |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — sau khi đăng nhập app có JWT và đọc `subscriptions` của chính người dùng qua kết nối được bảo vệ bằng RLS, như lúc mở app |
| Source reference | | FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>FR-PAY-001: xác minh phía server<br>BR-003: bảng quyền lợi Free/Pro<br>PROP-01/A1: mua/khôi phục gói Pro cần đăng nhập; khôi phục là đọc lại entitlement của tài khoản sau khi đăng nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-AUTH-STATE, IF-SYNC, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q23): When/Acceptance Criteria 2 — entitlement của tài khoản được đọc lại ngay khi đăng nhập xong (không chờ lần mở app kế tiếp) và không có nút "Khôi phục" riêng; PROP-01 chỉ nêu "mua/khôi phục cần đăng nhập", không nêu thời điểm khôi phục (ASSUMPTION A-F13-024, Q-beh-F13-15).

Business Rule: Khôi phục gói Pro không có điều khiển riêng: entitlement của tài khoản được đọc lại từ máy chủ ngay khi đăng nhập xong (T-STM dòng 12), kể cả khi người dùng đăng nhập thẳng từ S02 mà chưa qua chế độ khách; việc này độc lập với câu hỏi gộp dữ liệu của AccountPrivacy. Khách chưa đăng nhập không khôi phục được vì quyền lợi gắn với tài khoản (PROP-01/A1; LD_Quota_UC_001_SC_ALTERNATE_003).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Keep Pro at Exactly 7 Days of Cache Age

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The device is offline <br>AND the entitlement cache was last verified by the server exactly 7 days ago |
| | When | The user opens the app |
| | Then | The SW shall set the entitlement to Pro from the offline entitlement cache |
| Input Data | State | Entitlement = not yet determined (app starting) |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache: verified_at = exactly 7 days (604,800 seconds) before now; network = unavailable |
| Output Data | State | Entitlement = Pro (from cache) |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache unchanged |
| Acceptance Criteria | | 1. The entitlement shall be Pro when the cache age is exactly 604,800 seconds (7 days), because the cache is valid for at most 7 days. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — so sánh tuổi bộ nhớ đệm với 7 ngày; biên đúng 7 ngày được kiểm bằng đồng hồ giả lập khi thử |
| Source reference | | FR-PAY-002: entitlement được cache offline tối đa 7 ngày |
| Interfaces | | IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q3): Then/Acceptance Criteria 1 — đúng 7 ngày vẫn còn Pro (cửa sổ đóng ở 7 ngày); "tối đa 7 ngày" của nguồn không nêu biên (ASSUMPTION A-F13-003, Q-spec-F13-02).

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Fall Back to Free When the Offline Cache Is Older Than 7 Days

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The device is offline <br>AND the entitlement cache was last verified by the server 8 days ago |
| | When | The user opens the app |
| | Then | The SW shall set the entitlement to Free<br>The SW shall not use the expired entitlement cache<br>The SW shall display a notice that the Pro entitlement could not be verified |
| Input Data | State | Entitlement = not yet determined (app starting) |
| | Audio | Any |
| | UI | Any |
| | Data | Entitlement cache: verified_at = 8 days before now; network = unavailable |
| Output Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | 1 notice that the Pro entitlement could not be verified |
| | Data | Entitlement cache marked expired; 0 uses of the cached Pro entitlement |
| Acceptance Criteria | | 1. The entitlement shall be Free when the cache age exceeds 7 days (8 days in this scenario).<br>2. The SW shall use the cached Pro entitlement 0 times.<br>3. The SW shall display exactly 1 notice that the Pro entitlement could not be verified. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001 |
| Priority | | High |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — bộ nhớ đệm có thời điểm xác minh; app so sánh với 7 ngày và về Free |
| Source reference | | FR-PAY-002: quá hạn thì về Free nhưng không gián đoạn phiên đang live<br>BR-003: bảng quyền lợi Free/Pro |
| Interfaces | | IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q16): Then/Output UI — thông báo khi về Free do quá hạn bộ nhớ đệm là giả định (nội dung không được nêu); nguồn chỉ nêu "về Free" (ASSUMPTION A-F13-016, Q-beh-F13-10).

##### 3.3.1.4.2 Keep the LIVE Session Running When the Offline Cache Expires

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_001_SC_EXCEPTION_002 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The device is offline <br>AND The user has the Pro plan |
| | When | The system detects that the age of the entitlement cache exceeds 7 days |
| | Then | The SW shall keep the LIVE session running without interruption<br>The SW shall keep the Pro limits for the running session<br>The SW shall set the entitlement to Free when the session leaves LIVE state |
| Input Data | State | Session state = LIVE<br>Entitlement = Pro (from cache) |
| | Audio | ASR running and delivering text (not affected) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Entitlement cache age = 7 days + 1 second; session duration already above or below 30 minutes |
| Output Data | State | Session state = LIVE<br>Entitlement applied to the running session = Pro; entitlement after the session = Free |
| | Audio | ASR unchanged — still delivering text |
| | UI | Screen = S10 (Live Mode) unchanged; no interruption banner |
| | Data | Pending entitlement = Free; running session not ended by the downgrade |
| Acceptance Criteria | | 1. The SW shall interrupt the LIVE session 0 times because of the cache expiry.<br>2. The SW shall apply 0 Free limits (including the 30-minute session end) to the running session.<br>3. The entitlement shall be Free from the moment the session leaves LIVE state (1 transition, 0 delay). |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_ALTERNATE_002 |
| Priority | | Critical |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — thời điểm xác minh nằm trên thiết bị; việc hạ về Free chỉ được áp dụng khi nhận sự kiện rời LIVE |
| Source reference | | FR-PAY-002: quá hạn thì về Free nhưng không gián đoạn phiên đang live<br>BR-003: Free có giới hạn 30 phút/phiên, Pro không giới hạn |
| Interfaces | | IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE, IF-BILLING-SESSION-STATE |

⚠️ Not yet confirmed (Q4): Then/Acceptance Criteria 2 và 3 — phiên đang LIVE giữ giới hạn Pro (không bị cắt ở 30 phút) đến khi rời LIVE, rồi entitlement về Free (ASSUMPTION A-F13-004, Q-beh-F13-02).

Business Rule: FR-PAY-002 là tiêu chí an toàn cho phiên đang phát: người bán không bị dừng giữa buổi live vì lý do thanh toán. Việc kết thúc phiên Free ở 30 phút thuộc LiveSessionLifecycle.

### 3.3.2 Quota – Show Plan Benefits and Limits
ID: LD_Quota_UC_002<br>
Description: The SW shall show on S13 the Free and Pro benefits of BR-003, the current plan of the user, the price of each Pro plan returned by Google Play Billing, and the AI script usage of the current period; for a user in guest mode it shall show the Free plan and no AI script usage.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Show Free and Pro Benefits to a Free User

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Free plan <br>AND Google Play Billing is available |
| | When | The user opens S13 |
| | Then | The SW shall display the benefits table of Free and Pro<br>The SW shall display the price returned by Google Play Billing for each Pro plan<br>The SW shall mark the current plan as Free<br>The SW shall display the AI script usage of the current week out of 3<br>The SW shall enable the 2 purchase buttons |
| Input Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) opening |
| | Data | `ProductDetails` of the Pro monthly and Pro yearly products (parameters PRICE_X1 and PRICE_X2); `usage_quotas` of the current week: ai_scripts_used |
| Output Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | Benefits table, 6 rows, columns Free and Pro: "Thời lượng/phiên" — "30 phút" and "Không giới hạn"; "Kịch bản AI" — "3/tuần" and "100/tháng"; "Lưu kịch bản" — "3" and "Không giới hạn"; "Luật" — "Toàn bộ severity 3 + câu bắt buộc" and "Bộ luật theo ngành đầy đủ"; "Panic" — "Mẫu hệ thống" and "Tự soạn"; "Rehearsal chấm điểm" — "—" and "Có"<br>Price of the monthly plan and of the yearly plan as returned by `ProductDetails`<br>Current plan marker on the Free column<br>AI usage "ai_scripts_used / 3" for the current week<br>2 purchase buttons enabled |
| | Data | 0 hard-coded price amounts; ai_scripts_used read from `usage_quotas` |
| Acceptance Criteria | | 1. The benefits table shall have exactly 6 rows and 2 columns (12 values) with the values of BR-003 listed in Output UI.<br>2. The price shown for each Pro plan shall equal the price string returned by `ProductDetails`, and the SW shall contain 0 hard-coded price amounts.<br>3. S13 shall show exactly 1 current-plan marker, on the Free column.<br>4. The AI usage shall be displayed as ai_scripts_used out of 3 with at most 2 decimal places.<br>5. The SW shall enable 2 of 2 purchase buttons. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — `ProductDetails` cấp chuỗi giá đã định dạng; app đọc được `usage_quotas` của chính người dùng qua RLS |
| Source reference | | BR-003: bảng quyền lợi Free/Pro — thời lượng 30 phút/Không giới hạn, kịch bản AI 3/tuần và 100/tháng, lưu kịch bản 3, luật, panic, Rehearsal chấm điểm<br>FR-PAY-001: Google Play Billing cho gói Pro tháng/năm<br>FR-AI-004: Free 3 kịch bản/tuần; Pro tối đa 100/tháng<br>S13: Nâng cấp Pro |
| Interfaces | | IF-BILLING, IF-SYNC, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q17): Output UI — S13 trình bày các giá trị của BR-003 nguyên văn tiếng Việt của bảng; ô "Lưu kịch bản" của Pro là "—" ở BR-003 nhưng "Không giới hạn" ở §10.1 (đề xuất); dùng "Không giới hạn"; ô "Panic" của Free là "Mẫu hệ thống" theo §10.1 và FR-LIVE-010 (BR-003 ghi "—") (ASSUMPTION A-F13-017, Q-spec-F13-07).

⚠️ Not yet confirmed (Q18): Then/Acceptance Criteria 4 — S13 hiển thị lượng dùng quota AI của kỳ hiện tại (Free theo tuần, Pro theo tháng) đọc từ `usage_quotas`, tối đa 2 chữ số thập phân vì `ai_scripts_used` là số thập phân (FR-AI-005: 0,25 lượt); nguồn không nêu việc hiển thị này (ASSUMPTION A-F13-018, Q-spec-F13-08).

Business Rule: Mỗi hàng của bảng là hành vi do function khác thực thi (xem 2.2 Out of Scope); S13 chỉ hiển thị. Giá hiển thị là tham số `PRICE_X1` và `PRICE_X2` (PD-01); không ghi số tiền trong SRS.

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Show the Current Pro Plan to a Pro User

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Pro |
| Status | | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The user has the Pro plan |
| | When | The user opens S13 |
| | Then | The SW shall display the benefits table of Free and Pro<br>The SW shall mark the current plan as Pro with its period and expiry date<br>The SW shall display the AI script usage of the current month out of 100<br>The SW shall disable the 2 purchase buttons |
| Input Data | State | Entitlement = Pro |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) opening |
| | Data | Plan = pro_month or pro_year; expires_at; `usage_quotas` of the current month: ai_scripts_used |
| Output Data | State | Entitlement = Pro |
| | Audio | Any |
| | UI | Benefits table of 6 rows as in LD_Quota_UC_002_SC_MAIN_001<br>Current plan marker on the Pro column with the plan period (monthly or yearly) and the expiry date<br>AI usage "ai_scripts_used / 100" for the current month<br>2 purchase buttons disabled |
| | Data | expires_at read from the subscription or the entitlement cache |
| Acceptance Criteria | | 1. The benefits table shall have exactly 6 rows and 2 columns, identical to LD_Quota_UC_002_SC_MAIN_001.<br>2. S13 shall show exactly 1 current-plan marker, on the Pro column, with the plan period and the expires_at date.<br>3. The AI usage shall be displayed as ai_scripts_used out of 100 with at most 2 decimal places.<br>4. The SW shall disable 2 of 2 purchase buttons, because the user already has the Pro plan. |
| Verification | | Test |
| Dependency | | LD_Quota_UC_001_SC_MAIN_001; LD_PlayBilling_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — gói và `expires_at` có trong `subscriptions` và trong bộ nhớ đệm entitlement |
| Source reference | | BR-003: Pro — Kịch bản AI 100/tháng, thời lượng không giới hạn, bộ luật theo ngành đầy đủ<br>FR-AI-004: Pro tối đa 100/tháng<br>FR-PAY-002: entitlement được cache offline tối đa 7 ngày<br>S13: Nâng cấp Pro |
| Interfaces | | IF-SYNC, IF-ENTITLEMENT, IF-ENTITLEMENT-CACHE |

⚠️ Not yet confirmed (Q19): Then/Output UI — người dùng đã có Pro thì nút mua bị vô hiệu vì MVP không đổi gói trong app; việc đổi gói hoặc hủy đăng ký làm trong Google Play bên ngoài app và đến hệ thống qua RTDN (ASSUMPTION A-F13-019, Q-beh-F13-11).

Business Rule: Điều khiển bị vô hiệu không bấm được nên scenario này mô tả sự kiện làm nút mua bị vô hiệu: mở S13 khi entitlement là Pro. Lượng dùng quota ở kỳ Pro tính theo tháng (BR-003: 100/tháng).

##### 3.3.2.2.2 Show the Free Benefits Without AI Usage to a Guest

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_Quota_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The user is in guest mode (no signed-in account) <br>AND The user has the Free plan <br>AND Google Play Billing is available |
| | When | The user opens S13 |
| | Then | The SW shall display the benefits table of Free and Pro<br>The SW shall display the price returned by Google Play Billing for each Pro plan<br>The SW shall mark the current plan as Free<br>The SW shall not display the AI script usage<br>The SW shall enable the 2 purchase buttons |
| Input Data | State | Entitlement = Free<br>Sign-in state = guest mode (no Supabase Auth session) |
| | Audio | Any |
| | UI | Screen = S13 (Nâng cấp Pro) opening |
| | Data | `ProductDetails` of the Pro monthly and Pro yearly products (parameters PRICE_X1 and PRICE_X2); no `usage_quotas` row available (no account) |
| Output Data | State | Entitlement = Free |
| | Audio | Any |
| | UI | Benefits table of 6 rows as in LD_Quota_UC_002_SC_MAIN_001<br>Price of the monthly plan and of the yearly plan as returned by `ProductDetails`<br>Current plan marker on the Free column<br>0 AI usage lines<br>2 purchase buttons enabled |
| | Data | 0 hard-coded price amounts; 0 requests sent to the server |
| Acceptance Criteria | | 1. The benefits table shall have exactly 6 rows and 2 columns, identical to LD_Quota_UC_002_SC_MAIN_001.<br>2. The price shown for each Pro plan shall equal the price string returned by `ProductDetails`, and the SW shall contain 0 hard-coded price amounts.<br>3. S13 shall show exactly 1 current-plan marker, on the Free column, and 0 AI usage lines.<br>4. The SW shall send 0 requests to the server and read 0 `usage_quotas` rows for a guest.<br>5. The SW shall enable 2 of 2 purchase buttons; tapping one of them leads to the sign-in gate of LD_PlayBilling_UC_001_SC_EXCEPTION_004. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account); LD_Quota_UC_001_SC_ALTERNATE_003 (State) — The user has the Free plan |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — `ProductDetails` không phụ thuộc tài khoản của app; dòng lượng dùng cần `usage_quotas` của một tài khoản nên không hiện cho khách |
| Source reference | | BR-003: bảng quyền lợi Free/Pro — thời lượng 30 phút/Không giới hạn, kịch bản AI 3/tuần và 100/tháng, lưu kịch bản 3, luật, panic, Rehearsal chấm điểm<br>FR-PAY-001: Google Play Billing cho gói Pro tháng/năm<br>S13: Nâng cấp Pro<br>PROP-01/A1: quyền lợi của khách là Free; lượng dùng quota AI cần tài khoản (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-BILLING, IF-AUTH-STATE, IF-ENTITLEMENT |

⚠️ Not yet confirmed (Q22): Then/Acceptance Criteria 3–4 — khách xem S13 với bảng quyền lợi, giá và dấu gói Free nhưng không có dòng lượng dùng quota AI, vì `usage_quotas` thuộc tài khoản và khách không có JWT; không hiện giá trị giả "0 / 3" (ASSUMPTION A-F13-023, Q-beh-F13-14).

Business Rule: Giá hiển thị là tham số `PRICE_X1` và `PRICE_X2` (PD-01); không ghi số tiền trong SRS. Khách chỉ xem; nút mua đưa tới cổng đăng nhập chứ không tới luồng mua (PROP-01/A1).

#### 3.3.2.3 Edge Scenario
None. Các số của bảng quyền lợi (30 phút, 3/tuần, 100/tháng, 3 kịch bản) là giá trị hiển thị của LD_Quota_UC_002_SC_MAIN_001; việc thực thi từng ngưỡng (đúng 30 phút, hết 3 lượt) thuộc function khác (xem 2.2 Out of Scope).

#### 3.3.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — S13 chỉ hiển thị và không có đầu vào người dùng nào có thể sai; (2) trạng thái phiên — S13 là màn hình ngoài Live; (3) dịch vụ ngoài — Google Play Billing không trả được giá hoặc mất mạng thì nút mua bị vô hiệu và giá bị ẩn, xem LD_PlayBilling_UC_001_SC_EXCEPTION_001; (4) phần cứng — không dùng trực tiếp micro, loa, rung hay pin.

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001, NFR-PERF-002 và NFR-PERF-003 thuộc LiveGuardian, LiveTeleprompter và LiveSessionLifecycle theo registry. Mốc 10 giây từ kết quả mua đến lúc S13 hiện Pro là tham số hành vi nằm ở Acceptance Criteria của LD_PlayBilling_UC_002_SC_MAIN_001, không thành NFR.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Hạn 7 ngày của bộ nhớ đệm entitlement (FR-PAY-002) là tham số hành vi nằm ở Acceptance Criteria của LD_Quota_UC_001_SC_ALTERNATE_002, LD_Quota_UC_001_SC_EDGE_001 và LD_Quota_UC_001_SC_EXCEPTION_001; việc không gián đoạn phiên đang live nằm ở LD_Quota_UC_001_SC_EXCEPTION_002.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): C-2 và FR-PAY-003 được thực hiện bằng ràng buộc cấm LD_PlayBilling_UC_001_SC_EXCEPTION_003 (Inspection) chứ không tạo khối NFR. NFR-SEC-002 (RLS cho mọi bảng người dùng, gồm `subscriptions` và `usage_quotas`) và NFR-PRIV-001, NFR-PRIV-002 thuộc AccountPrivacy theo registry. NFR-SEC-003 (Edge Function giới hạn 10 req/phút/user, xác minh JWT) thuộc ScriptAI theo registry; F13 chỉ trích giới hạn này ở Acceptance Criteria 4 của LD_PlayBilling_UC_002_SC_EXCEPTION_002 vì `verify-purchase` cũng là Edge Function. NFR-SEC-001 (không secret trong APK) thuộc ScriptAI; khóa dùng để hỏi Google Play nằm ở phía server.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-USE-001 và NFR-A11Y-001 thuộc AppSettings theo registry.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry; F13 không chạy trong Live Mode ngoài việc đọc bộ nhớ đệm entitlement.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (chuỗi giao diện nằm trong tài nguyên, thay đổi mã SKU và giá không cần sửa mã) thuộc AppSettings theo registry; mã SKU của hai gói Pro là cấu hình (PD-01).

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. S13 chỉ vẽ giao diện của chính app và F13 không dùng micro, loa, rung hay pin; việc vẽ S13 trên màn hình không phải tác động môi trường.

## 5.2 Operating System Impact
No impact identified. Luồng mua do ứng dụng Google Play chạy và được tính ở mục 5.3; F13 không dùng foreground service, audio focus, quản lý nguồn hay nhiệt (thuộc LiveSessionLifecycle).

## 5.3 Communication Impact

### 5.3.1 Google Play Billing (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PlayBilling_UC_001_SC_MAIN_001,<br>LD_PlayBilling_UC_001_SC_MAIN_002,<br>LD_PlayBilling_UC_001_SC_ALTERNATE_001,<br>LD_PlayBilling_UC_001_SC_EXCEPTION_001,<br>LD_PlayBilling_UC_001_SC_EXCEPTION_002,<br>LD_PlayBilling_UC_002_SC_MAIN_001,<br>LD_PlayBilling_UC_002_SC_EXCEPTION_001,<br>LD_PlayBilling_UC_002_SC_EXCEPTION_002,<hr>LD_Quota_UC_002_SC_MAIN_001,<br>LD_Quota_UC_002_SC_ALTERNATE_002 |
| Resource Type | Google Play Billing |
| Impact Type | Usage |
| Impact Description | The SW shall use Google Play Billing to query the ProductDetails of the two Pro products, to launch the purchase flow of a Pro product, to receive its purchase result and to acknowledge a verified purchase. |
| Severity | Low |
| Risk | A completed purchase may stay without Pro entitlement - because the server verification can be rejected or delayed after the purchase is completed on Google Play. |

### 5.3.2 Google Play Billing (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PlayBilling_UC_001_SC_MAIN_001,<br>LD_PlayBilling_UC_001_SC_MAIN_002,<br>LD_PlayBilling_UC_001_SC_EXCEPTION_001,<br>LD_PlayBilling_UC_001_SC_EXCEPTION_003 |
| Resource Type | Google Play Billing |
| Impact Type | Constraint |
| Impact Description | The SW shall use Google Play Billing as the only payment method for the Pro subscription in the app and shall lead the user to no other payment method. |
| Severity | High |
| Risk | The app may lead users to a payment method other than Google Play's billing system, which §9.3 of the source does not allow - because a payment entry besides the Google Play purchase flow, such as VietQR, PayOS, SePay, an activation code or a web link, would be reachable from a screen of the app. |

### 5.3.3 HTTPS network (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PlayBilling_UC_002_SC_MAIN_001,<br>LD_PlayBilling_UC_002_SC_EXCEPTION_001,<br>LD_PlayBilling_UC_002_SC_EXCEPTION_002,<hr>LD_PlayBilling_UC_003_SC_MAIN_001,<br>LD_PlayBilling_UC_003_SC_ALTERNATE_001,<br>LD_PlayBilling_UC_003_SC_ALTERNATE_002,<br>LD_PlayBilling_UC_003_SC_EXCEPTION_001,<hr>LD_Quota_UC_001_SC_MAIN_001,<br>LD_Quota_UC_001_SC_ALTERNATE_001,<br>LD_Quota_UC_001_SC_ALTERNATE_005,<hr>LD_Quota_UC_002_SC_MAIN_001,<br>LD_Quota_UC_002_SC_ALTERNATE_001 |
| Resource Type | HTTPS network (Wi-Fi or cellular) |
| Impact Type | Usage |
| Impact Description | The SW shall use the HTTPS network to send the purchase token to the verify-purchase Edge Function, to receive Google Play RTDN messages in the rtdn-webhook Edge Function, and to read the subscription and the usage_quotas of the user. |
| Severity | Low |
| Risk | Verification retries may be rejected - because each user is limited to 10 requests per minute at the Edge Function (NFR-SEC-003). |

### 5.3.4 Network connectivity state (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PlayBilling_UC_002_SC_EXCEPTION_002,<hr>LD_Quota_UC_001_SC_ALTERNATE_002,<br>LD_Quota_UC_001_SC_EDGE_001,<br>LD_Quota_UC_001_SC_EXCEPTION_001,<br>LD_Quota_UC_001_SC_EXCEPTION_002 |
| Resource Type | Network connectivity state |
| Impact Type | Usage |
| Impact Description | The SW shall use the network connectivity state to decide whether the entitlement is read from the server or from the offline entitlement cache, and to retry a pending verification when connectivity returns. |
| Severity | Low |
| Risk | None identified. The connectivity state is only observed and no network request depends on it beyond the scenarios listed. |

## 5.4 Memory / Storage Impact

### 5.4.1 Encrypted key-value storage (EncryptedSharedPreferences) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PlayBilling_UC_002_SC_MAIN_001,<hr>LD_Quota_UC_001_SC_MAIN_001,<br>LD_Quota_UC_001_SC_ALTERNATE_001,<br>LD_Quota_UC_001_SC_ALTERNATE_002,<br>LD_Quota_UC_001_SC_ALTERNATE_004,<br>LD_Quota_UC_001_SC_ALTERNATE_005,<br>LD_Quota_UC_001_SC_EDGE_001,<br>LD_Quota_UC_001_SC_EXCEPTION_001,<br>LD_Quota_UC_001_SC_EXCEPTION_002,<hr>LD_Quota_UC_002_SC_ALTERNATE_001 |
| Resource Type | Encrypted key-value storage (EncryptedSharedPreferences) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the encrypted key-value storage to keep the entitlement cache (plan, expires_at and verified_at) for at most 7 days after the last server verification, and to delete that cache from the device when the user signs out. |
| Severity | Medium |
| Risk | The offline Pro period may last longer than 7 days - because the age of the cache is evaluated against the device clock, which the user can change. |

⚠️ Not yet confirmed (Q20): 5.4.1 — thư viện lưu khóa-giá trị mã hóa dùng cho bộ nhớ đệm entitlement chưa xác minh trạng thái hỗ trợ (UNKNOWN); và việc dùng đồng hồ thiết bị để tính tuổi bộ nhớ đệm có thể bị chỉnh tay; nguồn không nêu (ASSUMPTION A-F13-020, Q-beh-F13-12).

Note: Các thay đổi phía server (RTDN, ghi `subscriptions`) chạy trong Edge Function và không dùng tài nguyên Android thêm ngoài HTTPS ở bảng 5.3.3. Mọi scenario đều được trích ở ít nhất một bảng mục 5, trừ LD_PlayBilling_UC_001_SC_EXCEPTION_004 và LD_Quota_UC_001_SC_ALTERNATE_003 (chế độ khách, PROP-01/A1): hai scenario này chỉ đọc trạng thái đăng nhập trên máy nên không dùng tài nguyên môi trường nào — không mở luồng mua, không gửi yêu cầu mạng và không đọc hay ghi bộ nhớ đệm entitlement.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-PAY-001 | LD_PlayBilling_UC_001_SC_MAIN_001, LD_PlayBilling_UC_001_SC_MAIN_002, LD_PlayBilling_UC_001_SC_ALTERNATE_001, LD_PlayBilling_UC_001_SC_EXCEPTION_001, LD_PlayBilling_UC_001_SC_EXCEPTION_002, LD_PlayBilling_UC_002_SC_MAIN_001, LD_PlayBilling_UC_002_SC_EXCEPTION_001, LD_PlayBilling_UC_002_SC_EXCEPTION_002, LD_PlayBilling_UC_003_SC_MAIN_001, LD_PlayBilling_UC_003_SC_ALTERNATE_001, LD_PlayBilling_UC_003_SC_ALTERNATE_002, LD_PlayBilling_UC_003_SC_EXCEPTION_001, LD_Quota_UC_001_SC_MAIN_001, LD_Quota_UC_002_SC_MAIN_001, LD_PlayBilling_UC_001_SC_EXCEPTION_004, LD_Quota_UC_001_SC_ALTERNATE_005, LD_Quota_UC_002_SC_ALTERNATE_002 |
| FR-PAY-002 | LD_PlayBilling_UC_002_SC_MAIN_001, LD_PlayBilling_UC_002_SC_EXCEPTION_002, LD_PlayBilling_UC_003_SC_MAIN_001, LD_PlayBilling_UC_003_SC_ALTERNATE_002, LD_Quota_UC_001_SC_MAIN_001, LD_Quota_UC_001_SC_ALTERNATE_001, LD_Quota_UC_001_SC_ALTERNATE_002, LD_Quota_UC_001_SC_EDGE_001, LD_Quota_UC_001_SC_EXCEPTION_001, LD_Quota_UC_001_SC_EXCEPTION_002, LD_Quota_UC_002_SC_ALTERNATE_001, LD_Quota_UC_001_SC_ALTERNATE_003, LD_Quota_UC_001_SC_ALTERNATE_004, LD_Quota_UC_001_SC_ALTERNATE_005 |
| FR-PAY-003 | Prohibition — ràng buộc cấm "không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app" (Won't trong app): LD_PlayBilling_UC_001_SC_EXCEPTION_003 (Inspection) và LD_PlayBilling_UC_001_SC_EXCEPTION_001; xem thêm 2.2 Out of Scope |
| BR-003 | LD_PlayBilling_UC_002_SC_MAIN_001, LD_PlayBilling_UC_003_SC_MAIN_001, LD_Quota_UC_001_SC_MAIN_001, LD_Quota_UC_001_SC_ALTERNATE_001, LD_Quota_UC_001_SC_EXCEPTION_001, LD_Quota_UC_001_SC_EXCEPTION_002, LD_Quota_UC_002_SC_MAIN_001, LD_Quota_UC_002_SC_ALTERNATE_001, LD_Quota_UC_001_SC_ALTERNATE_003, LD_Quota_UC_001_SC_ALTERNATE_005, LD_Quota_UC_002_SC_ALTERNATE_002 |
| C-2 | LD_PlayBilling_UC_001_SC_MAIN_001, LD_PlayBilling_UC_001_SC_MAIN_002, LD_PlayBilling_UC_001_SC_EXCEPTION_001, LD_PlayBilling_UC_001_SC_EXCEPTION_002, LD_PlayBilling_UC_001_SC_EXCEPTION_003, LD_PlayBilling_UC_002_SC_MAIN_001, LD_PlayBilling_UC_002_SC_EXCEPTION_001, LD_PlayBilling_UC_003_SC_EXCEPTION_001, LD_PlayBilling_UC_001_SC_EXCEPTION_004 |
| G1 | Thông tin — VietQR song song với Play Billing là vi phạm chính sách Google Play tại Việt Nam; xử lý bằng Prohibition ở LD_PlayBilling_UC_001_SC_EXCEPTION_003 |
| §9.3 (kênh bán qua web và mã kích hoạt) | Out of scope — theo mặc định PD-03 không có kênh web hay mã kích hoạt trong phạm vi hiện tại; truyền thông ngoài app không thuộc phần mềm này (Q-prod-02 trong Q&A Log chung) |
| §10.1–§10.3 (giá 49k/69k/99k/590k, phép thử A/B, chi phí AI) | Out of scope — đề xuất tham khảo, không phải yêu cầu; giá là tham số `PRICE_X1`/`PRICE_X2` (PD-01; Q-prod-01 trong Q&A Log chung) |
| RK-5 | Deferred-Risk (PD-08) — vi phạm chính sách Play về thanh toán/FGS; ràng buộc C-2 và FR-PAY-003 vẫn là yêu cầu (xem LD_PlayBilling_UC_001_SC_EXCEPTION_003); không viết scenario riêng cho rủi ro |
| PROP-01/A1 (Chế độ khách — cổng đăng nhập khi mua/khôi phục gói Pro, entitlement Free của khách, xóa bộ nhớ đệm entitlement khi đăng xuất; chủ dự án duyệt 2026-12-14) | LD_PlayBilling_UC_001_SC_EXCEPTION_004, LD_Quota_UC_001_SC_ALTERNATE_003, LD_Quota_UC_001_SC_ALTERNATE_004, LD_Quota_UC_001_SC_ALTERNATE_005, LD_Quota_UC_002_SC_ALTERNATE_002 |
