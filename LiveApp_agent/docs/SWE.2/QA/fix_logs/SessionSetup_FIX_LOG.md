# FIX LOG — SessionSetup (F02)

**Function:** SessionSetup (F02) · **SAD version:** 1.0.3 (từ 1.0.1) · **Ngày:** 2026-12-21
**Căn cứ:** PROP-02 (`shared_ports.md` v1.2, `A-SP-48..A-SP-64`) và hai báo cáo review 2026-12-17 (static 8 phát hiện, dynamic 9 phát hiện). Quyết định mới đánh số `A-F02-200..218` trong `SessionSetup_QA_Log.md`.
**File sửa:** `LD_SWE2_SAD_SessionSetup.md`, `SessionSetup_QA_Log.md`, `registry_additions/SessionSetup.md`, file này. Không sửa SRS, shared_ports, registry, SAD khác.
**Kết quả kiểm:** `check_sad` 0 lỗi 0 cảnh báo; `verify_sequence --all --strict` 43 sequence, 0 lỗi 0 cảnh báo; `get_sequence_index --pending-only` 0 sequence chờ.

## Bảng phát hiện

Tên phát hiện theo số của từng báo cáo: "Static Fnn" là báo cáo static, "Dynamic Fnn" là báo cáo dynamic.

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| Static F01 — `ScriptRepository` không có nguồn `owner_id` | Serious | Defect | Đã sửa | SAD 2.1 (phụ thuộc), 2.3 #84, 2.4 #86, 2 sequence nhân bản và các sequence lưu kịch bản (step con `AppStartGate.await`, `AuthRepository.ownerId` dưới `saveScript` và `copyScript`) | A-F02-201; chữ ký SP-19 không đổi |
| Static F02 — Navigate không có bên thực hiện, S05 và S07 không có cạnh đi ra | Medium | Request | Đã sửa | SAD 2.1, 2.2.1, 2.2.2 #22, 2.3 #91..#94, 2.4 #96, 2.4.1; 8 sequence có Navigate sang S05 thêm step `AppNavHost.navigate` | A-F02-203; luồng điều hướng ghi là SRS-CR |
| Static F03 — `free_limit_reached` chưa có đường tới S13 | Medium | Question | Đã quyết | 2.4.1 (`UpgradeClicked`, `upgrade_action`), 4 sequence có nhánh `alt [user taps "Nâng cấp"]` (TemplateLibrary UC_001 SQ_004, SQ_005; UC_004 SQ_002; UC_005 SQ_012) | A-F02-204 theo A-SP-53 |
| Static F04 — "Tiếp tục phiên" ở S03 không có ở F02 | Medium | Question | Đã quyết | INIT bước 1 (`LiveEngine.recoverableSession`), 2.1, 2.2.2 #11, 2.3 #95, 2.4 #97, #98, 2.4.1 (`offer`, `ResumeOfferClicked`, `DeclineOfferClicked`) | A-F02-205 theo A-SP-62 |
| Static F05 — `addCategory` ẩn việc hạ READY về DRAFT và việc ghim `dict_version` | Medium | Defect | Đã sửa | 2.3 #16, 2.4 #32, #40, #103, #104; ProductEntry UC_001 SQ_002 viết lại | A-F02-206; `addCategory` nhận `dictVersion` |
| Static F06 — `.value` đọc một lần, không nói chờ giá trị đã nạp | Medium | Request | Đã sửa | 11 sequence đọc gói hoặc từ khóa (step `AppStartGate.await` trong `SessionRulesLoader`), 2.1 R-34, R-35, R-74, 2.3 #34, #35, #74, 2.4 #95 | A-F02-200, A-F02-207 |
| Static F07 — Danh sách bên gọi và bên dùng cổng lệch giữa các SAD | Medium | Confirm | Đã quyết | 2.4 #32 (thêm `ProductEditor`, `PreCheckService`, `CheckpointWriter`), 2.1 và 2.2.2 #23, 2.3 #96, #97 | A-F02-208; phần ngoài F02 (đổi tên `SetupViewModel`, bỏ trigger `SESSION_SETUP`) xem "Cần điều phối" |
| Static F08 — `panicLabels` có hai bản | Cosmetic | Request | Đã sửa | 2.4.1 `SessionTypeDefaults`, QA Log A-F02-132 | A-F02-209; kiểm khớp ở SWE.4 |
| Dynamic F01 — S03 không gọi `LiveEngine.recoverableSession` | Serious | Question | Đã sửa | INIT sequence và ma trận (thêm LiveEngine, AppStartGate, TimeSource), 2.4 #97 | A-F02-205 |
| Dynamic F02 — Input State của 9 scenario TemplateLibrary ghi "0 kịch bản" | Medium | Defect | Đã sửa | Ma trận và dòng `Input States` của 12 scenario: 9 TemplateLibrary (UC_001 SC_ALTERNATE_001, SC_EDGE_001, SC_EXCEPTION_001, SC_EXCEPTION_002; UC_002 SC_MAIN_001; UC_003 SC_MAIN_001, SC_EXCEPTION_001; UC_004 SC_EXCEPTION_001; UC_005 SC_EXCEPTION_004) và 3 SessionManagement (UC_001 SC_EXCEPTION_001, SC_EXCEPTION_002; UC_003 SC_EXCEPTION_001) | A-F02-210 |
| Dynamic F03 — INIT chỉ hủy collector của S07, `ProductDao.items` đọc hai lần | Medium | Request | Đã sửa | INIT: bước 5 (chỉ panel F04 mở PreCheck), bước thoát 6..9 (S07, S04, S05, S03) | A-F02-211; hai lần đọc giữ có lý do (A-F02-148) |
| Dynamic F04 — UiState đầu phát trước emission đầu của `observePhase` và `observeAll` | Medium | Request | Đã sửa | INIT (phát giá trị đầu, `flatMapLatest` theo owner id), 2.4.1 (`editable`, `loading`), 3.2 | A-F02-212 |
| Dynamic F05 — `update` và `addCategory` ghi cả dòng bằng `upsert` | Medium | Request | Đã sửa | UC_001 SQ_005 (`SessionDao.updateForm`), ProductEntry UC_001 SQ_002 (`SessionDao.appendCategory`), 2.4 #103, #104 | A-F02-206 |
| Dynamic F06 — Lỗi ghi không có step trả về ViewModel | Medium | Defect | Đã sửa | SessionManagement UC_003 SQ_001, SQ_002 (trả `StorageFailed` sau `discard`, snackbar `storage_failed`); TemplateLibrary UC_002 SQ_001 (`alt [updatePhase failed]`); 3.2 | A-F02-213 |
| Dynamic F07 — Nhân bản nhiều transaction, kill giữa chừng để lại phiên dở | Medium | Request | Đã sửa | UC_003 SQ_001, SQ_002 (`copy_pending`, `finishCopy`), INIT (`discardUnfinishedCopies`), 2.4 #99..#102, 2.4.1 (`copyPending`), 3.3 | A-F02-214; phía F01 xem "Cần điều phối" |
| Dynamic F08 — 42 `ref [INIT_SQ_001]` không giới hạn step | Medium | Request | Đã sửa | 42 dòng `ref` ghi "Steps 1 to 5 only" | Do công cụ ghi trước; không làm lại |
| Dynamic F09 — ProductEntry SQ_002 ghi sản phẩm trước rồi hạ pha ngầm | Medium | Defect | Đã sửa | ProductEntry UC_001 SQ_002 (đọc phiên, `updatePhase(DRAFT)` nếu READY, `save`, `load`, `addCategory`, `alt` lỗi) | A-F02-206; scenario không có Given READY, nhánh READY ghi là `alt` |

Tổng: 17 phát hiện — 14 đã sửa, 3 đã quyết (và đã áp dụng trong SAD), 0 chưa sửa.

## Câu hỏi đã trả lời

Đóng 15 dòng theo PD-09, Change note `2026-12-21: quyết định theo PD-09, A-F02-2nn`; không dòng nào chạm tiền, chi phí cố định, dữ liệu rời máy hay ràng buộc cứng, nên không dòng nào giữ `Open`.

- Q-spec-F02-20 (Free có chặn 30 phút ở S04?): không chặn; hạn mức ở LIVE (F10); F02 chỉ hiện thông báo không chặn khi Free và trên 30 phút (A-F02-215).
- Q-spec-F02-21 (cột `sponsored`): giữ cột; SRS-CR thêm vào SRS 7.1 (A-F02-218).
- Q-spec-F02-22 (danh sách ngành): `DictionaryStore.categories()` (A-SP-41); SRS-CR (A-F02-218).
- Q-spec-F02-23 (giấy quảng cáo "bắt buộc"): bắt buộc phải trả lời; SRS-CR (A-F02-218).
- Q-spec-F02-24 (nguồn kịch bản nhập): `MANUAL` (A-F02-218).
- Q-spec-F02-25 (chuỗi ngoài SRS): có khóa và ghi "string chưa có trong SRS", thêm 6 khóa mới; SRS-CR (A-F02-217).
- Q-if-F02-06 (`PreCheckPanel.render`): đã đối chiếu SAD F04 hàng 45 và SAD F09 hàng 26, chữ ký khớp (A-F02-218).
- Q-beh-F02-14 (đổi loại hay tài trợ của phiên READY về DRAFT): có, DRAFT trước (A-F02-206).
- Q-beh-F02-15 (xóa kịch bản có xác nhận?): không (A-F02-218).
- Q-beh-F02-16 (sửa block có đổi pha?): không (A-F02-218).
- Q-beh-F02-17 (nhân bản lỗi giữa chừng): bản ẩn `copy_pending`, `finishCopy`, dọn khi mở S03 (A-F02-214).
- Q-beh-F02-18 (pha đổi khi màn đang mở): `editable = false` đến khi có pha đầu (A-F02-212).
- Q-beh-F02-19 (đổi thứ tự block có báo PreCheck?): không (A-F02-218).
- Q-beh-F02-20 (nhập khi đã có kịch bản): mỗi phiên một kịch bản, ẩn mục nhập (A-F02-218).
- Q-beh-F02-21 (gợi ý khi gõ): sau 300 ms, `scanText` lỗi là "chưa kiểm" (A-F02-202).

Quyết định thiết kế mới (không từ câu hỏi): A-F02-200 (cổng khởi động), A-F02-201 (`ScriptRepository` tự đọc owner id), A-F02-203 (điều hướng), A-F02-204 (nút Nâng cấp), A-F02-205 (lời mời tiếp tục phiên), A-F02-206 (thứ tự và ghi theo cột), A-F02-207 (loại quan hệ), A-F02-208 (bên dùng `updatePhase`), A-F02-209 (`panicLabels`), A-F02-210..214, A-F02-216 (`UserTableDao`, A-SP-57), A-F02-217 (chuỗi mới).

## Chưa sửa và lý do

Không còn phát hiện chưa sửa trong phạm vi file của F02. Các việc ngoài phạm vi (file của function khác, `shared_ports.md`, SRS) không được sửa ở đây và nằm ở phần "Cần điều phối":

1. SAD F05, F10, F12, F13 và `shared_ports.md` (SP-06, SP-12, SP-13, SP-31) còn tên bên gọi `SetupViewModel`; F02 không có lớp này (bên gọi thật: `SessionRulesLoader`, `SessionEditor`, `ProductEditor`, `SessionDuplicator`, `SessionListViewModel`).
2. SAD F12 cần bỏ trigger `SESSION_SETUP` khỏi bên gọi: F02 không gọi `DictionarySyncManager.sync` (offline-first, A-F02-145).
3. F10: `RecoverableOffer.lastElapsedSec` (shared_ports) khác `elapsedSec` (SAD F10); F10 giao `declineResume` cho `PreLiveViewModel`, F02 để `SessionListViewModel` gọi (hàng #98 ghi `DESIGNED A-F02-205`); route `prelive` với session id mở luồng tiếp tục.
4. F01: đồng bộ lên máy chủ phải bỏ qua con của phiên có `copy_pending = 1` (sản phẩm, kịch bản, block; `timeline_items` do F06 sao chép) cho đến khi `finishCopy` xóa cờ; `UserTableDao` làm các thao tác hệ thống cho bốn bảng của F02 với `sync = true` (A-SP-57).
5. F09: A-F09-005 giả định F02 chặn 30 phút ở S04; theo PROP-02 hạn mức ở LIVE.
6. `AppNavHost.navigate(route: String, sessionId: String?)` dùng origin `DESIGNED A-SP-28` nhưng không có hàng trong `shared_ports.md`; cần thêm hoặc chấp nhận như hàng của registry mục 5.
7. SRS-CR: cột `sponsored` ở SRS 7.1; nguồn danh sách ngành; nghĩa của "bắt buộc" ở giấy quảng cáo; chuỗi ngoài SRS (`upgrade_action`, `free_live_limit_notice`, `resume_offer_action`, `resume_offer_decline`, `products_next_action`, `script_continue_action`); luồng điều hướng S03 → S04 → S05 → S07 → S08.
8. Thêm hàng `CMP-LIVE-LSL-CKPTW` (CheckpointWriter) vào registry khi gộp additions (đã lặp lại ở `registry_additions/SessionSetup.md` để `check_sad` giải được).

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Lối vào lịch sử báo cáo: mục "Lịch sử" trên S03 mở `report` không sessionId | 2.2, 2.4 No. 96, 2.4.1 | A-SP-68, A-F02-221, Q-spec-F02-27 (Open) |
| `ScriptEditorScreen` gọi `markTransformation` khi nội dung ô bằng nội dung đã lưu | 2.2, 2.3, 2.4 No. 105, 2.4.2 | A-F02-219 |
| `scanText` trả lỗi thì hiện "chưa kiểm", không coi là sạch | 2.2, 2.4 No. 84, 2.4.1, ghi chú sequence | A-F02-220 |
| "Shared types used" thêm `SessionConfig.sponsored`; `RecoverableOffer.elapsedSec` | 2.4.1 | — |
| `Platform`, `SessionType` khai báo ở `app.livedirector.matcher.model` | 2.4.1 | A-SP-66 |
| Bảng chuyển pha nhận PAUSED_MANUAL → PAUSED_INTERRUPTED | 2.2 (SessionRepository) | A-F02-222 |
