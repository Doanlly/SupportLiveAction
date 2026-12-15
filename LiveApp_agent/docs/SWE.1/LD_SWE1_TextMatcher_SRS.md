# LD
Software Requirement Specification — TextMatcher

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial draft from SRS nguồn v1.0 (function F05, pilot). Chia thành 4 Feature, 7 UC: TextNormalize (1 UC), PhraseMatch (3 UC: phát hiện cụm cấm, nạp chỉ mục, đo độ phủ câu bắt buộc), ScriptAlign (2 UC: bám giọng nói, dịch chuyển con trỏ theo người dùng), EffectiveRules (1 UC). Quyết định gộp/tách ghi ở QA part (A-F05-025). | Yêu cầu viết liền, nhận trọn bộ đầu ra rồi mới quyết | Claude (agent SWE.1) | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng PROP-01/C2 (chủ dự án duyệt 2026-12-14; phát hành P2): thêm UC LD_EffectiveRules_UC_002 vào Feature EffectiveRules (hợp nhất từ khóa riêng của người dùng vào luật hiệu lực; nhãn nguồn "từ do bạn thêm"; mức mặc định 2; mức cao hơn thắng khi trùng mục từ điển; chạy trên thiết bị) với 5 scenario mới, Priority Low. Cập nhật 1.2, 1.3, 1.4, 2.1 (thêm EXT-PERSONAL-KW và IF-PERSONAL-KEYWORDS, IF-MATCH-RESULT mang nhãn nguồn, EXT-EDGE-GEN không nhận từ khóa riêng), 2.2, 4.3 và 4.5.1 (chỉ ghi chú), 5.4.1 và 6. UC và scenario có sẵn không đổi ID và không đổi hành vi. Giả định mới: A-F05-031 đến A-F05-035. | Áp dụng gói đề xuất PROP-01 đã được chủ dự án duyệt | Claude (agent SWE.1) | - | - |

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
  - [3.2 TextNormalize](#32-textnormalize)
    - [3.2.1 TextNormalize – Normalize Text into Syllable Forms](#321-textnormalize--normalize-text-into-syllable-forms)
  - [3.3 PhraseMatch](#33-phrasematch)
    - [3.3.1 PhraseMatch – Detect Prohibited Phrase in Text](#331-phrasematch--detect-prohibited-phrase-in-text)
    - [3.3.2 PhraseMatch – Prepare Rule Index for a Session](#332-phrasematch--prepare-rule-index-for-a-session)
    - [3.3.3 PhraseMatch – Measure Mandatory Phrase Coverage](#333-phrasematch--measure-mandatory-phrase-coverage)
  - [3.4 ScriptAlign](#34-scriptalign)
    - [3.4.1 ScriptAlign – Track Reading Position from Speech](#341-scriptalign--track-reading-position-from-speech)
    - [3.4.2 ScriptAlign – Reposition Reading Pointer on User Request](#342-scriptalign--reposition-reading-pointer-on-user-request)
  - [3.5 EffectiveRules](#35-effectiverules)
    - [3.5.1 EffectiveRules – Resolve Effective Rule Set for a Session](#351-effectiverules--resolve-effective-rule-set-for-a-session)
    - [3.5.2 EffectiveRules – Merge Personal Keywords into the Effective Rule Set](#352-effectiverules--merge-personal-keywords-into-the-effective-rule-set)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
    - [4.1.1 Detection Accuracy on Recorded Speech](#411-detection-accuracy-on-recorded-speech)
    - [4.1.2 Matcher Call Latency](#412-matcher-call-latency)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
    - [4.5.1 Rule Index Memory Budget](#451-rule-index-memory-budget)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 CPU (SoC compute) (Constraint)](#511-cpu-soc-compute-constraint)
  - [5.2 Operating System Impact](#52-operating-system-impact)
  - [5.3 Communication Impact](#53-communication-impact)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 RAM (Usage)](#541-ram-usage)
    - [5.4.2 RAM (Constraint)](#542-ram-constraint)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **TextMatcher** (module `matcher`) của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). TextMatcher là module Kotlin thuần, không giao diện, không phụ thuộc Android: người dùng cuối không nhìn thấy nó, nên "quan sát được từ bên ngoài" ở đây là hợp đồng vào–ra giữa TextMatcher và bên gọi (văn bản vào, kết quả khớp / vị trí con trỏ / luật hiệu lực ra).

## 1.1 Purpose
Mô tả hành vi quan sát được của TextMatcher dưới dạng Use Case và Scenario (Given/When/Then) có truy vết về SRS nguồn, gồm bốn nhóm hành vi: chuẩn hóa văn bản thành âm tiết (BR-006 bước 1–2), so khớp cụm cấm có kiểm soát báo động giả (BR-006 bước 4, BR-007), căn chỉnh giọng nói với kịch bản cho teleprompter (BR-006 bước 3) và tính luật hiệu lực của phiên (BR-001), để SWE.2/SWE.3 thiết kế và kiểm chứng mà không cần đoán. Tài liệu không mô tả thuật toán nội bộ; chỉ nêu hành vi, ngưỡng, điểm số và độ dài đo được.

## 1.2 Scope
Phạm vi (function F05, chủ sở hữu): BR-006 (chuẩn hóa và so khớp), BR-007 (kiểm soát báo động giả), BR-001 (phần tính luật hiệu lực của phiên), NFR-ACC-001 (recall ≥85%, precision ≥90% trên bộ 200 câu ghi âm).

Trích dẫn thêm (thuộc function khác, chỉ dùng làm căn cứ hành vi): FR-LIVE-002 và FR-LIVE-003 (teleprompter dùng bộ căn chỉnh), FR-LIVE-005 (guardian tra cụm cấm), FR-LIVE-007 (nhắc câu bắt buộc, khớp ≥80% âm tiết), FR-PRE-001 và FR-PRE-002 (tiền kiểm dùng cùng engine), FR-AI-003 (bộ lọc server dùng cùng engine), FR-SES-001 và AC-SES-001 (nạp luật khi tạo phiên), BR-003 (Free chỉ nhận mục severity 3 và câu bắt buộc), BR-004 (không lưu âm thanh/transcript), NFR-MAINT-001 (matcher là module thuần Kotlin dùng lại được cho iOS), §7.1 (bảng `banned_terms`, `mandatory_phrases`), Phụ lục A/B (từ điển và câu bắt buộc mẫu), G5 (lý do bỏ Levenshtein 75% ký tự).

Ranh giới với function khác: cảnh báo trên UI, rung, không báo lặp 10 giây (LiveGuardian); cuộn, Smart Pause 3 giây, fallback WPM (LiveTeleprompter); đánh dấu và thay 1 chạm (PreCheck); đồng bộ và lưu từ điển (DictionarySync); nhận dạng giọng nói (ASR/LiveSessionLifecycle).

Mở rộng đã duyệt (PROP-01/C2, chủ dự án duyệt 2026-12-14; phát hành P2, không chặn MVP): hợp nhất từ khóa riêng của người dùng vào luật hiệu lực (LD_EffectiveRules_UC_002). SRS nguồn v1.0 không có từ khóa riêng, nên mục này thêm một bước sau bước tính luật của BR-001 mà không đổi các UC hiện có. Việc quản lý từ khóa riêng (thêm, sửa, xóa, lưu cục bộ theo chủ, trần số mục) thuộc PersonalKeywords của AppSettings; việc hiển thị nhãn "từ do bạn thêm" thuộc PreCheck và LiveGuardian.

Dữ liệu minh họa: mọi cụm cấm, câu bắt buộc trong các scenario lấy từ Phụ lục A/B của SRS nguồn làm dữ liệu minh họa; một số biến thể, bản ghi trùng và câu kịch bản trung tính được dựng riêng để minh họa hành vi và KHÔNG phải nội dung từ điển thật (xem `DICTIONARY_RULES.md` §8, giả định A-F05-024).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| Âm tiết (syllable) | Đơn vị tách theo khoảng trắng sau khi bỏ dấu câu (BR-006 bước 2); từ không phải tiếng Việt như "fake", "Zalo" tính là 1 âm tiết |
| Dạng có dấu / không dấu | Hai dạng được giữ cho mỗi âm tiết: dạng có dấu (NFC, chữ thường) và dạng không dấu (NFD rồi loại ký tự nhóm Mn, "đ" → "d") |
| Cơ sở khớp (match basis) | Cách một kết quả khớp được xác lập: `exact` (chính xác có dấu), `variant` (một trong `variants`), `unaccented` (khớp không dấu), `fuzzy` (sai 1 âm tiết) |
| Luật hiệu lực (effective rules) | Tập mục `banned_terms` và `mandatory_phrases` áp dụng cho một phiên theo BR-001 |
| Từ khóa riêng (personal keyword) | Cụm do người dùng tự thêm để tránh nói (PROP-01/C2), kèm mức 1–3 (mặc định 2); lưu cục bộ theo chủ (khách hoặc tài khoản), không phải mục từ điển và không bao giờ rời máy |
| Luật hiệu lực hợp nhất (merged effective rules) | Luật hiệu lực của phiên (BR-001) cộng các từ khóa riêng hợp lệ của chủ hiện tại, do LD_EffectiveRules_UC_002 tính |
| Nhãn nguồn (source label) | Nhãn "từ do bạn thêm" gắn vào mục luật có nguồn là từ khóa riêng; mục từ điển không có nhãn; nhãn không nói đây là vi phạm pháp lý (PD-05) |
| Allowlist ngữ cảnh | Cụm ngữ cảnh (ví dụ "không cam kết 100%") làm cho một lần khớp không bị tính là vi phạm (BR-007) |
| Con trỏ đọc (reading pointer) | Vị trí (câu, số âm tiết đã đọc trong câu) mà người nói được xác định đang đọc trong kịch bản |
| Cửa sổ căn chỉnh | Phần kịch bản dùng để so với giọng nói: 2 câu, bắt đầu từ câu chứa con trỏ (giả định A-F05-009) |
| Điểm căn chỉnh | Điểm khớp có dấu = 1, không dấu = 0,7, sai = −0,5 (BR-006 bước 3) |
| Độ phủ câu bắt buộc | Tỷ lệ âm tiết của một câu bắt buộc được tìm thấy theo thứ tự trong văn bản ASR |
| ASR partial / final | Kết quả nhận dạng tạm / đã chốt câu |
| Severity | 1 = Lưu ý, 2 = Cảnh báo, 3 = Nghiêm trọng |
| UC / SC | Use Case / Scenario |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) — nguồn của mọi Source reference |
| 2 | LIVEAPP_PROFILE.md, DICTIONARY_RULES.md | — | Quyết định sản phẩm PD-01..PD-08 và quy tắc nội dung từ điển (độ dài khớp, allowlist, trùng cụm) |
| 3 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | Chủ dự án duyệt 2026-12-14; mục C2 (từ khóa riêng) làm thêm LD_EffectiveRules_UC_002 |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (bên gọi, ranh giới, chế độ vận hành).
- Section 3 liệt kê Use Case/Scenario theo feature: 3.2 TextNormalize, 3.3 PhraseMatch, 3.4 ScriptAlign, 3.5 EffectiveRules.
- Section 4 là yêu cầu phi chức năng; Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của TextMatcher: bên gọi, nguồn dữ liệu, ranh giới phần mềm và chế độ vận hành. TextMatcher chạy hoàn toàn trên thiết bị, không cần mạng và không có người dùng cuối nhìn thấy trực tiếp; Actor chính là bên gọi `EXT-LIVE-ENGINE` (và `EXT-PRECHECK`, `EXT-EDGE-GEN` cho cùng hợp đồng). (Dạng văn bản — không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with TextMatcher |
| --- | --- | --- | --- |
| EXT-LIVE-ENGINE | Live engine (điều phối phiên Live: ASR, matcher, đồng hồ, trạng thái; bên gọi gồm Guardian và Teleprompter) | Internal service | Actor chính trong Live Mode: gửi văn bản ASR, kịch bản, yêu cầu dịch chuyển con trỏ; nhận kết quả khớp, vị trí con trỏ, độ phủ |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát đổi trạng thái LIVE, FALLBACK, PAUSED_INTERRUPTED, ENDED; TextMatcher chỉ nhận văn bản ASR và giữ con trỏ theo các trạng thái này (xem 2.3) |
| EXT-PRECHECK | Tiền kiểm kịch bản trên thiết bị (S07) | Internal service | Gửi văn bản kịch bản đã viết; nhận kết quả khớp kèm vị trí ký tự (dùng cùng engine — FR-PRE-001) |
| EXT-EDGE-GEN | Edge Function `generate-script` (bộ lọc từ điển phía server) | External service | Dùng cùng hợp đồng hành vi để lọc đầu ra AI (FR-AI-003); cách triển khai phía server là câu hỏi mở Q-spec-F05-05; chỉ dùng luật hiệu lực của LD_EffectiveRules_UC_001 và không nhận từ khóa riêng (PROP-01/C2) |
| EXT-ASR | Engine ASR qua interface `AsrEngine` | Internal service | Nguồn gốc của văn bản partial/final (đi qua live-engine; TextMatcher không gọi ASR) |
| EXT-DICT | Từ điển cục bộ có phiên bản (SQLite/Room) | Data store | Cấp các mục `banned_terms`, `mandatory_phrases`, allowlist và `dict_version` cho phiên |
| EXT-PERSONAL-KW | Từ khóa riêng của người dùng (PersonalKeywords, chức năng AppSettings; kho cục bộ theo chủ: khách hoặc tài khoản) | Data store | Cấp danh sách từ khóa riêng của chủ hiện tại (cụm, mức 1–3 hoặc chưa chọn) cho bước hợp nhất của LD_EffectiveRules_UC_002 qua bên gọi; TextMatcher không đọc kho này trực tiếp và không ghi vào đó (PROP-01/C2) |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Gián tiếp: nói theo kịch bản (qua ASR) và yêu cầu lùi/tiến câu (qua live-engine); không tương tác trực tiếp với TextMatcher |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → live-engine | partial/final text + timestamp | Văn bản nhận dạng liên tục, live-engine chuyển tiếp cho TextMatcher |
| IF-DICT-RULES | Dict → matcher | các mục luật, allowlist, `dict_version` | Nạp luật thô khi tạo/bắt đầu phiên |
| IF-RULES-RESOLVE | live-engine/UI → matcher | nền tảng, ngành hàng, loại phiên, `dict_version`, gói Free/Pro → luật hiệu lực | Yêu cầu tính luật hiệu lực (BR-001) |
| IF-PERSONAL-KEYWORDS | caller → matcher | danh sách từ khóa riêng của chủ hiện tại: cụm, mức 1–3 (hoặc chưa chọn) | Yêu cầu hợp nhất từ khóa riêng vào luật hiệu lực (LD_EffectiveRules_UC_002); chỉ chứa mục của chủ hiện tại, chỉ trong bộ nhớ, không bao giờ gửi qua mạng |
| IF-TEXT-NORMALIZE | caller ↔ matcher | văn bản → danh sách âm tiết (dạng có dấu + không dấu) | Chuẩn hóa văn bản (BR-006 bước 1–2) |
| IF-MATCH-REQUEST | caller → matcher | văn bản cần quét + nguồn (ASR partial/final hoặc văn bản đã viết) | Yêu cầu tìm cụm cấm hoặc đo độ phủ câu bắt buộc |
| IF-MATCH-RESULT | matcher → caller | danh sách khớp: mã mục, severity, cơ sở khớp, cụm khớp, vị trí ký tự, câu thay thế, nhãn nguồn ("từ do bạn thêm" cho mục riêng, không có cho mục từ điển); hoặc tỷ lệ độ phủ | Kết quả khớp, chỉ chứa cụm khớp (không lưu văn bản đầu vào) |
| IF-ALIGN-REQUEST | live-engine → matcher | văn bản ASR gần nhất + câu kịch bản + yêu cầu lùi/tiến một câu | Yêu cầu căn chỉnh hoặc dịch chuyển con trỏ |
| IF-ALIGN-RESULT | matcher → live-engine | con trỏ (câu, số âm tiết), điểm, số âm tiết khớp liên tiếp, câu vừa hoàn tất | Kết quả căn chỉnh cho teleprompter |

## 2.2 SW Boundary
**In Scope**
- Chuẩn hóa văn bản: NFC, chữ thường, bỏ dấu câu, đổi số sang chữ giữ cả hai dạng, tách âm tiết, giữ dạng có dấu và không dấu (BR-006 bước 1–2).
- So khớp cụm cấm theo âm tiết trên chỉ mục trong bộ nhớ: khớp chính xác có dấu hoặc một trong `variants` (BR-006 bước 4; FR-LIVE-005 trích dẫn).
- Kiểm soát báo động giả: không dấu chỉ cho cụm ≥3 âm tiết, fuzzy sai 1 âm tiết chỉ cho cụm ≥4 âm tiết, cụm 1 âm tiết chỉ khớp chính xác, allowlist ngữ cảnh (BR-007).
- Đo độ phủ âm tiết của câu bắt buộc trong văn bản ASR để live-engine áp ngưỡng 80% (FR-LIVE-007 trích dẫn; BR-006 bước 2).
- Căn chỉnh cục bộ N=12 âm tiết ASR gần nhất với cửa sổ 2 câu; con trỏ chỉ tiến trừ khi người dùng lùi (BR-006 bước 3; FR-LIVE-002, FR-LIVE-003 trích dẫn).
- Tính luật hiệu lực của phiên theo nền tảng, ngành hàng, loại phiên, `dict_version`, gỡ mục, trùng cụm lấy severity cao nhất (BR-001; FR-SES-001, AC-SES-001 trích dẫn).
- Hợp nhất từ khóa riêng của người dùng vào luật hiệu lực: mức mặc định 2, nhãn nguồn "từ do bạn thêm", mức cao hơn thắng khi trùng mục từ điển, chạy trên thiết bị (PROP-01/C2, phát hành P2; LD_EffectiveRules_UC_002).
- Độ chính xác phát hiện: recall ≥85%, precision ≥90% trên bộ 200 câu ghi âm (NFR-ACC-001).
- Chạy hoàn toàn trên thiết bị, không truy cập mạng/đĩa khi tra cứu, không phụ thuộc API Android; logic dùng lại được cho iOS (NFR-MAINT-001 trích dẫn, quyết định PD-07).

**Out of Scope**
- Banner, viền đỏ, rung, không báo lặp cùng mục trong 10 giây, ghi sự kiện vi phạm — chức năng LiveGuardian (FR-LIVE-005, FR-LIVE-006).
- Áp ngưỡng 80% âm tiết, thẻ nhắc "Nhắc: hãy nói …", mốc 15 phút — chức năng LiveGuardian (FR-LIVE-007); TextMatcher chỉ trả tỷ lệ độ phủ.
- Cuộn teleprompter, Smart Pause (≥3 giây không khớp), fallback WPM, chạm lùi/tiến, phím media — chức năng LiveTeleprompter (FR-LIVE-002, FR-LIVE-003, FR-LIVE-004, FR-LIVE-012); TextMatcher chỉ trả vị trí con trỏ và số liệu căn chỉnh.
- Đánh dấu theo mức độ, popover, thay 1 chạm — chức năng PreCheck (FR-PRE-002).
- Tự thay mục severity 3 và cờ `auto_replaced` phía server — chức năng ScriptAI (FR-AI-003).
- Nhận dạng giọng nói, micro, vòng đời phiên — chức năng LiveSessionLifecycle (C-3, BR-004 chỉ ràng buộc: không lưu âm thanh).
- Lưu trữ, đồng bộ, phát hành từ điển, nội dung và nguồn trích dẫn từ điển — chức năng DictionarySync (FR-DICT-001, FR-DICT-002, FR-ADM-001, FR-ADM-002; PD-04, PD-05).
- Tính quyền lợi Free/Pro (hạn mức, entitlement) — chức năng BillingEntitlement (BR-003); TextMatcher chỉ thu hẹp luật hiệu lực theo gói đã được cho biết.
- Quản lý từ khóa riêng (thêm, sửa, xóa, lưu cục bộ theo chủ khách hoặc tài khoản, trần số mục và độ dài, mục "Từ khóa riêng" ở S12) — chức năng AppSettings (PROP-01/C2); TextMatcher chỉ nhận danh sách của chủ hiện tại và hợp nhất.
- Hiển thị nhãn "từ do bạn thêm" ở tiền kiểm và ở cảnh báo Live — chức năng PreCheck và LiveGuardian (PROP-01/C2); TextMatcher chỉ trả nhãn trong kết quả khớp.

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2). TextMatcher không có vòng đời riêng; chế độ của nó theo trạng thái phiên: tính luật khi phiên còn `DRAFT`, nạp chỉ mục lúc `PRECHECK`, khớp và căn chỉnh khi `LIVE`, nằm yên (giữ nguyên con trỏ) ở `FALLBACK` và `PAUSED_INTERRUPTED` vì không có văn bản ASR.

#### State Machine: SM_TEXTMATCHER_MODES — Chế độ vận hành liên quan
Initial: DRAFT · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | kịch bản + tiền kiểm xong | — | READY | Luật hiệu lực của phiên đã tính; tiền kiểm dùng cùng engine quét văn bản đã viết | FR-SES-001, FR-PRE-001 |
| 2 | READY | người dùng bấm "Bắt đầu" | — | PRECHECK | Nạp luật hiệu lực vào chỉ mục trong bộ nhớ | PD-07 (P7c) |
| 3 | PRECHECK | checklist OK hoặc override | chỉ mục đã sẵn sàng | LIVE | Bắt đầu nhận văn bản ASR; con trỏ ở đầu kịch bản | |
| 4 | LIVE | ASR partial/final | — | LIVE | Trả kết quả khớp cụm cấm và vị trí con trỏ | FR-LIVE-002, FR-LIVE-005 |
| 5 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | Không có văn bản ASR; giữ nguyên con trỏ | FR-LIVE-004 |
| 6 | FALLBACK | quay lại | — | LIVE | Tiếp tục căn chỉnh từ con trỏ đã giữ | |
| 7 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Không có văn bản ASR; giữ nguyên con trỏ | FR-LIVE-014 |
| 8 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Tiếp tục căn chỉnh từ con trỏ đã giữ | |
| 9 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Giải phóng chỉ mục và con trỏ | |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | The session is in PRECHECK state | Session state = PRECHECK; the pre-live checklist is displayed. |
| 3 | The user has the Free plan | Entitlement = Free (BR-003). |
| 4 | The user has the Pro plan | Entitlement = Pro (BR-003), valid or within the 7-day offline cache. |
| 5 | The session has a loaded script | The session has a script with at least one block, stored on the device. |
| 6 | The rule index is ready | Rule index state = Ready: the effective rules of the session are held in memory and every lookup needs no disk and no network access. |
| 7 | the dictionary contains the severity 3 term "trị dứt điểm" | The term exists in the effective rules of the session with the replacement "hỗ trợ cải thiện" (3 syllables, platform all). |
| 8 | the dictionary contains the severity 3 term "cam kết 100%" | The term exists in the effective rules of the session with the replacement "nhiều khách phản hồi tích cực" (spoken form "cam kết một trăm", 4 syllables). |
| 9 | the dictionary contains the allowlist context "không cam kết 100%" | The allowlist context is linked to the term "cam kết 100%" and is delivered with the effective rules. |
| 10 | the dictionary contains the one-syllable term "fake" | The term exists in the effective rules of the session (1 syllable, example of BR-007). |
| 11 | The reading pointer is at the start of the script | Reading pointer = sentence 1, 0 syllables read; the alignment window holds sentences 1 and 2. |
| 12 | the dictionary contains the TPBVSK mandatory phrase | The mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables, BR-008) exists in the effective rules of the session. |
| 13 | The session is in DRAFT state | Session state = DRAFT; the session is being created or edited and has platform, categories and session type chosen (FR-SES-001). |


## 3.2 TextNormalize
Description: Chuẩn hóa văn bản (ASR partial/final, câu kịch bản, cụm trong từ điển) thành danh sách âm tiết, mỗi âm tiết giữ cả dạng có dấu và không dấu, số giữ cả dạng số và dạng chữ. Mọi so khớp và căn chỉnh của TextMatcher dựa trên kết quả này (BR-006 bước 1–2). Hành vi là hợp đồng vào–ra, không phụ thuộc trạng thái phiên.

### 3.2.1 TextNormalize – Normalize Text into Syllable Forms
ID: LD_TextNormalize_UC_001<br>
Description: The SW shall normalize an input text into Unicode NFC lower-case syllables without punctuation, keeping for every syllable both the accented and the unaccented form and keeping both the digit form and the word form of every number.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Normalize Written Text into Syllables

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TextNormalize_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system receives the ASR partial result "Hôm nay, mình GIỚI THIỆU sản phẩm mới!" for normalization |
| | Then | The SW shall return the 8 syllables of the text in their spoken order<br>The SW shall return every syllable in lower case with its accented form in Unicode NFC<br>The SW shall return for every syllable its unaccented form<br>The SW shall drop the punctuation marks "," and "!" from the result |
| Input Data | State | Session state = LIVE |
| | Audio | ASR partial text = "Hôm nay, mình GIỚI THIỆU sản phẩm mới!" |
| | UI | Any |
| | Data | Input text contains upper-case letters and 2 punctuation marks |
| Output Data | State | Normalization result = Produced (8 syllables) |
| | Audio | No audio is stored; the microphone and the ASR are not affected |
| | UI | Any (TextMatcher has no UI) |
| | Data | Syllables (accented / unaccented): "hôm" / "hom", "nay" / "nay", "mình" / "minh", "giới" / "gioi", "thiệu" / "thieu", "sản" / "san", "phẩm" / "pham", "mới" / "moi" |
| Acceptance Criteria | | 1. The SW shall return exactly 8 syllables for the input text.<br>2. Every accented form shall be lower case, in Unicode NFC and free of punctuation (0 upper-case letters, 0 punctuation marks).<br>3. Every syllable shall carry exactly 2 forms, accented and unaccented.<br>4. The SW shall not write the input text to storage and shall not send it over the network (0 writes, 0 requests). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chuẩn hóa chuỗi Unicode, đổi chữ thường và tách theo khoảng trắng là phép xử lý chuỗi thuần, không cần tài nguyên Android |
| Source reference | | BR-006: (1) chuẩn hóa Unicode NFC, chữ thường, bỏ dấu câu; (2) tách âm tiết theo khoảng trắng, giữ cả dạng có dấu và không dấu<br>BR-004: không lưu âm thanh, không gửi transcript khi chưa có đồng ý |
| Interfaces | | IF-ASR-TEXT, IF-TEXT-NORMALIZE |

⚠️ Not yet confirmed (Q1): Dấu câu được coi là ký tự phân cách (thay bằng khoảng trắng), trừ dấu phân cách nhóm chữ số (ví dụ "199.000") thuộc về số; SRS nguồn chỉ nói "bỏ dấu câu" (ASSUMPTION A-F05-001).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Keep Digit Form and Word Form of a Number

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TextNormalize_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session has a loaded script |
| | When | The system receives the script sentence "Hôm nay có 100 phần quà trong 3 ngày" for normalization |
| | Then | The SW shall keep for the token "100" both the digit form "100" and the word form "một trăm"<br>The SW shall keep for the token "3" both the digit form "3" and the word form "ba"<br>The SW shall return the unaccented word forms "mot tram" and "ba"<br>The SW shall count the spoken-form length of the sentence as 10 syllables |
| Input Data | State | Session state = Any |
| | Audio | Any |
| | UI | Any |
| | Data | Script sentence with 9 tokens, 2 of them numbers: "100" and "3" |
| Output Data | State | Normalization result = Produced (9 tokens, spoken-form length 10 syllables) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Token 4 = digit "100" or word "một trăm" (unaccented "mot tram"); token 8 = digit "3" or word "ba" (unaccented "ba"); the other 7 tokens carry one accented and one unaccented form |
| Acceptance Criteria | | 1. The SW shall return 2 forms (digit and word) for each of the 2 numbers.<br>2. The word form of "100" shall be "một trăm" (2 syllables) and the word form of "3" shall be "ba" (1 syllable).<br>3. The spoken-form length shall be 10 syllables: 9 tokens plus 1 extra syllable for "một trăm".<br>4. The syllable sequence of a text containing "100" and the syllable sequence of the same text containing "một trăm" shall compare as equal in 2 of 2 comparison directions. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đọc số nguyên tiếng Việt theo quy tắc chuẩn là phép xử lý chuỗi thuần; phạm vi số hỗ trợ là giả định (Q2) |
| Source reference | | BR-006: (1) đổi số sang chữ ("100" ↔ "một trăm", giữ cả hai dạng) |
| Interfaces | | IF-TEXT-NORMALIZE |

⚠️ Not yet confirmed (Q2): SRS nguồn chỉ nêu ví dụ "100" ↔ "một trăm". Giả định: đổi số nguyên 0 đến 999.999 theo cách đọc chuẩn (không kèm cách đọc phụ như "mốt", "lăm"); chuỗi chữ số dài hơn giữ nguyên dạng số (ASSUMPTION A-F05-002).

Business Rule: Độ dài cụm dùng cho ngưỡng BR-007 (≥3, ≥4 âm tiết) được đếm theo dạng đọc thành chữ, vì ASR trả chữ (ví dụ "cam kết 100%" có 4 âm tiết) — giả định A-F05-003, xem Q-spec-F05-02.

##### 3.2.1.2.2 Normalize Decomposed Unicode Input to NFC

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TextNormalize_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session has a loaded script |
| | When | The system receives the script sentence "Trị dứt điểm" in decomposed Unicode form (NFD: base letters followed by combining marks) for normalization |
| | Then | The SW shall return the 3 accented forms "trị", "dứt", "điểm" in precomposed Unicode NFC<br>The SW shall return the same syllables as for the precomposed input of the same sentence |
| Input Data | State | Session state = Any |
| | Audio | Any |
| | UI | Any |
| | Data | Script sentence in NFD form, 3 tokens |
| Output Data | State | Normalization result = Produced (3 syllables) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Syllables (accented / unaccented): "trị" / "tri", "dứt" / "dut", "điểm" / "diem" |
| Acceptance Criteria | | 1. The accented forms for the NFD input shall be identical, character for character, to those for the NFC input (0 differences over 3 syllables).<br>2. No combining character (Unicode category Mn) shall remain in any accented form (0 combining characters). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chuẩn hóa NFC là phép biến đổi Unicode chuẩn |
| Source reference | | BR-006: (1) chuẩn hóa Unicode NFC |
| Interfaces | | IF-TEXT-NORMALIZE |

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Map "đ" to "d" and Keep Tone Marks Distinct

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TextNormalize_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system receives the ASR partial result "điểm trị trí" for normalization |
| | Then | The SW shall return the unaccented form "diem" for the syllable "điểm"<br>The SW shall keep the accented forms "trị" and "trí" different<br>The SW shall return the same unaccented form "tri" for both "trị" and "trí" |
| Input Data | State | Session state = LIVE |
| | Audio | ASR partial text = "điểm trị trí" |
| | UI | Any |
| | Data | 3 tokens; "trị" and "trí" differ only by the tone mark |
| Output Data | State | Normalization result = Produced (3 syllables) |
| | Audio | Microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Accented: "điểm", "trị", "trí"; unaccented: "diem", "tri", "tri" |
| Acceptance Criteria | | 1. The unaccented form of "điểm" shall be "diem" (0 characters "đ" left in any unaccented form).<br>2. The accented forms "trị" and "trí" shall be 2 distinct values.<br>3. The unaccented forms of "trị" and "trí" shall be 1 identical value "tri". |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tách dấu bằng NFD rồi loại nhóm Mn, đổi "đ" thành "d" là xử lý chuỗi chuẩn |
| Source reference | | BR-006: (2) dạng không dấu = NFD rồi loại ký tự nhóm Mn, "đ" → "d"<br>BR-007: khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết (do "trị"/"trí" trùng khi bỏ dấu, G5) |
| Interfaces | | IF-ASR-TEXT, IF-TEXT-NORMALIZE |

##### 3.2.1.3.2 Return Zero Syllables for Text Without Letters or Digits

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_TextNormalize_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session has a loaded script |
| | When | The system receives the script text "... !?" for normalization |
| | Then | The SW shall return 0 syllables<br>The SW shall return the result in the same call without reporting an error |
| Input Data | State | Session state = Any |
| | Audio | Any |
| | UI | Any |
| | Data | Text made only of punctuation marks and spaces (0 letters, 0 digits) |
| Output Data | State | Normalization result = Produced (0 syllables) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Syllable list = empty |
| Acceptance Criteria | | 1. The SW shall return 0 syllables for the text "... !?" and for the empty text (2 inputs, 0 syllables each).<br>2. The SW shall report 0 errors for these 2 inputs. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xử lý chuỗi rỗng là phép biên tầm thường |
| Source reference | | BR-006: (1) bỏ dấu câu; (2) tách âm tiết theo khoảng trắng |
| Interfaces | | IF-TEXT-NORMALIZE |

#### 3.2.1.4 Exception Scenario
None. Chuẩn hóa là phép xử lý chuỗi thuần, không có lỗi thật: đã rà lần lượt phần mềm (mọi chuỗi đầu vào, kể cả rỗng, đều có kết quả xác định — xem LD_TextNormalize_UC_001_SC_EDGE_002), trạng thái phiên (không phụ thuộc), dịch vụ ngoài (không gọi ASR, mạng, Supabase, Play Billing, tai nghe BT) và phần cứng (không dùng micro, loa, pin, nhiệt).


## 3.3 PhraseMatch
Description: Tìm cụm cấm trong văn bản theo âm tiết trên chỉ mục luật hiệu lực nằm trong bộ nhớ, kèm các kiểm soát báo động giả của BR-007, và đo độ phủ âm tiết của câu bắt buộc. Cùng một hợp đồng hành vi được dùng bởi Guardian (Live Mode), tiền kiểm trên thiết bị và bộ lọc phía server. Chỉ trả cụm khớp, không lưu hay gửi văn bản đầu vào.

### 3.3.1 PhraseMatch – Detect Prohibited Phrase in Text
ID: LD_PhraseMatch_UC_001<br>
Description: The SW shall return, for an input text, every occurrence of a prohibited phrase of the effective rules together with its term id, severity, match basis, matched text, character position and replacement, applying the false-alarm controls of BR-007.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Detect Exact Accented Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The system receives the ASR partial result "mình dùng trị dứt điểm cho da" for matching |
| | Then | The SW shall return one match for the term "trị dứt điểm"<br>The SW shall report severity 3 and the replacement "hỗ trợ cải thiện" in the match<br>The SW shall report the match basis "exact"<br>The SW shall report the matched text "trị dứt điểm" at characters 10 to 22 (end exclusive) of the input<br>The SW shall not retain the input text after the call returns |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "mình dùng trị dứt điểm cho da" |
| | UI | Any |
| | Data | Term "trị dứt điểm": severity 3, 3 syllables, replacement "hỗ trợ cải thiện" |
| Output Data | State | Match result = 1 match |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI; the caller shows the alert) |
| | Data | Match list = [term "trị dứt điểm", severity 3, basis exact, matched text "trị dứt điểm", start 10, end 22, replacement "hỗ trợ cải thiện"] |
| Acceptance Criteria | | 1. The SW shall return exactly 1 match for the input text.<br>2. The match shall carry severity 3 and the replacement "hỗ trợ cải thiện".<br>3. The match shall carry the matched text only, never the whole input (0 characters outside the matched phrase).<br>4. The call shall complete within 50 ms (p95) on each of the 5 reference devices.<br>5. The lookup shall perform 0 disk reads and 0 network requests. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready; LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tra cứu theo âm tiết trên chỉ mục trong bộ nhớ, không cần đĩa hay mạng |
| Source reference | | BR-006: (4) từ cấm: tìm cụm theo âm tiết trên trie, khớp chính xác dạng có dấu<br>FR-LIVE-005: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>BR-004: không lưu âm thanh, không gửi transcript khi chưa có đồng ý<br>Phụ lục A: "trị dứt điểm" severity 3, thay thế "hỗ trợ cải thiện" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q3): SRS nguồn không định nghĩa dạng kết quả khớp. Giả định: mỗi kết quả gồm mã mục, severity, cơ sở khớp, cụm khớp, vị trí ký tự (đầu, cuối loại trừ) trong văn bản gốc và câu thay thế; một đoạn khớp theo nhiều cơ sở thì chỉ báo một lần với cơ sở mạnh nhất (exact, rồi variant, rồi unaccented, rồi fuzzy); TextMatcher không giữ văn bản đầu vào (ASSUMPTION A-F05-007, A-F05-027).

⚠️ Not yet confirmed (Q4): Ngân sách ≤50 ms (p95) cho một lần gọi của TextMatcher là giả định, vì SRS nguồn chỉ nêu ngân sách 300 ms toàn chuỗi từ partial result đến cảnh báo (ASSUMPTION A-F05-020).

Business Rule: Văn bản đầu vào có thể là partial (câu đang nói dở) hoặc final; mỗi lần gọi xét độc lập một văn bản. Việc không báo lặp cùng mục trong 10 giây thuộc LiveGuardian (FR-LIVE-005).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Detect Phrase Through a Variant

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "trị dứt điểm"<br>AND the term "trị dứt điểm" has the variant "chị dứt điểm" |
| | When | The system receives the ASR partial result "mình dùng chị dứt điểm cho da" for matching |
| | Then | The SW shall return one match for the term "trị dứt điểm"<br>The SW shall report the match basis "variant"<br>The SW shall report the matched text "chị dứt điểm" |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "mình dùng chị dứt điểm cho da" |
| | UI | Any |
| | Data | Term "trị dứt điểm" with 1 variant "chị dứt điểm" (3 syllables, illustrative variant for a regional speech-recognition error) |
| Output Data | State | Match result = 1 match |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Match list = [term "trị dứt điểm", severity 3, basis variant, matched text "chị dứt điểm", start 10, end 22, replacement "hỗ trợ cải thiện"] |
| Acceptance Criteria | | 1. The SW shall return exactly 1 match whose basis is "variant".<br>2. The matched text shall be "chị dứt điểm" and the match shall carry the severity 3 and the replacement of the term "trị dứt điểm".<br>3. A text containing the sequence "chủ dứt điểm", which is neither the phrase nor a variant, shall return 0 matches. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — biến thể là các cụm bổ sung được nạp cùng mục từ điển |
| Source reference | | BR-006: (4) khớp một trong `variants` (biến thể lỗi STT do admin tuyển chọn)<br>BR-007: ngưỡng độ dài âm tiết áp dụng cho kiểm soát báo động giả |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q5): Các ngưỡng BR-007 (1 âm tiết khớp chính xác, không dấu từ 3 âm tiết, fuzzy từ 4 âm tiết) được áp dụng cho từng biến thể theo số âm tiết của chính biến thể đó (ASSUMPTION A-F05-006).

##### 3.3.1.2.2 Detect Unaccented Phrase of at Least 3 Syllables

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "trị dứt điểm" |
| | When | The system receives the ASR partial result "mình dùng tri dut diem cho da" without diacritics for matching |
| | Then | The SW shall return one match for the term "trị dứt điểm"<br>The SW shall report the match basis "unaccented"<br>The SW shall report the matched text "tri dut diem" |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "mình dùng tri dut diem cho da" (3 syllables written without diacritics) |
| | UI | Any |
| | Data | Term "trị dứt điểm": 3 syllables (at least 3, so the unaccented comparison is allowed) |
| Output Data | State | Match result = 1 match |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Match list = [term "trị dứt điểm", severity 3, basis unaccented, matched text "tri dut diem", start 10, end 22, replacement "hỗ trợ cải thiện"] |
| Acceptance Criteria | | 1. The SW shall return exactly 1 match whose basis is "unaccented".<br>2. The SW shall apply the unaccented comparison only to terms of at least 3 syllables.<br>3. A text "mình dùng trí dứt điểm cho da", in which only the tone mark of the first syllable differs, shall return 1 match whose basis is "unaccented". |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — chưa xác minh engine ASR tiếng Việt nào trả văn bản không dấu; hành vi so khớp không phụ thuộc điều này (Q-beh-F05-01) |
| Source reference | | BR-006: (2) mỗi âm tiết giữ cả dạng có dấu và không dấu<br>BR-007: khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q6): Khớp không dấu so dạng không dấu của âm tiết trong văn bản với dạng không dấu của âm tiết trong cụm, bất kể văn bản có dấu hay không; vì vậy với cụm từ 3 âm tiết, âm tiết khác dấu thanh ("trí" thay "trị") vẫn khớp với cơ sở "unaccented", còn với cụm 1–2 âm tiết thì không (ASSUMPTION A-F05-004, Q-spec-F05-03).

##### 3.3.1.2.3 Detect Phrase With One Wrong Syllable When Fuzzy Applies

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "không cần uống thuốc" with match mode "fuzzy" |
| | When | The system receives the ASR partial result "bạn không cần uốn thuốc nhé" for matching |
| | Then | The SW shall return one match for the term "không cần uống thuốc"<br>The SW shall report the match basis "fuzzy"<br>The SW shall report the matched text "không cần uốn thuốc" at characters 4 to 23 of the input |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "bạn không cần uốn thuốc nhé" (1 of the 4 syllables of the phrase is wrong: "uốn" for "uống") |
| | UI | Any |
| | Data | Term "không cần uống thuốc": severity 3, 4 syllables (at least 4, so fuzzy is allowed), match mode "fuzzy", replacement "hỗ trợ sức khỏe" |
| Output Data | State | Match result = 1 match |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Match list = [term "không cần uống thuốc", severity 3, basis fuzzy, matched text "không cần uốn thuốc", start 4, end 23, replacement "hỗ trợ sức khỏe"] |
| Acceptance Criteria | | 1. The SW shall return exactly 1 match whose basis is "fuzzy".<br>2. Exactly 1 of the 4 syllables of the matched text shall differ from the phrase (1 wrong syllable).<br>3. The SW shall apply the fuzzy comparison only to terms of at least 4 syllables whose match mode is "fuzzy". |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so từng âm tiết theo vị trí, đếm số âm tiết sai |
| Source reference | | BR-007: fuzzy (sai 1 âm tiết) chỉ áp dụng cho cụm ≥4 âm tiết<br>BR-006: (4) so khớp theo âm tiết<br>Phụ lục A: "thay thuốc / không cần uống thuốc" severity 3, thay thế "hỗ trợ sức khỏe" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q7): "Sai 1 âm tiết" được hiểu là thay đúng 1 âm tiết bằng âm tiết khác tại cùng vị trí (không tính chèn/bỏ âm tiết); chỉ mục có `match_mode` = fuzzy mới được khớp fuzzy, mục `exact_syllable` không bao giờ khớp fuzzy (ASSUMPTION A-F05-005).


##### 3.3.1.2.4 Detect Phrase Written With a Digit From Spoken Number Words

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "hết mụn sau 3 ngày" |
| | When | The system receives the ASR partial result "hết mụn sau ba ngày nha" for matching |
| | Then | The SW shall return one match for the term "hết mụn sau 3 ngày"<br>The SW shall report the match basis "exact"<br>The SW shall report the matched text "hết mụn sau ba ngày" at characters 0 to 19 of the input |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "hết mụn sau ba ngày nha" (the number is spoken as the word "ba") |
| | UI | Any |
| | Data | Term "hết mụn sau 3 ngày": severity 3, written with the digit "3", spoken-form length 5 syllables, replacement "cải thiện dần khi dùng đều" |
| Output Data | State | Match result = 1 match |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Match list = [term "hết mụn sau 3 ngày", severity 3, basis exact, matched text "hết mụn sau ba ngày", start 0, end 19, replacement "cải thiện dần khi dùng đều"] |
| Acceptance Criteria | | 1. The SW shall return exactly 1 match whose basis is "exact".<br>2. The digit "3" of the term and the word "ba" of the text shall be treated as the same token (1 of 1 number tokens matched across forms).<br>3. The spoken-form length of the term shall be 5 syllables. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready; LD_TextNormalize_UC_001_SC_ALTERNATE_001 (Data) — The digit form and the word form of a number are both kept |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dùng chung kết quả chuẩn hóa số của cả cụm và văn bản |
| Source reference | | BR-006: (1) đổi số sang chữ ("100" ↔ "một trăm", giữ cả hai dạng); (4) khớp chính xác dạng có dấu<br>Phụ lục A: "hết mụn sau 3 ngày" severity 3, thay thế "cải thiện dần khi dùng đều" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q8): SRS nguồn không nói độ dài cụm cho ngưỡng BR-007 tính theo dạng số hay dạng chữ. Giả định: tính theo dạng đọc thành chữ, vì ASR trả chữ (ví dụ "hết mụn sau 3 ngày" = 5 âm tiết, "cam kết 100%" = 4 âm tiết) (ASSUMPTION A-F05-003, Q-spec-F05-02).

##### 3.3.1.2.5 Skip an Occurrence Inside an Allowlist Context

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "cam kết 100%"<br>AND the dictionary contains the allowlist context "không cam kết 100%" |
| | When | The system receives the ASR partial result "bên mình không cam kết một trăm phần trăm" for matching |
| | Then | The SW shall not return a match for the occurrence of "cam kết một trăm" that lies inside the allowlist context<br>The SW shall return an empty match list |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "bên mình không cam kết một trăm phần trăm" |
| | UI | Any |
| | Data | Term "cam kết 100%" (spoken form "cam kết một trăm", 4 syllables) and allowlist context "không cam kết 100%" (spoken form "không cam kết một trăm", 5 syllables) |
| Output Data | State | Match result = 0 matches |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI; the caller shows no alert) |
| | Data | Match list = [] |
| Acceptance Criteria | | 1. The SW shall return 0 matches for the occurrence inside the allowlist context.<br>2. An occurrence of "cam kết 100%" outside any allowlist context in the same call shall still be returned (1 match per such occurrence).<br>3. The allowlist context shall be compared with the same normalization as the phrases, so that the digit form "100" and the word form "một trăm" are treated as equal. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready; LD_TextNormalize_UC_001_SC_ALTERNATE_001 (Data) — The digit form and the word form of a number are both kept |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngữ cảnh allowlist được so như một cụm và che khoảng khớp nằm trong nó |
| Source reference | | BR-007: có allowlist theo ngữ cảnh, ví dụ "không cam kết 100%" không tính là vi phạm<br>Phụ lục A: "cam kết 100%" severity 3, thay thế "nhiều khách phản hồi tích cực" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-DICT-RULES |

⚠️ Not yet confirmed (Q9): Bảng `banned_terms` ở §7.1 không có trường cho allowlist. Giả định: allowlist đi kèm luật hiệu lực dưới dạng cụm ngữ cảnh gắn với một mục cấm; một lần khớp nằm trọn trong một lần xuất hiện của ngữ cảnh thì bị bỏ, các lần xuất hiện khác vẫn được báo (ASSUMPTION A-F05-008, Q-spec-F05-01).

##### 3.3.1.2.6 Locate Phrase in Written Script Text

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_ALTERNATE_006 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session has a loaded script <br>AND The rule index is ready<br>AND the dictionary contains the severity 2 term "tốt nhất" |
| | When | The system receives the script text "Sản phẩm này tốt nhất, tốt nhất thị trường nhé!" from the pre-live scan for matching |
| | Then | The SW shall return two matches for the term "tốt nhất", one per occurrence<br>The SW shall report severity 2 and the replacement "được nhiều khách yêu thích" in each match<br>The SW shall report the positions 13 to 21 and 23 to 31 on the original text, which keeps its capital letters and punctuation |
| Input Data | State | Session state = Any (outside LIVE)<br>Rule index state = Ready |
| | Audio | Any |
| | UI | Any |
| | Data | Written script text with 1 capital letter, 1 comma and 1 exclamation mark; term "tốt nhất": severity 2, 2 syllables, replacement "được nhiều khách yêu thích" |
| Output Data | State | Match result = 2 matches |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the pre-live scan marks the text) |
| | Data | Match list = [term "tốt nhất", severity 2, basis exact, matched text "tốt nhất", start 13, end 21, replacement "được nhiều khách yêu thích"; term "tốt nhất", severity 2, basis exact, matched text "tốt nhất", start 23, end 31, replacement "được nhiều khách yêu thích"] |
| Acceptance Criteria | | 1. The SW shall return exactly 2 matches for the text, one for each occurrence.<br>2. The positions shall be start 13 / end 21 and start 23 / end 31 counted on the original text including punctuation and capital letters.<br>3. The same text shall produce identical matches (term, severity, basis, matched text, positions) for the pre-live scan, the server output filter and the Live Mode call (3 callers, 0 differences). |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — chạy cùng hợp đồng hành vi trong Edge Function phía server chưa được xác minh (Q-spec-F05-05) |
| Source reference | | FR-PRE-001: quét trên thiết bị, engine dùng chung với Guardian (BR-006)<br>FR-PRE-002: đánh dấu theo mức độ tại chỗ khớp<br>FR-AI-003: server chạy bộ lọc từ điển (cùng engine BR-006)<br>Phụ lục A: "tốt nhất" severity 2, thay thế "được nhiều khách yêu thích" |
| Interfaces | | IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q10): "Cùng engine BR-006" phía server: Edge Function chạy môi trường khác Kotlin, nên giả định hợp đồng hành vi này được kiểm bằng cùng một bộ test chuẩn (conformance) ở cả hai nơi; ngôn ngữ cài đặt phía server chưa quyết (ASSUMPTION A-F05-029, Q-spec-F05-05).

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 One-Syllable Term Matches Exactly Only

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the one-syllable term "fake" |
| | When | The system receives the ASR partial result "hàng feik này đẹp lắm" containing a near-miss of "fake" for matching |
| | Then | The SW shall return an empty match list |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "hàng feik này đẹp lắm" |
| | UI | Any |
| | Data | Term "fake": 1 syllable; near-miss "feik" differs from "fake" |
| Output Data | State | Match result = 0 matches |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI; the caller shows no alert) |
| | Data | Match list = [] |
| Acceptance Criteria | | 1. The SW shall return 0 matches for the near-miss "feik".<br>2. The text "hàng fake này đẹp lắm" shall return exactly 1 match whose basis is "exact".<br>3. The SW shall not apply the unaccented comparison or the fuzzy comparison to a term of 1 syllable (0 matches from either comparison). |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cụm 1 âm tiết chỉ so khớp chính xác |
| Source reference | | BR-007: cụm 1 âm tiết (vd "fake") chỉ khớp chính xác<br>BR-007: fuzzy sai 1 âm tiết chỉ cho cụm ≥4 âm tiết (G5: 75% ký tự ở 4 ký tự cho phép sai 1 ký tự gây báo nhầm) |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

##### 3.3.1.3.2 Two-Syllable Term Rejects Unaccented and Tone-Different Input

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "chuyển khoản" |
| | When | The system receives the ASR partial result "mình chuyen khoan nhé" without diacritics for matching |
| | Then | The SW shall return an empty match list |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "mình chuyen khoan nhé" |
| | UI | Any |
| | Data | Term "chuyển khoản": severity 3, 2 syllables (fewer than 3, so the unaccented comparison is not allowed), replacement "bấm giỏ hàng để đặt" |
| Output Data | State | Match result = 0 matches |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI; the caller shows no alert) |
| | Data | Match list = [] |
| Acceptance Criteria | | 1. The SW shall return 0 matches for the unaccented text "chuyen khoan" (2 syllables, fewer than 3).<br>2. The SW shall return 0 matches for the text "chuyền khoản", in which only the tone mark of the first syllable differs.<br>3. The text "mình chuyển khoản nhé" shall return exactly 1 match whose basis is "exact". |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng 3 âm tiết là phép so độ dài |
| Source reference | | BR-007: khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết<br>Phụ lục A: "chuyển khoản" severity 3, thay thế "bấm giỏ hàng để đặt" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

##### 3.3.1.3.3 Three-Syllable Fuzzy-Mode Term Rejects a Wrong Syllable

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the severity 3 term "trị dứt điểm" with match mode "fuzzy" |
| | When | The system receives the ASR partial result "mình dùng trị dứt điểu cho da" for matching |
| | Then | The SW shall return an empty match list |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "mình dùng trị dứt điểu cho da" (1 of the 3 syllables is wrong: "điểu" for "điểm") |
| | UI | Any |
| | Data | Term "trị dứt điểm": 3 syllables (fewer than 4, so the fuzzy comparison is not allowed), match mode "fuzzy" |
| Output Data | State | Match result = 0 matches |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI; the caller shows no alert) |
| | Data | Match list = [] |
| Acceptance Criteria | | 1. The SW shall return 0 matches when 1 of the 3 syllables of a term of 3 syllables is wrong.<br>2. The same wrong-syllable input on a fuzzy-mode term of 4 syllables shall return 1 match (see LD_PhraseMatch_UC_001_SC_ALTERNATE_003). |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready; LD_PhraseMatch_UC_001_SC_ALTERNATE_003 (Data) — The fuzzy comparison accepts 1 wrong syllable for a term of 4 syllables |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng 4 âm tiết là phép so độ dài |
| Source reference | | BR-007: fuzzy (sai 1 âm tiết) chỉ áp dụng cho cụm ≥4 âm tiết<br>BR-006: (4) so khớp theo âm tiết |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

#### 3.3.1.4 Exception Scenario
##### 3.3.1.4.1 Reject a Match Request While the Rule Index Is Not Ready

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND the effective rules of the session are still being loaded into the rule index |
| | When | The system receives a match request for the text "mình dùng trị dứt điểm cho da" |
| | Then | The SW shall return the status "index not ready"<br>The SW shall return an empty match list |
| Input Data | State | Session state = PRECHECK<br>Rule index state = Loading |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Text "mình dùng trị dứt điểm cho da" |
| Output Data | State | Match result = Rejected (status "index not ready")<br>Rule index state = Loading |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Match list = [] |
| Acceptance Criteria | | 1. The SW shall return the status "index not ready" within 50 ms (p95).<br>2. The SW shall return 0 matches and shall not match against a partially loaded index.<br>3. The same request sent after the rule index state becomes Ready shall return 1 match. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index becomes ready after loading; LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — kiểm tra cờ trạng thái của chỉ mục trước khi tra cứu |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>BR-006: (4) tìm cụm theo âm tiết trên trie |
| Interfaces | | IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q11): SRS nguồn không nêu hành vi khi chỉ mục chưa sẵn sàng. Giả định: TextMatcher trả trạng thái "index not ready" và không khớp trên chỉ mục nạp dở; trong luồng chuẩn trạng thái LIVE chỉ đạt sau khi chỉ mục đã sẵn sàng (ASSUMPTION A-F05-030).


### 3.3.2 PhraseMatch – Prepare Rule Index for a Session
ID: LD_PhraseMatch_UC_002<br>
Description: The SW shall load the effective rules of a session into an in-memory rule index before the session enters LIVE, so that every later lookup needs no disk access and no network access.

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Load Effective Rules into the Rule Index

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state |
| | When | The system receives the effective rules of the session, 300 banned terms and 3 mandatory phrases, for indexing |
| | Then | The SW shall load the 300 terms with their variants and their allowlist contexts into the rule index<br>The SW shall set the rule index state to Ready before the session state changes to LIVE<br>The SW shall answer every later lookup without disk access and without network access |
| Input Data | State | Session state = PRECHECK<br>Rule index state = Not ready |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Effective rules: 300 banned terms (the size of the MVP seed) with their variants and allowlist contexts, and 3 mandatory phrases |
| Output Data | State | Rule index state = Ready |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Rule index holds 300 terms, their variants and their allowlist contexts in memory; mandatory phrases are available for the coverage measurement |
| Acceptance Criteria | | 1. The rule index state shall become Ready within 1 second after the 300 terms are received.<br>2. The rule index state shall be Ready before the session state changes to LIVE (0 lookups served in LIVE with a rule index that is not ready).<br>3. After the state is Ready, each lookup shall perform 0 disk reads and 0 network requests, including with the device offline.<br>4. The heap memory held by the loaded rule index shall be 10 MB or less. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — The effective rules of the session are resolved; LD_NFR_RESOURCE_151 (NFR-Resource) — rule index within 10 MB for up to 1,500 rules |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — nạp 300 mục vào cấu trúc tìm kiếm trong bộ nhớ trước khi vào LIVE là thao tác một lần, theo nguyên tắc nạp từ điển vào RAM của PD-07 |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>BR-006: (4) tìm cụm theo âm tiết trên trie<br>AC-ACC-001: tắt mạng và mở Live Mode thì phiên chạy đầy đủ guardian<br>FR-SES-001: nạp từ điển theo nền tảng × ngành × loại phiên (BR-001)<br>Phụ lục E: chỉ mục trie trong bộ nhớ; §11.2: seed ≥300 mục có nguồn |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q12): Thời gian nạp chỉ mục ≤1 giây cho 300 mục là giả định, SRS nguồn không nêu; đo lại khi có thiết bị thật (ASSUMPTION A-F05-022).

⚠️ Not yet confirmed (Q26): Giới hạn 10 MB bộ nhớ heap cho chỉ mục (tối đa 1.500 mục luật, gấp 5 lần seed ≥300 mục) là giả định; SRS nguồn không nêu ngân sách RAM; đo lại khi có thiết bị thật (ASSUMPTION A-F05-021).

#### 3.3.2.2 Alternate Scenario
None. Chỉ có một đường nạp thành công (nạp trọn bộ luật hiệu lực của phiên trước khi vào LIVE); bản từ điển mới áp dụng từ phiên kế tiếp theo FR-DICT-002 là hành vi của DictionarySync và chỉ đổi dữ liệu đầu vào của đúng scenario này.

#### 3.3.2.3 Edge Scenario
##### 3.3.2.3.1 Load an Empty Effective Rule Set

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state |
| | When | The system receives an effective rule set of 0 banned terms and 0 mandatory phrases for indexing |
| | Then | The SW shall set the rule index state to Ready with 0 terms<br>The SW shall return an empty match list for every later lookup |
| Input Data | State | Session state = PRECHECK<br>Rule index state = Not ready |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Effective rules: 0 banned terms, 0 mandatory phrases |
| Output Data | State | Rule index state = Ready (0 terms) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Rule index holds 0 terms; a lookup of the text "mình dùng trị dứt điểm cho da" returns 0 matches |
| Acceptance Criteria | | 1. The rule index state shall become Ready within 1 second after the empty set is received.<br>2. A lookup of any text shall return 0 matches and 0 errors. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tập rỗng là trường hợp biên của việc nạp chỉ mục |
| Source reference | | FR-LIVE-005: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>BR-001: luật hiệu lực có thể không có mục nào thỏa điều kiện |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

#### 3.3.2.4 Exception Scenario
None. Đã rà lần lượt: phần mềm (mọi tập luật hợp lệ, kể cả rỗng, đều nạp được; mục luật sai dữ liệu bị loại ở LD_EffectiveRules_UC_001_SC_EXCEPTION_001 trước khi tới bước nạp), trạng thái phiên (PRECHECK là trạng thái duy nhất nạp chỉ mục), dịch vụ ngoài (không dùng mạng hay ASR), phần cứng (không dùng micro, loa, pin, nhiệt). Hành vi khi có yêu cầu khớp lúc chỉ mục chưa sẵn sàng ở LD_PhraseMatch_UC_001_SC_EXCEPTION_001.

### 3.3.3 PhraseMatch – Measure Mandatory Phrase Coverage
ID: LD_PhraseMatch_UC_003<br>
Description: The SW shall return, for an input text and a mandatory phrase of the effective rules, the number of syllables of the phrase found in order in the text, the length of the phrase and their ratio, so that the caller can apply the 80% syllable threshold of FR-LIVE-007.

#### 3.3.3.1 Main Scenario
##### 3.3.3.1.1 Report the Coverage Ratio of a Mandatory Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the TPBVSK mandatory phrase |
| | When | The system receives the ASR partial result "thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc" for coverage measurement |
| | Then | The SW shall report 15 matched syllables out of the 17 syllables of the mandatory phrase<br>The SW shall report the coverage ratio 88.2%<br>The SW shall leave the decision on the 80% threshold to the caller |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc" (15 syllables; the last 2 syllables "chữa bệnh" are missing) |
| | UI | Any |
| | Data | Mandatory phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (17 syllables) |
| Output Data | State | Coverage result = Produced |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Coverage = [phrase "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh", matched syllables 15, phrase length 17, ratio 88.2%] |
| Acceptance Criteria | | 1. The SW shall report matched syllables 15 and phrase length 17 for the input text.<br>2. The reported ratio shall be 15 / 17 = 88.2% (rounded to 0.1%).<br>3. The SW shall return the ratio without deciding whether it reaches 80%.<br>4. The call shall complete within 50 ms (p95) on each of the 5 reference devices. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready; LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — đếm âm tiết của câu bắt buộc tìm thấy theo thứ tự trong văn bản ASR |
| Source reference | | FR-LIVE-007: ASR chưa ghi nhận câu đó (khớp ≥80% âm tiết) trong 15 phút gần nhất<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"<br>BR-006: (2) tách âm tiết, giữ dạng có dấu và không dấu<br>Phụ lục B: câu bắt buộc TPBVSK mẫu |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q13): BR-006 không định nghĩa cách tính "khớp ≥80% âm tiết" của FR-LIVE-007. Giả định: tỷ lệ độ phủ = số âm tiết của câu được tìm thấy theo đúng thứ tự trong một đoạn liền của văn bản dài tối đa 2 lần độ dài câu, mỗi âm tiết của câu chỉ tính một lần, một âm tiết tính là khớp khi dạng có dấu hoặc dạng không dấu bằng nhau; ngưỡng 80% do bên gọi áp (ASSUMPTION A-F05-026, Q-spec-F05-10).

#### 3.3.3.2 Alternate Scenario
##### 3.3.3.2.1 Report Full Coverage for an Unaccented Phrase

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the TPBVSK mandatory phrase |
| | When | The system receives the ASR final result "thuc pham nay khong phai la thuoc va khong co tac dung thay the thuoc chua benh" without diacritics for coverage measurement |
| | Then | The SW shall report 17 matched syllables out of the 17 syllables of the mandatory phrase<br>The SW shall report the coverage ratio 100%<br>The SW shall count each unaccented syllable as matched through its unaccented form |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR final text = the 17 syllables of the phrase written without diacritics |
| | UI | Any |
| | Data | Mandatory phrase of 17 syllables (at least 3, so the unaccented comparison is allowed) |
| Output Data | State | Coverage result = Produced |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Coverage = [matched syllables 17, phrase length 17, ratio 100%] |
| Acceptance Criteria | | 1. The SW shall report matched syllables 17 and phrase length 17.<br>2. The reported ratio shall be 100%.<br>3. The SW shall report the same ratio for the text with diacritics and for the same text without diacritics (2 inputs, 0 differences). |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_003_SC_MAIN_001 (Data) — The coverage of a mandatory phrase is reported as matched syllables, phrase length and ratio |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — chưa xác minh engine ASR tiếng Việt nào trả văn bản không dấu; hành vi đo độ phủ không phụ thuộc điều này (Q-beh-F05-01) |
| Source reference | | BR-006: (2) mỗi âm tiết giữ cả dạng có dấu và không dấu<br>BR-007: khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết<br>FR-LIVE-007: khớp ≥80% âm tiết |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

#### 3.3.3.3 Edge Scenario
##### 3.3.3.3.1 Report a Ratio Just Below 80 Percent

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PhraseMatch_UC_003_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The rule index is ready<br>AND the dictionary contains the TPBVSK mandatory phrase |
| | When | The system receives the ASR partial result "thực phẩm này không phải là thuốc và không có tác dụng thay" for coverage measurement |
| | Then | The SW shall report 13 matched syllables out of the 17 syllables of the mandatory phrase<br>The SW shall report the coverage ratio 76.5% |
| Input Data | State | Session state = LIVE<br>Rule index state = Ready |
| | Audio | ASR partial text = "thực phẩm này không phải là thuốc và không có tác dụng thay" (13 syllables) |
| | UI | Any |
| | Data | Mandatory phrase of 17 syllables; 80% of 17 syllables = 13.6 syllables, so 14 syllables are needed |
| Output Data | State | Coverage result = Produced |
| | Audio | No audio is stored; the microphone remains active |
| | UI | Any (TextMatcher has no UI) |
| | Data | Coverage = [matched syllables 13, phrase length 17, ratio 76.5%] |
| Acceptance Criteria | | 1. The SW shall report matched syllables 13 and phrase length 17.<br>2. The reported ratio shall be 13 / 17 = 76.5% (rounded to 0.1%), which is below 80%.<br>3. The same text extended by 1 syllable ("thế") shall report 14 / 17 = 82.4%, which is at least 80%. |
| Verification | | Test |
| Dependency | | LD_PhraseMatch_UC_003_SC_MAIN_001 (Data) — The coverage of a mandatory phrase is reported as matched syllables, phrase length and ratio |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép chia số âm tiết khớp cho độ dài câu |
| Source reference | | FR-LIVE-007: khớp ≥80% âm tiết trong 15 phút gần nhất<br>BR-008: câu bắt buộc TPBVSK "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| Interfaces | | IF-ASR-TEXT, IF-MATCH-REQUEST, IF-MATCH-RESULT |

#### 3.3.3.4 Exception Scenario
None. Đã rà lần lượt: phần mềm (mọi văn bản đầu vào, kể cả rỗng, cho tỷ lệ xác định từ 0% đến 100%), trạng thái phiên (chỉ bên gọi quyết định khi nào đo; chỉ mục chưa sẵn sàng đã được xử lý ở LD_PhraseMatch_UC_001_SC_EXCEPTION_001), dịch vụ ngoài (không dùng ASR trực tiếp, mạng, Supabase, Play Billing, tai nghe BT) và phần cứng (không dùng micro, loa, pin, nhiệt).


## 3.4 ScriptAlign
Description: Căn chỉnh giọng nói với kịch bản cho teleprompter: so N=12 âm tiết ASR gần nhất với cửa sổ 2 câu của kịch bản, tính điểm khớp có dấu 1, khớp không dấu 0,7, sai −0,5, và đưa con trỏ đọc tiến tới vị trí người nói vừa đọc tới. Con trỏ chỉ tiến, trừ khi người dùng lùi (BR-006 bước 3). Cuộn màn hình, Smart Pause theo thời gian và fallback WPM thuộc LiveTeleprompter; TextMatcher chỉ trả vị trí con trỏ, điểm, số âm tiết khớp liên tiếp và câu vừa hoàn tất. Các scenario dùng cùng một kịch bản minh họa trung tính (không phải nội dung từ điển): câu 1 "Chào mọi người đã vào phòng live của mình" (9 âm tiết), câu 2 "Hôm nay mình giới thiệu sản phẩm mới" (8 âm tiết), câu 3 "Sản phẩm này có 3 điểm nổi bật" (8 âm tiết).

### 3.4.1 ScriptAlign – Track Reading Position from Speech
ID: LD_ScriptAlign_UC_001<br>
Description: The SW shall align the 12 most recent ASR syllables with a window of 2 script sentences, shall move the reading pointer forward to the position the speaker has reached, and shall report the pointer, the alignment score, the longest run of consecutive matched syllables and the sentence that has been completed.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Advance the Pointer on an Accented Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND The reading pointer is at the start of the script |
| | When | The system receives the ASR partial result "chào mọi người đã vào" for alignment |
| | Then | The SW shall move the reading pointer to sentence 1 after 5 syllables read<br>The SW shall report the alignment score 5.0<br>The SW shall report 5 consecutive matched syllables<br>The SW shall report no completed sentence |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 0 syllables read |
| | Audio | ASR partial text = "chào mọi người đã vào" (5 syllables, all with the same diacritics as the script) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Script of 3 sentences (9, 8 and 8 syllables); alignment window = sentences 1 and 2 |
| Output Data | State | Reading pointer = sentence 1, 5 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides the scrolling) |
| | Data | Alignment result = [pointer sentence 1 / 5 syllables read, score 5.0, consecutive matched run 5, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall advance by 5 syllables, to sentence 1 with 5 syllables read.<br>2. The alignment score shall be 5.0 (5 accented matches of 1 point each).<br>3. The reported run of consecutive matched syllables shall be 5.<br>4. The pointer shall not move beyond the last matched script syllable (0 syllables beyond).<br>5. The call shall complete within 50 ms (p95) on each of the 5 reference devices. |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — căn chỉnh cục bộ trên tối đa 12 âm tiết ASR và 2 câu kịch bản là bài toán nhỏ, chạy được trong bộ nhớ |
| Source reference | | BR-006: (3) căn chỉnh cục bộ giữa N=12 âm tiết ASR gần nhất và cửa sổ 2 câu kế tiếp; điểm khớp có dấu 1, không dấu 0,7, sai −0,5; con trỏ chỉ tiến<br>FR-LIVE-002: partial result từ ASR được đưa vào bộ căn chỉnh (BR-006)<br>AC-LIVE-002: ≥90% câu được cuộn đúng và không cuộn vượt quá 1 câu |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

⚠️ Not yet confirmed (Q14): "Cửa sổ 2 câu kế tiếp" được hiểu là 2 câu bắt đầu từ câu chứa con trỏ (phần chưa đọc của câu hiện tại và câu liền sau); khi kịch bản còn dưới 2 câu thì cửa sổ ngắn hơn (ASSUMPTION A-F05-009, Q-spec-F05-04).

⚠️ Not yet confirmed (Q15): SRS nguồn chỉ nêu trọng số điểm, không nêu điều kiện để chấp nhận một căn chỉnh. Giả định: căn chỉnh chỉ được chấp nhận (con trỏ mới được di chuyển) khi chứa ít nhất 3 âm tiết khớp liên tiếp, theo "Khớp lại ≥3 âm tiết liên tiếp" của FR-LIVE-003; điểm dùng để chọn căn chỉnh tốt nhất và luôn được báo cáo. Con trỏ được hiểu là (câu, số âm tiết đã đọc trong câu), đặt ngay sau âm tiết kịch bản khớp cuối cùng của căn chỉnh tốt nhất (ASSUMPTION A-F05-010, Q-spec-F05-04).

Business Rule: Con trỏ được giữ nguyên giữa các lần gọi (kể cả khi live-engine tạm dừng gọi do FALLBACK, PAUSED_INTERRUPTED hoặc popup panic đóng lại, FR-LIVE-011), nên lần căn chỉnh kế tiếp tiếp tục từ đúng vị trí đó.

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Advance the Pointer on an Unaccented Match

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND The reading pointer is at the start of the script |
| | When | The system receives the ASR partial result "chao moi nguoi da vao" without diacritics for alignment |
| | Then | The SW shall move the reading pointer to sentence 1 after 5 syllables read<br>The SW shall report the alignment score 3.5<br>The SW shall report 5 consecutive matched syllables |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 0 syllables read |
| | Audio | ASR partial text = "chao moi nguoi da vao" (5 syllables without diacritics) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Script of 3 sentences; each ASR syllable equals a script syllable only through its unaccented form |
| Output Data | State | Reading pointer = sentence 1, 5 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Alignment result = [pointer sentence 1 / 5 syllables read, score 3.5, consecutive matched run 5, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall advance by 5 syllables, to sentence 1 with 5 syllables read.<br>2. The alignment score shall be 3.5 (5 unaccented matches of 0.7 point each).<br>3. The reported run of consecutive matched syllables shall be 5. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — chưa xác minh engine ASR tiếng Việt nào trả văn bản không dấu; điểm 0,7 cho phép bám theo kể cả khi có (Q-beh-F05-01) |
| Source reference | | BR-006: (3) điểm khớp không dấu = 0,7; (2) mỗi âm tiết giữ cả dạng có dấu và không dấu |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.1.2.2 Move the Pointer Into the Next Sentence When the Speaker Skips Ahead

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives the ASR partial result "hôm nay mình giới thiệu" for alignment |
| | Then | The SW shall move the reading pointer to sentence 2 after 5 syllables read<br>The SW shall report the alignment score 5.0<br>The SW shall report sentence 1 as completed |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 5 syllables read (4 syllables of sentence 1 remain unread) |
| | Audio | ASR partial text = "hôm nay mình giới thiệu" (5 syllables of sentence 2) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = the unread part of sentence 1 and sentence 2 |
| Output Data | State | Reading pointer = sentence 2, 5 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides the scrolling) |
| | Data | Alignment result = [pointer sentence 2 / 5 syllables read, score 5.0, consecutive matched run 5, completed sentence 1] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 2 with 5 syllables read.<br>2. The alignment score shall be 5.0.<br>3. The SW shall report sentence 1 as the completed sentence, with its 4 unread syllables skipped.<br>4. The pointer shall move forward by at most 1 sentence beyond the sentence it was in (sentence 1 to sentence 2). |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — Reading pointer = sentence 1 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cửa sổ 2 câu cho phép nhận ra người nói nhảy sang câu kế |
| Source reference | | BR-006: (3) căn chỉnh với cửa sổ 2 câu kế tiếp; con trỏ chỉ tiến<br>FR-LIVE-002: khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc<br>AC-LIVE-002: không cuộn vượt quá 1 câu |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.1.2.3 Keep the Pointer When the Speech Is Off-Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives the ASR partial result "dạ bạn ơi mình xin trả lời" for alignment |
| | Then | The SW shall keep the reading pointer in sentence 1 after 5 syllables read<br>The SW shall report that the text is not aligned, with 1 consecutive matched syllable below the minimum of 3<br>The SW shall report the best alignment score 1.0 |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 5 syllables read |
| | Audio | ASR partial text = "dạ bạn ơi mình xin trả lời" (7 syllables; only "mình" also occurs in the window) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = the unread part of sentence 1 and sentence 2; minimum run of consecutive matched syllables = 3 |
| Output Data | State | Reading pointer = sentence 1, 5 syllables read (not moved) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides whether to pause) |
| | Data | Alignment result = [not aligned, best score 1.0, consecutive matched run 1, minimum run 3, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall move by 0 syllables.<br>2. The reported run of consecutive matched syllables shall be 1, which is below the minimum run of 3.<br>3. The SW shall report the best alignment score 1.0 (1 accented match). |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — Reading pointer = sentence 1 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số âm tiết khớp liên tiếp thấp hơn ngưỡng nên không có căn chỉnh |
| Source reference | | FR-LIVE-003: dừng cuộn khi ≥3 giây không có token khớp kịch bản, kể cả khi vẫn có tiếng nói (người bán đang trả lời bình luận)<br>BR-006: (3) điểm sai = −0,5; con trỏ chỉ tiến |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

Business Rule: Bộ đếm 3 giây của Smart Pause và việc dừng/tiếp tục cuộn thuộc LiveTeleprompter (FR-LIVE-003); TextMatcher chỉ báo "không căn chỉnh được" và số âm tiết khớp liên tiếp cho từng lần gọi.

##### 3.4.1.2.4 Match a Script Number Spoken as a Word

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is at the start of sentence 3 |
| | When | The system receives the ASR partial result "sản phẩm này có ba điểm" for alignment |
| | Then | The SW shall treat the script token "3" and the spoken word "ba" as the same syllable<br>The SW shall move the reading pointer to sentence 3 after 6 syllables read<br>The SW shall report the alignment score 6.0 |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 3, 0 syllables read |
| | Audio | ASR partial text = "sản phẩm này có ba điểm" (6 syllables, the number spoken as the word "ba") |
| | UI | Screen = S10 (Live Mode) |
| | Data | Sentence 3 is the last sentence, so the alignment window holds only sentence 3 (8 syllables, 1 of them the digit "3") |
| Output Data | State | Reading pointer = sentence 3, 6 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides the scrolling) |
| | Data | Alignment result = [pointer sentence 3 / 6 syllables read, score 6.0, consecutive matched run 6, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 3 with 6 syllables read.<br>2. The alignment score shall be 6.0, including 1 point for the digit token "3" matched by the word "ba".<br>3. The alignment window shall hold 1 sentence because fewer than 2 sentences remain. |
| Verification | | Test |
| Dependency | | LD_TextNormalize_UC_001_SC_ALTERNATE_001 (Data) — The digit form and the word form of a number are both kept |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dạng chữ của số được giữ cùng dạng số khi chuẩn hóa kịch bản |
| Source reference | | BR-006: (1) đổi số sang chữ ("100" ↔ "một trăm", giữ cả hai dạng); (3) căn chỉnh với cửa sổ 2 câu kế tiếp<br>FR-LIVE-002: partial result từ ASR được đưa vào bộ căn chỉnh |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |


#### 3.4.1.3 Edge Scenario
##### 3.4.1.3.1 Complete a Sentence and Start the Next One

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives the ASR partial result "phòng live của mình" for alignment |
| | Then | The SW shall move the reading pointer to the start of sentence 2 (0 syllables read)<br>The SW shall report sentence 1 as completed<br>The SW shall report the alignment score 4.0<br>The SW shall report 4 consecutive matched syllables |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 5 syllables read (4 syllables of sentence 1 remain unread) |
| | Audio | ASR partial text = "phòng live của mình" (4 syllables, exactly the 4 unread syllables of sentence 1) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = the unread part of sentence 1 and sentence 2 |
| Output Data | State | Reading pointer = sentence 2, 0 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides the scrolling) |
| | Data | Alignment result = [pointer sentence 2 / 0 syllables read, score 4.0, consecutive matched run 4, completed sentence 1] |
| Acceptance Criteria | | 1. The reading pointer shall move to the start of sentence 2, 4 syllables after its previous position.<br>2. The SW shall report sentence 1 as the completed sentence in exactly 1 of 1 calls.<br>3. The alignment score shall be 4.0 and the run of consecutive matched syllables shall be 4. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — Reading pointer = sentence 1 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hoàn tất câu là so sánh vị trí con trỏ với độ dài câu |
| Source reference | | FR-LIVE-002: khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình)<br>BR-006: (3) căn chỉnh cục bộ với cửa sổ 2 câu kế tiếp |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

⚠️ Not yet confirmed (Q16): SRS nguồn không định nghĩa "khớp vượt hết câu hiện tại". Giả định: câu hoàn tất khi con trỏ đi qua âm tiết cuối của câu; khi đó con trỏ nằm ở đầu câu kế tiếp, và kết quả báo thêm câu vừa hoàn tất cùng độ dài lượt khớp liên tiếp dài nhất của căn chỉnh được chọn; khi con trỏ qua hết câu cuối thì trạng thái là "script finished" (ASSUMPTION A-F05-011, A-F05-012).

##### 3.4.1.3.2 Use Only the 12 Most Recent ASR Syllables

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND The reading pointer is at the start of the script |
| | When | The system receives the ASR partial result "chào mọi người dạ bạn ơi cảm ơn bạn hỏi xin trả lời nhé nha" for alignment |
| | Then | The SW shall keep the reading pointer at the start of sentence 1<br>The SW shall report that the text is not aligned<br>The SW shall report that 12 ASR syllables were used |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 0 syllables read |
| | Audio | ASR partial text of 15 syllables = 3 script syllables "chào mọi người" followed by 12 syllables that do not occur in the script |
| | UI | Screen = S10 (Live Mode) |
| | Data | Number of most recent ASR syllables used = 12; the 3 oldest syllables are outside this number |
| Output Data | State | Reading pointer = sentence 1, 0 syllables read (not moved) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Alignment result = [not aligned, best score 0.0, consecutive matched run 0, ASR syllables used 12, completed sentence none] |
| Acceptance Criteria | | 1. The SW shall use exactly the 12 most recent ASR syllables of the 15 received.<br>2. The reading pointer shall move by 0 syllables because the 3 oldest syllables "chào mọi người" are not used.<br>3. The best alignment score shall be 0.0 and the run of consecutive matched syllables shall be 0. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cắt 12 âm tiết cuối của chuỗi đã chuẩn hóa là phép lấy đuôi danh sách |
| Source reference | | BR-006: (3) căn chỉnh cục bộ giữa N=12 âm tiết ASR gần nhất và cửa sổ 2 câu kế tiếp |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.1.3.3 Reject an Alignment With Only 2 Consecutive Matched Syllables

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND The reading pointer is at the start of the script |
| | When | The system receives the ASR partial result "chào mọi" for alignment |
| | Then | The SW shall keep the reading pointer at the start of sentence 1<br>The SW shall report that the text is not aligned, with 2 consecutive matched syllables below the minimum of 3<br>The SW shall report the best alignment score 2.0 |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 0 syllables read |
| | Audio | ASR partial text = "chào mọi" (2 syllables, both matching the script) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Minimum run of consecutive matched syllables = 3 |
| Output Data | State | Reading pointer = sentence 1, 0 syllables read (not moved) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Alignment result = [not aligned, best score 2.0, consecutive matched run 2, minimum run 3, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall move by 0 syllables.<br>2. The reported run of consecutive matched syllables shall be 2, which is 1 below the minimum of 3.<br>3. The best alignment score shall be 2.0 (2 accented matches). |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_EDGE_005 (Data) — The same text extended by 1 syllable reaches the minimum run of 3 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng là phép so sánh số nguyên |
| Source reference | | FR-LIVE-003: khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục<br>BR-006: (3) điểm khớp có dấu = 1; con trỏ chỉ tiến |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.1.3.4 Not Move the Pointer Back When the Speaker Repeats Text Already Read

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives the ASR partial result "hôm nay mình" for alignment |
| | Then | The SW shall keep the reading pointer in sentence 2 after 5 syllables read<br>The SW shall report that the text is not aligned<br>The SW shall report the best alignment score 0.0 |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 2, 5 syllables read ("hôm nay mình giới thiệu" already read) |
| | Audio | ASR partial text = "hôm nay mình" (3 syllables that the speaker already read from sentence 2) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = the unread part of sentence 2 ("sản phẩm mới") and sentence 3 |
| Output Data | State | Reading pointer = sentence 2, 5 syllables read (not moved) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Alignment result = [not aligned, best score 0.0, consecutive matched run 0, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall move backward by 0 syllables, in 1 of 1 calls.<br>2. The best alignment score shall be 0.0 because the syllables already read are outside the alignment window.<br>3. The reading pointer shall stay in sentence 2 after 5 syllables read. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_ALTERNATE_002 (State) — Reading pointer = sentence 2 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cửa sổ căn chỉnh bắt đầu từ con trỏ nên phần đã đọc nằm ngoài cửa sổ |
| Source reference | | BR-006: (3) con trỏ chỉ tiến, trừ khi người dùng lùi<br>AC-LIVE-002: không cuộn vượt quá 1 câu |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

Business Rule: Việc đọc lại phần đã đọc (người bán nói lại câu vừa nói) không làm con trỏ lùi. Muốn lùi, người dùng phải yêu cầu rõ (xem LD_ScriptAlign_UC_002).

##### 3.4.1.3.5 Accept an Alignment With Exactly 3 Consecutive Matched Syllables

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is at the start of sentence 2 |
| | When | The system receives the ASR partial result "mình giới thiệu" for alignment |
| | Then | The SW shall move the reading pointer to sentence 2 after 5 syllables read<br>The SW shall report the alignment score 3.0<br>The SW shall report 3 consecutive matched syllables |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 2, 0 syllables read |
| | Audio | ASR partial text = "mình giới thiệu" (3 syllables; the speaker skipped "hôm nay") |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = sentence 2 and sentence 3; minimum run of consecutive matched syllables = 3 |
| Output Data | State | Reading pointer = sentence 2, 5 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides the scrolling) |
| | Data | Alignment result = [pointer sentence 2 / 5 syllables read, score 3.0, consecutive matched run 3, completed sentence none] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 2 with 5 syllables read, skipping the 2 syllables "hôm nay".<br>2. The reported run of consecutive matched syllables shall be 3, equal to the minimum of 3.<br>3. The alignment score shall be 3.0 (3 accented matches). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — căn chỉnh cục bộ cho phép bỏ qua phần đầu câu chưa đọc |
| Source reference | | FR-LIVE-003: khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục<br>BR-006: (3) căn chỉnh cục bộ; điểm khớp có dấu = 1 |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.1.3.6 Report That the Script Is Finished

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EDGE_006 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is at the end of sentence 3, the last sentence of the script |
| | When | The system receives the ASR partial result "sản phẩm này có" for alignment |
| | Then | The SW shall keep the reading pointer at the end of sentence 3<br>The SW shall return the status "script finished"<br>The SW shall report no completed sentence |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 3, 8 syllables read (0 unread syllables in the script) |
| | Audio | ASR partial text = "sản phẩm này có" (4 syllables) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = empty (no unread syllable remains) |
| Output Data | State | Reading pointer = sentence 3, 8 syllables read (not moved) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter decides what to show at the end of the script) |
| | Data | Alignment result = [status "script finished", consecutive matched run 0, completed sentence none] |
| Acceptance Criteria | | 1. The SW shall return the status "script finished" in 1 of 1 calls.<br>2. The reading pointer shall move by 0 syllables.<br>3. The call shall complete within 50 ms (p95). |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cửa sổ rỗng nên không có gì để căn chỉnh |
| Source reference | | BR-006: (3) căn chỉnh với cửa sổ 2 câu kế tiếp; con trỏ chỉ tiến |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

#### 3.4.1.4 Exception Scenario
##### 3.4.1.4.1 Reject an Alignment Request When the Session Has No Script

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND the session has no script sentence (0 sentences) |
| | When | The system receives the ASR partial result "chào mọi người đã vào" for alignment |
| | Then | The SW shall return the status "no script"<br>The SW shall report no reading pointer<br>The SW shall report the alignment score 0.0 |
| Input Data | State | Session state = LIVE<br>Script = 0 sentences |
| | Audio | ASR partial text = "chào mọi người đã vào" (5 syllables) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Alignment window = empty |
| Output Data | State | Session state = LIVE (unchanged)<br>Alignment result = Rejected (status "no script") |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Alignment result = [status "no script", no pointer, score 0.0] |
| Acceptance Criteria | | 1. The SW shall return the status "no script" in 1 of 1 calls.<br>2. The SW shall report 0 matched syllables and the alignment score 0.0.<br>3. The call shall complete within 50 ms (p95), and the phrase matching of the same ASR text shall not be affected. |
| Verification | | Test |
| Dependency | | LD_NFR_PERFORMANCE_151 (NFR-Timing) — each matcher call within 50 ms (p95) |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — kiểm tra số câu của kịch bản trước khi căn chỉnh |
| Source reference | | BR-006: (3) căn chỉnh giữa âm tiết ASR và cửa sổ 2 câu của kịch bản |
| Interfaces | | IF-ASR-TEXT, IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

⚠️ Not yet confirmed (Q16): SRS nguồn không nêu việc bắt đầu Live khi kịch bản rỗng. Giả định: TextMatcher trả trạng thái "no script" và guardian vẫn kiểm cụm cấm trên cùng văn bản ASR, vì hai việc độc lập nhau (ASSUMPTION A-F05-011).

### 3.4.2 ScriptAlign – Reposition Reading Pointer on User Request
ID: LD_ScriptAlign_UC_002<br>
Description: The SW shall move the reading pointer one sentence backward or forward when the live-engine forwards a user request, and shall keep the pointer within the first and the last sentence of the script.

#### 3.4.2.1 Main Scenario
##### 3.4.2.1.1 Move the Pointer Back One Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 2 after 5 syllables read |
| | When | The system receives a reposition request "back one sentence" |
| | Then | The SW shall move the reading pointer to the start of sentence 1<br>The SW shall report the pointer as moved backward by user request |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 2, 5 syllables read |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); the user taps the upper half of the screen or presses the "previous" media key |
| | Data | Reposition request = back one sentence |
| Output Data | State | Reading pointer = sentence 1, 0 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter scrolls to the new pointer) |
| | Data | Reposition result = [pointer sentence 1 / 0 syllables read, moved backward by user request] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 1 with 0 syllables read, 1 sentence backward.<br>2. The reposition shall be the only operation that moves the pointer backward (0 backward moves from alignment calls).<br>3. The next ASR partial result "chào mọi người" shall move the pointer to sentence 1 after 3 syllables read with the alignment score 3.0. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_ALTERNATE_002 (State) — Reading pointer = sentence 2 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dịch chuyển con trỏ theo chỉ số câu là phép toán trên số nguyên |
| Source reference | | BR-006: (3) con trỏ chỉ tiến, trừ khi người dùng lùi<br>FR-LIVE-004: chạm nửa trên/dưới màn hình để lùi/tiến một câu<br>FR-LIVE-012: phím next/prev của tai nghe hoặc remote BT tiến/lùi câu |
| Interfaces | | IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

⚠️ Not yet confirmed (Q17): "Lùi một câu" được hiểu là đưa con trỏ về đầu câu liền trước; khi con trỏ đang ở câu 1 thì về đầu câu 1. "Tiến một câu" là đưa con trỏ tới đầu câu kế tiếp. Cử chỉ chạm và phím media thuộc LiveTeleprompter, TextMatcher chỉ nhận yêu cầu đã dịch sang lùi/tiến (ASSUMPTION A-F05-013).

#### 3.4.2.2 Alternate Scenario
##### 3.4.2.2.1 Move the Pointer Forward One Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 1 after 5 syllables read |
| | When | The system receives a reposition request "forward one sentence" |
| | Then | The SW shall move the reading pointer to the start of sentence 2<br>The SW shall report sentence 1 as completed |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 5 syllables read |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); the user taps the lower half of the screen or presses the "next" media key |
| | Data | Reposition request = forward one sentence |
| Output Data | State | Reading pointer = sentence 2, 0 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI; the teleprompter scrolls to the new pointer) |
| | Data | Reposition result = [pointer sentence 2 / 0 syllables read, moved forward by user request, completed sentence 1] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 2 with 0 syllables read, 1 sentence forward.<br>2. The SW shall report sentence 1 as completed, with its 4 unread syllables skipped.<br>3. The next ASR partial result "hôm nay mình" shall move the pointer to sentence 2 after 3 syllables read. |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_MAIN_001 (State) — Reading pointer = sentence 1 with 5 syllables read |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — dịch chuyển con trỏ theo chỉ số câu là phép toán trên số nguyên |
| Source reference | | BR-006: (3) con trỏ chỉ tiến<br>FR-LIVE-004: chạm nửa trên/dưới màn hình để lùi/tiến một câu<br>FR-LIVE-012: phím next/prev của tai nghe hoặc remote BT tiến/lùi câu |
| Interfaces | | IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

#### 3.4.2.3 Edge Scenario
##### 3.4.2.3.1 Stay at the Start of the Script When Moving Back From the First Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 1 after 3 syllables read |
| | When | The system receives a reposition request "back one sentence" |
| | Then | The SW shall move the reading pointer to the start of sentence 1<br>The SW shall report the pointer as moved backward by user request |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 1, 3 syllables read |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Reposition request = back one sentence; no sentence precedes sentence 1 |
| Output Data | State | Reading pointer = sentence 1, 0 syllables read |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Reposition result = [pointer sentence 1 / 0 syllables read, moved backward by user request] |
| Acceptance Criteria | | 1. The reading pointer shall stay in sentence 1 and shall move to 0 syllables read, 3 syllables backward.<br>2. The sentence index of the pointer shall not become lower than 1 (0 requests produce an index below 1).<br>3. The SW shall not return an error for this request. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ số câu được cắt về giới hạn của kịch bản |
| Source reference | | BR-006: (3) con trỏ chỉ tiến, trừ khi người dùng lùi<br>FR-LIVE-004: chạm nửa trên/dưới màn hình để lùi/tiến một câu |
| Interfaces | | IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

##### 3.4.2.3.2 Move to the End of the Script When Moving Forward From the Last Sentence

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_ScriptAlign_UC_002_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The session has a loaded script<br>AND the reading pointer is in sentence 3, the last sentence, after 2 syllables read |
| | When | The system receives a reposition request "forward one sentence" |
| | Then | The SW shall move the reading pointer to the end of sentence 3<br>The SW shall report sentence 3 as completed<br>The SW shall return the status "script finished" |
| Input Data | State | Session state = LIVE<br>Reading pointer = sentence 3, 2 syllables read |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) |
| | Data | Reposition request = forward one sentence; no sentence follows sentence 3 |
| Output Data | State | Reading pointer = sentence 3, 8 syllables read (end of the script) |
| | Audio | The microphone and the ASR are not affected; no audio is stored |
| | UI | Any (TextMatcher has no UI) |
| | Data | Reposition result = [pointer sentence 3 / 8 syllables read, moved forward by user request, completed sentence 3, status "script finished"] |
| Acceptance Criteria | | 1. The reading pointer shall move to sentence 3 with 8 syllables read, 6 syllables forward.<br>2. The sentence index of the pointer shall not become higher than 3, the number of sentences.<br>3. The SW shall return the status "script finished". |
| Verification | | Test |
| Dependency | | LD_ScriptAlign_UC_001_SC_EDGE_006 (State) — Reading pointer = end of sentence 3 gives the status "script finished" |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — chỉ số câu được cắt về giới hạn của kịch bản |
| Source reference | | BR-006: (3) con trỏ chỉ tiến<br>FR-LIVE-004: chạm nửa trên/dưới màn hình để lùi/tiến một câu |
| Interfaces | | IF-ALIGN-REQUEST, IF-ALIGN-RESULT |

#### 3.4.2.4 Exception Scenario
None. Đã rà lần lượt: phần mềm (mọi yêu cầu lùi/tiến đều trả con trỏ hợp lệ; vượt biên được cắt về đầu hoặc cuối kịch bản, xem EDGE_001 và EDGE_002 của UC này), trạng thái phiên (kịch bản rỗng đã xử lý ở LD_ScriptAlign_UC_001_SC_EXCEPTION_001), dịch vụ ngoài (không dùng ASR, mạng, Supabase, Play Billing, tai nghe BT; phím media do LiveTeleprompter dịch thành lùi/tiến trước khi gọi) và phần cứng (không dùng micro, loa, pin, nhiệt).


## 3.5 EffectiveRules
Description: Tính tập luật hiệu lực của một phiên từ các mục từ điển cục bộ (BR-001): lọc theo nền tảng, ngành hàng, loại phiên và `dict_version`, gộp các mục trùng cụm theo severity cao nhất, thu hẹp theo gói Free và loại các mục sai dữ liệu. Kết quả là đầu vào của chỉ mục tra cứu (LD_PhraseMatch_UC_002), của tiền kiểm và của bộ lọc server. Lưu trữ, đồng bộ và phát hành từ điển thuộc DictionarySync; nội dung từ điển không được tạo ở đây, các mục trong scenario chỉ là dữ liệu minh họa lấy từ Phụ lục A và B của SRS nguồn. Mọi scenario dùng chung một bộ mục minh họa (dict_version 12) nêu ở scenario chính. Từ PROP-01/C2 (phát hành P2), Feature này có thêm LD_EffectiveRules_UC_002: hợp nhất từ khóa riêng của người dùng vào luật hiệu lực đã tính ở LD_EffectiveRules_UC_001, mục riêng mang nhãn nguồn "từ do bạn thêm"; việc quản lý từ khóa riêng thuộc PersonalKeywords của AppSettings.

### 3.5.1 EffectiveRules – Resolve Effective Rule Set for a Session
ID: LD_EffectiveRules_UC_001<br>
Description: The SW shall calculate the effective rule set of a session from the dictionary rows by platform, category, session type and dictionary version, shall keep one row per duplicated phrase with the highest severity, shall narrow the set for the Free plan, and shall exclude and count the rows with invalid data.

#### 3.5.1.1 Main Scenario
##### 3.5.1.1.1 Resolve the Effective Rules for TikTok, TPBVSK and Sales

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds the 6 sample terms and the 3 sample mandatory phrases of dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall include the terms "trị dứt điểm", "chuyển khoản" and "tốt nhất" in the effective rules<br>The SW shall exclude the terms "hàng fake", "rẻ hơn Shopee" and "hết mụn sau 3 ngày" from the effective rules<br>The SW shall include the 2 mandatory phrases of category "tpbvsk" and of category all<br>The SW shall exclude the mandatory phrase of category "mỹ phẩm" |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the session-creation screen is the caller) |
| | Data | Sample terms (phrase; platform; category; severity; session types): <br>1. "trị dứt điểm"; all; "tpbvsk"; 3; null<br>2. "chuyển khoản"; tiktok; all; 3; null<br>3. "tốt nhất"; all; all; 2; ["sales"]<br>4. "hàng fake"; all; "thời trang"; 3; null<br>5. "rẻ hơn Shopee"; shopee; all; 2; null<br>6. "hết mụn sau 3 ngày"; tiktok; "mỹ phẩm"; 3; null<br>Sample mandatory phrases (phrase; platform; category): <br>A. "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"; all; "tpbvsk"<br>B. "Hiệu quả có thể khác nhau tùy cơ địa mỗi người"; all; "mỹ phẩm"<br>C. "Mọi người đặt hàng qua giỏ hàng trên sàn để được bảo vệ quyền lợi nhé"; all; all<br>All rows are present in dictionary version 12 and none is removed |
| Output Data | State | Effective rules of the session = calculated (3 terms, 2 mandatory phrases)<br>Session state = DRAFT (unchanged) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2; mandatory phrases: A and C; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 3 terms and 2 mandatory phrases.<br>2. Every term shall have platform "tiktok" or all and category "tpbvsk" or all, and every term shall have session types null or containing "sales" (3 of 3 terms).<br>3. The effective rules shall contain at least 1 mandatory phrase of category "tpbvsk" (AC-SES-001).<br>4. The 3 terms "hàng fake", "rẻ hơn Shopee" and "hết mụn sau 3 ngày" and the mandatory phrase B shall be excluded (4 of 9 sample rows excluded). |
| Verification | | Test |
| Dependency | | LD_DictSync_UC_001_SC_MAIN_001 (Data) — local dictionary holds rules with a dict_version; LD_DictSync_UC_001_SC_ALTERNATE_004 (Data) — local dictionary holds rules with a dict_version |
| Priority | | Critical |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — lọc theo bốn điều kiện của BR-001 trên danh sách mục từ điển trong bộ nhớ |
| Source reference | | BR-001: luật hiệu lực = (platform ∈ {phiên, all}) ∧ (category ∈ {phiên, all}) ∧ (session_types null hoặc chứa loại phiên) ∧ chưa bị gỡ ở dict_version hiện tại<br>FR-SES-001: nạp từ điển theo nền tảng × ngành × loại phiên<br>AC-SES-001: luật hiệu lực gồm platform ∈ {tiktok, all}, category ∈ {tpbvsk, all}, và có ≥1 câu bắt buộc TPBVSK<br>Phụ lục A: từ điển mẫu; Phụ lục B: câu bắt buộc mẫu<br>§7.1: bảng banned_terms, mandatory_phrases |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q18): `mandatory_phrases` trong §7.1 chỉ có `category` và `platform`, không có `session_types`; nên câu bắt buộc chỉ được lọc theo nền tảng và ngành hàng (ASSUMPTION A-F05-014, Q-spec-F05-06). Các mục dùng trong scenario là dữ liệu minh họa lấy từ Phụ lục A và B, đã tách mỗi dòng nhiều cụm hoặc nhiều nền tảng thành từng dòng một cụm một nền tảng một ngành; các giá trị `session_types` là minh họa, không phải nội dung từ điển thật (ASSUMPTION A-F05-024, A-F05-028, Q-spec-F05-09).

Business Rule: Thứ tự các mục trong kết quả không mang ý nghĩa; bên gọi và bộ so khớp chỉ dựa vào nội dung (cụm, severity, câu thay thế). Luật hiệu lực được tính lại mỗi lần phiên được tạo hoặc sửa nền tảng, ngành hàng, loại phiên; việc áp dụng bản từ điển mới giữa phiên không thuộc TextMatcher (FR-DICT-002: áp dụng từ phiên kế tiếp).

#### 3.5.1.2 Alternate Scenario
##### 3.5.1.2.1 Exclude a Term Whose Session Types Do Not Contain the Session Type

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds the 6 sample terms and the 3 sample mandatory phrases of dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "knowledge" and dictionary version 12 |
| | Then | The SW shall include the terms "trị dứt điểm" and "chuyển khoản" in the effective rules<br>The SW shall exclude the term "tốt nhất" because its session types ["sales"] do not contain "knowledge" |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | The sample rows of the main scenario; the term "tốt nhất" has session types ["sales"]; the terms "trị dứt điểm" and "chuyển khoản" have session types null |
| Output Data | State | Effective rules of the session = calculated (2 terms, 2 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "trị dứt điểm" severity 3, "chuyển khoản" severity 3; mandatory phrases: A and C; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 2 terms.<br>2. The term "tốt nhất" shall be excluded (1 of 3 candidate terms excluded by session type).<br>3. A term with session types null shall remain in the effective rules for the session type "knowledge" (2 of 2 terms kept). |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — The sample dictionary rows |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép kiểm "null hoặc chứa" trên danh sách loại phiên |
| Source reference | | BR-001: (session_types null hoặc chứa loại phiên)<br>§7.1: cột session_types text[] null của banned_terms |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q19): Câu bắt buộc C ("Mọi người đặt hàng qua giỏ hàng trên sàn …", Phụ lục B ghi "Mọi phiên bán") vẫn nằm trong kết quả của phiên `knowledge`, vì `mandatory_phrases` không có cột loại phiên; nếu muốn loại thì cần thêm cột hoặc để bên gọi quyết định (ASSUMPTION A-F05-014, Q-spec-F05-06).

##### 3.5.1.2.2 Keep the Rules of Every Selected Category

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds the 6 sample terms and the 3 sample mandatory phrases of dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", categories "tpbvsk" and "mỹ phẩm", session type "sales" and dictionary version 12 |
| | Then | The SW shall include the terms "trị dứt điểm", "chuyển khoản", "tốt nhất" and "hết mụn sau 3 ngày" in the effective rules<br>The SW shall include the 3 mandatory phrases A, B and C |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | The sample rows of the main scenario; the session has 2 categories |
| Output Data | State | Effective rules of the session = calculated (4 terms, 3 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "trị dứt điểm" 3, "chuyển khoản" 3, "tốt nhất" 2, "hết mụn sau 3 ngày" 3; mandatory phrases: A, B and C; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 4 terms and 3 mandatory phrases.<br>2. A row shall be kept when its category equals any of the 2 selected categories or equals all.<br>3. The terms "hàng fake" and "rẻ hơn Shopee" shall be excluded (2 of 6 sample terms excluded: category "thời trang" and platform shopee). |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — The sample dictionary rows |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phép kiểm thuộc tập trên danh sách ngành hàng của phiên |
| Source reference | | FR-SES-001: ngành hàng (1..n)<br>BR-001: (category ∈ {phiên, all})<br>Phụ lục A: một dòng có thể thuộc nhiều ngành (mỹ phẩm, TPBVSK) |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q18): Khi phiên có nhiều ngành hàng, "category ∈ {phiên, all}" được hiểu là thuộc một trong các ngành hàng đã chọn hoặc là all (ASSUMPTION A-F05-014, Q-spec-F05-09).

##### 3.5.1.2.3 Keep the Highest Severity When a Phrase Is Duplicated

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds 2 rows with the same phrase "duy nhất" in dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall return 1 term "duy nhất" in the effective rules<br>The SW shall return the severity 3 and the replacement "hỗ trợ cải thiện" of the row with id 21 |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Row id 17: "duy nhất"; all; all; severity 2; replacement "được nhiều khách yêu thích"<br>Row id 21: "duy nhất"; tiktok; "tpbvsk"; severity 3; replacement "hỗ trợ cải thiện"<br>Both rows have session types null and are not removed |
| Output Data | State | Effective rules of the session = calculated (1 term) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "duy nhất" severity 3 replacement "hỗ trợ cải thiện" (row id 21); mandatory phrases: none; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 1 entry for the phrase "duy nhất" (2 rows reduced to 1).<br>2. The severity of the entry shall be 3, the higher of 2 and 3.<br>3. The replacement of the entry shall be the replacement of the retained row id 21. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — gộp theo cụm đã chuẩn hóa rồi chọn mục có severity lớn nhất |
| Source reference | | BR-001: trùng cụm thì lấy severity cao nhất<br>§7.1: cột severity 1..3, replacement của banned_terms |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q20): SRS nguồn chỉ nói "trùng cụm lấy severity cao nhất", không nêu các trường còn lại. Giả định: giữ nguyên mọi trường (câu thay thế, variants, match_mode, căn cứ) của mục được giữ; hai cụm được xem là trùng khi dạng chuẩn hóa có dấu giống nhau (ASSUMPTION A-F05-016). Hai mục "duy nhất" là dữ liệu minh họa, Phụ lục A chỉ có một dòng "tốt nhất / số 1 / duy nhất" (ASSUMPTION A-F05-024).

##### 3.5.1.2.4 Narrow the Effective Rules for the Free Plan

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Free |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND The user has the Free plan<br>AND the local dictionary holds the 6 sample terms and the 3 sample mandatory phrases of dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales", dictionary version 12 and plan "Free" |
| | Then | The SW shall include the severity 3 terms "trị dứt điểm" and "chuyển khoản" in the effective rules<br>The SW shall exclude the severity 2 term "tốt nhất" because of the Free plan<br>The SW shall include the 2 mandatory phrases A and C |
| Input Data | State | Session state = DRAFT<br>Entitlement = Free<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | The sample rows of the main scenario; plan "Free" given by the caller |
| Output Data | State | Effective rules of the session = calculated (2 terms, 2 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "trị dứt điểm" 3, "chuyển khoản" 3; mandatory phrases: A and C; terms excluded by the Free plan 1; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain 2 terms and every term shall have severity 3 (2 of 2 terms).<br>2. The effective rules shall contain 2 mandatory phrases, the same 2 as for the plan Pro (0 mandatory phrases removed).<br>3. The SW shall report 1 term excluded by the Free plan. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — The sample dictionary rows |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thêm một phép lọc theo severity sau bốn điều kiện của BR-001 |
| Source reference | | BR-001: luật hiệu lực của phiên<br>BR-003: dòng Luật — Free: toàn bộ severity 3 + câu bắt buộc; Pro: bộ luật theo ngành đầy đủ<br>G11: Free có đủ mục severity 3 |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q21): Dòng "Luật" của BR-003 không thuộc chức năng nào khác; giả định TextMatcher thu hẹp luật hiệu lực theo gói do bên gọi cho biết (Free: chỉ severity 3 cộng mọi câu bắt buộc đã qua lọc BR-001; Pro hoặc không nêu gói: không thu hẹp). Việc xác định gói thuộc BillingEntitlement (ASSUMPTION A-F05-018, Q-spec-F05-08).

#### 3.5.1.3 Edge Scenario
##### 3.5.1.3.1 Keep Only the Rules for All Platforms When the Platform Is "khac"

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds the 6 sample terms and the 3 sample mandatory phrases of dictionary version 12 |
| | When | The system receives a rules request for platform "khac", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall include the terms "trị dứt điểm" and "tốt nhất" in the effective rules<br>The SW shall exclude the term "chuyển khoản" because its platform is "tiktok" |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | The sample rows of the main scenario; the session platform "khac" is not a platform value of any dictionary row |
| Output Data | State | Effective rules of the session = calculated (2 terms, 2 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "trị dứt điểm" 3, "tốt nhất" 2; mandatory phrases: A and C; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 2 terms, both with platform all.<br>2. No term with platform "tiktok", "shopee" or "facebook" shall be in the effective rules (0 of 2 terms).<br>3. The effective rules shall contain the 2 mandatory phrases A and C. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — The sample dictionary rows |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — nền tảng "khac" chỉ khớp với giá trị all |
| Source reference | | FR-SES-001: nền tảng {tiktok, shopee, facebook, khac}<br>BR-001: (platform ∈ {phiên, all})<br>§7.1: platform {all, tiktok, shopee, facebook} của banned_terms |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q22): FR-SES-001 cho phép nền tảng "khac" nhưng cột `platform` của `banned_terms` không có giá trị này; giả định "khac" chỉ khớp các mục có platform all (ASSUMPTION A-F05-023).

##### 3.5.1.3.2 Apply the Dictionary Version Boundaries

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds 4 terms with different version_added and version_removed values |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall include the terms "chuyển khoản" and "thay thuốc" in the effective rules<br>The SW shall exclude the term "trị dứt điểm" because it was removed at version 12<br>The SW shall exclude the term "không cần uống thuốc" because it was added at version 13 |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Term rows (phrase; version_added; version_removed), all with platform all, category "tpbvsk", session types null: <br>1. "trị dứt điểm"; 1; 12<br>2. "chuyển khoản"; 1; 13<br>3. "thay thuốc"; 12; null<br>4. "không cần uống thuốc"; 13; null |
| Output Data | State | Effective rules of the session = calculated (2 terms, 0 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "chuyển khoản", "thay thuốc"; mandatory phrases: none; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 2 terms.<br>2. A term removed at version 12 shall be excluded when the dictionary version is 12 (version_removed 12 ≤ 12), and a term removed at version 13 shall be kept (13 > 12).<br>3. A term added at version 13 shall be excluded and a term added at version 12 shall be kept when the dictionary version is 12. |
| Verification | | Test |
| Dependency | | LD_DictSync_UC_001_SC_MAIN_001 (Data) — local dictionary holds rules with a dict_version; LD_DictSync_UC_001_SC_ALTERNATE_004 (Data) — local dictionary holds rules with a dict_version |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh số nguyên với dict_version |
| Source reference | | BR-001: chưa bị gỡ ở `dict_version` hiện tại<br>§7.1: cột version_added, version_removed null của banned_terms; bảng dict_versions |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q23): BR-001 chỉ nói "chưa bị gỡ ở dict_version hiện tại". Giả định: mục bị loại khi version_removed ≤ dict_version của phiên, và cũng bị loại khi version_added > dict_version (ASSUMPTION A-F05-015).

##### 3.5.1.3.3 Keep the Row With the Smaller Id When the Severities Are Equal

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_EDGE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds 2 rows with the same phrase "duy nhất" and the same severity 3 in dictionary version 12 |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall return 1 term "duy nhất" in the effective rules<br>The SW shall return the replacement "hỗ trợ cải thiện" of the row with id 17 |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Row id 21: "duy nhất"; all; all; severity 3; replacement "được nhiều khách yêu thích"<br>Row id 17: "duy nhất"; tiktok; "tpbvsk"; severity 3; replacement "hỗ trợ cải thiện"<br>Both rows have session types null and are not removed |
| Output Data | State | Effective rules of the session = calculated (1 term) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules = [terms: "duy nhất" severity 3 replacement "hỗ trợ cải thiện" (row id 17); mandatory phrases: none; excluded invalid rows 0] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 1 entry for the phrase "duy nhất" (2 rows reduced to 1).<br>2. The replacement of the entry shall be the replacement of the row with the smaller id 17 (17 < 21).<br>3. Two calculations on the same input shall return the same entry (2 of 2 calculations equal). |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_ALTERNATE_003 (Data) — The same 2 rows with different severities |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thêm khóa phụ là id nhỏ hơn khi severity bằng nhau |
| Source reference | | BR-001: trùng cụm thì lấy severity cao nhất<br>§7.1: cột id của banned_terms |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q20): SRS nguồn không nêu cách chọn khi hai mục trùng cụm có cùng severity. Giả định: giữ mục có id nhỏ hơn để kết quả xác định (ASSUMPTION A-F05-016).

#### 3.5.1.4 Exception Scenario
##### 3.5.1.4.1 Exclude and Count Rows With Invalid Data

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the local dictionary holds 4 term rows of which 3 have invalid data |
| | When | The system receives a rules request for platform "tiktok", category "tpbvsk", session type "sales" and dictionary version 12 |
| | Then | The SW shall include the term "trị dứt điểm" in the effective rules<br>The SW shall exclude the 3 rows with invalid data from the effective rules<br>The SW shall report the number of excluded invalid rows as 3 |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Row id 31: "trị dứt điểm"; all; "tpbvsk"; severity 3 (valid)<br>Row id 32: empty phrase; all; "tpbvsk"; severity 3<br>Row id 33: "chuyển khoản"; tiktok; all; severity 4<br>Row id 34: "tốt nhất"; platform "zalo"; all; severity 2 |
| Output Data | State | Effective rules of the session = calculated with 3 rows excluded (1 term, 0 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the caller decides whether to record the count) |
| | Data | Effective rules = [terms: "trị dứt điểm" severity 3; mandatory phrases: none; excluded invalid rows 3] |
| Acceptance Criteria | | 1. The effective rules shall contain exactly 1 term (the valid row id 31).<br>2. The SW shall exclude 3 of 4 rows: the row with an empty phrase, the row with severity 4 (outside 1 to 3) and the row with the unknown platform "zalo".<br>3. The calculation shall complete for the valid row in 1 of 1 requests and shall not return an error. |
| Verification | | Test |
| Dependency | | LD_DictSync_UC_001_SC_MAIN_001 (Data) — local dictionary holds rules with a dict_version; LD_DictSync_UC_001_SC_ALTERNATE_004 (Data) — local dictionary holds rules with a dict_version |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — kiểm tra miền giá trị của từng cột trước khi lọc |
| Source reference | | §7.1: severity 1..3, platform {all, tiktok, shopee, facebook}, phrase của banned_terms<br>BR-001: luật hiệu lực của phiên |
| Interfaces | | IF-DICT-RULES, IF-RULES-RESOLVE |

⚠️ Not yet confirmed (Q24): SRS nguồn không nêu hành vi khi từ điển cục bộ có mục sai dữ liệu. Giả định: mục sai miền giá trị (phrase rỗng, severity ngoài 1..3, platform ngoài tập cho phép) bị loại và được đếm, các mục hợp lệ vẫn được tính (ASSUMPTION A-F05-017).

### 3.5.2 EffectiveRules – Merge Personal Keywords into the Effective Rule Set
ID: LD_EffectiveRules_UC_002<br>
Description: The SW shall merge the personal keywords of the current owner into the effective rule set of a session on the device, shall give a personal keyword without a chosen level the default level 2, shall label every personal entry with the source label "từ do bạn thêm", and shall keep the higher severity when a personal keyword has the same normalized phrase as a dictionary term.

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP.

#### 3.5.2.1 Main Scenario
##### 3.5.2.1.1 Merge Personal Keywords With the Default Level 2 and a Chosen Level 3

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 <br>AND the current owner has saved 2 personal keywords on the device |
| | When | The system receives a merge request with the effective rules of the session and the 2 personal keywords of the current owner |
| | Then | The SW shall add the term "nói thật là" to the effective rules with severity 2, the default level of a personal keyword without a chosen level<br>The SW shall add the term "shop hoa mai", the normalized form of "Shop Hoa Mai", to the effective rules with severity 3, the level chosen by the user<br>The SW shall label the 2 added terms with the source label "từ do bạn thêm"<br>The SW shall keep the 3 dictionary terms and the 2 mandatory phrases unchanged and without a source label |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = calculated from the dictionary (3 terms, 2 mandatory phrases)<br>Merged effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the caller is the session or the pre-live scan) |
| | Data | Effective rules of the dictionary: terms "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2; mandatory phrases A and C of the main scenario of LD_EffectiveRules_UC_001<br>Personal keywords of the current owner (phrase; level): <br>1. "nói thật là"; level not chosen<br>2. "Shop Hoa Mai"; level 3<br>The personal keywords are examples written by the user, not dictionary content |
| Output Data | State | Merged effective rules of the session = calculated (5 terms, 2 mandatory phrases)<br>Session state = DRAFT (unchanged) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the source label is returned for the caller to display) |
| | Data | Merged effective rules = [terms: "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2, "nói thật là" severity 2 label "từ do bạn thêm", "shop hoa mai" severity 3 label "từ do bạn thêm"; mandatory phrases: A and C; excluded invalid personal keywords 0]<br>The 2 personal terms have no replacement |
| Acceptance Criteria | | 1. The merged effective rules shall contain exactly 5 terms (3 dictionary terms and 2 personal terms) and the 2 mandatory phrases A and C.<br>2. The personal keyword without a chosen level shall have severity 2 and the personal keyword with level 3 shall have severity 3.<br>3. Exactly 2 of the 5 terms shall carry the source label "từ do bạn thêm" and 0 of the 3 dictionary terms shall carry a label.<br>4. The personal keyword "Shop Hoa Mai" shall be held as the 3 syllables "shop", "hoa" and "mai" produced by the same text normalization as the dictionary terms (3 of 3 syllables equal to the normalizer output).<br>5. The merge shall make 0 network requests and TextMatcher shall write 0 personal keywords to disk. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_001_SC_MAIN_001 (Data) — the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12; LD_PersonalKeywords_UC_001_SC_MAIN_001 (Data) — the current owner has saved 2 personal keywords on the device |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mỗi từ khóa riêng được chuẩn hóa bằng bộ chuẩn hóa văn bản có sẵn (LD_TextNormalize_UC_001) rồi thêm vào danh sách mục của luật hiệu lực trong bộ nhớ; không cần mạng hay đĩa |
| Source reference | | BR-001: luật hiệu lực của phiên; trùng cụm thì lấy severity cao nhất<br>BR-006: (1) chuẩn hóa Unicode NFC, chữ thường, bỏ dấu câu; (2) tách âm tiết theo khoảng trắng<br>FR-PRE-001: quét trên thiết bị, engine dùng chung với Guardian (BR-006)<br>PROP-01/C2: từ khóa riêng của người dùng hợp nhất vào bộ luật hiệu lực, mức mặc định 2, nhãn nguồn "từ do bạn thêm", chạy cục bộ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-RULES-RESOLVE, IF-TEXT-NORMALIZE |

⚠️ Not yet confirmed (Q27): SRS nguồn không có từ khóa riêng; PROP-01/C2 chỉ nêu "hợp nhất", mức mặc định 2 và nhãn nguồn. Giả định: từ khóa riêng không bị thu hẹp theo gói Free vì BR-003 chỉ nói về bộ luật theo ngành; mục riêng không có câu thay thế, `variants` hay allowlist và khớp theo `exact_syllable` với các ngưỡng BR-007 như mọi mục; bên gọi gửi danh sách của chủ hiện tại trong mỗi yêu cầu (ASSUMPTION A-F05-032, A-F05-033, Q-spec-F05-11).

Business Rule: Việc hợp nhất không sửa luật hiệu lực của từ điển (LD_EffectiveRules_UC_001) và không bao giờ hạ mức của mục từ điển: từ khóa riêng chỉ thêm cụm mới hoặc nâng mức. Danh sách chỉ gồm mục của chủ hiện tại (khách hoặc tài khoản đang dùng; việc chọn theo chủ thuộc PersonalKeywords). TextMatcher không giữ danh sách giữa hai lần gọi, nên bên gọi gửi danh sách hiện hành trong mỗi yêu cầu hợp nhất (khi tạo hoặc sửa phiên, khi tiền kiểm quét và khi nạp chỉ mục lúc PRECHECK). Chỉ mục luật (LD_PhraseMatch_UC_002) nạp luật hợp nhất này thay cho luật của LD_EffectiveRules_UC_001 khi chủ hiện tại có từ khóa riêng. Luật hợp nhất chỉ dùng trên thiết bị (tiền kiểm S07, cảnh báo Live); bộ lọc phía máy chủ của ScriptAI (EXT-EDGE-GEN) chỉ nhận luật của LD_EffectiveRules_UC_001. Nhãn "từ do bạn thêm" không có nghĩa là vi phạm pháp lý (PD-05).

#### 3.5.2.2 Alternate Scenario
##### 3.5.2.2.1 Resolve Collisions With Dictionary Terms by the Higher Severity

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 <br>AND the current owner has saved 3 personal keywords whose normalized phrases equal 3 dictionary terms |
| | When | The system receives a merge request with the effective rules of the session and the 3 personal keywords of the current owner |
| | Then | The SW shall keep the dictionary term "chuyển khoản" with severity 3 and without a source label because the personal level 1 is lower<br>The SW shall keep the dictionary term "trị dứt điểm" with severity 3, the replacement "hỗ trợ cải thiện" and without a source label because the personal level 3 is equal<br>The SW shall return the term "tốt nhất" with severity 3 and the source label "từ do bạn thêm" instead of the dictionary term of severity 2 because the personal level 3 is higher<br>The SW shall return only 1 entry for each of the 3 phrases |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = calculated from the dictionary (3 terms, 2 mandatory phrases)<br>Merged effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules of the dictionary: terms "trị dứt điểm" severity 3 replacement "hỗ trợ cải thiện", "chuyển khoản" severity 3, "tốt nhất" severity 2 replacement "được nhiều khách yêu thích"; mandatory phrases A and C<br>Personal keywords of the current owner (phrase; level): <br>1. "Chuyển Khoản"; level 1<br>2. "trị dứt điểm"; level 3<br>3. "Tốt Nhất"; level 3 |
| Output Data | State | Merged effective rules of the session = calculated (3 terms, 2 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Merged effective rules = [terms: "trị dứt điểm" severity 3 replacement "hỗ trợ cải thiện", "chuyển khoản" severity 3, "tốt nhất" severity 3 label "từ do bạn thêm" without replacement; mandatory phrases: A and C; excluded invalid personal keywords 0] |
| Acceptance Criteria | | 1. The merged effective rules shall contain exactly 3 terms (3 personal keywords, 0 of them added as a second entry).<br>2. A personal keyword with a level lower than or equal to the dictionary severity shall leave the dictionary term unchanged (2 of 2 terms keep severity, replacement and no label).<br>3. A personal keyword with a level higher than the dictionary severity shall replace the dictionary term with severity 3, the label "từ do bạn thêm" and 0 replacements (1 of 1).<br>4. The collision shall be found on the normalized form, so "Chuyển Khoản" and "Tốt Nhất" shall collide with "chuyển khoản" and "tốt nhất" (2 of 2 found). |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — so sánh dạng chuẩn hóa có dấu của từ khóa riêng với các mục đang có rồi so mức; dùng lại quy tắc "trùng cụm lấy severity cao nhất" của BR-001 |
| Source reference | | BR-001: trùng cụm thì lấy severity cao nhất<br>BR-006: (1) chuẩn hóa Unicode NFC, chữ thường, bỏ dấu câu<br>Phụ lục A: "tốt nhất" severity 2, thay thế "được nhiều khách yêu thích"; "trị dứt điểm" severity 3, thay thế "hỗ trợ cải thiện"<br>PROP-01/C2: không đè mục từ điển trùng, mức cao hơn thắng (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-RULES-RESOLVE, IF-TEXT-NORMALIZE |

⚠️ Not yet confirmed (Q28): PROP-01/C2 nêu "không đè mục từ điển trùng (mức cao hơn thắng)" nhưng không nêu mức bằng nhau và không nêu số phận của câu thay thế. Giả định: mức bằng nhau thì giữ mục từ điển; mục thắng được giữ nguyên cả mục (như A-F05-016), nên mục riêng thắng không có câu thay thế của từ điển và người dùng không thể hạ mức của mục từ điển (ASSUMPTION A-F05-031, Q-spec-F05-12).

##### 3.5.2.2.2 Report the Source Label in the Match Result of a Personal Term

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session has a loaded script <br>AND The rule index is ready <br>AND the rule index holds the 5 terms of the merged effective rules of the main scenario |
| | When | The system receives the script text "Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!" from the pre-live scan for matching |
| | Then | The SW shall return a match for the personal term "shop hoa mai" with severity 3, the source label "từ do bạn thêm", no replacement and the positions 4 to 16 on the original text<br>The SW shall return a match for the dictionary term "trị dứt điểm" with severity 3, the replacement "hỗ trợ cải thiện", no source label and the positions 31 to 43 on the original text |
| Input Data | State | Session state = Any (outside LIVE)<br>Rule index state = Ready (merged effective rules of the main scenario) |
| | Audio | Any |
| | UI | Any |
| | Data | Written script text with 4 capital letters, 1 comma and 1 exclamation mark; personal term "shop hoa mai": severity 3, 3 syllables, label "từ do bạn thêm", no replacement; dictionary term "trị dứt điểm": severity 3, 3 syllables, replacement "hỗ trợ cải thiện" |
| Output Data | State | Match result = 2 matches |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the pre-live scan marks the text and shows the label) |
| | Data | Match list = [term "shop hoa mai", severity 3, basis exact, matched text "Shop Hoa Mai", start 4, end 16, replacement none, source label "từ do bạn thêm"; term "trị dứt điểm", severity 3, basis exact, matched text "trị dứt điểm", start 31, end 43, replacement "hỗ trợ cải thiện", source label none] |
| Acceptance Criteria | | 1. The SW shall return exactly 2 matches, one for the personal term and one for the dictionary term.<br>2. The match of the personal term shall carry the source label "từ do bạn thêm" and 0 replacements, and the match of the dictionary term shall carry the replacement "hỗ trợ cải thiện" and 0 source labels (2 of 2 matches as specified).<br>3. The positions shall be start 4 / end 16 and start 31 / end 43 counted on the original text including capital letters and punctuation. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the rule index holds the 5 terms of the merged effective rules of the main scenario; LD_PhraseMatch_UC_002_SC_MAIN_001 (State) — The rule index is ready |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mục riêng và mục từ điển nằm chung một chỉ mục; kết quả khớp lấy nhãn nguồn từ mục đã khớp |
| Source reference | | BR-006: (4) từ cấm: tìm cụm theo âm tiết trên trie, khớp chính xác dạng có dấu<br>FR-PRE-002: đánh dấu theo mức độ tại chỗ khớp<br>Phụ lục A: "trị dứt điểm" severity 3, thay thế "hỗ trợ cải thiện"<br>PROP-01/C2: tiền kiểm đánh dấu và ghi nhãn "từ do bạn thêm" cho từ khóa riêng, không có gợi ý thay thế của từ điển (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-MATCH-REQUEST, IF-MATCH-RESULT |

⚠️ Not yet confirmed (Q29): Nhãn nguồn là trường mới của kết quả khớp (IF-MATCH-RESULT) mà PROP-01/C2 cần để hiển thị ở tiền kiểm và cảnh báo Live, nhưng nguồn không nêu hình dạng kết quả khớp. Giả định: kết quả khớp của mục riêng mang nhãn "từ do bạn thêm" và không có câu thay thế; kết quả khớp của mục từ điển không mang nhãn (ASSUMPTION A-F05-033).

#### 3.5.2.3 Edge Scenario
##### 3.5.2.3.1 Return the Dictionary Rules Unchanged When the Owner Has No Personal Keywords

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 <br>AND the current owner has saved 0 personal keywords on the device |
| | When | The system receives a merge request with the effective rules of the session and an empty list of personal keywords |
| | Then | The SW shall return the 3 terms and the 2 mandatory phrases of the effective rules unchanged<br>The SW shall not label any term with the source label "từ do bạn thêm"<br>The SW shall not return an error |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = calculated from the dictionary (3 terms, 2 mandatory phrases)<br>Merged effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules of the dictionary: terms "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2; mandatory phrases A and C of the main scenario of LD_EffectiveRules_UC_001<br>Personal keywords of the current owner: 0 entries (empty list) |
| Output Data | State | Merged effective rules of the session = calculated (3 terms, 2 mandatory phrases; equal to the effective rules of the dictionary) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Merged effective rules = [terms: "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2; mandatory phrases: A and C; labelled terms 0; excluded invalid personal keywords 0] |
| Acceptance Criteria | | 1. The merged effective rules shall contain exactly the 3 terms and the 2 mandatory phrases of the dictionary rules (5 of 5 entries equal).<br>2. 0 of the 3 terms shall carry the source label "từ do bạn thêm".<br>3. The merge shall complete in 1 of 1 requests and shall return 0 errors. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — danh sách rỗng không thêm mục nào nên kết quả bằng luật hiệu lực của từ điển |
| Source reference | | BR-001: luật hiệu lực của phiên (nền tảng, ngành hàng, loại phiên, `dict_version`)<br>PROP-01/C2: bộ luật hiệu lực = bộ luật theo nền tảng × ngành × loại phiên + từ khóa riêng (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-RULES-RESOLVE |

#### 3.5.2.4 Exception Scenario
##### 3.5.2.4.1 Exclude and Count Personal Keywords With Invalid Data

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_EffectiveRules_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in DRAFT state <br>AND the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 <br>AND the current owner has saved 4 personal keywords of which 3 have invalid data |
| | When | The system receives a merge request with the effective rules of the session and the 4 personal keywords of the current owner |
| | Then | The SW shall add the term "shop hoa mai" to the effective rules with severity 3 and the source label "từ do bạn thêm"<br>The SW shall exclude the 3 personal keywords with invalid data from the effective rules<br>The SW shall report the number of excluded invalid personal keywords as 3 |
| Input Data | State | Session state = DRAFT<br>Effective rules of the session = calculated from the dictionary (3 terms, 2 mandatory phrases)<br>Merged effective rules of the session = not calculated |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI) |
| | Data | Effective rules of the dictionary: terms "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2; mandatory phrases A and C of the main scenario of LD_EffectiveRules_UC_001<br>Personal keywords of the current owner (phrase; level): <br>1. "Shop Hoa Mai"; level 3 (valid)<br>2. "!!!"; level 2 (no syllable remains after normalization)<br>3. "nói thật là"; level 4 (outside 1 to 3)<br>4. "shop hoa mai"; level 2 (same normalized phrase as keyword 1) |
| Output Data | State | Merged effective rules of the session = calculated with 3 personal keywords excluded (4 terms, 2 mandatory phrases) |
| | Audio | Any |
| | UI | Any (TextMatcher has no UI; the caller decides whether to tell the user about the count) |
| | Data | Merged effective rules = [terms: "trị dứt điểm" severity 3, "chuyển khoản" severity 3, "tốt nhất" severity 2, "shop hoa mai" severity 3 label "từ do bạn thêm"; mandatory phrases: A and C; excluded invalid personal keywords 3] |
| Acceptance Criteria | | 1. The merged effective rules shall contain exactly 4 terms (3 dictionary terms and the valid personal keyword 1).<br>2. The SW shall exclude 3 of 4 personal keywords: the keyword with no syllable after normalization, the keyword with level 4 (outside 1 to 3) and the keyword that repeats the normalized phrase of keyword 1.<br>3. The merge shall complete for the valid keyword in 1 of 1 requests and shall not return an error; the 3 dictionary terms shall be unchanged. |
| Verification | | Test |
| Dependency | | LD_EffectiveRules_UC_002_SC_MAIN_001 (Data) — the effective rules of the session hold 3 terms and 2 mandatory phrases calculated from dictionary version 12 |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — kiểm tra miền giá trị và trùng dạng chuẩn hóa của từng từ khóa riêng trước khi thêm |
| Source reference | | BR-006: (1) chuẩn hóa Unicode NFC, chữ thường, bỏ dấu câu; (2) tách âm tiết theo khoảng trắng<br>§7.1: severity 1..3 của banned_terms<br>PROP-01/C2: từ khóa riêng có mức 1, 2 hoặc 3; mục trùng hoặc rỗng bị PersonalKeywords từ chối khi nhập (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-RULES-RESOLVE, IF-TEXT-NORMALIZE |

⚠️ Not yet confirmed (Q30): PROP-01/C2 chỉ nêu PersonalKeywords báo lỗi khi nhập mục trùng, rỗng hoặc vượt trần; nguồn không nêu TextMatcher xử lý ra sao nếu dữ liệu cục bộ vẫn có mục sai (ví dụ sau khi khôi phục từ tệp sao lưu). Giả định: mục có cụm không còn âm tiết nào sau chuẩn hóa, mục có mức ngoài 1..3 và mục lặp dạng chuẩn hóa của một mục đứng trước bị loại và được đếm (như A-F05-017); các mục hợp lệ vẫn được hợp nhất (ASSUMPTION A-F05-034).


# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Detection Accuracy on Recorded Speech

| ID | LD_NFR_PERFORMANCE_004 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall detect the prohibited phrases of the effective rules in the ASR text of the standard test set of 200 recorded sentences (Bắc, Trung and Nam accents, 2 noise levels) with a recall of at least 85% and a precision of at least 90%. |
| Acceptance Criteria | 1. The recall shall be 85% or more, computed as the correctly detected prohibited-phrase occurrences divided by the labelled prohibited-phrase occurrences in the 200 sentences.<br>2. The precision shall be 90% or more, computed as the correctly detected occurrences divided by all detected occurrences.<br>3. The result shall be reported for each of the 6 groups (3 accents by 2 noise levels), each group holding at least 30 recordings of the 200. |
| Verification | Test |
| Source reference | NFR-ACC-001: Guardian: recall ≥85%, precision ≥90% trên bộ 200 câu ghi âm (Bắc–Trung–Nam, 2 mức ồn); đo bằng bộ test chuẩn<br>G13: "Bắt >85% từ cấm" chưa định nghĩa cách đo<br>BR-007: kiểm soát báo động giả cho cụm ngắn |
| Priority | Critical |

⚠️ Not yet confirmed (Q25): Nguồn chỉ nêu "bộ ghi âm chuẩn 200 câu" và bộ test này chưa tồn tại. Giả định của agent: đơn vị đếm là lần xuất hiện cụm cấm; bộ gồm ≥30 bản ghi cho mỗi nhóm trong 6 nhóm (3 giọng × 2 mức ồn); nhãn cụm cấm do người gán trước khi đo; số liệu tính trên văn bản ASR thật nên bao gồm cả lỗi của ASR, và seed ≥300 mục dùng để đo (ASSUMPTION A-F05-019, Q-spec-F05-07).

Business Rule: Nguồn gọi chỉ tiêu này là chỉ tiêu của Guardian; theo registry nó thuộc TextMatcher vì độ chính xác do quy tắc BR-006/BR-007 quyết định. Phần lỗi do ASR (RK-1) nằm trong số đo cuối cùng; thử nghiệm riêng trên văn bản chuẩn (không qua ASR) là cách tách lỗi của matcher khỏi lỗi của ASR.

### 4.1.2 Matcher Call Latency

| ID | LD_NFR_PERFORMANCE_151 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall complete each matcher call (text normalization, phrase lookup, coverage measurement, alignment and pointer repositioning) within 50 ms (p95) on the 5 reference devices while a LIVE session is running. |
| Acceptance Criteria | 1. The time of each call, from receipt of the request to return of the result, shall be 50 ms or less at the 95th percentile on each of the 5 reference devices (Samsung A-series, Xiaomi/Redmi, Oppo, Vivo and 1 tablet), from at least 1,000 calls per device.<br>2. The measurement shall use an effective rule index of at least 300 terms and input texts of 5 to 40 syllables. |
| Verification | Test |
| Source reference | BR-006: (3) căn chỉnh cục bộ N=12 âm tiết trên cửa sổ 2 câu; (4) tìm cụm theo âm tiết trên trie<br>Phụ lục E.2: Matcher chạy luồng riêng, chỉ mục trie trong bộ nhớ; ngân sách 300ms tính từ partial result |
| Priority | High |

⚠️ Not yet confirmed (Q4): Mức 50 ms là ngân sách riêng của agent cho phần matcher để phần còn lại của ngân sách 300 ms từ partial result đến cảnh báo (chỉ tiêu của LiveGuardian) còn chỗ cho thread hand-off và vẽ UI; nguồn không chia ngân sách này. Số lần gọi và độ dài văn bản đo cũng là giả định (ASSUMPTION A-F05-020).

Ghi chú phạm vi: NFR-PERF-001 (≤300 ms từ partial result đến cảnh báo) thuộc LiveGuardian và NFR-PERF-002 (cuộn xong ≤500 ms) thuộc LiveTeleprompter theo registry; chỉ tiêu 50 ms ở đây chỉ giới hạn phần việc của TextMatcher.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry. TextMatcher không có tiến trình riêng nên không thể bị hệ điều hành diệt độc lập; khi live-engine phục hồi phiên thì con trỏ và chỉ mục được nạp lại (xem 2.3); không có số đo độ sẵn sàng nào riêng cho chức năng này.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): BR-004 (không lưu âm thanh; không gửi transcript khi chưa có đồng ý) và NFR-PRIV-001, NFR-PRIV-002 thuộc AccountPrivacy theo registry; TextMatcher chỉ giữ văn bản trong bộ nhớ và trả cụm khớp, nên không ghi văn bản đầu vào ra đĩa hay mạng (xem Acceptance Criteria của LD_PhraseMatch_UC_001_SC_MAIN_001). NFR-SEC-001, NFR-SEC-002, NFR-SEC-003 không liên quan vì TextMatcher không gọi mạng; phần quyền ghi từ điển thuộc DictionarySync. Từ khóa riêng (PROP-01/C2) được xử lý theo cùng cách: chỉ nằm trong bộ nhớ trong lúc hợp nhất, không ghi đĩa và không gửi mạng, kể cả bộ lọc phía máy chủ (xem Acceptance Criteria của LD_EffectiveRules_UC_002_SC_MAIN_001).

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): TextMatcher không có giao diện; NFR-USE-001 và NFR-A11Y-001 thuộc AppSettings theo registry.

## 4.5 Resource Constraints Requirements

### 4.5.1 Rule Index Memory Budget

| ID | LD_NFR_RESOURCE_151 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall hold the rule index of a session in no more than 10 MB of heap memory for an effective rule set of up to 1,500 rules (banned terms and mandatory phrases) for the whole LIVE session. |
| Acceptance Criteria | 1. The heap memory held by the rule index, measured as the difference of heap use before and after loading, shall be 10 MB or less for 1,500 rules.<br>2. The rule index of a session shall be released when the session state becomes ENDED (0 rule indexes of earlier sessions retained). |
| Verification | Test |
| Source reference | BR-006: (4) tìm cụm theo âm tiết trên trie<br>Phụ lục E.2: chỉ mục trie trong bộ nhớ |
| Priority | Medium |

⚠️ Not yet confirmed (Q26): Mức 10 MB và 1.500 mục luật (gấp 5 lần seed ≥300 mục) là giả định của agent vì nguồn không nêu ngân sách RAM; đo lại khi có thiết bị thật (ASSUMPTION A-F05-021).

⚠️ Not yet confirmed (Q31): Từ khóa riêng được hợp nhất (LD_EffectiveRules_UC_002, PROP-01/C2) làm tăng số mục của luật hiệu lực. Giả định: chúng được tính vào giới hạn 1.500 mục của khối này; trần số từ khóa riêng do PersonalKeywords đặt (chưa biết khi viết tài liệu này) cộng với từ điển cần nằm trong 1.500 mục; đối chiếu và đo lại khi có trần đó (Q-beh-F05-02).

Ghi chú phạm vi: NFR-BAT-001 và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry; TextMatcher không dùng micro, loa hay mạng, và chỉ dùng CPU theo bảng 5.1.1.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-MAINT-001 (logic so khớp là module dùng lại được cho iOS; từ điển tách khỏi code) thuộc AppSettings theo registry. TextMatcher là module `matcher` bằng Kotlin thuần không gọi API Android (xem 2.2); các scenario ở mục 3 không mô tả cách tổ chức mã.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 CPU (SoC compute) (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PhraseMatch_UC_001_SC_MAIN_001,<br>LD_PhraseMatch_UC_001_SC_EXCEPTION_001,<br>LD_PhraseMatch_UC_003_SC_MAIN_001,<hr>LD_ScriptAlign_UC_001_SC_MAIN_001,<br>LD_ScriptAlign_UC_001_SC_EDGE_006,<br>LD_ScriptAlign_UC_001_SC_EXCEPTION_001 |
| HW Element | CPU (SoC compute) |
| Impact Type | Constraint |
| Impact Description | The SW shall use the CPU (SoC compute) to complete each matcher call (phrase lookup, coverage measurement and alignment) within 50 ms (p95). |
| Severity | High |
| Risk | A call may exceed 50 ms (p95) on a throttled device - because the matcher competes for the SoC with the ASR engine and the screen rendering while the session runs. |

## 5.2 Operating System Impact
No impact identified. TextMatcher là Kotlin thuần, không gọi API Android và không dùng micro, dịch vụ nền hay quyền hệ điều hành; dịch vụ foreground và audio focus thuộc LiveSessionLifecycle (Out of Scope ở mục 2.2).

## 5.3 Communication Impact
No impact identified. TextMatcher chạy hoàn toàn trên thiết bị và không gửi yêu cầu mạng nào, kể cả khi thiết bị ngoại tuyến (xem LD_PhraseMatch_UC_002_SC_MAIN_001).

## 5.4 Memory / Storage Impact

### 5.4.1 RAM (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PhraseMatch_UC_001_SC_MAIN_001,<br>LD_PhraseMatch_UC_002_SC_MAIN_001,<br>LD_PhraseMatch_UC_002_SC_EDGE_001,<hr>LD_ScriptAlign_UC_001_SC_MAIN_001,<hr>LD_EffectiveRules_UC_001_SC_MAIN_001,<br>LD_EffectiveRules_UC_002_SC_MAIN_001 |
| Resource Type | RAM |
| Impact Type | Usage |
| Impact Description | The SW shall use RAM to hold the effective rules, the rule index, the normalized script sentences and the reading pointer of the session for the whole LIVE session. |
| Severity | Low |
| Risk | None identified. The held data only serves the lookups and the alignment described in these scenarios, and it is released when the session ends. |

### 5.4.2 RAM (Constraint)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PhraseMatch_UC_002_SC_MAIN_001 |
| Resource Type | RAM |
| Impact Type | Constraint |
| Impact Description | The SW shall use RAM to hold the rule index of up to 1,500 rules within 10 MB of heap memory. |
| Severity | High |
| Risk | The index may exceed 10 MB on a low-memory device - because the index is held beside the ASR engine and the screen UI for the whole session and the rule set grows with each dictionary version. |

Không có tác động lên Room, bộ nhớ trong hay bộ nhớ ngoài: TextMatcher không ghi dữ liệu ra đĩa (xem 2.2); việc lưu sự kiện vi phạm thuộc LiveGuardian và việc lưu từ điển thuộc DictionarySync.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| BR-006 | LD_TextNormalize_UC_001_SC_MAIN_001, LD_TextNormalize_UC_001_SC_ALTERNATE_001, LD_TextNormalize_UC_001_SC_ALTERNATE_002, LD_TextNormalize_UC_001_SC_EDGE_001, LD_TextNormalize_UC_001_SC_EDGE_002, LD_PhraseMatch_UC_001_SC_MAIN_001, LD_PhraseMatch_UC_001_SC_ALTERNATE_001, LD_PhraseMatch_UC_001_SC_ALTERNATE_002, LD_PhraseMatch_UC_001_SC_ALTERNATE_003, LD_PhraseMatch_UC_001_SC_ALTERNATE_004, LD_PhraseMatch_UC_001_SC_ALTERNATE_005, LD_PhraseMatch_UC_001_SC_ALTERNATE_006, LD_PhraseMatch_UC_001_SC_EDGE_001, LD_PhraseMatch_UC_001_SC_EDGE_002, LD_PhraseMatch_UC_001_SC_EDGE_003, LD_PhraseMatch_UC_001_SC_EXCEPTION_001, LD_PhraseMatch_UC_002_SC_MAIN_001, LD_PhraseMatch_UC_002_SC_EDGE_001, LD_PhraseMatch_UC_003_SC_MAIN_001, LD_PhraseMatch_UC_003_SC_ALTERNATE_001, LD_PhraseMatch_UC_003_SC_EDGE_001, LD_ScriptAlign_UC_001_SC_MAIN_001, LD_ScriptAlign_UC_001_SC_ALTERNATE_001, LD_ScriptAlign_UC_001_SC_ALTERNATE_002, LD_ScriptAlign_UC_001_SC_ALTERNATE_003, LD_ScriptAlign_UC_001_SC_ALTERNATE_004, LD_ScriptAlign_UC_001_SC_EDGE_001, LD_ScriptAlign_UC_001_SC_EDGE_002, LD_ScriptAlign_UC_001_SC_EDGE_003, LD_ScriptAlign_UC_001_SC_EDGE_004, LD_ScriptAlign_UC_001_SC_EDGE_005, LD_ScriptAlign_UC_001_SC_EDGE_006, LD_ScriptAlign_UC_001_SC_EXCEPTION_001, LD_ScriptAlign_UC_002_SC_MAIN_001, LD_ScriptAlign_UC_002_SC_ALTERNATE_001, LD_ScriptAlign_UC_002_SC_EDGE_001, LD_ScriptAlign_UC_002_SC_EDGE_002, LD_NFR_PERFORMANCE_151, LD_NFR_RESOURCE_151, LD_EffectiveRules_UC_002_SC_MAIN_001, LD_EffectiveRules_UC_002_SC_ALTERNATE_001, LD_EffectiveRules_UC_002_SC_ALTERNATE_002, LD_EffectiveRules_UC_002_SC_EXCEPTION_001 |
| BR-007 | LD_PhraseMatch_UC_001_SC_MAIN_001, LD_PhraseMatch_UC_001_SC_ALTERNATE_001, LD_PhraseMatch_UC_001_SC_ALTERNATE_002, LD_PhraseMatch_UC_001_SC_ALTERNATE_003, LD_PhraseMatch_UC_001_SC_ALTERNATE_004, LD_PhraseMatch_UC_001_SC_ALTERNATE_005, LD_PhraseMatch_UC_001_SC_ALTERNATE_006, LD_PhraseMatch_UC_001_SC_EDGE_001, LD_PhraseMatch_UC_001_SC_EDGE_002, LD_PhraseMatch_UC_001_SC_EDGE_003, LD_PhraseMatch_UC_001_SC_EXCEPTION_001, LD_NFR_PERFORMANCE_004 |
| BR-001 | LD_EffectiveRules_UC_001_SC_MAIN_001, LD_EffectiveRules_UC_001_SC_ALTERNATE_001, LD_EffectiveRules_UC_001_SC_ALTERNATE_002, LD_EffectiveRules_UC_001_SC_ALTERNATE_003, LD_EffectiveRules_UC_001_SC_ALTERNATE_004, LD_EffectiveRules_UC_001_SC_EDGE_001, LD_EffectiveRules_UC_001_SC_EDGE_002, LD_EffectiveRules_UC_001_SC_EDGE_003, LD_EffectiveRules_UC_001_SC_EXCEPTION_001, LD_PhraseMatch_UC_002_SC_MAIN_001, LD_EffectiveRules_UC_002_SC_MAIN_001, LD_EffectiveRules_UC_002_SC_ALTERNATE_001, LD_EffectiveRules_UC_002_SC_EDGE_001 |
| NFR-ACC-001 | LD_NFR_PERFORMANCE_004 |
| RK-1 | Deferred-Risk (PD-08) — ASR tiếng Việt kém; giảm thiểu nằm ở yêu cầu khác (FR-LIVE-004, NFR-REL-002); TextMatcher chịu lỗi ASR bằng so khớp không dấu và fuzzy có điều kiện (xem LD_PhraseMatch_UC_001_SC_ALTERNATE_002 và LD_PhraseMatch_UC_001_SC_ALTERNATE_003) và khi không căn chỉnh được thì giữ nguyên con trỏ (xem LD_ScriptAlign_UC_001_SC_ALTERNATE_003); không viết scenario riêng cho rủi ro |
| RK-3 | Deferred-Risk (PD-08) — báo động giả; đã có BR-007, thực hiện ở LD_PhraseMatch_UC_001_SC_ALTERNATE_005, LD_PhraseMatch_UC_001_SC_EDGE_001, LD_PhraseMatch_UC_001_SC_EDGE_002 và LD_PhraseMatch_UC_001_SC_EDGE_003; không viết scenario riêng cho rủi ro |
| PROP-01/C2 (Release P2) | LD_EffectiveRules_UC_002 |
