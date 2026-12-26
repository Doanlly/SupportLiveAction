# FIX LOG — TextMatcher (F05)

**Function:** TextMatcher (F05), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_TextMatcher.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-24 (thuộc đợt sửa 2026-12-21)
**Căn cứ:** gói đề xuất PROP-02 (`shared_ports.md` v1.2; A-SP-49, A-SP-51, A-SP-54); báo cáo review tĩnh (6 phát hiện) và động (5 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F05-200..211` trong `docs/SWE.2/QA/TextMatcher_QA_Log.md`

Ghi chú đánh số: S01..S06 là F01..F06 của báo cáo tĩnh; D01..D05 là F01..F05 của báo cáo động.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Confirm | Đã quyết | 2.4.1 hàng "Shared types used"; A-F05-200 | `Platform`, `SessionType`, `Plan` khai báo ở `app.livedirector.matcher.model`; giá trị không đổi. F02, F13 và shared_ports §2 cần ghi cùng package |
| S02 | Serious | Confirm | Đã sửa | 1.1; 2.1 đến 2.3 (AppStartGate); 2.4 hàng 14; 3.1.4, 3.1.8, 3.1.9 (15 scenario có `resolve`); A-F05-201 | Theo A-SP-51: chờ `AppStartGate.await()` trước khi đọc gói và từ khóa riêng. Sau 2 giây cổng vẫn mở với giá trị mặc định |
| S03 | Medium | Request | Đã sửa | 1.2; 2.2.1.2; 3.1.1 (INIT); A-F05-202 | `java.text.Normalizer` cô lập trong `nfc` / `nfd`; `matcher` không có Hilt `@Module`. Chưa kiểm chứng bằng build |
| S04 | Medium | Request | Đã quyết | 1.2; ghi chú sau bảng 2.4.2; A-F05-203 | F05 sở hữu hợp đồng hành vi và `matcher_vectors.json`. SAD F03 cần trỏ đúng tệp này |
| S05 | Medium | Request | Đã sửa | 2.1 đến 2.4, 2.2.2, 3.3; 21 scenario đổi bên gọi (13 EffectiveRules dùng SessionRulesLoader, 5 văn bản viết dùng ScriptScanner, 3 coverage dùng MandatoryPhraseTracker); bỏ step `indexStatus` ở `LD_PhraseMatch_UC_002_SC_MAIN_001`; `registry_additions/TextMatcher.md`; A-F05-204, A-F05-208, A-F05-210 | Bỏ SetupViewModel và PreCheckService khỏi 2.1 đến 2.3; bên gọi không có scenario chỉ ghi ở 2.2.2 và cột Consumer |
| S06 | Medium | Defect | Đã sửa | Input State, message và ghi chú ở 3.1.4, 3.1.8, 3.1.9; 3.2 hàng "Plan not FREE"; A-F05-128 | "PRO" đổi thành `PRO_MONTH`; chỉ thu hẹp khi `plan` là FREE |
| D01 | Serious | Confirm | Đã quyết | `LD_PhraseMatch_UC_002_SQ_001`, `SQ_002` (message 1); 3.2 "Index not ready" | Theo A-SP-54 (nhánh A của review): LiveEngine gọi `arm` trước khi start ASR và trước LIVE; `arm` lỗi thì hủy start. SAD F10 đã ghi đúng thứ tự này |
| D02 | Medium | Confirm | Đã sửa | 3.1.1 (ghi chú hàng hủy); 3.2 "Index released"; 3.4 hàng 3; A-F05-205 | Bên giữ chỉ mục thả: `GuardianEngine.disarm` (SAD F08 đã có) và `RuleIndexHolder.release` |
| D03 | Medium | Request | Đã sửa | 7 scenario `LD_EffectiveRules_UC_001` (ALTERNATE_001..004, EDGE_001..003), ma trận và T-SEQ | Thêm step validate và `excludedInvalidRows = 0` |
| D04 | Medium | Question | Đã quyết | `LD_ScriptAlign_UC_001_SC_EXCEPTION_001`; 3.2 "No script"; 2.4.1; A-F05-206 | NO_SCRIPT là hợp đồng phòng vệ: `TeleprompterEngine.start` của F07 đã từ chối kịch bản rỗng |
| D05 | Cosmetic | Defect | Đã sửa | `LD_EffectiveRules_UC_002_SC_ALTERNATE_002` (ma trận và T-SEQ) | "10 syllables" đổi thành "11 syllables" |

Tổng: 11 phát hiện; 7 Đã sửa, 4 Đã quyết, 0 Chưa sửa.

## Yêu cầu từ Function khác đã xử lý

| Nguồn | Yêu cầu | Xử lý |
|---|---|---|
| F08 | `findForbidden` trả một `MatchHit` cho mỗi lần xuất hiện | Xác nhận: 2.2.1.1, 2.4 hàng 2 và 3, 2.4.1 `MatchHit`; A-F05-207 |
| F07 (Q-if-F07-09) | `ScriptAligner` không giữ trạng thái, gọi được trên Default | Xác nhận: 2.2.1.4, 3.3, ghi chú luồng ở 3.1.6 và 3.1.7; A-F05-208 |
| A-SP-51 | Từ khóa riêng nạp xong trước lần đọc đầu; chỉ mục chưa sẵn sàng là "chưa kiểm" | 1.1, 3.2 "Index not ready", `LD_PhraseMatch_UC_001_SC_EXCEPTION_001`; A-F05-201 |

## Câu hỏi đã trả lời

| Q | Quyết định |
|---|---|
| Q-spec-F05-13 | `covered` chỉ true khi đủ mọi âm tiết; F08 so `ratio ≥ 0,80`, F04 dùng `covered` (A-F05-209) |
| Q-spec-F05-14 | Một `MatchHit` cho mỗi lần xuất hiện; mục khác nhau chồng lấn đều được trả (A-F05-207) |
| Q-if-F05-01 | Bên gọi theo SAD đã chốt của F02, F04, F06, F08, F09 (A-F05-204) |
| Q-if-F05-04 | `sponsoredOnly` do F12 đặt; F02 không lọc riêng (A-F05-211) |
| Q-des-F05-01 | Giữ `Matcher.indexStatus`; chỉ ScriptScanner dùng (A-F05-210) |
| Q-des-F05-02 | Giữ `AlignCursor.NONE` làm giá trị phòng vệ (A-F05-206) |
| Q-beh-F05-03 | 10 MB cho mỗi chỉ mục; bên giữ tự thả; chưa đo (A-F05-205) |

## Chưa sửa và lý do

Không còn phát hiện nào chưa sửa trong SAD F05. Các việc nằm ở tệp của bên khác (shared_ports, SAD F02, F03, F08, F13, component_registry, SRS F05) được nêu trong báo cáo cuối cho điều phối. Các số về thời gian và bộ nhớ vẫn là ngân sách thiết kế, chưa đo.
