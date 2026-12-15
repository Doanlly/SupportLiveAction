# LD
Software Requirement Specification — ScriptAI

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (6 UC, 24 scenario (6 MAIN, 6 ALTERNATE, 3 EDGE, 9 EXCEPTION), 3 NFR, 20 giả định A-F03) | Viết đầy đủ function F03 ScriptAI theo registry chốt 2026-12-13; không có Retired ID | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01 mục A1 (chủ dự án duyệt 2026-12-14): thêm scenario LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 (cổng đăng nhập khi khách bấm "Tạo kịch bản AI", không gọi Edge Function; tổng 25 scenario); thêm Condition 20, entity EXT-ACCOUNT, interface IF-AUTH-STATE; thu hẹp guard dòng 1–2 và thêm dòng 8 của SM_SCRIPTAI_REQUEST; cập nhật Section 1, 2, 5, 6 | Áp dụng gói đề xuất PROP-01 đã duyệt; không đổi ID có sẵn | Claude | - | - |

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
  - [3.2 ScriptGeneration](#32-scriptgeneration)
    - [3.2.1 ScriptGeneration – Generate AI Script](#321-scriptgeneration--generate-ai-script)
    - [3.2.2 ScriptGeneration – Validate Output and Retry Once](#322-scriptgeneration--validate-output-and-retry-once)
    - [3.2.3 ScriptGeneration – Instruct the Model With Compliance Rules](#323-scriptgeneration--instruct-the-model-with-compliance-rules)
    - [3.2.4 ScriptGeneration – Filter Generated Script](#324-scriptgeneration--filter-generated-script)
    - [3.2.5 ScriptGeneration – Enforce AI Quota](#325-scriptgeneration--enforce-ai-quota)
    - [3.2.6 ScriptGeneration – Regenerate One Block](#326-scriptgeneration--regenerate-one-block)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 AI Script Generation Time](#411-ai-script-generation-time)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
    - [4.3.1 No AI Key or Secret in the APK](#431-no-ai-key-or-secret-in-the-apk)
    - [4.3.2 Edge Function JWT Verification and Rate Limit](#432-edge-function-jwt-verification-and-rate-limit)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
    - [5.3.1 HTTPS network (Constraint)](#531-https-network-constraint)
    - [5.3.2 Network connectivity state (Usage)](#532-network-connectivity-state-usage)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Room (Usage)](#541-room-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **ScriptAI** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được của chức năng tạo kịch bản bằng AI ở màn hình S06 "Tạo kịch bản AI" (module client `sync`) và hợp đồng vào–ra của Edge Function `generate-script` (backend), dưới dạng Use Case và Scenario có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán. Edge Function và mô hình AI là thực thể ngoài: tài liệu chỉ nêu cái vào, cái ra và hành vi nhìn thấy được, không mô tả thiết kế nội bộ.

## 1.2 Scope
Phạm vi (function sở hữu): FR-AI-001, FR-AI-002, FR-AI-003, FR-AI-004, FR-AI-005, AC-AI-001, C-1, NFR-SEC-001, NFR-SEC-003. Module đích: `sync` và backend `generate-script`.

Chỉ trích dẫn (thuộc function khác): BR-003 (bảng quyền lợi Free/Pro, thuộc BillingEntitlement; ScriptAI chỉ áp phần hạn mức kịch bản AI), BR-006 và BR-007 (chuẩn hóa/so khớp và allowlist, thuộc TextMatcher; bộ lọc server dùng cùng engine), BR-001 (luật hiệu lực), BR-002 (block mặc định theo loại phiên), BR-008 và Phụ lục B (câu bắt buộc), FR-ACC-001 (JWT, thuộc AccountPrivacy), FR-PRD-001 (dữ liệu sản phẩm), FR-PRE-001 và FR-PRE-003 (quét và chèn câu bắt buộc trên thiết bị, thuộc PreCheck), FR-TPL-001 và FR-TPL-003 (soạn tay và mẫu, thuộc SessionSetup), FR-LIVE-010 (nội dung panic, thuộc LiveDirectorClock), NFR-MAINT-001 (prompt tách khỏi mã, thuộc AppSettings).

Dữ liệu dùng: Phụ lục C (prompt và JSON schema), §7.1 `scripts`, `script_blocks`, `usage_quotas`, Phụ lục E.3 (`app_config`: `ai_model`, `quota`). §10.3 (chi phí AI) chỉ là thông tin, không sinh yêu cầu; các con số của nguồn (3 kịch bản/tuần, 100/tháng, ≤30 giây p90) được giữ nguyên, khả năng đạt khi dùng AI qua gói miễn phí không phải câu hỏi của SWE.1 (PD-07, quy tắc P7e). Kịch bản do AI sinh chỉ là bản nháp để người dùng biên tập; app không khẳng định kịch bản tuân thủ chính sách sàn hay pháp luật (BR-005, PD-05).

Bổ sung theo gói đề xuất PROP-01 (chủ dự án duyệt 2026-12-14), mục A1: tạo kịch bản AI vẫn cần tài khoản vì JWT và hạn mức nằm ở máy chủ; người dùng ở chế độ khách (chưa đăng nhập) bấm "Tạo kịch bản AI" thì thấy cổng đăng nhập và không có yêu cầu nào tới Edge Function (scenario LD_ScriptGeneration_UC_001_SC_EXCEPTION_006). Cơ chế chế độ khách thuộc AccountPrivacy; mọi scenario khác của function này mô tả người dùng đã đăng nhập (xem ghi chú sau bảng ở 3.1).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Edge Function (EF) | Supabase Edge Function `generate-script`; kiểm JWT, giới hạn tốc độ và quota, gọi mô hình AI, kiểm schema, lọc từ điển, trả JSON và ghi `usage_quotas` |
| JWT | Mã thông báo đăng nhập do Supabase Auth cấp; client gửi kèm mỗi yêu cầu tới EF |
| Block | Một khối của kịch bản (hook, body, urgency, outro, knowledge, qa, experience, verdict); gồm danh sách câu, mỗi câu tối đa 200 ký tự |
| Structured output | Chế độ của mô hình AI trả JSON đúng một schema cho trước (Phụ lục C) |
| `AI_SCHEMA_ERROR` | Mã lỗi EF trả khi đầu ra của mô hình vẫn sai schema sau 1 lần thử lại; không trừ quota (FR-AI-002) |
| Lượt quota | Đơn vị của `usage_quotas.ai_scripts_used`: tạo một kịch bản = 1 lượt, tạo lại một block = 0,25 lượt |
| `auto_replaced` | Cờ EF gắn lên block có ít nhất một cụm severity 3 đã được tự thay bằng gợi ý thay thế (FR-AI-003) |
| Severity | Mức của từ cấm: 1 = lưu ý, 2 = cảnh báo, 3 = nghiêm trọng |
| Câu bắt buộc | Câu người bán phải nói theo ngành hàng; câu TPBVSK lấy nguyên văn theo BR-008 |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| Giờ VN | UTC+7 (Việt Nam không có giờ mùa hè); mốc reset của quota Free là 00:00 thứ Hai theo giờ VN |
| Request state | Trạng thái của yêu cầu tạo kịch bản trên S06: Idle, Generating, Shown, ErrorShown (do agent định nghĩa, xem 2.3) |
| p90 | Phân vị thứ 90 của các lần đo |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |
| Chế độ khách | Dùng app khi chưa đăng nhập (nút "Dùng thử không cần đăng nhập" ở S02): không có phiên Supabase Auth và không có JWT nên không gửi được yêu cầu tới Edge Function; tạo kịch bản AI cần đăng nhập (PROP-01/A1; chức năng AccountPrivacy sở hữu chế độ này) |
| Cổng đăng nhập | Thông báo "Cần đăng nhập để dùng tính năng này" với nút "Đăng nhập" và "Để sau", hiện khi khách chạm tính năng cần tài khoản; sau khi đăng nhập xong app quay lại màn trước đó (PROP-01/A1) |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định sản phẩm PD-01..PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Giả định và câu hỏi mở; phần của function này nằm ở `QA/_parts/ScriptAI_QA.md` |
| 4 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Mục A1 (chế độ khách và cổng đăng nhập) do chủ dự án duyệt 2026-12-14; nguồn của dòng `PROP-01/A1` ở Source reference |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case và Scenario của Feature ScriptGeneration (3.2).
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của ScriptAI: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with ScriptAI |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Chọn tone, bấm "Tạo kịch bản AI" và điều khiển tạo lại từng block trên S06; xem kịch bản trả về; ở chế độ khách chỉ thấy cổng đăng nhập khi bấm "Tạo kịch bản AI" (PROP-01/A1) |
| EXT-OS | Hệ điều hành Android | Internal service | Cho biết thiết bị đang online hay offline trước khi gửi yêu cầu |
| EXT-AUTH | Supabase Auth | External service | Cấp JWT cho người dùng đã đăng nhập; EF xác minh JWT của mỗi yêu cầu (FR-ACC-001); chế độ khách không có phiên Supabase Auth nên không có JWT (PROP-01/A1) |
| EXT-EDGE-GEN | Edge Function `generate-script` | External service | Nhận yêu cầu; kiểm JWT, giới hạn 10 yêu cầu/phút/user và quota; gọi mô hình AI; kiểm schema; lọc từ điển; trả JSON; ghi `usage_quotas` |
| EXT-AI-MODEL | Mô hình AI sinh kịch bản (tên cấu hình `app_config.ai_model`) | External service | Nhận prompt, trả JSON theo structured output; chỉ EF gọi (C-1); không có khóa AI trong APK |
| EXT-SERVER-DB | Postgres của Supabase: `usage_quotas`, `subscriptions`, `app_config` | Data store | EF đọc gói, hạn mức và tên model; ghi `usage_quotas` nguyên tử |
| EXT-SERVER-DICT | Từ điển phía server (`banned_terms`, `mandatory_phrases` đã published) | Data store | EF lấy luật hiệu lực và câu bắt buộc của phiên |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher) | Internal service | Engine chuẩn hóa và so khớp (BR-006) dùng chung để EF lọc đầu ra |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) | Data store | Client lưu `scripts` và `script_blocks` trước, đồng bộ sau (offline-first) |
| EXT-PRECHECK | Tiền kiểm trên thiết bị (chức năng PreCheck) | Internal service | Quét kịch bản khi AI trả kết quả (FR-PRE-001); ngoài phạm vi ScriptAI |
| EXT-ACCOUNT | Trạng thái đăng nhập của app (chức năng AccountPrivacy) | Internal service | Cho biết người dùng đã đăng nhập hay đang ở chế độ khách; mở màn hình đăng nhập (S02) khi người dùng chọn "Đăng nhập" ở cổng đăng nhập (PROP-01/A1) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-NET-STATE | OS → client | trạng thái kết nối online/offline | Client đọc trước khi gửi yêu cầu |
| IF-AI-GEN | client → EXT-EDGE-GEN | {session, products, tone, session_type} → JSON schema Phụ lục C (`blocks`, `panic`) cộng `model_name` và `flags` mỗi block | Chỉ qua Edge Function (C-1) |
| IF-AI-REGEN | client → EXT-EDGE-GEN | {session, products, tone, session_type} + bộ chọn block (`block_type`, `product_pin`) → `blocks` có đúng 1 phần tử | Tạo lại một block (FR-AI-005) |
| IF-AI-JWT | client → EXT-EDGE-GEN; EXT-EDGE-GEN ↔ EXT-AUTH | JWT của người dùng; kết quả xác minh | EF xác minh JWT của mỗi yêu cầu (NFR-SEC-003) |
| IF-AI-ERROR | EXT-EDGE-GEN → client | mã lỗi `AI_SCHEMA_ERROR`, `AUTH_INVALID`, `RATE_LIMITED`, `QUOTA_EXCEEDED`, `AI_UNAVAILABLE` | Phản hồi lỗi, không trừ quota |
| IF-AI-MODEL | EXT-EDGE-GEN → EXT-AI-MODEL | prompt + JSON schema → JSON có cấu trúc | Gọi model theo `app_config.ai_model` |
| IF-SERVER-DB | EXT-EDGE-GEN ↔ EXT-SERVER-DB | đọc `subscriptions`, `app_config`, `usage_quotas`; ghi `usage_quotas` nguyên tử | Gói, hạn mức, tên model |
| IF-SERVER-DICT | EXT-SERVER-DICT → EXT-EDGE-GEN | luật hiệu lực (BR-001) và câu bắt buộc của phiên | Dùng cho prompt và bộ lọc |
| IF-AI-MATCH | EXT-MATCHER → EXT-EDGE-GEN | cụm khớp (mục, severity, gợi ý thay thế) trên từng câu | Bộ lọc đầu ra dùng cùng engine BR-006 |
| IF-LOCALDB | client ↔ Room | ghi `scripts`, `script_blocks`; cập nhật một block | Offline-first |
| IF-SCRIPT-SCAN | client → EXT-PRECHECK | thông báo có kịch bản hoặc block mới được lưu | Kích hoạt quét trên thiết bị (FR-PRE-001) |
| IF-AUTH-STATE | EXT-ACCOUNT → client | trạng thái đăng nhập: đã đăng nhập hoặc chế độ khách | Client đọc khi người dùng bấm "Tạo kịch bản AI"; ở chế độ khách hiện cổng đăng nhập và không gửi yêu cầu (PROP-01/A1) |

## 2.2 SW Boundary
**In Scope**
- Gửi {session, products, tone, session_type} từ S06 tới EF `generate-script` kèm JWT; hiển thị kịch bản đủ các block bắt buộc của loại phiên trong ≤30 giây (p90); lưu cục bộ (FR-AI-001, AC-AI-001, BR-002).
- Mọi lời gọi AI chỉ đi qua EF; không có khóa AI trong APK (C-1, NFR-SEC-001).
- EF kiểm JWT và giới hạn 10 yêu cầu/phút/user (NFR-SEC-003, FR-AI-001).
- Structured output, validate schema phía server, thử lại tối đa 1 lần, `AI_SCHEMA_ERROR` không trừ quota (FR-AI-002).
- Prompt yêu cầu chèn câu bắt buộc theo ngành và cấm nội dung vi phạm; bộ lọc từ điển phía server tự thay mục severity 3 và gắn cờ `auto_replaced` (FR-AI-003, BR-006, BR-008).
- Ghi `usage_quotas` nguyên tử; Free 3 kịch bản/tuần (reset 00:00 thứ Hai giờ VN); Pro 100/tháng (FR-AI-004, BR-003).
- Tạo lại một block, mỗi lần 0,25 lượt quota (FR-AI-005).
- Hành vi khi offline: không gọi AI, soạn tay và mẫu vẫn dùng được (local-first).
- Chế độ khách: khi khách bấm "Tạo kịch bản AI" trên S06, hiện cổng đăng nhập và không gửi yêu cầu nào tới Edge Function (FR-AI-001, PROP-01/A1).

**Out of Scope**
- Đăng nhập, cấp và làm mới JWT, xóa tài khoản (FR-ACC-001, FR-ACC-002) — chức năng AccountPrivacy; ScriptAI chỉ dùng JWT.
- Cơ chế chế độ khách, màn hình đăng nhập, việc quay lại màn trước sau khi đăng nhập và việc gộp dữ liệu cục bộ vào tài khoản (PROP-01/A1) — chức năng AccountPrivacy; ScriptAI chỉ nêu việc chặn tạo kịch bản AI ở chế độ khách.
- Gói và quyền lợi Free/Pro, mua gói, bộ nhớ đệm quyền lợi 7 ngày (FR-PAY-001, FR-PAY-002, BR-003) — chức năng BillingEntitlement; ScriptAI chỉ áp hạn mức kịch bản AI.
- Quét kịch bản trên thiết bị, popover, nút thay 1 chạm, cảnh báo thiếu câu bắt buộc, hộp xác nhận khi bắt đầu Live (FR-PRE-001, FR-PRE-002, FR-PRE-003, FR-PRE-004) — chức năng PreCheck.
- Tạo phiên, nhập sản phẩm, soạn tay, thư viện mẫu, giới hạn lưu 3 kịch bản (FR-SES-001, FR-PRD-001, FR-TPL-001, FR-TPL-002, FR-TPL-003) — chức năng SessionSetup.
- Thuật toán chuẩn hóa và so khớp, allowlist (BR-006, BR-007) — chức năng TextMatcher; nội dung, xuất bản và đồng bộ từ điển (FR-DICT-001, FR-ADM-001, FR-ADM-002) — chức năng DictionarySync.
- Nội dung và dùng nút panic (FR-LIVE-010) — chức năng LiveDirectorClock; dựng timeline từ kịch bản (FR-TML-001) — chức năng TimelinePlanner.
- Gợi ý cải thiện bằng AI sau live (FR-RPT-002, P2) — Deferred; chi phí AI (§10.3) chỉ là thông tin, không có yêu cầu chi phí.
- Không có lời gọi AI nào từ thiết bị tới nhà cung cấp mô hình: bị cấm bởi C-1 (kiểm bằng LD_NFR_SECURITY_001).

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). Tạo kịch bản AI diễn ra ở Pre-Live khi phiên còn `DRAFT`; việc chuyển `DRAFT → READY` (kịch bản và tiền kiểm xong) thuộc SessionSetup và PreCheck.

#### State Machine: SM_SCRIPTAI_MODES — Trạng thái phiên liên quan
Initial: DRAFT · Final: READY
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | kịch bản AI (hoặc block tạo lại) được lưu cục bộ | — | DRAFT | trạng thái phiên không đổi; tiền kiểm trên thiết bị được thông báo | ScriptAI không đổi trạng thái phiên |
| 2 | DRAFT | kịch bản + tiền kiểm xong | — | READY | — | thuộc PreCheck và SessionSetup |

Trạng thái của yêu cầu tạo kịch bản trên S06 (do agent định nghĩa để SWE.2/SWE.3 dùng; không có trong nguồn §5.2).

#### State Machine: SM_SCRIPTAI_REQUEST — Trạng thái yêu cầu tạo kịch bản trên S06
Initial: Idle · Final: Shown
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Idle | người dùng bấm "Tạo kịch bản AI" | đã đăng nhập; thiết bị online | Generating | gửi yêu cầu tới EF kèm JWT | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| 2 | Idle | người dùng bấm "Tạo kịch bản AI" | đã đăng nhập; thiết bị offline | ErrorShown | không gửi yêu cầu; báo cần kết nối | LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| 3 | Generating | EF trả kịch bản hợp lệ | — | Shown | lưu Room; hiện các block | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| 4 | Generating | EF trả mã lỗi, hoặc mất kết nối, hoặc không phản hồi sau 60 giây | — | ErrorShown | báo lỗi; không đổi kịch bản | LD_ScriptGeneration_UC_001_SC_EXCEPTION_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_ScriptGeneration_UC_001_SC_EXCEPTION_004, LD_ScriptGeneration_UC_001_SC_EXCEPTION_005 |
| 5 | Shown | người dùng bấm tạo lại một block | thiết bị online | Generating | gửi yêu cầu tạo lại một block | LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| 6 | Shown | người dùng bấm tạo lại một block | thiết bị offline | ErrorShown | không gửi yêu cầu; báo cần kết nối | Xem Q ở LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| 7 | ErrorShown | người dùng đóng thông báo hoặc bấm lại | — | Idle | điều khiển tạo kịch bản dùng lại được | |
| 8 | Idle | người dùng bấm "Tạo kịch bản AI" | chế độ khách (không có tài khoản đăng nhập); kiểm trước trạng thái kết nối | Idle | hiện cổng đăng nhập "Cần đăng nhập để dùng tính năng này"; không gửi yêu cầu | LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 |

⚠️ Not yet confirmed (Q1): Bảng trạng thái yêu cầu và việc hiển thị kịch bản ngay trên S06 (rồi sang S07 để biên tập và tiền kiểm) là cách hiểu của agent; AC-AI-001 chỉ nêu "hiển thị kịch bản" và không nêu màn hình. (ASSUMPTION A-F03-013, Q-spec-F03-09)

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 2 | The device is online | Network connectivity is available. |
| 3 | The device is offline | No network connectivity is available. |
| 4 | The user has the Free plan | Entitlement = Free (BR-003); on the server the user has no active Pro subscription record. |
| 5 | The user has the Pro plan | Entitlement = Pro (BR-003); on the server the subscription record of the user is active and its expiry is in the future. |
| 6 | The session is in DRAFT state for AI generation | 1. Session state = DRAFT. 2. S06 (Tạo kịch bản AI) is displayed. 3. The session is saved with its session type, platform and categories (FR-SES-001). |
| 7 | The session is a sales session with 2 products | session_type = sales; platform = tiktok; categories = tpbvsk; the products SP1 and SP2 are saved, each with at least 2 USPs (FR-PRD-001); a tone is selected on S06. |
| 8 | The session is a review session with 1 product | session_type = review; platform = tiktok; categories = mỹ phẩm; the product SP1 is saved with at least 2 USPs (FR-PRD-001); a tone is selected on S06. |
| 9 | The session is a knowledge session | session_type = knowledge; platform = tiktok; no product is required (BR-002); a tone is selected on S06. |
| 10 | The AI quota of the user is not exhausted | The remaining AI quota of the user in the current period is at least the cost of the request: 1 for a script, 0.25 for a block (BR-003, FR-AI-004). |
| 11 | The remaining AI quota is below the cost of the request | The remaining AI quota of the user in the current period is less than the cost of the request: 1 for a script, 0.25 for a block. |
| 12 | The JWT of the user is not valid | The JWT sent with the request is missing, malformed, expired or not signed by Supabase Auth. |
| 13 | The Edge Function has admitted the request | The JWT is verified, the request is within 10 requests per minute per user and the remaining AI quota covers the cost of the request. |
| 14 | The user has sent 10 admitted requests within the last 60 seconds | Exactly 10 requests of the user were admitted by the Edge Function in the 60 seconds before the current request. |
| 15 | the server dictionary contains the severity 3 term "trị dứt điểm" | The effective rules of the session (BR-001) on the server contain the term with severity 3 and the replacement "hỗ trợ cải thiện". |
| 16 | the server dictionary contains the severity 2 term "tốt nhất" | The effective rules of the session (BR-001) on the server contain the term with severity 2 and the replacement "được nhiều khách yêu thích". |
| 17 | the server dictionary contains the allowlist context "không cam kết 100%" | The effective rules of the session on the server contain the allowlist context "không cam kết 100%" for the term "cam kết 100%" (BR-007). |
| 18 | the session contains a product of the TPBVSK category | At least one product of the session belongs to the TPBVSK category and the effective mandatory phrases of the session on the server contain "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (BR-008). |
| 19 | A script generated by AI is displayed | The script of the session with source ai is displayed on S06 together with its blocks. |
| 20 | The user is in guest mode (no signed-in account) | No Supabase Auth session exists on the device, so no JWT is available; the user entered the app with "Dùng thử không cần đăng nhập" (PROP-01/A1). AI script generation needs an account (FR-AI-001). |

Ghi chú (PROP-01/A1): Condition 1 mô tả người dùng đã đăng nhập. Tạo kịch bản AI cần JWT và hạn mức ở máy chủ nên mọi scenario của function này, trừ LD_ScriptGeneration_UC_001_SC_EXCEPTION_006, mô tả người dùng đã đăng nhập; người dùng ở chế độ khách (Condition 20) chỉ thấy cổng đăng nhập và không có yêu cầu nào tới Edge Function.

## 3.2 ScriptGeneration
Description: Tạo kịch bản livestream bằng AI trên S06 qua Edge Function `generate-script`: gửi yêu cầu, kiểm JWT, giới hạn tốc độ và quota, gọi mô hình theo prompt có câu bắt buộc, kiểm schema và thử lại 1 lần, lọc từ điển và tự thay mục severity 3, ghi quota nguyên tử, trả kịch bản đủ block bắt buộc của loại phiên, và tạo lại từng block. Tài liệu chỉ nêu hành vi quan sát được ở client và hợp đồng vào–ra của EF; mô hình AI và EF là thực thể ngoài.

### 3.2.1 ScriptGeneration – Generate AI Script
ID: LD_ScriptGeneration_UC_001<br>
Description: The SW shall generate a script that contains all required blocks of the session type through the Edge Function `generate-script` when the user requests an AI script on S06, shall store the script on the device and shall display it within 30 seconds (p90), and shall show the sign-in gate instead of sending a request when the user is in guest mode.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Generate Sales Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state for AI generation <br>AND The session is a sales session with 2 products <br>AND The AI quota of the user is not exhausted <br>AND The device is online |
|  | When | The user presses "Tạo kịch bản AI" on S06 |
|  | Then | The SW shall send one request with the session, the 2 products, the tone and the session type to the Edge Function `generate-script` together with the JWT of the user<br>The SW shall display a script with the blocks hook, body for SP1, body for SP2, urgency and outro<br>The SW shall store the script on the device with the source ai and the model name returned by the server<br>The SW shall notify the on-device pre-check that a new script is stored |
| Input Data | State | Session state = DRAFT<br>Request state = Idle |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) |
|  | Data | session_type = sales; platform = tiktok; categories = tpbvsk; products SP1 and SP2 with at least 2 USPs each; tone = a tone label selected on S06<br>AI quota remaining of the user is at least 1 script |
| Output Data | State | Request state = Shown<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the blocks hook, body (SP1), body (SP2), urgency and outro in the order returned |
|  | Data | One scripts row (source = ai, tone, model_name = the name returned by the server) and one script_blocks row per returned block (at least 5; body rows with the product_id of SP1 and SP2) stored in Room<br>Server ai_scripts_used of the user increased by 1<br>Pre-check notified 1 time |
| Acceptance Criteria |  | 1. The SW shall display the script with all required blocks of the sales session type within 30 seconds (p90) after the user presses "Tạo kịch bản AI".<br>2. The request shall contain only the 4 data items session, products, tone and session_type, and shall contain no audio and no transcript.<br>3. The app shall send 0 requests to an AI provider host; the only AI-related endpoint it contacts shall be the Edge Function `generate-script`.<br>4. The displayed script shall contain at least 1 hook block, 1 body block for each of the 2 products (SP1 and SP2), 1 urgency block and 1 outro block.<br>5. The stored scripts row shall have the source ai and a model_name equal to the value of app_config.ai_model used for the request; the number of script_blocks rows shall equal the number of returned blocks.<br>6. The pre-check shall be notified exactly 1 time for the stored script. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_001_SC_MAIN_002; LD_ProductEntry_UC_001_SC_MAIN_001; LD_SessionManagement_UC_002_SC_MAIN_001; LD_NFR_PERFORMANCE_131; LD_NFR_SECURITY_001 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — client gọi HTTPS tới Edge Function kèm JWT của Supabase Auth; khóa AI chỉ nằm ở phía server; ngân sách 30 giây (p90) là mục tiêu theo nguồn và được kiểm bằng LD_NFR_PERFORMANCE_131 |
| Source reference |  | FR-AI-001: client gửi {session, products, tone, session_type} tới Edge Function `generate-script`, trả JSON theo schema<br>AC-AI-001: còn quota, bấm "Tạo kịch bản AI" thì ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên<br>BR-002: sales gồm Hook/Body×SP/Urgency/Outro<br>C-1: không nhúng API key AI trong APK; mọi lời gọi AI đi qua Edge Function<br>BR-004: không gửi transcript lên server khi chưa có đồng ý<br>S06: màn hình Tạo kịch bản AI |
| Interfaces |  | IF-NET-STATE, IF-AI-GEN, IF-AI-JWT, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q1): Then và Output Data — kịch bản hiện ngay trên S06 và được ghi cục bộ trước (một dòng `scripts`, mỗi block một dòng `script_blocks`). (ASSUMPTION A-F03-013, Q-spec-F03-09)

⚠️ Not yet confirmed (Q2): Acceptance Criteria 2 — nội dung `session` và `products` trong yêu cầu, tập giá trị của `tone` và việc yêu cầu không chứa âm thanh hay transcript là cách hiểu của agent; FR-AI-001 chỉ nêu tên bốn mục. (ASSUMPTION A-F03-001, Q-spec-F03-01)

⚠️ Not yet confirmed (Q3): Then và Output Data — `model_name` do EF trả về để lưu vào `scripts.model_name` là giả định; Phụ lục C không có trường này. (ASSUMPTION A-F03-002, Q-spec-F03-02)

⚠️ Not yet confirmed (Q4): Acceptance Criteria 4 — tập block bắt buộc của loại phiên sales (hook, body cho từng sản phẩm, urgency, outro) và ánh xạ sang `block_type` của Phụ lục C theo BR-002. (ASSUMPTION A-F03-003, Q-spec-F03-03)

Business Rule: Mỗi lần tạo thành công tiêu tốn 1 lượt quota (xem LD_ScriptGeneration_UC_005_SC_MAIN_001 và LD_ScriptGeneration_UC_005_SC_ALTERNATE_001); tạo lại một block xem LD_ScriptGeneration_UC_006_SC_MAIN_001. Kịch bản AI chỉ là bản nháp để biên tập ở S07; app không khẳng định kịch bản tuân thủ chính sách sàn hay pháp luật (BR-005).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Generate Review Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state for AI generation <br>AND The session is a review session with 1 product <br>AND The AI quota of the user is not exhausted <br>AND The device is online |
|  | When | The user presses "Tạo kịch bản AI" on S06 |
|  | Then | The SW shall send one request with the session, the product, the tone and the session type to the Edge Function `generate-script` together with the JWT of the user<br>The SW shall display a script with the blocks hook, experience, body and verdict<br>The SW shall store the script on the device with the source ai and the model name returned by the server<br>The SW shall notify the on-device pre-check that a new script is stored |
| Input Data | State | Session state = DRAFT<br>Request state = Idle |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) |
|  | Data | session_type = review; platform = tiktok; categories = mỹ phẩm; product SP1 with at least 2 USPs; tone = a tone label selected on S06<br>AI quota remaining of the user is at least 1 script |
| Output Data | State | Request state = Shown<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the blocks hook, experience, body and verdict in the order returned |
|  | Data | One scripts row (source = ai) and one script_blocks row per returned block (at least 4) stored in Room<br>Server ai_scripts_used of the user increased by 1<br>Pre-check notified 1 time |
| Acceptance Criteria |  | 1. The SW shall display the script with all required blocks of the review session type within 30 seconds (p90) after the user presses "Tạo kịch bản AI".<br>2. The displayed script shall contain at least 1 hook block, 1 experience block, 1 body block and 1 verdict block.<br>3. The stored scripts row shall have the source ai; the number of script_blocks rows shall equal the number of returned blocks.<br>4. The pre-check shall be notified exactly 1 time for the stored script. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_001_SC_MAIN_002; LD_ProductEntry_UC_001_SC_MAIN_001; LD_SessionManagement_UC_002_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_131 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cùng luồng gọi Edge Function như phiên sales; chỉ khác tập block bắt buộc |
| Source reference |  | FR-AI-001: client gửi {session, products, tone, session_type} tới Edge Function `generate-script`<br>AC-AI-001: ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên<br>BR-002: review gồm Mở/Trải nghiệm/Ưu-nhược/Kết luận |
| Interfaces |  | IF-NET-STATE, IF-AI-GEN, IF-AI-JWT, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 2 — ánh xạ "Mở/Trải nghiệm/Ưu-nhược/Kết luận" sang hook, experience, body, verdict và số block mỗi loại (mỗi loại ít nhất 1) là giả định. (ASSUMPTION A-F03-003, Q-spec-F03-03)

##### 3.2.1.2.2 Generate Knowledge Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state for AI generation <br>AND The session is a knowledge session <br>AND The AI quota of the user is not exhausted <br>AND The device is online |
|  | When | The user presses "Tạo kịch bản AI" on S06 |
|  | Then | The SW shall send one request with the session, an empty products list, the tone and the session type to the Edge Function `generate-script` together with the JWT of the user<br>The SW shall display a script with the blocks hook, knowledge, qa and outro<br>The SW shall store the script on the device with the source ai and the model name returned by the server<br>The SW shall notify the on-device pre-check that a new script is stored |
| Input Data | State | Session state = DRAFT<br>Request state = Idle |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) |
|  | Data | session_type = knowledge; platform = tiktok; products = none; tone = a tone label selected on S06<br>AI quota remaining of the user is at least 1 script |
| Output Data | State | Request state = Shown<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the blocks hook, knowledge, qa and outro in the order returned |
|  | Data | One scripts row (source = ai) and one script_blocks row per returned block (at least 4; product_id empty) stored in Room<br>Server ai_scripts_used of the user increased by 1<br>Pre-check notified 1 time |
| Acceptance Criteria |  | 1. The SW shall display the script with all required blocks of the knowledge session type within 30 seconds (p90) after the user presses "Tạo kịch bản AI".<br>2. The SW shall send the request with 0 products and the EF shall accept it.<br>3. The displayed script shall contain at least 1 hook block, 1 knowledge block, 1 qa block and 1 outro block.<br>4. The stored scripts row shall have the source ai; the number of script_blocks rows shall equal the number of returned blocks.<br>5. The pre-check shall be notified exactly 1 time for the stored script. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_001_SC_MAIN_002; LD_SessionManagement_UC_002_SC_ALTERNATE_003; LD_NFR_PERFORMANCE_131 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cùng luồng gọi Edge Function; phiên chia sẻ kiến thức không cần giỏ hàng nên danh sách sản phẩm có thể rỗng |
| Source reference |  | FR-AI-001: client gửi {session, products, tone, session_type} tới Edge Function `generate-script`<br>AC-AI-001: ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên<br>BR-002: knowledge gồm Mở/Kiến thức×N/Q&A/Kết; không cần giỏ hàng |
| Interfaces |  | IF-NET-STATE, IF-AI-GEN, IF-AI-JWT, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 3 — ánh xạ "Mở/Kiến thức×N/Q&A/Kết" sang hook, knowledge, qa, outro và N ≥ 1 (số block knowledge) là giả định; nguồn không nêu giá trị N. (ASSUMPTION A-F03-003, Q-spec-F03-03)

#### 3.2.1.3 Edge Scenario
None. Ngưỡng biên của UC này là 30 giây (p90) và 60 giây phía client, đã nằm ở Acceptance Criteria của LD_ScriptGeneration_UC_001_SC_MAIN_001 và LD_ScriptGeneration_UC_001_SC_EXCEPTION_002; giới hạn 10 yêu cầu/phút nằm ở Acceptance Criteria của LD_ScriptGeneration_UC_001_SC_EXCEPTION_005; nguồn không nêu ngưỡng biên nào khác.

#### 3.2.1.4 Exception Scenario
##### 3.2.1.4.1 Stop When the Device Is Offline

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state for AI generation <br>AND The device is offline |
|  | When | The user presses "Tạo kịch bản AI" on S06 |
|  | Then | The SW shall send no request to the Edge Function<br>The SW shall tell the user that an internet connection is needed to generate an AI script<br>The SW shall keep the manual and template script editing available without network |
| Input Data | State | Session state = DRAFT<br>Request state = Idle |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) |
|  | Data | Network connectivity = none; AI quota of the user not read |
| Output Data | State | Request state = ErrorShown<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the message that an internet connection is needed; the way to manual and template script editing (S07) stays reachable |
|  | Data | 0 requests sent; 0 scripts rows and 0 script_blocks rows created; server ai_scripts_used unchanged |
| Acceptance Criteria |  | 1. The SW shall send 0 requests to the Edge Function while the device is offline.<br>2. The message shall be displayed on S06 and shall state that a connection is needed.<br>3. The user shall be able to create a script with the source manual or template with 0 network requests.<br>4. The SW shall create 0 scripts rows and 0 script_blocks rows. |
| Verification |  | Test |
| Dependency |  | LD_TemplateLibrary_UC_001_SC_MAIN_001 (Service) — manual script editing and templates work without network; LD_TemplateLibrary_UC_004_SC_MAIN_001 (Service) — manual script editing and templates work without network |
| Priority |  | High |
| Operating mode |  | Offline |
| Technical Feasibility |  | FEASIBLE — trạng thái kết nối đọc được từ hệ điều hành trước khi gửi; soạn tay và mẫu chạy hoàn toàn trên Room (local-first) |
| Source reference |  | FR-AI-001: client gửi yêu cầu tới Edge Function (cần mạng)<br>C-1: mọi lời gọi AI đi qua Edge Function, không gọi AI trên thiết bị<br>FR-TPL-001: lưu, sửa kịch bản và sửa nội dung từng block trên thiết bị<br>FR-TPL-003: thư viện mẫu có sẵn |
| Interfaces |  | IF-NET-STATE, IF-LOCALDB |

⚠️ Not yet confirmed (Q5): Then và Acceptance Criteria — client đọc trạng thái kết nối trước khi gửi (offline thì không gửi) và "soạn tay vẫn dùng được" là cách hiểu theo local-first; nguồn không nêu hành vi offline ở S06. Cùng hành vi áp dụng khi tạo lại một block lúc offline (SM_SCRIPTAI_REQUEST dòng 6). (ASSUMPTION A-F03-011, Q-beh-F03-03)

Business Rule: Quyết định local-first: dịch vụ từ xa chỉ dùng cho AI sinh kịch bản; soạn tay và mẫu không cần mạng (PD-07, P7b). Không có AI chạy trên thiết bị (C-1).

##### 3.2.1.4.2 Stop Waiting When the Connection Fails or No Response Arrives

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The session is in DRAFT state for AI generation <br>AND The device is online |
|  | When | The system detects that the connection is lost or that no response arrives within 60 seconds after the request is sent |
|  | Then | The SW shall stop waiting for the response<br>The SW shall display an error message that the script could not be generated and that the user can try again<br>The SW shall keep the stored scripts and script_blocks rows unchanged |
| Input Data | State | Request state = Generating |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | Request sent with the JWT of the user; no response received |
| Output Data | State | Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the error message; the generate control is usable again after the message is dismissed |
|  | Data | 0 scripts rows and 0 script_blocks rows created or changed |
| Acceptance Criteria |  | 1. The SW shall stop waiting 60 seconds after the request is sent when no response has arrived.<br>2. The SW shall display exactly 1 error message on S06.<br>3. The SW shall create or change 0 scripts rows and 0 script_blocks rows. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — client HTTP có timeout và phát hiện mất kết nối; ngưỡng 60 giây là giả định của agent |
| Source reference |  | FR-AI-001: client gửi yêu cầu tới Edge Function và chờ JSON trả về<br>AC-AI-001: ≤30 giây (p90) — 60 giây là gấp đôi mục tiêu, dùng làm ngưỡng bỏ chờ phía client |
| Interfaces |  | IF-AI-GEN, IF-AI-REGEN, IF-NET-STATE |

⚠️ Not yet confirmed (Q5): Then và Acceptance Criteria 1 — ngưỡng bỏ chờ 60 giây (gấp đôi 30 giây của AC-AI-001) là giả định; nếu EF hoàn tất sau khi client bỏ chờ thì lượt quota có thể đã bị trừ mà client không nhận được kịch bản. (ASSUMPTION A-F03-011, Q-beh-F03-03)

##### 3.2.1.4.3 Return AI_UNAVAILABLE When the Model or the Dictionary Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_003 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request |
|  | When | The system detects that the AI model call or the dictionary lookup of the Edge Function fails |
|  | Then | The SW shall return the error code AI_UNAVAILABLE to the client<br>The SW shall return no script text<br>The SW shall not deduct quota<br>The SW shall display an error message that the AI service is unavailable and that no quota was used |
| Input Data | State | Request state = Generating<br>Generation request = Admitted |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | The model call returns an error or the server dictionary cannot be read |
| Output Data | State | Generation request = Rejected (AI_UNAVAILABLE)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the error message |
|  | Data | Response with the error code only and 0 sentences<br>server ai_scripts_used unchanged<br>0 scripts rows created |
| Acceptance Criteria |  | 1. The response shall contain the code AI_UNAVAILABLE and 0 sentences of script text.<br>2. server ai_scripts_used shall remain unchanged (increase of 0).<br>3. The SW shall display exactly 1 error message and create 0 scripts rows. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — lỗi gọi model hoặc đọc từ điển bắt được ở EF; EF không trả văn bản chưa lọc (fail-closed) |
| Source reference |  | FR-AI-001: Edge Function kiểm tra JWT và quota, gọi model, trả JSON<br>FR-AI-003: server chạy bộ lọc từ điển lên đầu ra (không bỏ qua bộ lọc)<br>FR-AI-002: không trừ quota khi lỗi (nguồn nêu cho AI_SCHEMA_ERROR) |
| Interfaces |  | IF-AI-GEN, IF-AI-MODEL, IF-SERVER-DICT, IF-AI-ERROR |

⚠️ Not yet confirmed (Q6): Then — mã `AI_UNAVAILABLE` và nội dung thông báo là do agent đặt; nguồn chỉ nêu mã `AI_SCHEMA_ERROR`. (ASSUMPTION A-F03-005, Q-spec-F03-05)

⚠️ Not yet confirmed (Q7): Then và Acceptance Criteria 1 — khi model hoặc từ điển lỗi, EF không trả văn bản chưa lọc và không trừ quota. (ASSUMPTION A-F03-017, Q-beh-F03-07)

⚠️ Not yet confirmed (Q8): Acceptance Criteria 2 — mọi đường lỗi đều không trừ quota; nguồn chỉ nêu rõ cho `AI_SCHEMA_ERROR`. (ASSUMPTION A-F03-006, Q-beh-F03-01)

##### 3.2.1.4.4 Reject Request With Invalid JWT

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The JWT of the user is not valid |
|  | When | The system receives a generation request at the Edge Function |
|  | Then | The SW shall return the error code AUTH_INVALID to the client<br>The SW shall call no model and read or write no quota for the request<br>The SW shall tell the user that signing in is needed and offer the sign-in screen |
| Input Data | State | Request state = Generating<br>Generation request = Received |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | JWT variants: missing; malformed; expired; signed with a wrong key |
| Output Data | State | Generation request = Rejected (AUTH_INVALID)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the sign-in-required message with the way to S02 (Đăng nhập) |
|  | Data | 0 model calls; server ai_scripts_used unchanged; 0 scripts rows created |
| Acceptance Criteria |  | 1. Each of the 4 JWT variants (missing, malformed, expired, signed with a wrong key) shall be rejected with AUTH_INVALID.<br>2. The request shall cause 0 model calls and 0 changes to usage_quotas.<br>3. The client shall offer S02 (Đăng nhập) within the displayed message. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_001_SC_MAIN_002; LD_NFR_SECURITY_003 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — Edge Function của Supabase xác minh được JWT do Supabase Auth cấp |
| Source reference |  | NFR-SEC-003: Edge Function xác minh JWT<br>FR-AI-001: Edge Function kiểm tra JWT<br>FR-ACC-001: đăng nhập bằng email OTP hoặc Google qua Supabase Auth |
| Interfaces |  | IF-AI-GEN, IF-AI-JWT, IF-AI-ERROR |

⚠️ Not yet confirmed (Q9): Then — EF lấy danh tính người dùng chỉ từ JWT đã xác minh và khi `AUTH_INVALID` client báo cần đăng nhập lại và mở S02; nguồn không nêu phản ứng của client. (ASSUMPTION A-F03-018, Q-beh-F03-08)

⚠️ Not yet confirmed (Q6): Then — mã `AUTH_INVALID` và nội dung thông báo là do agent đặt. (ASSUMPTION A-F03-005, Q-spec-F03-05)

##### 3.2.1.4.5 Reject the 11th Request Within One Minute

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_005 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The user has sent 10 admitted requests within the last 60 seconds |
|  | When | The system receives another generation request of the user at the Edge Function |
|  | Then | The SW shall return the error code RATE_LIMITED to the client<br>The SW shall call no model and deduct no quota for the request<br>The SW shall tell the user to try again later |
| Input Data | State | Request state = Generating<br>Generation request = Received |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | Admitted requests of the user in the last 60 seconds = 10; the user has the Pro plan with at least 20 scripts of quota left, so that the rejection is not caused by quota |
| Output Data | State | Generation request = Rejected (RATE_LIMITED)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the message to try again later |
|  | Data | 0 model calls; server ai_scripts_used unchanged; 0 scripts rows created |
| Acceptance Criteria |  | 1. The first 10 requests of one user in any 60-second window shall be processed.<br>2. The 11th request in the same 60-second window shall be rejected with RATE_LIMITED.<br>3. The rejected request shall cause 0 model calls and 0 changes to usage_quotas.<br>4. The requests of another user in the same window shall not be counted against the 10 requests of this user. |
| Verification |  | Test |
| Dependency |  | LD_NFR_SECURITY_003 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — giới hạn theo user trong cửa sổ 60 giây là phép đếm thông thường; cách cài do SWE.2 quyết định |
| Source reference |  | NFR-SEC-003: Edge Function giới hạn 10 req/phút/user<br>FR-AI-001: Edge Function kiểm tra JWT và quota trước khi gọi model |
| Interfaces |  | IF-AI-GEN, IF-AI-JWT, IF-AI-ERROR |

⚠️ Not yet confirmed (Q10): Given và Acceptance Criteria — cửa sổ trượt 60 giây, đếm theo user id, chỉ tính yêu cầu đã được nhận xử lý; nguồn chỉ nêu "10 req/phút/user". (ASSUMPTION A-F03-010, Q-spec-F03-08)

⚠️ Not yet confirmed (Q6): Then — mã `RATE_LIMITED` và nội dung thông báo là do agent đặt. (ASSUMPTION A-F03-005, Q-spec-F03-05)

##### 3.2.1.4.6 Show the Sign-in Gate When a Guest Presses Create AI Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is in guest mode (no signed-in account) <br>AND The session is in DRAFT state for AI generation |
|  | When | The user presses "Tạo kịch bản AI" on S06 |
|  | Then | The SW shall display the notice "Cần đăng nhập để dùng tính năng này" with the buttons "Đăng nhập" and "Để sau"<br>The SW shall send no request to the Edge Function `generate-script`<br>The SW shall keep the manual and template script editing available without signing in<br>The SW shall keep the request state at Idle |
| Input Data | State | Session state = DRAFT<br>Request state = Idle<br>Sign-in state = guest mode (no Supabase Auth session) |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) with a tone selected |
|  | Data | JWT on the device = none; network connectivity = online or offline (not read); AI quota of the user not read |
| Output Data | State | Request state = Idle<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) with the notice "Cần đăng nhập để dùng tính năng này" and the buttons "Đăng nhập" and "Để sau"; the way to manual and template script editing (S07) stays reachable |
|  | Data | 0 requests sent; 0 scripts rows and 0 script_blocks rows created; server ai_scripts_used unchanged |
| Acceptance Criteria |  | 1. The SW shall send 0 requests to the Edge Function `generate-script` while the user is in guest mode.<br>2. Exactly 1 notice "Cần đăng nhập để dùng tính năng này" shall be displayed, with exactly 2 buttons "Đăng nhập" and "Để sau".<br>3. When the user presses "Để sau", the notice shall close, S06 shall remain displayed and the request state shall remain Idle (0 requests sent).<br>4. When the user presses "Đăng nhập" and completes the sign-in, the app shall return to S06 (the screen before the notice) with the tone selected before the notice still selected.<br>5. The user shall be able to create a script with the source manual or template with 0 sign-in steps and 0 network requests.<br>6. The SW shall create 0 scripts rows and 0 script_blocks rows. |
| Verification |  | Test |
| Dependency |  | LD_AccountAuth_UC_004_SC_MAIN_001 (State) — The user is in guest mode (no signed-in account); LD_SessionManagement_UC_001_SC_MAIN_001 (State) — The session is in DRAFT state for AI generation |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — the sign-in state is read on the device before a request is built; without a JWT the Edge Function is never called |
| Source reference |  | FR-AI-001: Edge Function kiểm tra JWT; khách không có JWT nên client không gửi yêu cầu<br>FR-ACC-001: đăng nhập bằng email OTP hoặc Google qua Supabase Auth; JWT chỉ có khi đã đăng nhập<br>S06: màn hình Tạo kịch bản AI<br>PROP-01/A1: khách cần đăng nhập để tạo kịch bản AI; cổng "Cần đăng nhập để dùng tính năng này" với nút "Đăng nhập" và "Để sau" (chủ dự án duyệt 2026-12-14) |
| Interfaces |  | IF-AUTH-STATE |

⚠️ Not yet confirmed (Q21): Description/When/Then và Acceptance Criteria 4 — cổng đăng nhập hiện khi khách bấm "Tạo kịch bản AI" trên S06 (không chặn việc mở S06 hay chọn tone) và được kiểm trước trạng thái kết nối, nên khách offline cũng thấy cổng chứ không thấy thông báo cần kết nối; sau khi đăng nhập xong S06 vẫn giữ tone đã chọn và không tự gửi yêu cầu. (ASSUMPTION A-F03-022, Q-beh-F03-10)

Business Rule: Đổi nguồn (PROP-01/A1: đăng nhập không còn là cổng bắt buộc; chế độ khách không có JWT). SRS nguồn coi đăng nhập là cổng bắt buộc của app nên mọi người dùng ở S06 đều có JWT; PROP-01/A1 (chủ dự án duyệt 2026-12-14) cho dùng app ở chế độ khách và thắng nguồn, nên khách có thể ở S06 và việc bấm "Tạo kịch bản AI" phải dẫn tới cổng đăng nhập chứ không tới một lời gọi Edge Function. Tạo kịch bản AI vẫn cần tài khoản vì JWT và hạn mức `usage_quotas` nằm ở máy chủ (FR-AI-001, FR-AI-004); soạn tay, chọn mẫu và nhập kịch bản vẫn dùng được ở chế độ khách (LD_TemplateLibrary_UC_001, LD_TemplateLibrary_UC_004 và LD_TemplateLibrary_UC_005). Trường hợp JWT thiếu của LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 là hợp đồng phía Edge Function với client đã đăng nhập, không phải lối đi của khách.

### 3.2.2 ScriptGeneration – Validate Output and Retry Once
ID: LD_ScriptGeneration_UC_002<br>
Description: The SW shall validate the structured output of the model against the JSON schema of Appendix C and the required blocks of the session type, shall call the model once more when the first output is invalid, and shall return AI_SCHEMA_ERROR without deducting quota when the output of the retry is also invalid.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Accept Schema-Valid Output

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_002_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request |
|  | When | The system receives the structured output of the model for the request |
|  | Then | The SW shall validate the output against the JSON schema of Appendix C<br>The SW shall check that the output contains all required blocks of the session type<br>The SW shall hand the accepted output to the dictionary filter<br>The SW shall call the model exactly once for the request |
| Input Data | State | Generation request = Admitted<br>Model attempts = 1 |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Output whose block_type values are inside the 8 allowed values; each sentence at most 200 characters, including one sentence of exactly 200 characters; the required blocks of a sales session (hook, body for SP1 and SP2, urgency, outro); product_pin = SP1 or SP2 on the body blocks; an optional panic object whose values are arrays of strings |
| Output Data | State | Generation request = Validated<br>Model attempts = 1 |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | Accepted output handed to the dictionary filter; 0 further model calls |
| Acceptance Criteria |  | 1. The SW shall accept a block only when its block_type is one of hook, body, urgency, outro, knowledge, qa, experience or verdict.<br>2. The SW shall accept a sentence of at most 200 characters, including a sentence of exactly 200 characters.<br>3. The SW shall accept the output only when it contains at least 1 block of each required type of the session type.<br>4. The SW shall call the model exactly 1 time when the first output is valid. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — kiểm JSON schema và đếm block theo loại là phép kiểm thông thường trên dữ liệu có cấu trúc, không cần truy cập ngoài |
| Source reference |  | FR-AI-001: Edge Function gọi model, trả JSON theo schema (Phụ lục C)<br>FR-AI-002: dùng structured output/JSON schema của model và validate lại phía server<br>Phụ lục C: block_type enum 8 giá trị, sentences maxLength 200, product_pin, suggested_minute, panic<br>AC-AI-001: kịch bản đủ các block bắt buộc của loại phiên |
| Interfaces |  | IF-AI-MODEL |

⚠️ Not yet confirmed (Q11): Then và Acceptance Criteria 3 — việc kiểm đủ block bắt buộc của loại phiên nằm trong bước validate phía server; JSON schema của Phụ lục C chỉ bắt buộc `blocks`. (ASSUMPTION A-F03-004, Q-spec-F03-04)

Business Rule: `product_pin`, `suggested_minute` và `panic` là trường tùy chọn của schema Phụ lục C; `block_type` và `sentences` là bắt buộc cho mỗi block.

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Retry Once After an Invalid Output

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_002_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request |
|  | When | The system detects that the first output of the model violates the schema |
|  | Then | The SW shall call the model one more time with the same request<br>The SW shall validate the second output in the same way as the first<br>The SW shall return the script when the second output is valid<br>The SW shall record the usage of one script once for the request |
| Input Data | State | Generation request = Admitted<br>Model attempts = 1 |
|  | Audio | Any |
|  | UI | Any |
|  | Data | First output violates the schema in one of 4 ways: a sentence of 201 characters; text that is not JSON; a block_type outside the 8 allowed values; a missing required block<br>The second output is valid |
| Output Data | State | Generation request = Succeeded<br>Model attempts = 2 |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior; the client displays the script as in LD_ScriptGeneration_UC_001_SC_MAIN_001 |
|  | Data | Response with the validated and filtered blocks<br>server ai_scripts_used increased by 1 once, not by 2 |
| Acceptance Criteria |  | 1. The SW shall call the model exactly 2 times for the request: the first call and 1 retry.<br>2. Each of the 4 violation kinds shall trigger the retry.<br>3. The second output shall pass the same validation before it is returned: 0 invalid blocks in the response.<br>4. server ai_scripts_used shall increase by exactly 1 for the request, not by 2. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — EF tự gọi lại model một lần khi kiểm schema thất bại; số lần gọi đếm được |
| Source reference |  | FR-AI-002: sai schema thì thử lại tối đa 1 lần<br>FR-AI-004: Edge Function ghi `usage_quotas` nguyên tử (một lượt cho một kịch bản)<br>Phụ lục C: sentences maxLength 200, block_type enum<br>AC-AI-001: kịch bản đủ các block bắt buộc của loại phiên |
| Interfaces |  | IF-AI-MODEL, IF-SERVER-DB |

⚠️ Not yet confirmed (Q11): Input Data — thiếu một block bắt buộc được coi là sai schema (kích hoạt thử lại). (ASSUMPTION A-F03-004, Q-spec-F03-04)

⚠️ Not yet confirmed (Q8): Then và Acceptance Criteria 4 — lần thử lại không tính thêm lượt quota; nguồn chỉ nêu "thử lại tối đa 1 lần". (ASSUMPTION A-F03-006, Q-beh-F03-01)

#### 3.2.2.3 Edge Scenario
None. Ngưỡng 200 ký tự được dùng làm dữ liệu: đúng 200 ký tự được chấp nhận ở LD_ScriptGeneration_UC_002_SC_MAIN_001 và 201 ký tự bị coi là sai schema ở LD_ScriptGeneration_UC_002_SC_ALTERNATE_001; giới hạn thử lại tối đa 1 lần nằm ở Acceptance Criteria của LD_ScriptGeneration_UC_002_SC_ALTERNATE_001 và LD_ScriptGeneration_UC_002_SC_EXCEPTION_001; nguồn không nêu ngưỡng biên nào khác.

#### 3.2.2.4 Exception Scenario
##### 3.2.2.4.1 Return AI_SCHEMA_ERROR When the Retry Also Fails

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_002_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request |
|  | When | The system detects that the second output of the model violates the schema |
|  | Then | The SW shall return the error code AI_SCHEMA_ERROR to the client<br>The SW shall return no script text<br>The SW shall not deduct quota<br>The SW shall display an error message that no valid script could be produced and that no quota was used |
| Input Data | State | Request state = Generating<br>Generation request = Admitted<br>Model attempts = 2 |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | The first output and the second output both violate the schema |
| Output Data | State | Generation request = Rejected (AI_SCHEMA_ERROR)<br>Request state = ErrorShown<br>Model attempts = 2 |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the error message; the generate control is usable again after the message is dismissed |
|  | Data | Response with the error code only and 0 sentences<br>server ai_scripts_used unchanged<br>0 scripts rows created |
| Acceptance Criteria |  | 1. The SW shall call the model at most 2 times for the request; 0 third call.<br>2. The response shall contain the code AI_SCHEMA_ERROR and 0 sentences of script text.<br>3. server ai_scripts_used shall remain unchanged (increase of 0).<br>4. The client shall display exactly 1 error message and create 0 scripts rows. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_002_SC_ALTERNATE_001 |
| Priority |  | High |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — EF dừng sau lần thử lại thứ nhất và trả mã lỗi; số lần gọi model đếm được |
| Source reference |  | FR-AI-002: vẫn lỗi thì trả `AI_SCHEMA_ERROR` và không trừ quota<br>AC-AI-001: kịch bản chỉ hiển thị khi đủ các block bắt buộc |
| Interfaces |  | IF-AI-MODEL, IF-AI-ERROR |

⚠️ Not yet confirmed (Q6): Then — nội dung thông báo lỗi ở client do thiết kế UI định nghĩa; nguồn chỉ nêu mã `AI_SCHEMA_ERROR`. (ASSUMPTION A-F03-005, Q-spec-F03-05)

### 3.2.3 ScriptGeneration – Instruct the Model With Compliance Rules
ID: LD_ScriptGeneration_UC_003<br>
Description: The SW shall build every model request so that the prompt requires the mandatory phrases of the session, forbids the non-compliant content listed in Appendix C, asks for JSON output only and calls the model configured on the server.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Require Mandatory Phrase and Forbid Non-Compliant Content

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_003_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request <br>AND the session contains a product of the TPBVSK category |
|  | When | The system calls the AI model for the request |
|  | Then | The SW shall include in the prompt the instruction to insert the mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>The SW shall include in the prompt the ban on absolute claims, treatment or cure claims, result time frames, competitor comparisons, off-platform redirection and invented reviews or figures<br>The SW shall include in the prompt the session type, the tone and the platform of the session<br>The SW shall ask the model for JSON output only, as structured output with the JSON schema of Appendix C<br>The SW shall call the model whose name is the value of app_config.ai_model |
| Input Data | State | Generation request = Admitted<br>Model attempts = 0 |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Effective mandatory phrases of the session include the TPBVSK phrase of BR-008; session_type = sales; platform = tiktok; tone = a tone label selected on S06; app_config.ai_model = the configured model name |
| Output Data | State | Model attempts = 1 |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | Model call whose prompt holds 1 instruction per effective mandatory phrase with the phrase verbatim (the TPBVSK phrase among them), 6 prohibition clauses, the session type, tone and platform values and the JSON-only instruction; structured output with the schema of Appendix C; model = app_config.ai_model |
| Acceptance Criteria |  | 1. The prompt shall contain 1 instruction for each effective mandatory phrase of the session, with the phrase verbatim, and the TPBVSK phrase shall be among them.<br>2. The prompt shall contain 6 prohibition clauses: absolute claims, treatment or cure claims, result time frames, competitor comparisons, off-platform redirection, invented reviews or figures.<br>3. The prompt shall contain the session type, the tone and the platform of the session.<br>4. The model call shall request structured output with the JSON schema of Appendix C and no other output format.<br>5. The model name used shall equal the value of app_config.ai_model; after the value is changed the next request shall use the new name with 0 app releases. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001; LD_DictAdmin_UC_003_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — prompt là văn bản cấu hình phía server và model gọi theo tên cấu hình; nguồn yêu cầu chế độ structured output nên model được chọn phải hỗ trợ chế độ này |
| Source reference |  | FR-AI-001: Edge Function kiểm tra JWT và quota rồi gọi model<br>FR-AI-003: Prompt PHẢI yêu cầu chèn câu bắt buộc theo ngành<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>Phụ lục C: prompt hệ thống — KHÔNG dùng khẳng định tuyệt đối, điều trị, mốc thời gian, so sánh đối thủ, điều hướng ngoài sàn, review/số liệu bịa đặt; BẮT BUỘC chèn các câu; chỉ trả JSON theo schema<br>FR-AI-002: dùng structured output/JSON schema của model<br>§9.2 Luật BVQLNTD 2023: prompt AI cấm bịa đặt review/số liệu<br>G6: model cấu hình ở server (`ai_model`); chi phí AI chỉ là thông tin (§10.3)<br>Phụ lục E.3: bảng app_config (ai_model, quota) |
| Interfaces |  | IF-AI-MODEL, IF-SERVER-DB, IF-SERVER-DICT |

⚠️ Not yet confirmed (Q12): Acceptance Criteria 1–5 — Phụ lục C là prompt rút gọn; SWE.1 chỉ yêu cầu các mệnh đề nêu trong đó; câu bắt buộc lấy nguyên văn từ từ điển server; prompt và tên model là cấu hình phía server. (ASSUMPTION A-F03-020, Q-spec-F03-11)

Business Rule: Prompt chỉ yêu cầu mô hình; app không khẳng định kịch bản tuân thủ chính sách sàn hay pháp luật (BR-005, PD-05). Prompt và tên model là cấu hình phía server, có phiên bản, tách khỏi mã (NFR-MAINT-001 thuộc AppSettings); chi phí AI chỉ là thông tin (§10.3).

#### 3.2.3.2 Alternate Scenario
None. Tập câu bắt buộc theo ngành là dữ liệu từ điển (Phụ lục B), không phải biến thể hành vi; LD_ScriptGeneration_UC_003_SC_MAIN_001 yêu cầu mọi câu trong tập hiệu lực của phiên, nên phiên có nhiều câu hoặc không có câu nào dùng cùng một quy tắc.

#### 3.2.3.3 Edge Scenario
None. Nguồn không nêu ngưỡng hay giới hạn số câu bắt buộc trong prompt.

#### 3.2.3.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — prompt là cấu hình phía server, không có đầu vào người dùng nào có thể sai; (2) trạng thái phiên — yêu cầu đã được EF nhận xử lý; (3) dịch vụ ngoài — lỗi model hoặc từ điển xem LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, JWT không hợp lệ xem LD_ScriptGeneration_UC_001_SC_EXCEPTION_004, vượt giới hạn tốc độ xem LD_ScriptGeneration_UC_001_SC_EXCEPTION_005; (4) phần cứng — không dùng.

### 3.2.4 ScriptGeneration – Filter Generated Script
ID: LD_ScriptGeneration_UC_004<br>
Description: The SW shall run the dictionary filter of the server over every sentence of the generated script with the same normalization and matching engine as the on-device matcher, shall replace each severity 3 phrase with its suggested replacement and shall flag the block with auto_replaced.

#### 3.2.4.1 Main Scenario
##### 3.2.4.1.1 Replace Severity 3 Phrases and Flag the Block

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_004_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request <br>AND the server dictionary contains the severity 3 term "trị dứt điểm" <br>AND the server dictionary contains the severity 2 term "tốt nhất" |
|  | When | The system receives schema-valid output in which one sentence contains "trị dứt điểm" and another sentence contains "tốt nhất" |
|  | Then | The SW shall replace the phrase "trị dứt điểm" with its replacement "hỗ trợ cải thiện" in the sentence<br>The SW shall flag the block that contained the replacement with auto_replaced<br>The SW shall leave the phrase "tốt nhất" unchanged<br>The SW shall apply the same filter to every string of the panic object<br>The SW shall return the filtered blocks |
| Input Data | State | Generation request = Validated<br>Model attempts = 1 |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Body block of SP1 with the sentence "Sản phẩm này trị dứt điểm tình trạng mất ngủ." and a second sentence "Sản phẩm này tri dut diem tình trạng mất ngủ." written without diacritics in the phrase<br>Urgency block with the sentence "Đây là lựa chọn tốt nhất cho bạn."<br>panic object with one string that contains "trị dứt điểm" |
| Output Data | State | Generation request = Filtered |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior; the client displays the filtered text as in LD_ScriptGeneration_UC_001_SC_MAIN_001 |
|  | Data | Body block of SP1 with the sentences "Sản phẩm này hỗ trợ cải thiện tình trạng mất ngủ." (twice, one per input sentence) and the flag auto_replaced<br>Urgency block unchanged and without the flag<br>panic string with "hỗ trợ cải thiện" in place of "trị dứt điểm" |
| Acceptance Criteria |  | 1. The response shall contain 0 occurrences of "trị dứt điểm" in sentences and in panic strings.<br>2. Each replaced phrase shall equal the replacement of the dictionary entry: "hỗ trợ cải thiện".<br>3. The block that contained at least 1 replacement shall carry the flag auto_replaced, and a block with 0 replacements shall carry no such flag.<br>4. The phrase "tốt nhất" (severity 2) shall remain in the sentence unchanged, and the urgency block shall have 0 changes.<br>5. The filter shall match the phrase with and without diacritics ("trị dứt điểm" and "tri dut diem"), as the on-device matcher does for a phrase of at least 3 syllables. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_002_SC_MAIN_001; LD_TextNormalize_UC_001_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_MAIN_001; LD_DictAdmin_UC_003_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Normal |
| Technical Feasibility |  | UNKNOWN — nguồn yêu cầu bộ lọc của EF dùng cùng engine BR-006 với bộ so khớp thuần Kotlin trên thiết bị; EF chạy trên Deno nên cách dùng chung engine (cài lại, biên dịch chung hay gọi dịch vụ) chưa rõ; cần SWE.2 chốt (xem câu hỏi kèm theo) |
| Source reference |  | FR-AI-003: server chạy bộ lọc từ điển (cùng engine BR-006) lên đầu ra, tự thay mục severity 3 bằng gợi ý thay thế và gắn cờ `auto_replaced`<br>BR-006: chuẩn hóa Unicode, tách âm tiết, mỗi âm tiết giữ dạng có dấu và không dấu<br>BR-007: khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết<br>BR-001: luật hiệu lực của phiên theo nền tảng, ngành và loại phiên; trùng cụm thì lấy severity cao nhất<br>Phụ lục A: "trị dứt điểm" mức 3 thay bằng "hỗ trợ cải thiện"; "tốt nhất" mức 2<br>§7.1: `script_blocks.flags` jsonb |
| Interfaces |  | IF-AI-MATCH, IF-SERVER-DICT, IF-AI-GEN |

⚠️ Not yet confirmed (Q13): Then và Acceptance Criteria 4 — chỉ mục severity 3 được tự thay; mục severity 2 (và 1) giữ nguyên để tiền kiểm trên thiết bị cảnh báo; nguồn không nêu rõ hành vi với severity 2. (ASSUMPTION A-F03-016, Q-beh-F03-06)

⚠️ Not yet confirmed (Q14): Technical Feasibility và Acceptance Criteria 5 — cách EF dùng "cùng engine BR-006" chưa rõ vì EF chạy Deno còn bộ so khớp là Kotlin thuần. (ASSUMPTION A-F03-019, Q-beh-F03-09)

⚠️ Not yet confirmed (Q15): Then và Output Data — chuỗi trong `panic` cũng được lọc như câu của block; nguồn chỉ nêu "lọc lên đầu ra". (ASSUMPTION A-F03-014, Q-beh-F03-05)

⚠️ Not yet confirmed (Q3): Output Data — cờ `auto_replaced` nằm trong trường `flags` của block trả về (khớp `script_blocks.flags`); Phụ lục C không có trường này. (ASSUMPTION A-F03-002, Q-spec-F03-02)

#### 3.2.4.2 Alternate Scenario
##### 3.2.4.2.1 Leave an Allowlisted Phrase Unchanged

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_004_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request <br>AND the server dictionary contains the allowlist context "không cam kết 100%" |
|  | When | The system receives schema-valid output in which one sentence contains "không cam kết 100%" and another sentence contains "cam kết 100%" alone |
|  | Then | The SW shall leave the sentence with "không cam kết 100%" unchanged<br>The SW shall replace "cam kết 100%" with "nhiều khách phản hồi tích cực" in the other sentence<br>The SW shall flag only the block that contained the replacement with auto_replaced |
| Input Data | State | Generation request = Validated |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Outro block with the sentence "Chúng tôi không cam kết 100% kết quả giống nhau cho mọi người."<br>Body block of SP1 with the sentence "Shop cam kết 100% hài lòng."<br>The dictionary term "cam kết 100%" has severity 3 and the replacement "nhiều khách phản hồi tích cực" |
| Output Data | State | Generation request = Filtered |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | Outro sentence unchanged and the outro block without the flag<br>Body sentence "Shop nhiều khách phản hồi tích cực hài lòng." and the body block with the flag auto_replaced |
| Acceptance Criteria |  | 1. The sentence that contains the allowlisted context "không cam kết 100%" shall have 0 changes.<br>2. The sentence that contains "cam kết 100%" outside the context shall be replaced with "nhiều khách phản hồi tích cực".<br>3. The outro block shall carry 0 flags and the body block shall carry the flag auto_replaced. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_004_SC_MAIN_001; LD_PhraseMatch_UC_001_SC_ALTERNATE_005 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | UNKNOWN — allowlist theo ngữ cảnh là một phần của engine BR-006/BR-007; §7.1 không có cột lưu allowlist nên nguồn dữ liệu phía server chưa rõ (xem câu hỏi kèm theo) |
| Source reference |  | FR-AI-003: server chạy bộ lọc từ điển (cùng engine BR-006) lên đầu ra<br>BR-007: có allowlist theo ngữ cảnh, ví dụ "không cam kết 100%" không tính là vi phạm<br>Phụ lục A: "cam kết 100%" mức 3 thay bằng "nhiều khách phản hồi tích cực" |
| Interfaces |  | IF-AI-MATCH, IF-SERVER-DICT |

⚠️ Not yet confirmed (Q13): Then — bộ lọc server tôn trọng allowlist như bộ so khớp trên thiết bị; nguồn chỉ nêu allowlist ở BR-007 và không nêu rõ cho bộ lọc server. (ASSUMPTION A-F03-016, Q-beh-F03-06)

⚠️ Not yet confirmed (Q14): Technical Feasibility — nguồn dữ liệu allowlist phía server (§7.1 không có bảng hay cột allowlist) và cách đưa vào bộ lọc chưa rõ. (ASSUMPTION A-F03-019, Q-beh-F03-09)

##### 3.2.4.2.2 Do Not Insert a Missing Mandatory Phrase on the Server

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_004_SC_ALTERNATE_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The Edge Function has admitted the request <br>AND the session contains a product of the TPBVSK category |
|  | When | The system receives schema-valid output in which no sentence contains the mandatory phrase of the TPBVSK category |
|  | Then | The SW shall return the filtered script without adding any sentence<br>The SW shall not return an error and shall treat the request as a valid result<br>The SW shall leave the detection of the missing mandatory phrase to the on-device pre-check |
| Input Data | State | Generation request = Validated |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Output of 5 blocks with 12 sentences in total; none of the sentences contains "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Output Data | State | Generation request = Succeeded |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior; the client displays the script as in LD_ScriptGeneration_UC_001_SC_MAIN_001 |
|  | Data | Response with 12 sentences (0 added)<br>server ai_scripts_used increased by 1 |
| Acceptance Criteria |  | 1. The response shall contain exactly the 12 sentences accepted from the model after filtering, with 0 sentences added by the server.<br>2. The response shall not carry an error code.<br>3. server ai_scripts_used shall increase by 1 for the request. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — EF chỉ lọc và trả đúng các câu đã được model sinh; việc phát hiện và chèn câu bắt buộc thiếu thuộc tiền kiểm trên thiết bị |
| Source reference |  | FR-AI-003: Prompt PHẢI yêu cầu chèn câu bắt buộc theo ngành (nguồn không yêu cầu server tự chèn)<br>BR-008: câu bắt buộc TPBVSK<br>FR-PRE-003: nhắc/chèn câu bắt buộc thiếu khi tiền kiểm (chức năng PreCheck) |
| Interfaces |  | IF-AI-GEN, IF-SERVER-DICT, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q13): Then và Acceptance Criteria 1 — server không tự chèn câu bắt buộc, chỉ yêu cầu qua prompt; nguồn chỉ nêu "Prompt PHẢI yêu cầu chèn" và không nêu server chèn thay. (ASSUMPTION A-F03-016, Q-beh-F03-06)

Business Rule: Câu bắt buộc thiếu sau khi AI trả kịch bản được phát hiện bởi tiền kiểm trên thiết bị (FR-PRE-001, FR-PRE-003); ScriptAI không hứa kịch bản chứa đủ câu bắt buộc.

#### 3.2.4.3 Edge Scenario
None. Nguồn không nêu ngưỡng hay giới hạn riêng cho bộ lọc server; các ngưỡng khớp (âm tiết, fuzzy) thuộc TextMatcher (BR-007).

#### 3.2.4.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — đầu ra sai schema đã bị chặn ở UC_002 trước khi lọc; (2) trạng thái phiên — không áp dụng; (3) dịch vụ ngoài — lỗi đọc từ điển server xem LD_ScriptGeneration_UC_001_SC_EXCEPTION_003; (4) phần cứng — không dùng.

### 3.2.5 ScriptGeneration – Enforce AI Quota
ID: LD_ScriptGeneration_UC_005<br>
Description: The SW shall admit a generation request only when the remaining AI quota of the user covers its cost, shall write the usage to usage_quotas atomically when a valid result is returned and shall start a new quota period at the reset time of the plan.

#### 3.2.5.1 Main Scenario
##### 3.2.5.1.1 Deduct One Script From the Free Weekly Quota

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_005_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Free |
| Status |  | Draft |
| Description | Given | The user has the Free plan <br>AND The AI quota of the user is not exhausted <br>AND The Edge Function has admitted the request |
|  | When | The system returns a valid script for the request |
|  | Then | The SW shall write the usage to usage_quotas for the current week in one atomic operation<br>The SW shall increase ai_scripts_used by 1<br>The SW shall return the script to the client |
| Input Data | State | Generation request = Succeeded |
|  | Audio | Any |
|  | UI | Any |
|  | Data | usage_quotas row of the user for the current week with ai_scripts_used = 0; the Free limit is 3 scripts per week; the week starts at 00:00 on Monday, UTC+7 |
| Output Data | State | Generation request = Succeeded |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | usage_quotas row of the user for the current week with ai_scripts_used = 1<br>Response with the script |
| Acceptance Criteria |  | 1. The SW shall increase ai_scripts_used by exactly 1 (from 0 to 1) for one valid script.<br>2. The usage_quotas row shall belong to the week whose period_start is 00:00 on Monday of the current week, UTC+7.<br>3. The SW shall write the usage in the same atomic operation that checks the limit, so that 0 requests pass the check without being counted.<br>4. The SW shall apply the Free limit of 3 scripts per week, so that the 3 scripts of a week are admitted and the 4th is rejected as in LD_ScriptGeneration_UC_005_SC_EXCEPTION_001. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — ghi một dòng `usage_quotas` theo kỳ là thao tác cơ sở dữ liệu thông thường; chi tiết nguyên tử hóa thuộc SWE.2 |
| Source reference |  | FR-AI-004: Edge Function ghi `usage_quotas` nguyên tử; Free 3 kịch bản/tuần (reset 00:00 thứ Hai, giờ VN)<br>BR-003: Free kịch bản AI 3/tuần<br>§7.1: `usage_quotas` (user_id, period_start, ai_scripts_used numeric)<br>Phụ lục E.3: `app_config` (quota) |
| Interfaces |  | IF-SERVER-DB, IF-AI-GEN |

⚠️ Not yet confirmed (Q16): Input Data và Acceptance Criteria 2 — tuần Free bắt đầu 00:00 thứ Hai theo giờ VN (UTC+7) và `period_start` là mốc đó; nguồn không nêu cách lưu `period_start`. (ASSUMPTION A-F03-008, Q-spec-F03-07)

⚠️ Not yet confirmed (Q17): Acceptance Criteria 3 và 4 — quy tắc nhận yêu cầu là (đã dùng + chi phí) ≤ hạn mức; hạn mức lấy từ cấu hình `app_config.quota` ở server. (ASSUMPTION A-F03-007, Q-spec-F03-06)

⚠️ Not yet confirmed (Q8): Then — chỉ trừ khi trả kịch bản hợp lệ; nguồn chỉ nêu "không trừ quota" cho `AI_SCHEMA_ERROR`. (ASSUMPTION A-F03-006, Q-beh-F03-01)

#### 3.2.5.2 Alternate Scenario
##### 3.2.5.2.1 Deduct One Script From the Pro Monthly Quota

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_005_SC_ALTERNATE_001 |
| Type |  | Functional |
| Product Variant |  | Pro |
| Status |  | Draft |
| Description | Given | The user has the Pro plan <br>AND The AI quota of the user is not exhausted <br>AND The Edge Function has admitted the request |
|  | When | The system returns a valid script for the request |
|  | Then | The SW shall write the usage to usage_quotas for the current month in one atomic operation<br>The SW shall increase ai_scripts_used by 1<br>The SW shall return the script to the client |
| Input Data | State | Generation request = Succeeded |
|  | Audio | Any |
|  | UI | Any |
|  | Data | usage_quotas row of the user for the current calendar month with ai_scripts_used = 40; the Pro limit is 100 scripts per month; subscription of the user active with an expiry in the future |
| Output Data | State | Generation request = Succeeded |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | usage_quotas row of the user for the current month with ai_scripts_used = 41<br>Response with the script |
| Acceptance Criteria |  | 1. The SW shall increase ai_scripts_used by exactly 1 (from 40 to 41) for one valid script.<br>2. The SW shall apply the Pro limit of 100 scripts per month and shall not apply the Free limit of 3 scripts per week: a Pro user with ai_scripts_used = 40 shall be admitted.<br>3. The SW shall treat the user as Pro only when the subscription record on the server is active with an expiry in the future. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_005_SC_MAIN_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — như quota Free; chỉ khác hạn mức và kỳ |
| Source reference |  | FR-AI-004: Pro tối đa 100/tháng (BR-003)<br>BR-003: Pro kịch bản AI 100/tháng<br>§7.1: `subscriptions` (status, expires_at), `usage_quotas` |
| Interfaces |  | IF-SERVER-DB, IF-AI-GEN |

⚠️ Not yet confirmed (Q16): Input Data — kỳ Pro là tháng dương lịch; nguồn chỉ nêu "tối đa 100/tháng" mà không nêu thời điểm bắt đầu và reset của kỳ Pro. (ASSUMPTION A-F03-008, Q-spec-F03-07)

⚠️ Not yet confirmed (Q18): Acceptance Criteria 3 — gói của người dùng được EF xác định từ bản ghi `subscriptions` ở server, không từ dữ liệu client gửi lên. (ASSUMPTION A-F03-009, Q-beh-F03-02)

⚠️ Not yet confirmed (Q17): Acceptance Criteria 2 — hạn mức Pro 100 lấy từ cấu hình `app_config.quota` ở server. (ASSUMPTION A-F03-007, Q-spec-F03-06)

#### 3.2.5.3 Edge Scenario
##### 3.2.5.3.1 Start a New Free Week at 00:00 Monday Vietnam Time

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_005_SC_EDGE_001 |
| Type |  | Functional |
| Product Variant |  | Free |
| Status |  | Draft |
| Description | Given | The user has the Free plan <br>AND The AI quota of the user is not exhausted |
|  | When | The system receives a generation request at 00:00:00 on Monday, UTC+7, from a user who used 3 scripts in the week that has just ended |
|  | Then | The SW shall evaluate the request against a new week with ai_scripts_used = 0<br>The SW shall admit the request and, after a valid script, write ai_scripts_used = 1 for the new week<br>The SW shall leave the usage of the ended week unchanged |
| Input Data | State | Generation request = Received |
|  | Audio | Any |
|  | UI | Any |
|  | Data | Previous week: ai_scripts_used = 3 (limit 3); request time 00:00:00 Monday UTC+7 (17:00:00 Sunday UTC); a second request of the same user at 23:59:59 Sunday UTC+7 (16:59:59 Sunday UTC) |
| Output Data | State | Generation request = Succeeded |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | New usage_quotas row with period_start = 00:00 Monday UTC+7 and ai_scripts_used = 1<br>Previous week row with ai_scripts_used = 3 unchanged |
| Acceptance Criteria |  | 1. The request at 00:00:00 on Monday, UTC+7, shall be evaluated against the new week and admitted (ai_scripts_used = 0 before the request).<br>2. The request at 23:59:59 on Sunday, UTC+7, shall be evaluated against the old week and rejected with QUOTA_EXCEEDED (3 + 1 > 3).<br>3. The reset time shall be determined in UTC+7, not in UTC: 17:00:00 on Sunday UTC shall start the new week.<br>4. The row of the ended week shall keep ai_scripts_used = 3. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_005_SC_MAIN_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — ranh giới tuần tính theo UTC+7 là phép so sánh thời gian; thời điểm 00:00 thứ Hai UTC+7 tương ứng 17:00 Chủ nhật UTC |
| Source reference |  | FR-AI-004: Free 3 kịch bản/tuần (reset 00:00 thứ Hai, giờ VN)<br>BR-003: Free kịch bản AI 3/tuần |
| Interfaces |  | IF-SERVER-DB, IF-AI-GEN |

⚠️ Not yet confirmed (Q16): Input Data và Acceptance Criteria 3 — giờ VN là UTC+7 (không có giờ mùa hè) và tuần bắt đầu thứ Hai; nguồn không nêu cách xử lý yêu cầu đang chạy lúc qua mốc reset (ở đây tính theo thời điểm EF nhận yêu cầu). (ASSUMPTION A-F03-008, Q-spec-F03-07)

##### 3.2.5.3.2 Admit Only One of Two Simultaneous Requests With One Script Left

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_005_SC_EDGE_002 |
| Type |  | Functional |
| Product Variant |  | Free |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The user has the Free plan <br>AND The AI quota of the user is not exhausted |
|  | When | The system receives two generation requests of the same user at the same time while only 1 script of the week remains |
|  | Then | The SW shall return a valid script for exactly one of the two requests<br>The SW shall return the error code QUOTA_EXCEEDED for the other request<br>The SW shall leave ai_scripts_used at the limit of the week without exceeding it |
| Input Data | State | Generation request = Received (2 requests) |
|  | Audio | Any |
|  | UI | Any |
|  | Data | usage_quotas row of the user for the current week with ai_scripts_used = 2 (limit 3); 2 requests received within the same second, both with a valid JWT and within 10 requests per minute |
| Output Data | State | One request Succeeded; one request Rejected (QUOTA_EXCEEDED) |
|  | Audio | Unchanged — no microphone use |
|  | UI | No UI change — server-side behavior |
|  | Data | usage_quotas row with ai_scripts_used = 3 (not 4)<br>1 response with a script and 1 response with the error code only |
| Acceptance Criteria |  | 1. Exactly 1 of the 2 requests shall return a script.<br>2. The other request shall return QUOTA_EXCEEDED and 0 sentences of script text.<br>3. ai_scripts_used shall equal exactly 3 after both requests are finished; the value 4 shall never be stored. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_005_SC_MAIN_001; LD_ScriptGeneration_UC_005_SC_EXCEPTION_001 |
| Priority |  | High |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — ghi nguyên tử ngăn hai yêu cầu cùng vượt hạn mức; cơ chế cụ thể thuộc SWE.2 |
| Source reference |  | FR-AI-004: Edge Function ghi `usage_quotas` nguyên tử; Free 3 kịch bản/tuần<br>BR-003: Free kịch bản AI 3/tuần |
| Interfaces |  | IF-SERVER-DB, IF-AI-GEN, IF-AI-ERROR |

⚠️ Not yet confirmed (Q17): Acceptance Criteria 1–3 — "nguyên tử" được hiểu là hai yêu cầu đồng thời không cùng vượt hạn mức; nguồn không nêu thời điểm kiểm (trước hay sau khi gọi model) nên bài kiểm chỉ xét kết quả cuối. (ASSUMPTION A-F03-007, Q-spec-F03-06)

#### 3.2.5.4 Exception Scenario
##### 3.2.5.4.1 Reject When the Remaining Quota Is Below the Cost

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_005_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | The user is signed in <br>AND The device is online <br>AND The remaining AI quota is below the cost of the request |
|  | When | The system receives a generation request of a whole script at the Edge Function |
|  | Then | The SW shall return the error code QUOTA_EXCEEDED to the client<br>The SW shall call no model and deduct no quota for the request<br>The SW shall tell the user that the AI quota of the current period is used up<br>The SW shall keep the manual and template script editing available |
| Input Data | State | Request state = Generating<br>Generation request = Received |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | Three data cases: a Free user with ai_scripts_used = 3 (limit 3); a Free user with ai_scripts_used = 2.75 (remaining 0.25, below the cost of 1 for a script); a Pro user with ai_scripts_used = 100 (limit 100) |
| Output Data | State | Generation request = Rejected (QUOTA_EXCEEDED)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the message that the AI quota is used up; the way to manual and template script editing stays reachable |
|  | Data | 0 model calls; ai_scripts_used unchanged in each case (3, 2.75 and 100); 0 scripts rows created |
| Acceptance Criteria |  | 1. Each of the 3 data cases shall be rejected with QUOTA_EXCEEDED.<br>2. The rejected request shall cause 0 model calls and 0 changes to usage_quotas.<br>3. The SW shall display exactly 1 message on S06 and create 0 scripts rows.<br>4. A Free user with ai_scripts_used = 2.75 shall be rejected for a whole script even though 0.25 remains. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_005_SC_MAIN_001; LD_ScriptGeneration_UC_005_SC_ALTERNATE_001; LD_Quota_UC_002_SC_MAIN_001 |
| Priority |  | Critical |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — so sánh số dư với chi phí là phép kiểm đơn giản trước khi gọi model |
| Source reference |  | FR-AI-004: Free 3 kịch bản/tuần; Pro tối đa 100/tháng<br>BR-003: Free kịch bản AI 3/tuần; Pro 100/tháng<br>FR-AI-001: Edge Function kiểm tra quota trước khi gọi model |
| Interfaces |  | IF-SERVER-DB, IF-AI-GEN, IF-AI-ERROR, IF-LOCALDB |

⚠️ Not yet confirmed (Q6): Then — mã `QUOTA_EXCEEDED` và nội dung thông báo là do agent đặt; nguồn không nêu mã lỗi khi hết quota. (ASSUMPTION A-F03-005, Q-spec-F03-05)

⚠️ Not yet confirmed (Q17): Input Data và Acceptance Criteria 4 — quy tắc (đã dùng + chi phí) ≤ hạn mức nên còn 0,25 thì không đủ cho một kịch bản (chi phí 1). (ASSUMPTION A-F03-007, Q-spec-F03-06)

### 3.2.6 ScriptGeneration – Regenerate One Block
ID: LD_ScriptGeneration_UC_006<br>
Description: The SW shall regenerate a single block of the AI script through the Edge Function, shall replace only that block, and shall charge 0.25 of a script to the AI quota of the user.

#### 3.2.6.1 Main Scenario
##### 3.2.6.1.1 Regenerate One Block and Charge 0.25

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | A script generated by AI is displayed <br>AND The user is signed in <br>AND The device is online <br>AND The AI quota of the user is not exhausted |
|  | When | The user chooses to regenerate the body block of SP1 on S06 |
|  | Then | The SW shall send one request with the session, the products, the tone, the session type and the selector of the block (body, SP1) to the Edge Function together with the JWT of the user<br>The SW shall replace only the body block of SP1 with the returned block<br>The SW shall keep the other blocks of the script unchanged<br>The SW shall notify the on-device pre-check that a block has changed |
| Input Data | State | Request state = Shown<br>Session state = DRAFT |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) showing the script with 5 blocks (hook, body SP1, body SP2, urgency, outro) |
|  | Data | Selector = block_type body with product_pin SP1; Free user with ai_scripts_used = 1.0 (limit 3) |
| Output Data | State | Request state = Shown<br>Session state = DRAFT |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the new body block of SP1 in the same position; the other 4 blocks are unchanged |
|  | Data | script_blocks row of the body block of SP1 updated in Room<br>Server ai_scripts_used = 1.25 (increase of 0.25)<br>Pre-check notified 1 time |
| Acceptance Criteria |  | 1. The SW shall replace exactly 1 block and keep the 4 other blocks unchanged (same text, same order).<br>2. The returned block shall have the block_type body and the product_pin SP1, and shall contain 0 sentences longer than 200 characters and 0 phrases of severity 3.<br>3. server ai_scripts_used shall increase by exactly 0.25 (from 1.0 to 1.25).<br>4. The pre-check shall be notified exactly 1 time for the changed block. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_001_SC_MAIN_001; LD_ScriptGeneration_UC_005_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — cùng Edge Function với tạo kịch bản; khác ở bộ chọn block và chi phí 0,25 lượt |
| Source reference |  | FR-AI-005: tạo lại một block; mỗi lần tính 0,25 lượt quota<br>FR-AI-001: client gửi {session, products, tone, session_type} tới Edge Function `generate-script`<br>FR-AI-002: validate lại phía server<br>FR-AI-003: bộ lọc server và cờ `auto_replaced`<br>§7.1: `script_blocks` |
| Interfaces |  | IF-NET-STATE, IF-AI-REGEN, IF-AI-JWT, IF-LOCALDB, IF-SCRIPT-SCAN |

⚠️ Not yet confirmed (Q19): Then và Acceptance Criteria — hợp đồng yêu cầu của việc tạo lại một block (cùng bốn mục như tạo kịch bản cộng bộ chọn block gồm `block_type` và `product_pin`; EF trả đúng 1 block); nguồn chỉ nêu "tạo lại một block". (ASSUMPTION A-F03-015, Q-spec-F03-10)

Business Rule: Tạo lại một block chịu cùng kiểm JWT, giới hạn tốc độ, schema, bộ lọc và quota như tạo kịch bản; chỉ khác chi phí 0,25 lượt (FR-AI-005). Không đặt ngân sách thời gian riêng cho tạo lại một block vì nguồn không nêu.

#### 3.2.6.2 Alternate Scenario
None. Người dùng Pro tạo lại một block giống LD_ScriptGeneration_UC_006_SC_MAIN_001, chỉ khác hạn mức 100/tháng đã nêu ở LD_ScriptGeneration_UC_005_SC_ALTERNATE_001; chi phí 0,25 lượt như nhau cho cả hai gói (FR-AI-005).

#### 3.2.6.3 Edge Scenario
##### 3.2.6.3.1 Allow a Regeneration That Uses the Last 0.25

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_006_SC_EDGE_001 |
| Type |  | Functional |
| Product Variant |  | Free |
| Status |  | Draft |
| Description | Given | A script generated by AI is displayed <br>AND The user has the Free plan <br>AND The AI quota of the user is not exhausted <br>AND The device is online |
|  | When | The user chooses to regenerate one block while exactly 0.25 of the weekly quota remains |
|  | Then | The SW shall admit the request because the remaining quota equals the cost of the request<br>The SW shall replace the selected block with the returned block<br>The SW shall increase ai_scripts_used by 0.25 to the limit of the week |
| Input Data | State | Request state = Shown |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) showing the script |
|  | Data | Free user with ai_scripts_used = 2.75 (2 scripts and 3 regenerations; limit 3) |
| Output Data | State | Request state = Shown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the new block |
|  | Data | Server ai_scripts_used = 3.0<br>script_blocks row of the selected block updated in Room |
| Acceptance Criteria |  | 1. The SW shall admit the regeneration when remaining quota = 0.25 and cost = 0.25.<br>2. server ai_scripts_used shall equal exactly 3.0 after the regeneration.<br>3. After this regeneration the remaining quota shall be 0, so that the next request of any kind shall be rejected as in LD_ScriptGeneration_UC_006_SC_EXCEPTION_001. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Normal |
| Technical Feasibility |  | FEASIBLE — số dư và chi phí đều là bội của 0,25 nên so sánh chính xác |
| Source reference |  | FR-AI-005: mỗi lần tạo lại một block tính 0,25 lượt quota<br>FR-AI-004: Free 3 kịch bản/tuần<br>BR-003: Free kịch bản AI 3/tuần |
| Interfaces |  | IF-AI-REGEN, IF-SERVER-DB |

⚠️ Not yet confirmed (Q17): Acceptance Criteria 1 và 2 — biên của quy tắc (đã dùng + chi phí) ≤ hạn mức: còn đúng 0,25 thì được nhận. (ASSUMPTION A-F03-007, Q-spec-F03-06)

#### 3.2.6.4 Exception Scenario
##### 3.2.6.4.1 Reject a Regeneration When No Quota Remains

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_006_SC_EXCEPTION_001 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | A script generated by AI is displayed <br>AND The device is online <br>AND The remaining AI quota is below the cost of the request |
|  | When | The user chooses to regenerate one block |
|  | Then | The SW shall return the error code QUOTA_EXCEEDED to the client<br>The SW shall call no model and deduct no quota for the request<br>The SW shall keep the displayed block and the stored script unchanged<br>The SW shall tell the user that the AI quota of the current period is used up |
| Input Data | State | Request state = Generating<br>Generation request = Received |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | Two data cases: a Free user with ai_scripts_used = 3.0 (limit 3); a Pro user with ai_scripts_used = 100 (limit 100) |
| Output Data | State | Generation request = Rejected (QUOTA_EXCEEDED)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the message that the AI quota is used up; the displayed block keeps its text |
|  | Data | 0 model calls; ai_scripts_used unchanged in each case (3.0 and 100); the script_blocks row unchanged |
| Acceptance Criteria |  | 1. Each of the 2 data cases shall be rejected with QUOTA_EXCEEDED.<br>2. The rejected request shall cause 0 model calls and 0 changes to usage_quotas.<br>3. The displayed block and the stored script_blocks row shall keep their text with 0 changes. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_006_SC_MAIN_001; LD_ScriptGeneration_UC_005_SC_EXCEPTION_001 |
| Priority |  | Medium |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — kiểm quota trước khi gọi model như tạo kịch bản |
| Source reference |  | FR-AI-005: mỗi lần tạo lại một block tính 0,25 lượt quota<br>FR-AI-004: Free 3 kịch bản/tuần; Pro tối đa 100/tháng<br>BR-003: hạn mức theo gói |
| Interfaces |  | IF-AI-REGEN, IF-AI-ERROR, IF-SERVER-DB |

⚠️ Not yet confirmed (Q6): Then — mã `QUOTA_EXCEEDED` và nội dung thông báo là do agent đặt. (ASSUMPTION A-F03-005, Q-spec-F03-05)

##### 3.2.6.4.2 Return AI_SCHEMA_ERROR for a Regeneration After the Retry

| Field | Subfield | Content |
| --- | --- | --- |
| ID |  | LD_ScriptGeneration_UC_006_SC_EXCEPTION_002 |
| Type |  | Functional |
| Product Variant |  | Common |
| Status |  | Draft |
| Description | Given | A script generated by AI is displayed <br>AND The Edge Function has admitted the request |
|  | When | The system detects that the second output of the model for the regeneration request violates the schema |
|  | Then | The SW shall return the error code AI_SCHEMA_ERROR to the client<br>The SW shall not deduct quota<br>The SW shall keep the displayed block and the stored script unchanged<br>The SW shall display an error message that no valid block could be produced and that no quota was used |
| Input Data | State | Request state = Generating<br>Generation request = Admitted<br>Model attempts = 2 |
|  | Audio | Any |
|  | UI | Screen = S06 (Tạo kịch bản AI) waiting for the result |
|  | Data | Regeneration of the body block of SP1; the first output has a sentence of 201 characters; the second output contains 2 blocks instead of the 1 selected block |
| Output Data | State | Generation request = Rejected (AI_SCHEMA_ERROR)<br>Request state = ErrorShown |
|  | Audio | Unchanged — no microphone use |
|  | UI | Screen = S06 (Tạo kịch bản AI) shows the error message; the displayed block keeps its text |
|  | Data | Response with the error code only and 0 sentences<br>server ai_scripts_used unchanged (increase of 0, not 0.25)<br>the script_blocks row unchanged |
| Acceptance Criteria |  | 1. The SW shall call the model at most 2 times for the request.<br>2. The response shall contain the code AI_SCHEMA_ERROR and 0 sentences of script text.<br>3. server ai_scripts_used shall remain unchanged (increase of 0, not 0.25).<br>4. The displayed block and the stored script_blocks row shall keep their text with 0 changes. |
| Verification |  | Test |
| Dependency |  | LD_ScriptGeneration_UC_002_SC_EXCEPTION_001; LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| Priority |  | Medium |
| Operating mode |  | Degraded |
| Technical Feasibility |  | FEASIBLE — cùng cơ chế validate và thử lại một lần như tạo kịch bản |
| Source reference |  | FR-AI-002: sai schema thì thử lại tối đa 1 lần; vẫn lỗi thì trả `AI_SCHEMA_ERROR` và không trừ quota<br>FR-AI-005: tạo lại một block; mỗi lần tính 0,25 lượt quota |
| Interfaces |  | IF-AI-REGEN, IF-AI-MODEL, IF-AI-ERROR |

⚠️ Not yet confirmed (Q19): Input Data — với tạo lại một block, đầu ra đúng khi chứa đúng 1 block đúng bộ chọn; nguồn không nêu cách validate riêng cho tạo lại một block. (ASSUMPTION A-F03-015, Q-spec-F03-10)

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 AI Script Generation Time

| ID | LD_NFR_PERFORMANCE_131 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall display a script that contains all required blocks of the session type within 30 seconds (p90) after the user presses "Tạo kịch bản AI" with the AI quota not exhausted and the device online, measured from the press to the moment the script is displayed on S06, on the 5 reference devices. |
| Acceptance Criteria | 1. The time from the press of "Tạo kịch bản AI" to the display of the script shall be 30 seconds or less at the 90th percentile, from at least 100 generations in total and at least 20 generations on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet).<br>2. The measurement shall include the generations in which the first output of the model was invalid and the model was called a second time.<br>3. The measurement shall cover the sales, review and knowledge session types with at least 20 generations of each type. |
| Verification | Test |
| Source reference | AC-AI-001: còn quota, bấm "Tạo kịch bản AI" thì ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên<br>FR-AI-001: Edge Function kiểm tra JWT và quota, gọi model, trả JSON theo schema |
| Priority | High |

⚠️ Not yet confirmed (Q20): Description và Acceptance Criteria 1–3 — mốc đo (từ lúc bấm đến lúc hiện kịch bản trên S06), cỡ mẫu ≥100 lần (≥20 lần mỗi máy, ≥20 lần mỗi loại phiên), việc tính cả các lần thử lại và việc dùng 5 thiết bị tham chiếu là giả định của agent; AC-AI-001 chỉ nêu "≤30 giây (p90)". (ASSUMPTION A-F03-012, Q-beh-F03-04)

Business Rule: Con số 30 giây (p90) giữ nguyên theo nguồn (PD-07, quy tắc P7e). Chi phí AI (§10.3) chỉ là thông tin và không sinh yêu cầu. Độ trễ của từng bước bên trong Edge Function không được nêu riêng; các scenario LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_001 và LD_ScriptGeneration_UC_001_SC_ALTERNATE_002 có Acceptance Criteria về giới hạn 30 giây.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. Mức sẵn sàng của Edge Function và của nhà cung cấp mô hình AI không có NFR trong nguồn; ScriptAI chỉ nêu cách client xử lý khi lỗi mạng hoặc dịch vụ lỗi (LD_ScriptGeneration_UC_001_SC_EXCEPTION_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_003) và không đặt mức khả dụng.

## 4.3 Security & Privacy Requirements

### 4.3.1 No AI Key or Secret in the APK

| ID | LD_NFR_SECURITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall contain no AI provider key and no other secret in the APK, and shall send every request that leads to an AI model call only to the Edge Function `generate-script`, verified by a secret scan in the CI pipeline and by inspection of the network requests made during an AI script generation. |
| Acceptance Criteria | 1. The secret scan in the CI pipeline shall report 0 findings on every build of the release APK.<br>2. The CI pipeline shall fail the build when the secret scan reports at least 1 finding.<br>3. During 1 generation of each of the 3 session types (sales, review and knowledge), the app shall send 0 requests to a host other than the Edge Function host of the project. |
| Verification | Inspection |
| Source reference | NFR-SEC-001: không có secret trong APK; quét secret trong CI<br>C-1: không nhúng API key AI trong APK; mọi lời gọi AI qua Edge Function |
| Priority | Critical |

Business Rule: Các khóa của nhà cung cấp mô hình chỉ nằm ở phía server (cấu hình Edge Function). Danh sách các loại bí mật mà bước quét phải bắt và công cụ quét do SWE.2 chọn; SWE.1 chỉ yêu cầu kết quả 0 phát hiện và bản dựng thất bại khi có phát hiện.

### 4.3.2 Edge Function JWT Verification and Rate Limit

| ID | LD_NFR_SECURITY_003 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall verify the JWT of every request to the Edge Function `generate-script` and shall process at most 10 requests per minute for each user, rejecting a request with an invalid JWT with AUTH_INVALID and a request above the limit with RATE_LIMITED, verified by a load test. |
| Acceptance Criteria | 1. In a load test in which 1 user with a valid JWT and ample quota sends 20 requests within 60 seconds, exactly 10 requests shall be processed and exactly 10 requests shall be rejected with RATE_LIMITED.<br>2. Each of the 4 invalid JWT kinds (missing, malformed, expired and signed with a wrong key) shall be rejected with AUTH_INVALID, with 0 model calls for the request.<br>3. The limit shall be counted for each user: while user A sends 20 requests within 60 seconds, 10 requests of user B in the same 60 seconds shall all be processed. |
| Verification | Test |
| Source reference | NFR-SEC-003: Edge Function giới hạn 10 req/phút/user; xác minh JWT; kiểm thử tải<br>FR-AI-001: Edge Function kiểm tra JWT và quota |
| Priority | High |

⚠️ Not yet confirmed (Q10): Description và Acceptance Criteria 1 và 3 — cửa sổ trượt 60 giây và việc đếm theo user id lấy từ JWT đã xác minh là giả định; nguồn chỉ nêu "10 req/phút/user" và "kiểm thử tải". (ASSUMPTION A-F03-010, Q-spec-F03-08)

Business Rule: Scenario LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 và LD_ScriptGeneration_UC_001_SC_EXCEPTION_005 thể hiện hành vi nhìn thấy ở client của hai kiểm tra này.

Ghi chú phạm vi (không có requirement bổ sung): NFR-SEC-002 (RLS cho mọi bảng người dùng, gồm `usage_quotas`; từ điển chỉ admin ghi) thuộc AccountPrivacy và DictionarySync theo registry; NFR-PRIV-001 và NFR-PRIV-002 thuộc AccountPrivacy. BR-004 (không gửi transcript lên server khi chưa có đồng ý) được thực hiện bằng Acceptance Criteria của LD_ScriptGeneration_UC_001_SC_MAIN_001: yêu cầu tạo kịch bản không chứa âm thanh và không chứa transcript.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-USE-001 và NFR-A11Y-001 thuộc AppSettings theo registry. Nội dung và hình thức thông báo lỗi trên S06 do thiết kế giao diện định nghĩa; các scenario của function này chỉ nêu việc hiển thị đúng một thông báo.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry. Chi phí AI (§10.3: ngân sách ≤1.000đ/kịch bản) chỉ là thông tin để chủ sản phẩm theo dõi và không sinh yêu cầu; nguồn không nêu ngân sách RAM hay dung lượng cho ScriptAI.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (từ điển và prompt tách khỏi code và có phiên bản; 100% chuỗi trong tài nguyên) thuộc AppSettings theo registry. Việc prompt và tên model nằm ở cấu hình phía server được nêu ở Acceptance Criteria của LD_ScriptGeneration_UC_003_SC_MAIN_001.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact
No impact identified. ScriptAI chỉ hiển thị giao diện của app và gửi yêu cầu qua mạng; không dùng micro, loa, bộ rung hay cảm biến, và không có yêu cầu nào về pin ngoài mức dùng thông thường.

## 5.2 Operating System Impact
No impact identified. ScriptAI không dùng dịch vụ nền hay quyền đặc biệt của hệ điều hành; trạng thái kết nối chỉ được đọc khi người dùng bấm (xem 5.3.2).

## 5.3 Communication Impact

### 5.3.1 HTTPS network (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ScriptGeneration_UC_001_SC_MAIN_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_002,<br>LD_ScriptGeneration_UC_001_SC_EXCEPTION_002,<br>LD_ScriptGeneration_UC_001_SC_EXCEPTION_003,<br>LD_ScriptGeneration_UC_001_SC_EXCEPTION_004,<br>LD_ScriptGeneration_UC_001_SC_EXCEPTION_005,<br>LD_ScriptGeneration_UC_005_SC_EXCEPTION_001,<br>LD_ScriptGeneration_UC_006_SC_MAIN_001,<br>LD_ScriptGeneration_UC_006_SC_EDGE_001,<br>LD_ScriptGeneration_UC_006_SC_EXCEPTION_001,<br>LD_ScriptGeneration_UC_006_SC_EXCEPTION_002 |
| Resource Type | HTTPS network (Wi-Fi or cellular) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the HTTPS network to send each generation or regeneration request with the JWT of the user to the Edge Function `generate-script` and to receive its JSON response, and shall send no request to an AI provider host. |
| Severity | High |
| Risk | A generation may fail or exceed 30 seconds (p90) - because it depends on the mobile connection, on the Edge Function and on the AI model, none of which the app controls; the client stops waiting after 60 seconds. |

### 5.3.2 Network connectivity state (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ScriptGeneration_UC_001_SC_MAIN_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_002,<br>LD_ScriptGeneration_UC_001_SC_EXCEPTION_001,<br>LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| Resource Type | Network connectivity state |
| Impact Type | Usage |
| Impact Description | The SW shall use the network connectivity state to decide, when the user presses "Tạo kịch bản AI" or regenerates a block, whether the request is sent or the user is told that a connection is needed. |
| Severity | Low |
| Risk | The state may say online while the Edge Function cannot be reached - because the connectivity state does not prove that the server is reachable; the 60-second wait limit of the scenario LD_ScriptGeneration_UC_001_SC_EXCEPTION_002 covers this case. |

## 5.4 Memory / Storage Impact

### 5.4.1 Room (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_ScriptGeneration_UC_001_SC_MAIN_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_001,<br>LD_ScriptGeneration_UC_001_SC_ALTERNATE_002,<br>LD_ScriptGeneration_UC_006_SC_MAIN_001,<br>LD_ScriptGeneration_UC_006_SC_EDGE_001 |
| Resource Type | Room |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room database to store a generated script in one scripts row and one script_blocks row for each block before it is synchronized, and to update the script_blocks row of a regenerated block. |
| Severity | Low |
| Risk | A script with missing blocks may be stored - because the process can be killed between the writes of the rows of one script. |

Note: Các scenario không có mục nào ở section 5.3 và 5.4 vì chạy hoàn toàn ở Edge Function hoặc máy chủ và không dùng thêm tài nguyên của thiết bị: LD_ScriptGeneration_UC_002_SC_MAIN_001, LD_ScriptGeneration_UC_002_SC_ALTERNATE_001, LD_ScriptGeneration_UC_002_SC_EXCEPTION_001, LD_ScriptGeneration_UC_003_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_002, LD_ScriptGeneration_UC_005_SC_MAIN_001, LD_ScriptGeneration_UC_005_SC_ALTERNATE_001, LD_ScriptGeneration_UC_005_SC_EDGE_001, LD_ScriptGeneration_UC_005_SC_EDGE_002 (lý do ghi ở Q&A part của function). Scenario LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 cũng không có mục nào ở section 5 vì chỉ hiển thị thông báo cổng đăng nhập của chính app, không gửi yêu cầu mạng, không đọc trạng thái kết nối và không ghi cơ sở dữ liệu (quy tắc 7 của playbook Environment).

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-AI-001 | LD_NFR_PERFORMANCE_131, LD_NFR_SECURITY_003, LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_001, LD_ScriptGeneration_UC_001_SC_EXCEPTION_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_ScriptGeneration_UC_001_SC_EXCEPTION_004, LD_ScriptGeneration_UC_001_SC_EXCEPTION_005, LD_ScriptGeneration_UC_001_SC_EXCEPTION_006, LD_ScriptGeneration_UC_002_SC_MAIN_001, LD_ScriptGeneration_UC_003_SC_MAIN_001, LD_ScriptGeneration_UC_005_SC_EXCEPTION_001, LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| FR-AI-002 | LD_ScriptGeneration_UC_002_SC_MAIN_001, LD_ScriptGeneration_UC_002_SC_ALTERNATE_001, LD_ScriptGeneration_UC_002_SC_EXCEPTION_001, LD_ScriptGeneration_UC_003_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_ScriptGeneration_UC_006_SC_MAIN_001, LD_ScriptGeneration_UC_006_SC_EXCEPTION_002 |
| FR-AI-003 | LD_ScriptGeneration_UC_003_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_ScriptGeneration_UC_006_SC_MAIN_001 |
| FR-AI-004 | LD_ScriptGeneration_UC_005_SC_MAIN_001, LD_ScriptGeneration_UC_005_SC_ALTERNATE_001, LD_ScriptGeneration_UC_005_SC_EDGE_001, LD_ScriptGeneration_UC_005_SC_EDGE_002, LD_ScriptGeneration_UC_005_SC_EXCEPTION_001, LD_ScriptGeneration_UC_002_SC_ALTERNATE_001, LD_ScriptGeneration_UC_006_SC_EDGE_001, LD_ScriptGeneration_UC_006_SC_EXCEPTION_001 |
| FR-AI-005 | LD_ScriptGeneration_UC_006_SC_MAIN_001, LD_ScriptGeneration_UC_006_SC_EDGE_001, LD_ScriptGeneration_UC_006_SC_EXCEPTION_001, LD_ScriptGeneration_UC_006_SC_EXCEPTION_002 |
| AC-AI-001 | LD_NFR_PERFORMANCE_131, LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_002, LD_ScriptGeneration_UC_001_SC_EXCEPTION_002, LD_ScriptGeneration_UC_002_SC_MAIN_001, LD_ScriptGeneration_UC_002_SC_ALTERNATE_001, LD_ScriptGeneration_UC_002_SC_EXCEPTION_001 |
| C-1 | LD_NFR_SECURITY_001, LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| NFR-SEC-001 | LD_NFR_SECURITY_001 |
| NFR-SEC-003 | LD_NFR_SECURITY_003, LD_ScriptGeneration_UC_001_SC_EXCEPTION_004, LD_ScriptGeneration_UC_001_SC_EXCEPTION_005 |
| BR-001 | LD_ScriptGeneration_UC_004_SC_MAIN_001 |
| BR-002 | LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_001, LD_ScriptGeneration_UC_001_SC_ALTERNATE_002 |
| BR-003 | LD_ScriptGeneration_UC_005_SC_MAIN_001, LD_ScriptGeneration_UC_005_SC_ALTERNATE_001, LD_ScriptGeneration_UC_005_SC_EDGE_001, LD_ScriptGeneration_UC_005_SC_EDGE_002, LD_ScriptGeneration_UC_005_SC_EXCEPTION_001, LD_ScriptGeneration_UC_006_SC_EDGE_001, LD_ScriptGeneration_UC_006_SC_EXCEPTION_001 |
| BR-004 | LD_ScriptGeneration_UC_001_SC_MAIN_001 |
| BR-006 | LD_ScriptGeneration_UC_004_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_001 |
| BR-007 | LD_ScriptGeneration_UC_004_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_001 |
| BR-008 | LD_ScriptGeneration_UC_003_SC_MAIN_001, LD_ScriptGeneration_UC_004_SC_ALTERNATE_002 |
| FR-ACC-001 | LD_ScriptGeneration_UC_001_SC_EXCEPTION_004, LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 |
| FR-TPL-001 | LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| FR-TPL-003 | LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 |
| FR-PRE-003 | LD_ScriptGeneration_UC_004_SC_ALTERNATE_002 |
| PROP-01/A1 (Chế độ khách — cổng đăng nhập của "Tạo kịch bản AI"; chủ dự án duyệt 2026-12-14) | LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 |
| RK-2 | Deferred-Risk (PD-08) — sàn thay đổi chính sách; từ điển có phiên bản (FR-DICT-001, FR-ADM-002, thuộc DictionarySync); bộ lọc và prompt của Edge Function dùng luật hiệu lực hiện hành của máy chủ (xem LD_ScriptGeneration_UC_004_SC_MAIN_001 và LD_ScriptGeneration_UC_003_SC_MAIN_001); không viết scenario riêng cho rủi ro |
| RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu; kịch bản AI chỉ là bản nháp và ScriptAI không hứa kịch bản tuân thủ (xem LD_ScriptGeneration_UC_004_SC_ALTERNATE_002); không viết scenario riêng cho rủi ro |

Note: §10.3 (chi phí AI: ngân sách ≤1.000đ/kịch bản, ≤17.000đ/tháng cho một người dùng Pro trong trường hợp xấu nhất) và quy tắc P7e (PD-07) chỉ là thông tin; các con số của nguồn (3 kịch bản/tuần, 100/tháng, ≤30 giây p90, 0,25 lượt mỗi block) được giữ nguyên và không có yêu cầu nào về chi phí.
