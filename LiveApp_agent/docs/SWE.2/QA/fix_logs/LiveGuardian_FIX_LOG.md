# FIX LOG — LiveGuardian (F08)

**Function:** LiveGuardian (F08), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-21
**Căn cứ:** gói đề xuất PROP-02 (quyết định A-SP-48..64, `shared_ports.md` v1.2); báo cáo review tĩnh (9 phát hiện) và động (10 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F08-200..217` trong `docs/SWE.2/QA/LiveGuardian_QA_Log.md`

Ghi chú đánh số: cột "Finding" dùng S01..S09 cho báo cáo tĩnh và D01..D10 cho báo cáo động, đúng số F01..F09 và F01..F10 của từng báo cáo.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, quyết định) | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Confirm | Đã sửa | §2.4 #2 (`suspend GuardianEngine.disarm(): Unit`, Origin DESIGNED A-SP-49); §3.2 mode Finished/Disarmed; §3.3; INIT bước 4 và 8; MandatoryPhrase SQ_006 (viết lại); A-F08-201 | `disarm` không ghi `missed`: `missed` do bước xử lý ENDED ghi (khôi phục A-F08-130). Chặn đua: `disarm` kiểm pha ENDED, nếu mode chưa Finished thì chạy xử lý ENDED một lần rồi `flush`. Cần F10 gọi theo thứ tự cuối phiên (xem báo cáo) |
| S02 | Serious | Defect | Đã sửa | §2.1 (ReportRepository chỉ phụ thuộc CMP-CORE-VIOL; R-03); §2.2.2 #16; §2.3 #3; §2.4 #4 (bên dùng GuardianPresenter, LiveEngine); A-F08-202 | `ReportRepository` không còn là bên dùng của `mandatoryStatus`; trạng thái cuối do LiveEngine đọc và đưa vào EndedHandover (A-SP-49) |
| S03 | Serious | Defect | Đã sửa | §2.1 (CMP-LIVE-GUARD phụ thuộc CMP-CORE-LSH, CMP-CORE-ASG; CMP-LIVE-ENGINE); §2.2.2 #3, #20 (LiveStateHolder); §2.3 #19, #38; §2.4 #31, #51; UC001 SQ_006, SQ_010, SQ_011; MandatoryPhrase SQ_006; INIT; A-F08-200 | GuardianEngine đọc `LiveStateReader.state()` từ LiveStateHolder; LiveEngine ghi `LiveStateWriter.publish`; không còn vòng Hilt |
| S04 | Medium | Request | Đã sửa | §2.2.1 GuardianTechLog; §2.4 #54 (`suspend GuardianTechLog.purgeOlderThan`); INIT bước 4; §3.3; §3.4 hàng IO; A-F08-207 | Dọn tệp quá 30 ngày ở mỗi lần arm (qua `ViolationLogger.start`) và khi ghi. F01 cần gồm thư mục log vào lệnh xóa dữ liệu (xem báo cáo) |
| S05 | Medium | Question | Đã quyết | §2.2.1 MandatoryPhraseTracker; §2.4 #5; §2.4.1 AlertUiState; A-F08-209 | Tối đa một thẻ nhắc; `onMilestone` trả tối đa một Remind, các câu đến hạn khác giữ PENDING. Không đổi scenario |
| S06 | Medium | Request | Đã sửa | §2.1 (AlertOverlay phụ thuộc CMP-UI-STG-LIVESTD; R-40); §2.2.2 #22; §2.3 #40; §2.4 #55 + kiểu FlashSchedule ở §2.4.1; UC001 SQ_001 (matrix + T-SEQ bước 3); registry_additions; A-F08-208 | Một hàng vẽ ở SQ_001, áp dụng cho mọi sequence có viền nháy |
| S07 | Medium | Question | Đã quyết | §2.2.1 GuardianTechLog; A-F08-207 | Giữ GuardianTechLog là ngoại lệ có chủ ý của A-SP-32 (phải ghi được khi Room lỗi); lý do ghi ở mô tả thành phần |
| S08 | Medium | Request | Đã sửa | §2.4 #52 (`ViolationLogger.start`), #53 (`suspend ViolationLogger.flush`); §2.1 R-06; §3.3; INIT bước 4 và 8; A-F08-206 | Bộ tiêu thụ mốc chạy trong `arm` trên luồng matcher; coroutine ghi chạy trên scope riêng của ViolationLogger đến khi hàng đợi cạn |
| S09 | Medium | Question | Đã quyết | §2.1 R-39; §2.2.2 #21; §2.3 #39; §2.4 #50 (`suspend AppStartGate.await()`, DESIGNED A-SP-51); INIT bước 1; A-F08-205 | `arm` chờ `AppStartGate` trước khi đọc kho; không cần lời gọi cổng thứ hai ở ViolationRepository |
| D01 | Serious | Defect | Đã sửa | INIT (viết lại, nhánh `break [a read of the rules failed]`); §2.4 #1; §2.4.1 GuardianError; §3.2 mode Arming; A-F08-204 | `arm` lỗi: trả failure, mode về Disarmed, LiveEngine hủy việc bắt đầu, pha ở lại PRECHECK, hiệu ứng StartFailed (phía F10) |
| D02 | Serious | Confirm | Đã sửa | §2.4 #2; INIT bước 8; MandatoryPhrase SQ_006 bước 4 (disarm trên luồng matcher, kiểm pha, flush, thả chỉ mục/tracker/cooldown); §3.2; §3.3; A-F08-201 | Gộp với S01; `arm` đặt lại toàn bộ trạng thái |
| D03 | Medium | Request | Đã sửa | INIT (viết lại: arm, rồi ASR và pha LIVE, rồi mở S10); mọi `ref` đến INIT; §3.2 mode Listening (PRECHECK và LIVE đều nghe); A-F08-204 | Cảnh báo xảy ra trước khi pane gắn không hiện nhưng vẫn rung và ghi (chấp nhận, ghi ở Note INIT) |
| D04 | Medium | Question | Đã quyết | Ghi chú bước "pick the hit" ở mọi sequence cảnh báo; matrix tương ứng; MandatoryPhrase SQ_002..SQ_004 (ghi chú said); A-F08-210 | Giữ cửa sổ 10 s theo SRS Q11 và thêm quy tắc "nhìn thấy liên tục"; với `said` mọi văn bản đạt 0,80 làm mới thời điểm nhận dạng. Cần F05 trả một MatchHit cho mỗi lần xuất hiện |
| D05 | Medium | Request | Đã sửa | UC001 SQ_001, 002, 004, 005, 006, 007, 008, 009, 012; UC002 SQ_002, SQ_004 (đổi thứ tự: `alerts()` trước `AlertSink.dispatch`) và matrix; A-F08-211 | Thẻ nhắc giữ thứ tự cũ vì không có phản hồi thiết bị |
| D06 | Medium | Request | Đã sửa | UC001 SQ_004..007, SQ_012; UC002 SQ_002, SQ_004; MandatoryPhrase SQ_008 (thêm bước hết hạn của bộ đếm 3 s và 5 s; SQ_009 tách bước 5 thành hai); INIT bước 9 (hủy bộ đếm khi gỡ pane); A-F08-212 | Hai bộ đếm nằm ở hai bước riêng |
| D07 | Medium | Request | Đã sửa | Cột Note của 28 T-SEQ (dòng `Output:` theo matrix; INIT và SQ_006 ghi từng trạng thái chuyển tiếp); A-F08-213 | Trạng thái chứa dấu chấm phẩy đã được đổi thành dấu phẩy |
| D08 | Medium | Defect | Đã sửa | Note `ref` ở 27 sequence ("Steps 1 to 3 only"); INIT bước 1 đến 3 là phần mở đầu, bước 4 và 5 là phần thoát; A-F08-214 | Giới hạn bước tự viết (A-SP-50); SQ_006 của MandatoryPhrase cũng dùng "Steps 1 to 3 only" |
| D09 | Medium | Request | Đã sửa | MandatoryPhrase SQ_006 (viết lại: đọc trạng thái cuối, công bố ENDED, xử lý ENDED, `disarm` rồi `flush`, ghi `missed`); INIT bước 8; §2.4 #53; A-F08-201, A-F08-206 | Ghi `missed` và vi phạm cuối phiên đã xong trước khi `disarm` trả về, nên F11 đọc một lần là đủ |
| D10 | Medium | Question | Đã quyết | §2.4.1 ViolationEvent, MandatoryEvent (định nghĩa `elapsedSec`, `atMs` là khóa sắp xếp); INIT bước 3; A-F08-215 | `elapsedSec` là số giây kể từ lần `arm` gần nhất; F11 sắp theo `atMs` |

Tổng: 19 phát hiện: 14 Đã sửa (S01, S02, S03, S04, S06, S08, D01, D02, D03, D05, D06, D07, D08, D09), 5 Đã quyết (S05, S07, S09, D04, D10; các thay đổi trực tiếp đã làm trong SAD), 0 Chưa sửa.

## Câu hỏi đã trả lời

Tất cả 15 hàng Q còn Open đã đóng (Status `Closed`, Change note `2026-12-21: quyết định theo PD-09, A-F08-2nn`).

| Hàng Q | Quyết định |
|---|---|
| Q-spec-F08-13 | Giữ "Alerting" là trạng thái hiển thị của pane (A-F08-120), xác nhận ở A-F08-217 |
| Q-spec-F08-14 | Xóa cả hai bảng theo `atMs` trong một transaction (A-F08-136), xác nhận ở A-F08-217 |
| Q-spec-F08-15 | `elapsedSec` tính từ lần `arm` gần nhất; `atMs` là khóa sắp xếp: A-F08-215 |
| Q-if-F08-01 | Hợp đồng pane theo A-SP-21 (A-F08-101, 102, 118), xác nhận ở A-F08-217 |
| Q-if-F08-02 | Guardian chọn câu theo `phraseId`, nhóm sản phẩm khi thiếu (A-F08-121, 128), xác nhận ở A-F08-217 |
| Q-if-F08-03 | Ngưỡng 80 % đặt ở tracker (A-F08-127), xác nhận ở A-F08-217 |
| Q-if-F08-04 | Engine bỏ hit `allowlisted` (A-F08-122), xác nhận ở A-F08-217 |
| Q-if-F08-05 | Phát `alerts()` trước khi rung, nên không cần giả định về `pulse` không chặn cho đường 300 ms: A-F08-211 |
| Q-if-F08-06 | `receivedAtNanos` cùng gốc với `TimeSource.elapsedNanos()` (A-F08-143), xác nhận ở A-F08-217 |
| Q-beh-F08-12 | Một cảnh báo cho mỗi kết quả, severity cao nhất (A-F08-122), xác nhận ở A-F08-217 |
| Q-beh-F08-13 | Cửa sổ 10 s kèm quy tắc nhìn thấy liên tục: A-F08-210 |
| Q-beh-F08-14 | Banner và thẻ đang hiện không bị xóa khi tạm dừng (A-F08-132), xác nhận ở A-F08-217 |
| Q-beh-F08-15 | Mọi văn bản đạt 0,80 làm mới thời điểm nhận dạng, các partial của một câu cho một `said`: A-F08-210 |
| Q-beh-F08-16 | Tối đa một thẻ, một Remind cho mỗi mốc: A-F08-209 |
| Q-beh-F08-17 | Chỉ dựng lại thời điểm `said` sau crash (A-F08-129), xác nhận ở A-F08-217 |

Không hàng nào liên quan đến tiền, chi phí cố định, dữ liệu rời máy hay ràng buộc cứng, nên không hàng nào giữ Open.

## Chưa sửa và lý do

Không có phát hiện nào chưa sửa. Bốn việc cần bên khác phối hợp (không thuộc file của F08, ghi ở báo cáo "Cần điều phối"): F10 gọi theo thứ tự bắt đầu và kết thúc mới; F05 trả một MatchHit cho mỗi lần xuất hiện; F01 gồm thư mục log của GuardianTechLog vào lệnh xóa dữ liệu và đặt `sync = false` cho hai bảng; điều phối viên sửa cột Consumers của SP-08 cho `mandatoryStatus`.

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Quan hệ `LiveEngine` → `GuardianEngine`: arm trước khi phiên vào LIVE | 2.1 (R-01), 2.3 dòng 1 | A-SP-54 |
