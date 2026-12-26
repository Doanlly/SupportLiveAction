# FIX LOG — LiveDirectorClock (F09)

**Function:** LiveDirectorClock (F09), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_LiveDirectorClock.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-21
**Căn cứ:** gói đề xuất PROP-02 (quyết định A-SP-48..64, `shared_ports.md` v1.2); báo cáo review tĩnh (9 phát hiện) và động (7 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F09-200..220` trong `docs/SWE.2/QA/LiveDirectorClock_QA_Log.md`

Ghi chú đánh số: cột "Finding" dùng S01..S09 cho báo cáo tĩnh và D01..D07 cho báo cáo động, đúng số F01..F09 và F01..F07 của từng báo cáo.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, quyết định) | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Defect | Đã sửa | §2.1 (CMP-CORE-RPT chỉ phụ thuộc CMP-CORE-CLK-RES); §2.2.2 #17; §2.4 #3 (bên dùng chỉ ClockPresenter); A-F09-201 | `ReportRepository` không còn đọc `DirectorClock.state`; F11 đọc `resultsFor` và lấy thời gian đã trôi qua từ `EndedHandover` (A-SP-49) |
| S02 | Serious | Defect | Đã sửa | §2.1 (CMP-LIVE-CLOCK, CMP-LIVE-PANIC phụ thuộc CMP-CORE-LSH; R-03, R-44, R-45); §2.2.2 #4, #23; §2.3; §2.4 #46 (`LiveStateReader.state`, DESIGNED A-SP-48), #55 (`LiveStateWriter.publish`); INIT bước 1 và 3; UC_001 SQ_001, SQ_003; 4 sequence nạp nút; A-F09-200 | `DirectorClock` và `PanicController` không còn phụ thuộc `LiveEngine`, hết vòng Hilt; chỉ `LiveEngine` ghi pha |
| S03 | Medium | Request | Đã sửa (phần F09) | §2.2.1 PanicTemplateRepository; §2.4.1 (mã bộ, nhãn, 6 văn bản hệ thống); A-F09-202 | F09 là nguồn duy nhất của bộ panic theo loại phiên; việc F02 bỏ `panicLabels` ghi ở "Cần điều phối" |
| S04 | Medium | Request | Đã sửa | §2.2.1.11; §2.4 #22, #23; `registry_additions/LiveDirectorClock.md`; A-F09-203 | `PanicTextComposer` chuyển sang gói `app.livedirector.ui.live.panic.domain`; `component_registry.md` cần cập nhật (Cần điều phối) |
| S05 | Medium | Request | Đã sửa | §2.2.1.10; §2.4.1 PanicState; INIT bước 1 (hai hàng `AppDispatchers.default`, `LiveStateReader.state`) và bước 3; PB UC_002 SQ_001 hàng 4.1.1.1; §3.2; §3.3; A-F09-204 | `PanicController` singleton có scope riêng; collector tạo một lần; không bao giờ hủy |
| S06 | Medium | Request | Đã sửa | §2.4.1 MilestoneResultEntity; A-F09-205 | Bỏ `createdAtMs` vì không ai đọc |
| S07 | Medium | Request | Đã sửa | §2.2.1.11; §2.4 #47 (`Result<List<MatchHit>>`, DESIGNED A-SP-12); §2.4.1 PanicSaveOutcome.NotChecked, PanicEditorUiState; chuỗi `panic_editor_not_checked`; PB UC_003 SQ_001 và SQ_003 (nhánh `break [the scan failed]`) + ma trận; A-F09-206 | Quét lỗi nghĩa là chưa kiểm tra: không lưu, giữ chữ đã gõ, người dùng lưu lại được |
| S08 | Medium | Question | Đã sửa | §2.3 R-58..R-61; §2.4 #56 (`suspend AppStartGate.await()`, DESIGNED A-SP-51); `DirectorClock.start`, nạp nút của `PanicController`, `PanicTextComposer` (3 sequence), `saveCustom` (hàng `AppStartGate.await` trước khi gán `ownerId`); A-F09-207 | Gói và `ownerId` luôn đã giải quyết khi tiếp tục phiên; đóng Q-if-F09-12 |
| S09 | Medium | Request | Đã sửa | §2.4 #14 (`Result<Unit>`, DESIGNED A-F09-208), #57 (`TechLogStore.append`); §2.3 R-62; UC_002 SQ_002 và SQ_003 (nhánh `alt [record returned a failure]`) + ma trận (cột TechLogStore); §3.3; A-F09-208 | Ghi lỗi trong scope kết quả riêng, không dừng đồng hồ, log không kèm nội dung mốc |
| D01 | Medium | Request | Đã sửa | Input States (ma trận và T-SEQ) của UC_001 SQ_002, SQ_005; UC_002 SQ_001, SQ_008; PB UC_001 SQ_001, SQ_002; PB UC_002 SQ_002, SQ_003; PB UC_003 SQ_001..SQ_003; A-F09-209 | Thêm cờ sound, gói Free, hướng ngang, phiên DRAFT. PB UC_002 SQ_002/003 giữ bước chuyển pha (cần để chọn văn bản Pro); Given của SRS đạt được sau hàng 3, ghi trong Input States |
| D02 | Medium | Question | Đã quyết | Description của ma trận UC_001 SQ_003, UC_003 SQ_001, PB UC_002 SQ_001; Note hàng 5 (mic), hàng 4, hàng 6; A-F09-210 | Các bước sau Output State của SRS là minh họa, ghi rõ trong Description và Note |
| D03 | Medium | Request | Đã sửa | §2.4.1 ClockState và ClockUiState (`unavailable`); chuỗi `pane_unavailable`; §2.2.1 ClockBar, ClockPresenter, DirectorClock; UC_001 SQ_001 (nhánh `break [a read failed]`, hàng 1.1.11); §3.2 mode Clock Unavailable; A-F09-211 | Lỗi `start`: phiên vẫn LIVE, pane hiện "không khả dụng", F10 ghi `TechLogStore`, F09 không gọi lại `start`. Trường mới của `ClockState` cần ghi vào `shared_ports.md` (Cần điều phối) |
| D04 | Medium | Request | Đã sửa | INIT (viết lại: bước 1, 3, dòng `Output:`); Note của mọi `ref` đến INIT ("Step 1 only" cho S10, "Step 2 only" cho S07); A-F09-213 | Giới hạn bước tự viết (A-SP-50) |
| D05 | Medium | Request | Đã sửa | UC_001 SQ_002..SQ_005; UC_002 SQ_001..SQ_009; UC_003 DirectorClock SQ_001..SQ_003; PB UC_001 SQ_003; PB UC_002 SQ_001; `Output:` ở UC_002 SQ_001 và PB UC_001 SQ_001; A-F09-214 | `ref` có tham số; hàng "N nhịp một giây trôi qua" thay cho ref thứ hai; bỏ INIT đứng riêng khi đã lồng; PB UC_002 SQ_001 dùng `ref [PB_UC_001_SQ_001]` "Step 3 only" |
| D06 | Medium | Request | Đã sửa | Như S05 (PanicState nguyên tử; `open` tra mã trong `update`; ENDED xóa nút và popup cùng lúc); INIT bước 3; PB UC_002 SQ_001; §3.3; A-F09-204 | Hết cuộc đua ENDED và chạm nút |
| D07 | Medium | Defect | Đã sửa | INIT và UC_001 SQ_001 viết lại theo thứ tự của F10: `start`, rồi `LiveStateWriter.publish(LIVE)`, rồi `ref INIT Step 1 only` (S10 mở sau cùng), rồi khung hình đầu; bốn sequence nạp nút; §1.1, §1.2; `notices()` giữ `SharedFlow(replay = 1)`; A-F09-200, A-F09-218; mở Q-spec-F09-18 (SRS-CR) | Hết xung đột giữa SAD và thứ tự bắt đầu của F10; scenario "tiếp tục sau sự cố" không có trong SRS nên chỉ nhánh `alt` checkpoint |

Tổng: 16 phát hiện: 15 Đã sửa (S01, S02, S03 phần F09, S04, S05, S06, S07, S08, S09, D01, D03, D04, D05, D06, D07), 1 Đã quyết (D02; các thay đổi trực tiếp đã làm trong SAD), 0 Chưa sửa.

Thay đổi khác theo PROP-02: Q-spec-F09-14 (6 văn bản hệ thống, A-F09-215), Q-spec-F09-17 (không telemetry `milestone_done`, A-F09-216), A-SP-57 (cột bảng và `sync = false`, A-F09-217), chuỗi giao diện chưa có trong SRS (A-F09-212), `TimeSource.elapsedNanos` bằng `SystemClock.elapsedRealtimeNanos()` (A-F09-219). Gợi ý của F08 (Guardian arm trước đồng hồ) đã dùng: mốc không bao giờ đến trước `arm` (INIT, SQ_001, A-F09-218).

Phạm vi sửa: 27 trên 27 T-SEQ và 27 ma trận có thay đổi (ref, Input States, hàng mới hoặc cả ba); §2.4 từ 54 lên 57 dòng (thêm #55, #56, #57; sửa #1, #3, #14, #22, #23, #39, #43, #46, #47, #50, #53); §2.3 thêm R-57..R-62; §3.2 thêm mode Clock Unavailable; §3.3 thêm dòng scope kết quả; `registry_additions` sửa gói của PanicTextComposer và thêm dòng CMP-CORE-ACC-TECHLOG (chỉ để `check_sad` giải được ID, F01 là chủ).

## Câu hỏi đã trả lời

18 hàng Q còn Open đã đóng (Status `Closed`, Change note `2026-12-21: quyết định theo PD-09, A-F09-2nn`) và 1 hàng mới mở.

| Hàng Q | Quyết định |
|---|---|
| Q-spec-F09-14 | Agent viết 6 văn bản hệ thống, mỗi câu tối đa 80 ký tự, trung tính, không từ cấm (A-F09-215); trả lời của PROP-02 §4 |
| Q-spec-F09-15 | Chữ của 5 chuỗi chưa có trong SRS ở §2.4.1, đánh dấu "string chưa có trong SRS" (A-F09-212) |
| Q-spec-F09-16 | Chỉ đánh dấu severity 3 (A-F09-220) |
| Q-spec-F09-17 | Không gửi telemetry `milestone_done` (A-F09-216); trả lời của PROP-02 §4 |
| Q-if-F09-02 | Hợp đồng pane theo SAD F10 v1.0.3: `start` một lần rồi S10 mở sau cùng (A-F09-213, A-F09-218) |
| Q-if-F09-03 | Guardian arm trước đồng hồ (F08 đã sửa), giữ A-F09-110 (A-F09-220) |
| Q-if-F09-04 | Giữ A-F09-116; ENDED không gọi `holdForPopup` (A-F09-204) |
| Q-if-F09-05 | Giữ A-F09-108, A-F09-126 (A-F09-220) |
| Q-if-F09-07 | Giữ A-F09-103, A-F09-110 (A-F09-220) |
| Q-if-F09-11 | Giữ A-F09-111 (A-F09-220) |
| Q-if-F09-12 | Gói đọc sau `AppStartGate.await()` (A-F09-207) |
| Q-beh-F09-09 | `SystemClock.elapsedRealtimeNanos()` (A-F09-219) |
| Q-beh-F09-10 | Giữ A-F09-103, A-F09-104 (A-F09-220) |
| Q-beh-F09-11 | Giữ A-F09-104, A-F09-107 (A-F09-220) |
| Q-beh-F09-12 | Giữ A-F09-117, A-F09-118 (A-F09-220) |
| Q-beh-F09-13 | Giữ `SharedFlow(replay = 1)` kèm `resetReplayCache`, ghi phương án dự phòng (A-F09-218) |
| Q-beh-F09-14 | Giữ A-F09-118, A-F09-126 (A-F09-220) |
| Q-beh-F09-15 | Giữ A-F09-106 (A-F09-220) |

Hàng mới mở: **Q-spec-F09-18** (SRS-CR, Open): đề nghị SWE.1 thêm scenario "Tiếp tục phiên sau sự cố: đồng hồ khôi phục thời gian đã trôi qua" cho nhánh checkpoint của `DirectorClock.start`.

Không hàng nào liên quan đến tiền, chi phí cố định, dữ liệu rời máy hay ràng buộc cứng, nên không hàng nào giữ Open vì lý do đó.

## Chưa sửa và lý do

Không có phát hiện nào chưa sửa. Việc cần bên khác phối hợp (không thuộc file của F09, ghi ở báo cáo "Cần điều phối"):

- `shared_ports.md`: thêm `unavailable: Boolean` vào `ClockState` (SP-10); cột Consumers của `DirectorClock.state` chỉ còn ClockPresenter; `TechLogStore.append` có thêm bên gọi DirectorClock.
- `component_registry.md`: gói của CMP-UI-CLK-COMPOSE là `app.livedirector.ui.live.panic.domain`.
- F01: TableSpec của `milestone_results` (`sync = false`, không cột chủ, xóa và xuất qua phiên của chủ) và `panic_templates` (tên cột chuẩn, `sync = true`) cho `UserTableDao`.
- F02: chỉ giữ `panicSetCode`, bỏ `panicLabels` (F09 giữ mã nút, nhãn và văn bản hệ thống).
- F07: bỏ lệnh `holdForPopup` còn xếp hàng khi engine dừng.
- F10: xác nhận gọi `DirectorClock.start` một lần, ghi `TechLogStore` khi lỗi và mở S10 sau khi phát LIVE kể cả ở đường tiếp tục phiên.
- SWE.1: scenario tiếp tục phiên sau sự cố (Q-spec-F09-18); giả định A-F09-005 của SWE.1 (F02 chặn gói Free ở S04) đã lỗi thời vì 30 phút của gói Free chỉ áp lúc LIVE, SAD F09 không dựa vào giả định này.

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| `DirectorClock.stop` chỉ trả về sau khi ghi xong kết quả mốc (chờ tối đa 500 ms) | 2.2, 2.4 No. 2, 3.2, 3.3, ghi chú sequence kết thúc | A-SP-10, A-F09-221 |
| `registry_additions/PreCheck.md`: gói `PanicTextComposer` là `...panic.domain` (SAD F09 đã đúng) | registry_additions | — |
