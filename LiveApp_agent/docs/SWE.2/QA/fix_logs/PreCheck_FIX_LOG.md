# FIX LOG — PreCheck (F04)

**Function:** PreCheck (F04) · **SAD version:** 1.0.3 (từ 1.0.1 và 1.0.2) · **Ngày:** 2026-12-21
**Căn cứ:** PROP-02 (`shared_ports.md` v1.2, `A-SP-48`, `A-SP-50`, `A-SP-51`, `A-SP-63`) và hai báo cáo review 2026-12-17 (static 11 phát hiện, dynamic 4 phát hiện). Quyết định mới đánh số `A-F04-200..215` trong `PreCheck_QA_Log.md`.
**File sửa:** `LD_SWE2_SAD_PreCheck.md`, `PreCheck_QA_Log.md`, `registry_additions/PreCheck.md`, file này. Không sửa SRS, shared_ports, registry, SAD khác.
**Kết quả kiểm:** `check_sad` 0 lỗi 0 cảnh báo (27 scenario và INIT, 53 dòng giao diện ở 2.4); `verify_sequence --all --strict` 28 sequence, 0 lỗi 0 cảnh báo; `get_sequence_index --pending-only` 0 sequence chờ; grep đuôi `.puml`, đường dẫn cá nhân, câu "đã được rà soát pháp lý", `returnRoute: String`, `GuardianEngine.disarm(): Unit`, `OpenGateDialog`, `GateOverrideConfirmed`, `OPENED`, "read the current value", `ref` không giới hạn: không còn kết quả trong SAD.

## Bảng phát hiện

Số theo từng báo cáo: S01..S11 là báo cáo static (F01..F11 của báo cáo), D01..D04 là báo cáo dynamic (F01..F04 của báo cáo).

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| S01 — Chưa có hợp đồng vẽ dấu đánh dấu lên text của block do F02 giữ | Serious | Confirm | Đã quyết | SAD 2.4 #52 (`PreCheckPanel.markTransformation(blockId): VisualTransformation`), 2.2.1 `PreCheckPanel`, 2.3, 2.4.2; UC_001 SQ_002 (hàng `markTransformation`, F02 áp chỉ khi text ô soạn thảo còn bằng text đã lưu) | A-F04-204; chưa kiểm chứng cách `VisualTransformation` dịch vị trí trên trình soạn thảo của F02; F02 phải gọi hàm này (xem "Cần điều phối") |
| S02 — F04 và F02 lệch nhau về lúc lưu text đang gõ: trigger `USER_EDIT` không phát khi gõ | Serious | Defect | Đã quyết | SAD mục 1.1 (hai chỗ lệch SRS), 2.4 #2, #33, 2.4.1 `ScanTrigger`, 3.1.2; UC_001 SQ_002 (gõ: gợi ý qua `scanText`; chạm Lưu: `saveBlock`, `savedEvents`, debounce 300 ms, báo cáo, đánh dấu), UC_001 SQ_003, SQ_004, SQ_005, SQ_007, SQ_011 (hai lần Lưu cách 200 ms) | A-F04-205; Q-spec-F04-17 mở, đề nghị đổi SRS **SRS-CR-02**; phần đủ SRS cần sửa ở F02 hoặc SRS (xem "Chưa sửa và lý do") |
| S03 — `scanText` trả danh sách rỗng khi chỉ mục chưa nạp và F09 coi "không có hit" là PASSED | Serious | Defect | Đã sửa | SAD 2.4 #2 (`suspend PreCheckService.scanText(sessionId, text): Result<List<MatchHit>>`, chữ ký đúng v1.2), 2.4.1 (`ScanFailure`, `INDEX_WAIT_MAX_MS`), 3.1.2 UC_001 SQ_002, SQ_012, 3.2 (chế độ Index loading, Not checked) | A-F04-202, A-F04-203 theo A-SP-51; `IndexNotReady` sau tối đa 3 giây; bên gọi hiện "chưa kiểm", không bao giờ coi là sạch |
| S04 — `AppDispatchers` (CMP-CORE-DISP) được dùng nhưng không có trong mô hình | Medium | Request | Đã sửa | SAD 2.1 (thêm `AppDispatchers`, `AppStartGate`), 2.2.2 #17, #18, 2.3 R-41..R-45, 2.4 #49, #50 (`AppDispatchers.default()`, `.io()`, Origin `DESIGNED A-SP-18`), #51 (`suspend AppStartGate.await()`), 3.3 | A-F04-200, A-F04-201; F04 không tiêm `LiveEngine` (A-SP-48) |
| S05 — Hai chủ cho lần quét khi mở S07; `ScanTrigger.OPENED`, `TEMPLATE`, `GATE` không bao giờ dùng | Medium | Question | Đã sửa | SAD 2.2.1 `ScanScheduler`, 2.4 #9..#12, 2.4.1 `ScanTrigger` (AI_RESULT, TEMPLATE, IMPORTED, USER_EDIT, RULES_CHANGED), INIT (bước hỏi lần quét đầu `PreCheckService.scanSession` do ViewModel gọi sau `open`), UC_001 SQ_008 (ghi chú nối vào lần dựng do `open` bắt đầu) | A-F04-206; lần quét của `gate` không đi qua scheduler |
| S06 — Độ phủ câu bắt buộc đo trên văn bản toàn kịch bản nối lại, SRS nói theo "một câu" | Medium | Question | Đã quyết | SAD 2.2.1 `ScriptScanner`, 2.4 #16, #23, #24; UC_003 SQ_001, SQ_003 (độ phủ theo từng block) | A-F04-207; một câu không bao giờ nối qua hai block; còn cửa sổ nhiều câu trong một block ở F05 (xem "Cần điều phối") |
| S07 — Vòng đời `open` / `close` chưa kín với cổng bắt đầu ở S08 | Medium | Request | Đã quyết | SAD 2.4 #4, #6, #7, 3.2 (chế độ Closed, Gate dialog), 3.4 hàng 4 và 5; UC_004 SQ_001 (S07 đóng: quét theo yêu cầu, thả chỉ mục ngay, giữ báo cáo trong RAM), SQ_002, SQ_007 (không `close` sau kết quả của hộp), INIT (`open` idempotent) | A-F04-208; đóng Q-beh-F04-10 và Q-beh-F04-11; Q-spec-F04-18 mở, đề nghị thêm scenario vào SRS **SRS-CR-03** |
| S08 — `RuleIndexHolder` đọc `.value` của `StateFlow` đầu vào mà không bảo đảm đã nạp, và không quét lại khi đầu vào đổi | Medium | Request | Đã sửa | SAD 2.2.1 `RuleIndexHolder`, 2.4 #13 (`ensure` chờ `AppStartGate.await()`), #48 (`changes(): Flow<Unit>`), 3.1.1 INIT (bộ thu `changes()` và bước hủy), UC_001 SQ_012 (`ensure` chờ `AppStartGate`), 2.4 #4 (`gate` so phiên bản luật của báo cáo với hiện hành), 3.2 (`RULES_CHANGED`) | A-F04-203, A-F04-209; `gate` so phiên bản từ điển, gói và vân tay từ khóa riêng với báo cáo và quét lại nếu khác; A-SP-51 (chờ `awaitLoaded` trước lần đọc từ khóa riêng đầu tiên) |
| S09 — `gate` không đợi lần quét đang chạy dở | Medium | Request | Đã sửa | SAD 2.4 #4, 3.3; UC_004 SQ_006 viết lại (`gate` lấy khóa quét trước, chờ lần quét đang chạy rồi quyết định) | A-F04-210 |
| S10 — Không có đường lỗi khi dựng chỉ mục, đọc Room hoặc quét: "Bắt đầu" có thể treo | Medium | Request | Đã sửa | SAD 2.4 #13 (`Result<ScanRules>`), 2.4.1 (`NotCheckedReason`, `PreCheckReport.notChecked`, `PreCheckUiState.notChecked`, `GateDialogUi` biến thể "chưa kiểm được"), 3.2 (chế độ Not checked); UC_001 SQ_012 (alt/else: thất bại sau 3 giây hiện `precheck_not_checked`); 15 hàng `ensure` trong T-SEQ đổi kiểu trả `Result<ScanRules>`; UC_004 SQ_001 | A-F04-203, A-F04-214; `gate` trả BLOCKED khi chưa kiểm được và hộp có biến thể riêng; người dùng vẫn có hai nút như SRS |
| S11 — Cột Consumer của `DictionaryStore`, `EntitlementRepository`, `PersonalKeywordStore` ở SAD F12 / F13 / F14 không khớp 2.4 của F04 | Cosmetic | Request | Đã quyết | SAD 2.4 và 2.4.2 của F04 giữ nhất quán: bên dùng là `RuleIndexHolder`, không phải `PreCheckService` | Lỗi nằm ở SAD của F12, F13, F14, ngoài phạm vi của F04 (xem "Cần điều phối") |
| D01 — `PreLiveViewModel` giữ "waiting for the dialog result" mãi khi người dùng chọn "Quay lại" (CANCELLED) | Serious | Confirm | Đã sửa | SAD 2.2.1 `PreCheckViewModel`, 2.3 #35, 2.4 #46, #47, #53 (`PreLiveViewModel.uiState()`), 2.4.1 (`GateDialogResult`, `GateDialogDismissed`, `GateResult`), 3.2 (chế độ Gate dialog); UC_004 SQ_001, SQ_002, SQ_003, SQ_004, SQ_007 | A-F04-212 theo A-SP-63: hộp hiện từ `PreLiveUiState.gateDialog`; mọi lối ra (tiếp tục, quay lại, vuốt bỏ) có sự kiện `GateDialogResult` tới F10, F10 xóa `gateDialog` và `busy`; xoay màn hình vẽ lại từ trạng thái, không gửi kết quả |
| D02 — `ref [LD_PreLiveCheck_UC_001_SQ_002]` ghi "finds no hit" nhưng sequence đích kết thúc với 1 red mark; `ref` không giới hạn bước | Medium | Request | Đã sửa | UC_002 SQ_002, SQ_004 (dòng quét lại tường minh thay `ref`; alt `[fixer check]`/else; không còn `ref` trong SAD) | A-F04-213 theo A-SP-50 |
| D03 — Hai lời gọi `RuleIndexHolder.ensure` cùng lúc không dùng chung một lần dựng; 3.2 và 3.3 nói khác nhau về trigger thứ hai | Medium | Request | Đã sửa | SAD 2.4 #13, 3.2, 3.3, UC_001 SQ_008 (ghi chú nối vào lần dựng do `open` bắt đầu) | A-F04-211: một `Deferred` dựng dùng chung; lần quét đã bắt đầu không bao giờ bị hủy; `collectLatest` chỉ bỏ trigger bị thay trước khi bắt đầu |
| D04 — Kết quả của `PreCheckFixer` xử lý khác nhau giữa UC_002 và UC_003, và chỉ có nhánh `Applied` | Medium | Request | Đã sửa | SAD 2.4.1 (`FixResult`, `FixSkipReason`, khóa chuỗi), UC_002 SQ_002, SQ_004, UC_003 SQ_002 (alt `[Applied]`/else `[Skipped]` cho STALE_RANGE, BLOCK_MISSING, SAVE_FAILED: snackbar rồi `scanSession`) | A-F04-213, A-F04-214; Applied: chỉ đổi tạm khoảng được chạm, báo cáo kế tiếp là nguồn duy nhất (UC_003: cảnh báo giữ nguyên, nút chèn tắt "đang kiểm lại") |

Tổng: 15 phát hiện (11 static, 4 dynamic) — 10 đã sửa, 5 đã quyết (S01, S02, S06, S07, S11; đã áp dụng phần của F04 vào SAD), 0 chưa sửa hoàn toàn; các phần còn lại nằm ngoài F04 được ghi ở hai mục dưới.

## Phạm vi sửa trong SAD

- Mục 1: thêm hai quy tắc thiết kế (không bao giờ coi lần quét không chạy được là sạch; hai chỗ lệch SRS ghi là đề nghị đổi), cập nhật dòng cổng ở S08 (A-F04-215, SRS-CR-01).
- Mục 2: thêm `AppDispatchers` và `AppStartGate`; quan hệ R-41..R-45; 2.3 #41..#45; 2.4 thêm #48..#53 và đổi #1, #2, #4, #6, #7, #13, #43, #44, #46, #47; 2.4.1 kiểu mới (`NotCheckedReason`, `ScanFailure`, `GateDialogDismissed`, `PreLive*`, khóa chuỗi); 2.4.2 làm mới.
- Mục 3: viết lại 12 sequence (INIT, UC_001 SQ_002, SQ_012, UC_002 SQ_002, SQ_004, UC_003 SQ_002, UC_004 SQ_001, SQ_002, SQ_003, SQ_004, SQ_006, SQ_007) cùng ma trận của chúng; sửa câu chữ ở UC_001 SQ_003, SQ_004, SQ_005, SQ_007, SQ_008, SQ_011, UC_003 SQ_001, SQ_003; 15 hàng `RuleIndexHolder.ensure` đổi kiểu trả `Result<ScanRules>`; 3.2, 3.3, 3.4 cập nhật. 27 scenario của SRS và INIT vẫn có ma trận và T-SEQ đầy đủ; UC_004 SQ_005 (ALLOWED) không đổi.
- Chuỗi giao diện mới (string chưa có trong SRS, A-F04-214): `precheck_fix_stale`, `precheck_fix_block_missing`, `precheck_fix_save_failed`, `precheck_not_checked`, `gate_dialog_not_checked`.

## Câu hỏi đã trả lời

Đóng 3 dòng theo PD-09, Change note `2026-12-21: quyết định theo PD-09, A-F04-2nn`; không dòng nào chạm tiền, chi phí cố định, dữ liệu rời máy hay ràng buộc cứng.

- Q-spec-F04-16 (cổng ở S07 hay S08): giữ S08 theo A-SP-12 và A-SP-43; `gate` không đổi chữ ký; câu chữ SRS ghi thành **SRS-CR-01** (A-F04-215).
- Q-beh-F04-10 (chỉ mục thả khi nào, dựng lại khi luật đổi): thả khi `close`; `RuleIndexHolder.changes()` phát tín hiệu và service quét lại bằng trigger `RULES_CHANGED`; chờ tối đa 3 giây rồi `IndexNotReady` (A-F04-208, A-F04-209).
- Q-beh-F04-11 (báo cáo và chỉ mục khi `gate` hỏi lúc S07 đã đóng): `gate` quét theo yêu cầu, thả chỉ mục ngay sau khi quyết định, giữ báo cáo trong RAM cho hộp xác nhận và lần override; không `close` sau kết quả của hộp; `gate` chờ lần quét đang chạy (A-F04-208, A-F04-210).

Dòng mới mở và giữ `Open` (cần chủ dự án, vì đổi SRS; mặc định đã chọn nên SAD không chờ):
- Q-spec-F04-17 (SRS-CR-02): SRS nói đánh dấu đỏ 300 đến 350 ms sau lần gõ cuối, F02 chỉ lưu khi chạm Lưu; mặc định A-F04-205, chờ chủ dự án xác nhận.
- Q-spec-F04-18 (SRS-CR-03): SRS không có scenario "chạm Bắt đầu ở S08 khi S07 chưa mở"; mặc định A-F04-208, chờ chủ dự án xác nhận.

Các dòng đã `Closed` từ trước (Q-if-F04-01..05, Q-des-F04-01) chỉ được ghi chú khi A-F04-205, A-F04-212 thay quyết định cũ (Q-if-F04-03).

## Chưa sửa và lý do

- S02 (phần còn lại): đánh dấu đỏ hiện sau lần lưu, không phải 300 đến 350 ms sau lần gõ cuối như SRS UC_001 ALT_001, EDGE_001. Muốn khớp hoàn toàn cần F02 lưu nháp sau mỗi lần gõ (đổi SAD F02) hoặc đổi câu chữ SRS (SRS-CR-02, Q-spec-F04-17). F04 không tự sửa được.
- S07 (phần còn lại): SRS thiếu scenario "vào S08 khi S07 chưa mở"; SAD thực hiện bằng nhánh quét theo yêu cầu trong UC_004 SQ_001 nhưng không thêm scenario mới (SRS-CR-03, Q-spec-F04-18).
- S01: chưa kiểm chứng việc `VisualTransformation` dịch đúng vị trí trên trình soạn thảo của F02 (đo ở SWE.3); F02 phải áp `markTransformation` (xem dưới).
- S06: cửa sổ khớp qua nhiều câu trong cùng một block thuộc `Matcher.coverage` của F05; F04 chỉ đảm bảo không nối qua block.
- S11 và các chỗ sửa ở SAD khác: xem "Cần điều phối" bên dưới.

## Cần điều phối

- **F02 (SessionSetup):** (1) gọi `PreCheckPanel.markTransformation(blockId)` trong `ScriptEditorScreen` và chỉ áp khi text ô soạn thảo bằng text đã lưu (A-F04-204); (2) giữ phát `ScriptSavedEvent` MANUAL sau mỗi lần chạm Lưu và dùng `Result` của `scanText` (hiện "chưa kiểm" khi thất bại); (3) nếu chủ dự án muốn đúng SRS 300 đến 350 ms thì F02 phải lưu nháp sau mỗi lần gõ (Q-spec-F04-17).
- **F06 (TimelineScreen):** SAD F06 còn nhắc effect `OpenGateDialog` và sự kiện `GateOverrideConfirmed` (khoảng dòng 17, 70, 179, 182, 207); đổi sang hộp hiện từ `PreLiveUiState.gateDialog` và sự kiện `PreLiveUiEvent.GateDialogResult(sessionId, result)` theo A-SP-63.
- **F05:** cửa sổ khớp câu bắt buộc qua nhiều câu trong một block (A-F04-207).
- **F12, F13, F14:** cột Consumer của `DictionaryStore`, `EntitlementRepository`, `PersonalKeywordStore` nên ghi `RuleIndexHolder` (F12, F14 đang ghi `PreCheckService`; F13 chưa ghi `RuleIndexHolder`) (S11).
- **shared_ports.md:** dòng SP-02 và SP-28 có cột Consumers ghi `PreCheckService` dù F04 không đọc trạng thái live và không tiêm `LiveEngine` (A-F04-201); xem lại cho khớp A-SP-48.
- **status.md và lần cập nhật SWE.1 sau:** ghi ba đề nghị đổi SRS **SRS-CR-01** (cổng ở S08, UC_004 MAIN_001, MAIN_002), **SRS-CR-02** (đánh dấu 300 ms sau lần lưu hoặc F02 lưu nháp), **SRS-CR-03** (thêm scenario vào S08 khi S07 chưa mở).
