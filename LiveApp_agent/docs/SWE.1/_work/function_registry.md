# SWE.1 Function Registry — BẢN CHỐT (LD)

> Chốt ngày 2026-12-13 theo `guideline/SWE1_Function_Registry.md` (đề xuất F01–F14, chấp nhận nguyên trạng; ghi nhận ở QA Log A-001).
> Cập nhật 2026-12-15 sau khi áp dụng gói PROP-01 (QA Log A-020): cột "UC ước lượng" nay ghi số UC thực tế; thêm Feature mới (`LocalData`, `AppTheme`, `AppLanguage`, `AlertFeedback`, `AboutSupport`, `PersonalKeywords`); Function vẫn là F01–F14.
> Mỗi FR/NFR/BR/AC/C của SRS nguồn thuộc ≥1 function (bảng gán ID ở dưới) hoặc là Deferred (xem `deferred.md`). Số ID chưa gán = 0.

## 1. Bảng function

| # | Function (tên file) | Feature prefix | Module đích | Màn hình | UC ước lượng | Thứ tự | Status |
|---|---|---|---|---|---|---|---|
| F05 | `TextMatcher` | `TextNormalize`, `PhraseMatch`, `ScriptAlign`, `EffectiveRules` (thêm khi viết) | `matcher` | — | 4 → 8 | 1 (pilot) | CHECKED |
| F08 | `LiveGuardian` | `GuardianAlert`, `MandatoryPhrase` | `live-engine`, `matcher` | S10 | 3 → 3 | 2 (pilot) | CHECKED |
| F07 | `LiveTeleprompter` | `Teleprompter`, `ScrollFallback`, `HandsFree` | `live-engine`, `ui` | S10 | 5 → 6 | 3 | CHECKED |
| F10 | `LiveSessionLifecycle` | `LivePrecheck`, `LiveInterruption`, `LiveCheckpoint`, `LiveSessionEnd` (thêm khi viết), `Rehearsal` (UC_001 luyện tập; UC_002 nghe thử, P3) | `live-engine`, `asr` | S09, S10, S14 | 6 → 11 | 4 | CHECKED |
| F09 | `LiveDirectorClock` | `DirectorClock`, `PanicButtons` | `live-engine`, `ui` | S10 | 3 → 6 | 5 | CHECKED |
| F06 | `TimelinePlanner` | `TimelinePlan` | `ui`, `core` | S08 | 3 → 3 | 6 | CHECKED |
| F04 | `PreCheck` | `PreLiveCheck` | `ui`, `matcher` | S07 | 4 → 4 | 7 | CHECKED |
| F03 | `ScriptAI` | `ScriptGeneration` | `sync`, backend `generate-script` | S06 | 5 → 6 | 8 | CHECKED |
| F02 | `SessionSetup` | `SessionManagement`, `ProductEntry`, `TemplateLibrary` (UC_005 nhập kịch bản bằng dán hoặc tệp) | `ui`, `core` | S03, S04, S05 | 6 → 9 | 9 | CHECKED |
| F12 | `DictionarySync` | `DictSync`, `DictAdmin` | `dict-store`, `sync`, backend `dict-delta` | (S12 phụ) | 4 → 5 | 10 | CHECKED |
| F11 | `PostLiveReport` | `ReportSummary`, `ReportHistory` | `ui`, `core` | S11 | 2 → 3 | 11 | CHECKED |
| F13 | `BillingEntitlement` | `PlayBilling`, `Quota` | `billing`, backend `verify-purchase`, `rtdn-webhook` | S13 | 4 → 5 | 12 | CHECKED |
| F01 | `AccountPrivacy` | `AccountAuth` (UC_004..008: khách, gộp dữ liệu, đăng xuất, mục Tài khoản, trang xóa tài khoản), `ConsentPrivacy`, `Onboarding`, `UserDataSync` (thêm khi viết), `LocalData` (PROP-01/B6, P2) | `core`, `sync` (+ Supabase Auth) | S01, S02, S12 (Tài khoản, Dữ liệu của tôi, riêng tư) | 6 → 20 | 13 | CHECKED |
| F14 | `AppSettings` | `DisplaySettings` (UC_004 màu chữ và giãn dòng; UC_005 thứ tự mục S12), `AppTheme`, `AppLanguage`, `AlertFeedback`, `AboutSupport`, `PersonalKeywords` (PROP-01) | `ui` | S12 | 2 → 12 | 14 | CHECKED |

Tên Feature prefix là duy nhất toàn dự án (guideline §2). Mã UC `LD_<Feature>_UC_nnn` do function sở hữu feature đặt.

## 2. Bảng gán ID nguồn → function (owner = function viết yêu cầu; "cite" = function khác chỉ trích dẫn)

| Function | FR | BR | AC | NFR | C | Ghi chú / ID dùng chung |
|---|---|---|---|---|---|---|
| F01 AccountPrivacy | FR-ACC-001, 002, 003; FR-SET-002 | BR-004 (owner), BR-005 (onboarding) | AC-ACC-001, AC-ACC-002 | NFR-PRIV-001, NFR-PRIV-002, NFR-SEC-002 (bảng người dùng/RLS) | — | Sở hữu thêm: §7.2 đồng bộ offline-first + thời hạn lưu giữ (A-006); danh sách sự kiện telemetry §12 gắn FR-ACC-003(c) |
| F02 SessionSetup | FR-SES-001, 002, 003; FR-PRD-001; FR-TPL-001, 002, 003 | BR-001 (nạp luật khi tạo phiên), BR-002, BR-003 (cite: giới hạn lưu 3 kịch bản Free) | AC-SES-001 | — | — | FR-PRD-002 (P2), FR-PRD-003 (P3) → Deferred |
| F03 ScriptAI | FR-AI-001, 002, 003, 004, 005 | BR-003 (cite: quota AI), BR-006 (cite: bộ lọc server dùng cùng engine) | AC-AI-001 | NFR-SEC-001, NFR-SEC-003 | C-1 | Phụ lục C (prompt/schema) là nguồn của FR-AI-001/002 |
| F04 PreCheck | FR-PRE-001, 002, 003, 004 | BR-005 (cite), BR-008 (cite: câu bắt buộc chèn) | AC-PRE-002 | — | — | Màu severity: Phụ lục A/§FR-PRE-002 |
| F05 TextMatcher | — | BR-006 (owner), BR-007 (owner), BR-001 (owner phần tính luật hiệu lực) | — | NFR-ACC-001 | — | F04/F07/F08/F03 chỉ trích kết quả khớp |
| F06 TimelinePlanner | FR-TML-001, 002, 003 | BR-002 (cite: khung timeline theo loại phiên), BR-008 (cite: mặc định lặp 15 phút) | — | — | — | |
| F07 LiveTeleprompter | FR-LIVE-002, 003, 004, 011, 012 | BR-006 (cite) | AC-LIVE-002, AC-LIVE-012 | NFR-PERF-002 | — | FR-LIVE-013 (P2) → Deferred |
| F08 LiveGuardian | FR-LIVE-005, 006, 007 | BR-007 (cite), BR-008 (owner), BR-004 (cite) | AC-LIVE-006 | NFR-PERF-001 | — | Mẫu rút gọn có sẵn ở `sample/` (chỉ 2 UC); bản đầy đủ viết lại, giữ định dạng |
| F09 LiveDirectorClock | FR-LIVE-008, 009, 010 | BR-002 (cite: bộ panic theo loại phiên), BR-003 (cite: panic tự soạn là Pro) | — | — | — | |
| F10 LiveSessionLifecycle | FR-LIVE-001, 014, 015, 016, 017 (phần MVP rút gọn) | BR-003 (cite: Free 30 phút/phiên; chấm điểm Rehearsal là Pro) | — | NFR-PERF-003, NFR-REL-001, NFR-REL-002, NFR-BAT-001, NFR-THERM-001, NFR-OEM-001 | C-3, C-4 | §5.2 (T-STM trạng thái phiên) thuộc F10; C-4 phủ bằng Inspection/Out-of-Scope |
| F11 PostLiveReport | FR-RPT-001, 003 | BR-005 (báo cáo), BR-004 (cite) | — | — | — | FR-RPT-002 (P2) → Deferred; BG-1, BG-2 là KPI tham chiếu |
| F12 DictionarySync | FR-DICT-001, 002; FR-ADM-001, 002 | BR-001 (cite: gỡ mục ở `dict_version`) | — | NFR-SEC-002 (từ điển chỉ admin ghi) | — | FR-DICT-003 (P2) → Deferred; PD-04/PD-05 và `DICTIONARY_RULES.md` ràng buộc FR-ADM-001/002 |
| F13 BillingEntitlement | FR-PAY-001, 002, 003 | BR-003 (owner) | — | — | C-2 | FR-PAY-003 (Won't) viết thành ràng buộc cấm; PD-01 (PRICE_X1/X2), PD-03 (không kênh web) |
| F14 AppSettings | FR-SET-001, FR-SET-003 (P2, `LD_AppLanguage_UC_001`) | — | — | NFR-USE-001, NFR-A11Y-001, NFR-MAINT-001 | — | §6 màu/font/bố cục; mâu thuẫn tương phản đã chốt theo PROP-01/B0 (Q-spec-01 Closed); thêm `LD_NFR_ACCESSIBILITY_243` |

Kiểm đủ (nguồn có 55 FR): ACC 3 + SES 3 + PRD 3 + AI 5 + PRE 4 + TPL 3 + TML 3 + LIVE 17 (001→F10; 002/003/004→F07; 005/006/007→F08; 008/009/010→F09; 011/012→F07; 013→Deferred F07; 014/015/016/017→F10) + RPT 3 + DICT 3 + PAY 3 + SET 3 + ADM 2 = 55. NFR 17 = PERF 3 + REL 2 + BAT + THERM + OEM + ACC + SEC 3 + PRIV 2 + USE + A11Y + MAINT. BR 8, AC 8, C 4 đều có chủ.

## 2a. Gán mục PROP-01 → function (không phải ID nguồn; chủ dự án duyệt 2026-12-14)

| Mục | Function chủ | Function có sửa theo | UC mới |
|---|---|---|---|
| A1 chế độ khách | F01 | F02, F03, F12, F13 | `LD_AccountAuth_UC_004`, `_005` |
| A2 cách đăng nhập khả thi | F01 | — | (sửa `LD_AccountAuth_UC_001`) |
| A3 đăng xuất, mục Tài khoản | F01 | F13 (xóa bộ nhớ đệm quyền lợi) | `LD_AccountAuth_UC_006`, `_007` |
| A4 trang web xin xóa tài khoản | F01 | — | `LD_AccountAuth_UC_008` |
| B0 màu tương phản | F14 | F07, F08 | — |
| B1 chủ đề | F14 | — | `LD_AppTheme_UC_001` |
| B2 bảng màu (P2) | F14 | — | `LD_AppTheme_UC_002` |
| B3 màu chữ teleprompter, giãn dòng (P2) | F14 | F07 | `LD_DisplaySettings_UC_004` |
| B4 ngôn ngữ (P2) | F14 | — | `LD_AppLanguage_UC_001` |
| B5 phản hồi cảnh báo (P2) | F14 | F08, F09 | `LD_AlertFeedback_UC_001` |
| B6 dữ liệu của tôi (P2) | F01 | F14 (vị trí ở S12) | `LD_LocalData_UC_001..004` |
| B7 về ứng dụng và hỗ trợ | F14 | — | `LD_AboutSupport_UC_001`, `_002` |
| C1 nhập kịch bản | F02 | F04 | `LD_TemplateLibrary_UC_005` |
| C2 từ khóa riêng (P2) | F14 (giao diện), F05 (hợp nhất) | F04, F08, F11 | `LD_PersonalKeywords_UC_001`, `LD_EffectiveRules_UC_002` |
| C3 nghe thử (P3) | F10 | — | `LD_Rehearsal_UC_002` |

Ngoài bảng hợp đồng: F14 thêm `LD_DisplaySettings_UC_005` (thứ tự tám mục của S12). Tổng: 20 + 1 = 21 UC mới.

## 3. Thông tin tham chiếu (không bắt buộc phủ)
BG-1..BG-5, A-1..A-6, G1..G13, S01..S14 là thông tin; RK-1..RK-6 xử lý theo PD-08 (nhãn `Deferred-Risk (PD-08)`, xem `deferred.md`).

## 4a. ID NFR cố định toàn dự án (bắt buộc dùng đúng số này; chống trùng giữa các file — A-010)

| NFR nguồn | ID SWE.1 | Function viết |
|---|---|---|
| NFR-PERF-001 | LD_NFR_PERFORMANCE_001 | F08 |
| NFR-PERF-002 | LD_NFR_PERFORMANCE_002 | F07 |
| NFR-PERF-003 | LD_NFR_PERFORMANCE_003 | F10 |
| NFR-ACC-001 | LD_NFR_PERFORMANCE_004 | F05 |
| NFR-REL-001 | LD_NFR_RELIABILITY_001 | F10 |
| NFR-REL-002 | LD_NFR_RELIABILITY_002 | F10 |
| NFR-OEM-001 | LD_NFR_RELIABILITY_003 | F10 |
| NFR-BAT-001 | LD_NFR_RESOURCE_001 | F10 |
| NFR-THERM-001 | LD_NFR_RESOURCE_002 | F10 |
| NFR-SEC-001 | LD_NFR_SECURITY_001 | F03 |
| NFR-SEC-002 (bảng người dùng + RLS) | LD_NFR_SECURITY_002 | F01 |
| NFR-SEC-003 | LD_NFR_SECURITY_003 | F03 |
| NFR-SEC-002 (từ điển chỉ admin ghi) | LD_NFR_SECURITY_004 | F12 |
| NFR-PRIV-001 | LD_NFR_PRIVACY_001 | F01 |
| NFR-PRIV-002 | LD_NFR_PRIVACY_002 | F01 |
| NFR-USE-001 | LD_NFR_USABILITY_001 | F14 |
| NFR-A11Y-001 | LD_NFR_ACCESSIBILITY_001 | F14 |
| NFR-MAINT-001 | LD_NFR_MAINTAINABILITY_001 | F14 |

NFR phụ (một NFR nguồn cần >1 block, hoặc yêu cầu phi chức năng do agent suy ra từ FR): đánh số `100 + 10×nn + k` với nn = số function (F07 → 171..179; F10 → 201..209; F14 → 241..249…) và k = 1..9, cùng category; `Source reference` vẫn trích mã nguồn. Số trong bảng trên không được dùng cho NFR khác.

## 4. Phân loại NFR → category ID (A-003)
| NFR nguồn | `LD_NFR_<CATEGORY>` |
|---|---|
| NFR-PERF-001/002/003 | PERFORMANCE |
| NFR-ACC-001 (độ chính xác guardian) | PERFORMANCE |
| NFR-REL-001/002, NFR-OEM-001 | RELIABILITY |
| NFR-BAT-001, NFR-THERM-001 | RESOURCE |
| NFR-SEC-001/002/003 | SECURITY |
| NFR-PRIV-001/002 | PRIVACY |
| NFR-USE-001 | USABILITY |
| NFR-A11Y-001 | ACCESSIBILITY |
| NFR-MAINT-001 | MAINTAINABILITY |
