# FIX LOG — LiveTeleprompter (F07)

**Function:** LiveTeleprompter (F07), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_LiveTeleprompter.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-21
**Căn cứ:** gói đề xuất PROP-02 (quyết định A-SP-48..64, `shared_ports.md` v1.2); báo cáo review tĩnh (8 phát hiện) và động (8 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F07-201..220` trong `docs/SWE.2/QA/LiveTeleprompter_QA_Log.md` (201..217 gắn với phát hiện và điểm PROP-02, 218..220 chốt các câu hỏi mở theo PD-09)

Ghi chú đánh số: cột "Finding" dùng S01..S08 cho báo cáo tĩnh và D01..D08 cho báo cáo động, đúng số F01..F08 của từng báo cáo.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, quyết định) | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Defect | Đã sửa | §2.1 (bỏ ReportRepository, thêm CheckpointWriter và RehearsalViewModel; R-04, R-23); §2.2.2; §2.3 #4, #23; §2.4 #3 (bên dùng `position()`: TeleprompterPresenter, LiveEngine, CheckpointWriter, RehearsalViewModel); A-F07-202 | Báo cáo không đọc `TeleprompterEngine.position()` nữa; tiến độ khối đi trong `EndedHandover.blockProgress` do `LiveEngine` lấy từ `sentences()` và vị trí cuối trước khi dừng engine (INIT #4). Cột Consumers của SP-09 ở `shared_ports.md` cần sửa (xem "Cần điều phối") |
| S02 | Serious | Confirm | Đã sửa | §2.2.1 MediaKeyHandler; §2.4 #27, §2.4.1 `MediaKeyEvent`, `VolumeKey`; HandsFree SQ_001..SQ_006 (ghi chú giải mã, trả `true`); A-F07-203 | Chỉ `ACTION_DOWN` với `repeatCount` 0 phát sự kiện; `ACTION_UP` và lặp bị bỏ; callback trả `true` cho DOWN và UP của phím đã xử lý; PLAY_PAUSE, HEADSETHOOK, PLAY, PAUSE đều thành đảo giữ. `VolumeKey` có `button`, `action`, `repeatCount` |
| S03 | Medium | Question | Đã quyết | HandsFree SQ_005, SQ_006 (hàng 2.1 và 2.1.1); §2.4.1 `VolumeKey`; A-F07-204 | `LiveScreen` giữ focus ở gốc S10 và chuyển phím từ `onPreviewKeyEvent` vào `TeleprompterPane.onVolumeKey`. Chưa thử trên máy; F10 xác nhận khi viết `LiveScreen` (xem "Cần điều phối") |
| S04 | Medium | Request | Đã sửa | §2.2.1 SentencePlanner; §2.4 #8; A-F07-205 | Dấu kết câu chỉ ngắt khi theo sau là khoảng trắng hoặc hết khối; không ngắt dấu chấm giữa hai chữ số; danh sách viết tắt TP, ThS, TS, GS, PGS, Mr, Mrs, Dr, v.v, vd; chuỗi dấu tính một lần. Có mẫu kiểm thử ("199.000đ", "3.5", "TP.HCM", "v.v.", "?!") |
| S05 | Medium | Confirm | Đã sửa | §1.1; §2.1 (CMP-LIVE-TPR phụ thuộc CMP-CORE-LSH, không phụ thuộc CMP-LIVE-ENGINE; thêm CMP-CORE-LSH); §2.2.2; §2.3 #24, #39; §2.4 #38 (`LiveStateReader.state()`, Origin DESIGNED A-SP-48), #50 (`LiveStateWriter.publish`); INIT #2.1.12, #4.1.5; mọi T-SEQ có echo pha; A-F07-201 | Engine không inject `LiveEngine`; `LiveEngine` ghi pha qua `LiveStateWriter.publish`, engine đọc qua `LiveStateReader.state()`. Một chiều: `LiveEngine` gọi engine con, engine con báo ngược bằng Flow |
| S06 | Medium | Request | Đã sửa | INIT #2.1.6 .. #2.1.17 (đọc `AsrEngine.state()`, `alt`/`else` chọn Following hoặc FixedPace, cửa sổ 3 giây chỉ khi Following); §3.2 Following và FixedPace; A-F07-208, A-F07-209 | Lần LIVE đầu sau `start` khi engine đang FixedPace không phải là "quay về giọng" (thứ tự khởi động A-SP-54 làm engine sẵn sàng trước khi LIVE đến) |
| S07 | Medium | Request | Đã sửa | §2.1 R-16 và §2.3 #16 (nay `MediaSession` → `MediaKeyHandler`, "Platform to Data"); R-38 (LiveScreen → TeleprompterPane `onVolumeKey`) | Hướng callback theo quy ước: bên gọi là Platform |
| S08 | Medium | Request | Đã sửa | INIT #2.1.16.1 .. #2.1.16.4; §2.4 #25 (`setCallback(callback, handler)`), #51 `MediaSession.setFlags`, #52 `MediaSession.setPlaybackState`; A-F07-216 | `activate()` gọi được từ Default vì callback đi qua `Handler(Looper.getMainLooper())`; thêm `setFlags(FLAG_HANDLES_MEDIA_BUTTONS)` và `setPlaybackState(PAUSED)` trước `setActive(true)`. Chưa kiểm chứng trên máy tham chiếu |
| D01 | Serious | Defect | Đã sửa | §1.1; §2.2.1 TeleprompterEngine; §2.4 #36, #37 (bên dùng `LiveEngine`), #49; ScrollFallback UC_001 SQ_001 (viết lại: `LiveEngine` ghi FALLBACK, công bố, rồi `AsrEngine.stop()`), SQ_004 (viết lại: yêu cầu về giọng, `LiveEngine` gọi `AsrEngine.start`), SQ_007 (viết lại: ASR khởi động lỗi); §3.2; §3.3; A-F07-207 (A-SP-55) | F07 không gọi `AsrEngine.stop` hay `start`; đọc `AsrEngine.state()` và phát `TeleprompterEngine.status`. Đề xuất cuộn đều vẫn ở F07 |
| D02 | Medium | Request | Chưa sửa | Đã dựng lại trạng thái cho 5 ma trận: INIT, Teleprompter UC_001 SQ_006, ScrollFallback UC_001 SQ_001, SQ_004, SQ_007; A-F07-213 | 28 ma trận còn lại giữ cách mô hình trạng thái cũ (chỉ state của owner trực tiếp); chưa thêm state của pane, ASR, micro và popup. Xem "Chưa sửa và lý do" |
| D03 | Medium | Request | Đã sửa | §2.2.1 FixedPaceScroller; ScrollFallback UC_001 SQ_001 #6 và UC_002 SQ_006 #6 (thêm `else`: tín hiệu cũ hoặc tín hiệu hết kịch bản); §3.2 FixedPace; A-F07-210 | Sau câu cuối `FixedPaceScroller` phát chỉ số bằng số câu làm tín hiệu kết thúc; engine chỉ nhận chỉ số bằng con trỏ + 1 khi run là FixedPace; hết kịch bản đặt `scriptFinished` |
| D04 | Medium | Request | Đã sửa | Teleprompter UC_001 SQ_006 (matrix và T-SEQ #7.1.3: `SmartPauseMonitor.restart`, `position`; Output State); A-F07-214 | Cùng con trỏ và văn bản như MAIN_001: kết quả con trỏ câu 3 sau 0 âm tiết, câu 2 hoàn thành, 0 câu bị mất; bỏ "câu 2 sau 8 âm tiết" |
| D05 | Medium | Defect | Đã sửa | 32 hàng `ref [LD_LiveTeleprompter_INIT_SQ_001]` (Note "Steps 1 to 3 only; …"); A-F07-217 | INIT có hai bước thoát ở mức trên cùng (#4 và #5) nên công cụ `fix_init_ref_steps.py` không tự sửa; giới hạn viết tay theo A-SP-50 |
| D06 | Medium | Request | Đã sửa | 33 T-SEQ: thêm 56 dòng `Output: <Component> = <trạng thái>` lấy từ dòng "→ Output State" của ma trận; HandsFree SQ_005 (`LiveScreen`), SQ_006 (`LiveScreen`); A-F07-215 | Hai dòng đặt sai chỗ (ARW-079, ARW-082) đã chuyển và thống nhất chữ |
| D07 | Medium | Request | Đã sửa | ScrollFallback UC_001 SQ_001, SQ_004, SQ_007; INIT #4.1.1; §3.2; §3.3 (hẹn giờ yêu cầu); A-F07-207, A-F07-211 | Có trạng thái "đang chờ giọng" (`voicePending`), hẹn giờ yêu cầu 2,4 giây là coroutine con chỉ gửi tín hiệu vào hàng đợi, `stop` hủy collector và hẹn giờ; echo pha bỏ khi bằng pha ánh xạ từ yêu cầu gần nhất; chạm VOICE lần hai khi đang chờ bị bỏ; 3.2 bỏ "return to LIVE from FALLBACK" |
| D08 | Medium | Question | Đã quyết | §3.2 (Held by the user, Held by interruption); Teleprompter UC_001 SQ_006 (ghi chú); A-F07-212; `Q-spec-F07-17` (SRS-CR, Open) | F07 coi PAUSED_INTERRUPTED đến khi đang Held do người dùng là Held do gián đoạn; khi LIVE trở lại về Following (việc giữ thủ công mất). SRS 5.2 thiếu dòng chuyển PAUSED_MANUAL sang PAUSED_INTERRUPTED; F10 phải gọi `markInterrupted` cả từ PAUSED_MANUAL |

Tổng: 13 Đã sửa, 2 Đã quyết, 1 Chưa sửa (D02).

## Câu hỏi đã trả lời

Mọi câu trả lời theo PD-09 (chủ dự án đưa ý tưởng, agent chọn). Không có câu hỏi nào về tiền, chi phí cố định, dữ liệu cá nhân rời máy hay ràng buộc cứng, nên không câu nào ở lại Open vì lý do đó.

| Câu hỏi | Quyết định | Ghi chú |
|---|---|---|
| Q-spec-F07-14 | A-F07-218: thông báo tự tắt sau 5 giây | Closed |
| Q-spec-F07-15 | A-F07-218: ước lượng tới 500 câu, không giới hạn cứng | Closed |
| Q-spec-F07-16 | A-F07-206: `start` trả `Result.failure`, trạng thái UNAVAILABLE một lần, `LiveEngine` tiếp tục phiên | Closed |
| Q-if-F07-04 | A-F07-219: giữ hợp đồng pane A-SP-21; yêu cầu với F10 ở "Cần điều phối" | Closed |
| Q-if-F07-07 | A-F07-219: `holdForPopup` theo cặp, gọi lặp bị bỏ | Closed |
| Q-if-F07-08 | A-F07-218: đọc `display()` một lần lúc attach, `volumeKeysControl` mặc định tắt | Closed |
| Q-if-F07-09 | A-F07-219: `ScriptAligner` gọi ở coroutine của engine (Default) | Closed |
| Q-des-F07-01 | A-F07-219: các kiểu `TeleprompterGesture`, `MediaKeyEvent` và ba luồng chỉ đọc do điều phối viên gộp vào `shared_ports.md` | Closed |
| Q-des-F07-03 | A-F07-218: chỉ cam kết phím âm lượng vật lý của máy | Closed |
| Q-beh-F07-09 | A-F07-216: `setFlags` và `setPlaybackState(PAUSED)` trước `setActive(true)` | Closed; cần thử trên máy tham chiếu |
| Q-beh-F07-10 | A-F07-220: phím media áp từ `start` đến `stop` dù S10 ở nền | Closed |
| Q-beh-F07-11 | A-F07-220 và A-F07-212 | Closed |
| Q-beh-F07-12 | A-F07-220: giữ quy tắc bước câu của A-F07-110 | Closed |
| Q-beh-F07-13 | A-F07-210: tín hiệu hết kịch bản ở cuộn đều | Closed |
| Q-beh-F07-14 | A-F07-220: lỗi luôn được đếm, đề xuất chỉ ở Following hoặc SmartPaused | Closed |
| Q-beh-F07-15 | A-F07-212: đóng popup khôi phục trạng thái trước popup | Closed |

Câu hỏi mới mở: `Q-spec-F07-17` (SRS-CR: thêm dòng PAUSED_MANUAL sang PAUSED_INTERRUPTED vào SRS 5.2). Năm assumption cũ được ghi "sửa một phần bởi A-F07-2nn": A-F07-108, A-F07-112, A-F07-115, A-F07-126, A-F07-128.

## Chưa sửa và lý do

- **D02** (ma trận không mô hình trạng thái của pane, ASR, micro, popup, con trỏ): đã dựng lại đủ cho 5 ma trận bị chạm nhiều nhất trong gói này (INIT, Teleprompter UC_001 SQ_006, ScrollFallback UC_001 SQ_001, SQ_004, SQ_007). 28 ma trận còn lại chưa dựng lại vì mỗi ma trận phải thêm cột và dòng Input/Output State cho nhiều owner, đổi nhiều ô không thuộc các điểm PROP-02 và dễ làm lệch với T-SEQ vừa được tạo `Output:` từ chính các ma trận này. Việc cần làm: lần sửa sau thêm cột pane, ASR, micro và popup cho 28 ma trận, rồi chạy lại `check_sad` và `verify_sequence --strict`.

## Cần điều phối

Thay đổi ở file chung hoặc SAD khác (F07 không tự sửa):

1. `shared_ports.md` SP-09: cột Consumers của `TeleprompterEngine.position()` ghi `ReportRepository`; đổi thành TeleprompterPresenter, LiveEngine, CheckpointWriter, RehearsalViewModel (A-SP-49). Gộp thêm các kiểu `TeleprompterGesture`, `MediaKeyEvent`, `VolumeKey` và ba luồng `sentences()`, `status()`, `notices()` nếu chưa có (Q-des-F07-01).
2. `component_registry.md`: hàng `CMP-LIVE-LSL-CKPTW` (CheckpointWriter) nằm ở additions của cả F10 và F07; chỉ giữ một.
3. SAD F10 (LiveSessionLifecycle): (a) khi nhận mode TIMER_FALLBACK, ghi FALLBACK, công bố rồi mới gọi `AsrEngine.stop()`; (b) khi nhận mode VOICE trong FALLBACK, gọi `AsrEngine.start` (tối đa 2 giây), thành công thì ghi LIVE, thất bại hoặc quá hạn thì dừng ASR đến muộn, giữ FALLBACK và để `AsrEngine.state()` là FAILED; (c) gọi `LiveStateWriter.publish` sau mỗi lần ghi pha; (d) xử lý `TeleprompterEngine.start` trả `Result.failure` (tiếp tục LIVE, ghi `TechLogStore`); (e) lấy `sentences()` và vị trí cuối làm `EndedHandover.blockProgress` trước khi dừng engine; (f) `markInterrupted` cả từ PAUSED_MANUAL; (g) `LiveScreen` giữ focus ở gốc S10 và chuyển phím âm lượng qua `onPreviewKeyEvent` vào `TeleprompterPane.onVolumeKey`; (h) `CheckpointWriter` và `RehearsalViewModel` dùng `position()`.
4. SRS F07 hoặc SRS F10, mục 5.2: thêm dòng chuyển PAUSED_MANUAL sang PAUSED_INTERRUPTED (`Q-spec-F07-17`, SRS-CR).
5. SAD F09: `PanicController` gọi `holdForPopup` theo cặp. SAD F05: xác nhận `ScriptAligner` không giữ trạng thái và gọi được ở Default. SAD F10: xác nhận hợp đồng pane A-SP-21 (Q-if-F07-04).
