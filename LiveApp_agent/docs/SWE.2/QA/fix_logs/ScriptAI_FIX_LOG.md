# FIX LOG — ScriptAI (F03)

**Function:** ScriptAI (F03), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_ScriptAI.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-24 (đợt "2026-12-21 PROP-02 and review fixes")
**Căn cứ:** gói PROP-02 (A-SP-51, 52, 53, 60, 63; `shared_ports.md` v1.2; mục 4 là câu trả lời cho Q-spec-F03-13); báo cáo review tĩnh (10 phát hiện) và động (4 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F03-200..218` trong `docs/SWE.2/QA/ScriptAI_QA_Log.md`

Ghi chú đánh số: S01..S10 là F01..F10 của báo cáo tĩnh; D01..D04 là F01..F04 của báo cáo động.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, quyết định) | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Confirm | Đã sửa | §2.4 #42 `host(returnTarget: NavTarget, callback)`, #43 `ReturnTargetStore.remember`; §2.1 R-32; §2.2.1 AiGenScreen; UC_001 SQ_007, SQ_009; A-F03-202 | `sessionId` đi cùng `NavTarget("script_ai", sessionId)` |
| S02 | Serious | Confirm | Đã sửa | §2.2.1 AiScriptGenerator; §3.2 GENERATING; §3.3; hàng `AppDispatchers.default` ở 13 sequence sinh và tạo lại; `ScriptRepository.blocks` trước `saveNew` (UC_001 SQ_001..003); INIT bước rời S06; A-F03-200 | Chọn phương án (a): phạm vi ứng dụng. Khóa mới `ai_error_script_exists` khi người dùng đã viết kịch bản ở S07 trong lúc chờ |
| S03 | Serious | Confirm | Đã sửa | §2.4.1 hợp đồng (header, Client mapping); §2.4 #3, #8; §2.4.2 IF-AI-JWT; UC_001 SQ_007 (ghi chú `accessToken`); A-F03-201 | `verify_jwt = false`; hàm tự kiểm. Cấu hình Supabase chưa kiểm chứng (A-F03-129) |
| S04 | Medium | Request | Đã quyết | §2.4.1 SessionConfig, GenSession.sponsored, hợp đồng; §2.4 #36; §2.2.2 #16; A-F03-205 | `RuleResolver` không cần gói; thêm `sponsored`. Chủ sở hữu bộ vector kiểm thử chung Kotlin/TypeScript: chưa có, cần điều phối (đề xuất F05) |
| S05 | Medium | Confirm | Đã sửa | §2.4 #30; §2.4.1 Rules in short; A-F03-206 | `active` hoặc `canceled` còn hạn là Pro. SRS-CR: Q-spec-F03-15 |
| S06 | Medium | Request | Đã sửa | §2.1 R-33; §2.3 #33; §2.4 #44, #45; §2.4.1 GateCallback; UC_001 SQ_009 (nhánh `Để sau` / đăng nhập) | |
| S07 | Medium | Question | Đã quyết | §2.2.1 AiGenViewModel; §3.2 IDLE; A-F03-203, A-F03-204 | `Authenticating`: nút bị tắt. `AppStartGate.await()` trước `ownerId` ở 9 scenario sinh |
| S08 | Medium | Request | Đã sửa | §2.1 R-34; §2.3 #34; §2.4 #46 `AppDispatchers.default()`; §3.3 (Main, Default) | |
| S09 | Medium | Request | Đã sửa | §2.4 #21, #22 `DESIGNED A-F03-211`; Q-if-F03-03 đóng | F12 cần thêm `generate-script` vào cột Consumer (cần điều phối) |
| S10 | Medium | Request | Đã sửa | §2.4.1 Server data, AiUsageRow, hợp đồng; §2.4 #31..33; §3.1 (Input/Output State theo đơn vị); A-F03-207 | Theo A-SP-52: bảng `ai_usage`, cột `units` (đơn vị 1/4 lượt). SRS-CR: Q-spec-F03-18 |
| D01 | Serious | Confirm | Đã sửa | §2.4 #42..45; UC_001 SQ_009; §3.2 GUEST_GATED; A-F03-202 | Phía F01 đã sửa ở SAD F01 1.0.3; còn một câu cũ `host(returnRoute, callback)` trong SAD F01 (cần điều phối) |
| D02 | Medium | Request | Đã sửa | Mọi T-SEQ: hàng `Output:` và dòng `Input States:`; matrix UC_004 SQ_001, SQ_002 (luật chuyển vào Input State của DictionaryFilter) | Kiểm bằng `sad_dynamic_tools.py build`: từ 99 lệch `ARW-` còn 0 |
| D03 | Medium | Request | Đã sửa | Hàng `ref [LD_ScriptAI_INIT_SQ_001]` (Step 1 only) ở 15 sequence client; `ref [LD_ScriptGeneration_UC_001_SQ_001]` ở 10 sequence máy chủ và 4 sequence tạo lại; INIT có `Output:` ở bước mở | Số hàng trong mọi T-SEQ đã đổi theo |
| D04 | Medium | Confirm | Đã sửa | UC_001 SQ_001..003, UC_006 SQ_001, SQ_002 (nhánh `alt [S07 mở]`); §1.1; §2.4 #14; §2.4.2 IF-SCRIPT-SCAN; A-F03-210 | Giữ thiết kế F04. SRS-CR: Q-spec-F03-16 |

## Điểm PROP-02 áp dụng ngoài các phát hiện

| Quyết định | Áp dụng |
|---|---|
| A-SP-51 | `AppStartGate.await()` trước `AuthRepository.ownerId()` (§2.4 #47; A-F03-204) |
| A-SP-52 | Đơn vị 1/4 lượt ở máy khách và máy chủ; `ai_usage.units`; hạn mức 12 và 400 trong `app_config.quota` (A-F03-207) |
| A-SP-53 | Hộp hết lượt có nút `Nâng cấp` → `Navigate("plan", null)`; UC_005 SQ_005, UC_006 SQ_003 (A-F03-208) |
| A-SP-60 | `NavTarget`, `ReturnTargetStore`, `GateCallback.onSignedIn` / `onDismiss` (A-F03-202) |
| A-SP-63 | Mọi lối ra của cổng đăng nhập và hộp hết lượt có sự kiện; hộp suy ra từ `UiState.dialog` |
| PROP-02 mục 4 (Q-spec-F03-13) | `AiProvider` không phụ thuộc nhà cung cấp, model từ `AI_MODEL`, khóa là secret (A-F03-209) |

## Câu hỏi đã trả lời

| Q | Quyết định | Trạng thái |
|---|---|---|
| Q-spec-F03-12 (nhãn giọng) | `thân thiện`, `chuyên nghiệp`, `sôi động` (A-F03-212) | Closed |
| Q-spec-F03-13 (nhà cung cấp AI) | Mặc định: model gói miễn phí của Google Gemini, `AI_MODEL`, secret (A-F03-209) | **Open — chờ chủ dự án** (chi phí cố định, chữ rời máy) |
| Q-spec-F03-14 (`panic`) | Không lưu, không dùng (A-F03-213) | Closed |
| Q-if-F03-03 (DictServerDb) | `DESIGNED A-F03-211` | Closed |
| Q-if-F03-04 (cờ `autoReplaced`) | Giữ `saveBlock` đóng băng (A-F03-218) | Closed |
| Q-beh-F03-11 (chữ thông báo) | Chữ mặc định ở §2.4.1 (A-F03-214) | Closed |
| Q-beh-F03-12 (tính vào 3 kịch bản Free) | Có tính (A-F03-215) | Closed |
| Q-beh-F03-13 (thay kịch bản) | Không có (A-F03-216) | Closed |
| Q-beh-F03-14 (lưu lỗi sau khi trừ lượt) | Chấp nhận (A-F03-217) | Closed |

SRS-CR mới, đang Open: Q-spec-F03-15 (Pro gồm `canceled` còn hạn), Q-spec-F03-16 (câu "pre-check notified 1 time"), Q-spec-F03-17 (`AI_MODEL` thay `app_config.ai_model`), Q-spec-F03-18 (`ai_usage.units` thay `usage_quotas.ai_scripts_used`).

## Chưa sửa và lý do

- Không có phát hiện nào ở trạng thái "Chưa sửa".
- Còn mở ngoài SAD này: chủ sở hữu bộ vector kiểm thử chung (S04), cột Consumer ở SAD F12 (S09), câu cũ ở SAD F01 (D01), SAD F13 đọc `ai_usage.units` (S10), bốn SRS-CR.
- Chưa kiểm chứng: cấu hình `verify_jwt` và API của Supabase, API và gói miễn phí của nhà cung cấp AI.

## Kết quả kiểm tra

- `check_sad.py`: 0 lỗi, 0 cảnh báo.
- `verify_sequence.py --all --strict`: 26 sequence, 0 lỗi, 0 cảnh báo.
- `get_sequence_index.py --pending-only`: không còn sequence chờ.
- `sad_dynamic_tools.py build`: 0 lệch `ARW-` giữa matrix và T-SEQ.

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Bộ vector kiểm thử chung: dẫn chiếu tệp `matcher_vectors.json` của module `matcher` (chủ: F05) | 1.2, 2.4.2 | A-F03-219 (A-F05-203) |
| `registry_additions`: `CMP-EF-AIG-DB` dùng `ai_usage` thay `usage_quotas` | registry_additions | A-SP-65 |
