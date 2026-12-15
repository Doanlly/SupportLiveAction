# Deferred / Out-of-scope — SWE.1 (LD)

Định dạng: `ID | lý do` (công cụ `build_traceability.py check --deferred` đọc từng dòng). FR `Won't` (FR-PAY-003) KHÔNG nằm ở đây vì phải được trích trong SRS (ràng buộc cấm, xem guideline §9).

## Hoãn theo phát hành (P2/P3) — không viết scenario; liệt kê ở §6 của SRS function sở hữu là `Deferred (P2)`/`Deferred (P3)`
- FR-PRD-002 | Deferred (P2) — dán link sản phẩm từ sàn (OpenGraph). Function F02 SessionSetup.
- FR-PRD-003 | Deferred (P3) — OCR bao bì on-device. Function F02 SessionSetup.
- FR-LIVE-013 | Deferred (P2) — lệnh giọng nói có từ đánh thức. Function F07 LiveTeleprompter.
- FR-LIVE-017 | Phần chấm điểm Deferred (P2); chỉ viết bản MVP rút gọn không chấm điểm ở F10 LiveSessionLifecycle (Feature Rehearsal UC_001). "Nghe thử" bằng giọng đọc của máy là UC gọn P3 `LD_Rehearsal_UC_002` (PROP-01/C3), không phải chấm điểm.
- FR-RPT-002 | Deferred (P2) — gợi ý cải thiện bằng AI. Function F11 PostLiveReport.
- FR-DICT-003 | Deferred (P2) — người dùng báo cáo từ cấm mới. Function F12 DictionarySync.
- FR-SET-003 | P2 — giao diện tiếng Anh (MVP chỉ tiếng Việt; chuỗi PHẢI nằm trong tài nguyên → thuộc NFR-MAINT-001, F14). Từ 2026-12-14 đã có UC gọn `LD_AppLanguage_UC_001` (PROP-01/B4, Release P2); phần dịch tiếng Anh vẫn là sản phẩm phát hành P2.

## Rủi ro tạm bỏ qua (PD-08) — chỉ liệt kê, KHÔNG viết UC/scenario/NFR riêng
- RK-1 | Deferred-Risk (PD-08) — ASR tiếng Việt kém trong phòng ồn/giọng địa phương; giảm thiểu đã nằm trong yêu cầu FR-LIVE-004/NFR-REL-002.
- RK-2 | Deferred-Risk (PD-08) — sàn thay đổi chính sách; từ điển có phiên bản (FR-DICT-001/ADM-002).
- RK-3 | Deferred-Risk (PD-08) — báo động giả; đã có BR-007.
- RK-4 | Deferred-Risk (PD-08) — OEM diệt tiến trình; đã có NFR-OEM-001, FR-LIVE-016.
- RK-5 | Deferred-Risk (PD-08) — vi phạm chính sách Play về thanh toán/FGS; ràng buộc C-2, C-3 vẫn là yêu cầu (không hoãn).
- RK-6 | Deferred-Risk (PD-08) — người dùng tin app "đảm bảo không vi phạm"; BR-005 và quy tắc trung thực PD-05 vẫn là yêu cầu (không hoãn).

## UC gọn của gói PROP-01 (chủ dự án duyệt 2026-12-14) — không phải Deferred, nhưng KHÔNG thuộc MVP
Mỗi UC dưới đây có scenario đầy đủ nhưng `Priority` = Low, Business Rule "Phát hành P2/P3" và hàng `PROP-01/<mục> (Release P2/P3)` ở §6; không chặn việc phát hành MVP (xem QA Log A-021).
- Release P2: `LD_LocalData_UC_001..004` (F01, B6), `LD_AppTheme_UC_002` (F14, B2), `LD_DisplaySettings_UC_004` (F14, B3), `LD_AppLanguage_UC_001` (F14, B4), `LD_AlertFeedback_UC_001` (F14, B5), `LD_PersonalKeywords_UC_001` (F14, C2), `LD_EffectiveRules_UC_002` (F05, C2); cùng các scenario Low của F04, F07, F08, F09, F11 gắn với B3, B5, C2.
- Release P3: `LD_Rehearsal_UC_002` (F10, C3).

## Ngoài phạm vi MVP (thông tin, không phải ID bắt buộc)
- Nhận comment Facebook/TikTok/Shopee (§11.4, P2/P3), iOS (A-2), đồng bộ nhiều thiết bị (P3), loại phiên talkshow/đấu giá/co-host (P2, BR-002/FR-SES-002).
