# FIX LOG — PostLiveReport (F11)

**Function:** PostLiveReport (F11) · **SAD version:** 1.0.3 (từ 1.0.2) · **Ngày:** 2026-12-21

**Căn cứ:** PROP-02 (`A-SP-49`, `A-SP-51`, `A-SP-54`, `shared_ports.md` v1.2) và hai báo cáo review 2026-12-17 (static 8 phát hiện, dynamic 6 phát hiện). Quyết định mới đánh số `A-F11-201..220`.

**File sửa:** `LD_SWE2_SAD_PostLiveReport.md`, `QA/PostLiveReport_QA_Log.md`, `_work/registry_additions/PostLiveReport.md`.

**Kết quả kiểm:** `check_sad` 0 lỗi, 0 cảnh báo (25 scenario + INIT, 26 ma trận, 26 T-SEQ, 30 dòng 2.4); `verify_sequence --all --strict` 26 sequence, 0 pending, 0 lỗi, PASS; `get_sequence_index --pending-only` rỗng.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, A-Fnn-2nn) | Ghi chú |
|---|---|---|---|---|---|
| S01 — `execution_rate` không được ghi khi báo cáo hoàn tất qua `ensureReport` | Serious | Defect | Đã sửa | 2.1 R-22; 2.3; 2.4 #22; 3.1 mọi T-SEQ có `ensureReport`; A-F11-205 | `ReportViewModel` ghi qua `CheckpointStore.saveExecutionRate` của F10. Còn khe nhỏ: tiến trình chết giữa ghi hàng READY và ghi tỷ lệ; đường đọc hàng READY từ lịch sử không ghi |
| S02 — Route `report` không `sessionId` không có step và không màn nào điều hướng tới | Medium | Question | Đã sửa | 3.1 INIT (`ScreenShown(null)` rồi `ref` lịch sử); A-F11-208 | Việc đặt liên kết ở màn khác thuộc F02, xem Cần điều phối |
| S03 — Hàng READY còn pha ENDED không có đường làm nốt | Medium | Defect | Đã sửa | 1.1; 2.2.1.4; 3.1; 3.2; 3.3; A-F11-204 | Ghi pha REPORTED trước, hàng READY sau, trong `NonCancellable`; chỉ gọi `updatePhase` khi phiên còn ENDED |
| S04 — Báo cáo của phiên quá 12 tháng hiện 0 vi phạm | Medium | Confirm | Đã sửa | 2.4 #3; 2.4.1 `ReportView`; 3.1; 3.2; A-F11-206 | `build(summary, nowMs)`; hiện "không có dữ liệu" |
| S05 — `ReportRepository` (Data) gọi `ReportCalculator` (Domain) | Medium | Request | Đã quyết | 1.2; 2.2.1; A-F11-213 | Giữ lời gọi (hàm thuần cùng module); quy tắc chung: Cần điều phối |
| S06 — `history(ownerId)` đọc `.value` một lần, không chờ nạp, không theo đổi chủ | Medium | Request | Đã sửa | 2.1 R-32; 2.4 #30; 3.1 INIT và lịch sử; A-F11-207 (`A-SP-51`) | `AppStartGate.await()` và `flatMapLatest` |
| S07 — `createFor` đọc sự kiện và kết quả mốc được ghi bất đồng bộ | Medium | Request | Đã quyết | 1.2; A-F11-214 (`A-SP-54`) | Sự kiện vi phạm: F10 chờ `disarm()` trước `createFor`. Kết quả mốc bấm ngay lúc kết thúc còn khe: Cần điều phối |
| S08 — Flow `history` và `observe` ném ngoại lệ qua biên; `observe` không có đường lỗi | Medium | Request | Đã sửa | 2.2; 3.1 lịch sử SQ_002 (nhánh lỗi); 3.2; A-F11-210 | `catch` trên mọi collector; không đổi chữ ký SP-16 |
| D01 — UC_001 SQ_008 ghi "11 events" nhưng chỉ có 8 | Medium | Defect | Đã sửa | 3.1 LD_ReportSummary_UC_001_SQ_008 và ma trận | 8 sự kiện theo SRS |
| D02 — Việc dọn 12 tháng không có message ở 3.1 | Medium | Request | Đã sửa | 3.1 LD_ReportHistory_UC_001_SQ_005; A-F11-211 | `purgeViolationSnapshots` rồi `clearViolationFigures` |
| D03 — `DictionaryStore.entry` ném lỗi không có nhánh xử lý | Medium | Request | Đã sửa | 2.1, 2.3, 2.4, 3.1: bỏ lời gọi từ điển; A-F11-201 (`A-SP-49`) | Không còn lời gọi nên không còn ngoại lệ; lệch SRS ghi ở Q-spec-F11-18 |
| D04 — Hai `ref` không giới hạn step làm lần thử lại bị đọc sai | Medium | Request | Đã sửa | 3.1 LD_ReportSummary_UC_001_SQ_010 (viết rõ các step thử lại); LD_ReportHistory_UC_001_SQ_007 (`ref` giới hạn step) | — |
| D05 — Cửa sổ "hàng READY + pha ENDED" còn do huỷ coroutine và `updatePhase` lỗi | Medium | Confirm | Đã sửa | 2.4.1 `ReportFailure` `WRITE_FAILED`; 3.1 UC_001 SQ_001 (`alt`/`else`); 3.3; A-F11-204 | Cùng cách sửa với S03 |
| D06 — Collector lịch sử bị nói đóng khi mở báo cáo trong khi SQ_003 cần nó mở | Medium | Question | Đã sửa | 2.2; 3.1 lịch sử SQ_002, SQ_003; 3.2; 3.3; A-F11-209 | Kèm: thêm `TimeSource` và `AppDispatchers` ở SQ_003, bước huỷ `observe`, bỏ qua `ScreenShown` lặp |

## Áp dụng quyết định điều phối

| Quyết định | Nội dung đã áp ở F11 | Ghi ở |
|---|---|---|
| A-SP-49 | Báo cáo chỉ dùng `EndedHandover`, repository của `core`; bỏ `DictionaryStore.entry`; dùng `ViolationEvent.replacement`; MISSED là mọi mục `mandatoryStatus` chưa SAID (PENDING hoặc REMINDED) | A-F11-201, A-F11-202, A-F11-203 |
| A-SP-51 | `AppStartGate.await()` trước khi đọc chủ | A-F11-207 |
| A-SP-54 | Thứ tự kết thúc: chờ `disarm()` rồi mới `createFor` | A-F11-214 |
| Gợi ý từ fixer khác | Xếp hạng theo `atMs`, không theo `elapsedSec` | A-F11-201 |

## Câu hỏi đã trả lời

| Q | Quyết định |
|---|---|
| Q-spec-F11-14 | A-F11-215: `LiveEngine` gọi `createFor` ở ENDED, S11 gọi `ensureReport` |
| Q-spec-F11-16 | A-F11-216: nhận từ khóa riêng bằng `source == PERSONAL` |
| Q-spec-F11-17 | A-F11-212: agent viết chữ tiếng Việt ngắn kèm khóa chuỗi (PROP-02 §4) |
| Q-beh-F11-08 | A-F11-217: `HANDOVER_MISSING`, không hiện trong lịch sử |
| Q-beh-F11-09 | A-F11-218: mốc không có kết quả là chưa trả lời |
| Q-beh-F11-10 | A-F11-219: block 0 câu không tính |
| Q-beh-F11-11 | A-F11-220: số của báo cáo là số sự kiện đọc lại |

Câu hỏi mở mới (SRS-CR, giữ `Open`): **Q-spec-F11-18** (SRS EXCEPTION_001 và Q3 đòi tra từ điển lúc hiển thị) và **Q-spec-F11-19** (Q16 và ví dụ của EDGE_004 so với MISSED của A-SP-49).

## Chưa sửa và lý do

Không có phát hiện nào ở trạng thái "Chưa sửa". Hai điểm lệch SRS (Q-spec-F11-18, -19) chờ SWE.1 vì không được sửa SRS ở đợt này.

## Cần điều phối

1. A-SP-27 và SAD F10 2.4 #28: thêm `ReportViewModel` (module `ui`) là bên gọi `CheckpointStore.saveExecutionRate` (A-F11-205).
2. A-SP-49: danh sách nguồn thiếu `TimelineRepository` (cần cho Execution Rate, A-F11-203).
3. F09: chờ ghi xong kết quả mốc trước khi `stop` trả về (A-F11-214).
4. F02: có đặt liên kết "Lịch sử" ở S03 (route `report` không `sessionId`) hay không (A-F11-208).
5. Quy tắc chung cho lời gọi Data → Domain cùng module (A-F11-213).
6. SWE.1: cập nhật SRS theo Q-spec-F11-18 và Q-spec-F11-19.

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Nguồn đọc của báo cáo gồm `TimelineRepository` | SAD đã đúng (1.2); sửa ở `shared_ports.md` mục 5 | A-SP-49, A-F11-203 |
| Lối vào chế độ lịch sử: mục "Lịch sử" của S03 | 3.1 (INIT), 3.2 (chế độ History) | A-SP-68, A-F11-208 |
| Kết quả mốc được ghi xong trước `createFor` (câu "not awaited" bỏ) | 1.2 | A-F09-221, A-F11-214 |
