# FIX LOG — LiveSessionLifecycle (F10)

**Function:** LiveSessionLifecycle (F10), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_LiveSessionLifecycle.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-21
**Căn cứ:** gói đề xuất PROP-02 (quyết định A-SP-48..64, `shared_ports.md` v1.2); báo cáo review tĩnh (16 phát hiện) và động (16 phát hiện) ngày 2026-12-17; các ghi chú điều phối từ SAD v1.0.3 của F07, F08 và F02 (xem cuối tệp)
**Quyết định mới:** `A-F10-200..235` trong `docs/SWE.2/QA/LiveSessionLifecycle_QA_Log.md` (36 dòng)

Ghi chú đánh số: cột "Finding" dùng S01..S16 cho báo cáo tĩnh và D01..D16 cho báo cáo động, đúng số "Fnn" ở tiêu đề từng phát hiện của mỗi báo cáo. Các con số trong SAD là ngân sách thiết kế, chưa đo.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
|---|---|---|---|---|---|
| S05 | Medium | Defect | Đã sửa | 2.1 (4 block RELATED: `TeleprompterPane`, `AlertOverlay`, `ClockBar`, `PanicPanel`), 2.2.2 #37–#40, 2.3, 2.4 #177–#181; A-F10-208 | `LiveScreen` giữ focus ở gốc S10 và chuyển phím âm lượng bằng `onPreviewKeyEvent` tới `TeleprompterPane.onVolumeKey`; chữ ký lấy từ SAD của F07, F08, F09 |
| S06 | Medium | Request | Đã sửa | 2.4.1 (`PreLiveUiEvent.PermissionResult(permission, granted)`), `LD_LivePrecheck_UC_001_SQ_006`, `LD_LiveCheckpoint_UC_002_SQ_005`; A-F10-207 | Từ API 33 xin `POST_NOTIFICATIONS` sau quyền micro; từ chối không chặn việc bắt đầu |
| S01 | Serious | Confirm | Đã sửa | 2.2.1 `LiveEngine`, 2.4 #102 `suspend GuardianEngine.disarm(): Unit`, #189 `GuardianEngine.mandatoryStatus()`, `LD_LiveSessionEnd_UC_001_SQ_001/002/004/005`, `LD_LiveSessionEnd_UC_002_SQ_001`; A-F10-202, A-F10-221 | `disarm` chỉ xả ghi và thả chỉ mục luật, không ghi `missed`; `missed` do `ReportRepository.createFor` suy ra từ `EndedHandover.mandatoryStatus`; câu "Guardian ghi missed" đã bỏ |
| S07 | Medium | Question | Đã quyết | 3.2 (PAUSED_MANUAL, PAUSED_INTERRUPTED), `LD_LiveInterruption_UC_001`; A-F10-205 | Thêm cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED (`InterruptionRequest.Pause` cả khi đang PAUSED_MANUAL); cần đối chiếu với bảng chuyển pha của SP-03 (xem "Cần điều phối") |
| S08 | Medium | Confirm | Đã sửa | 2.1/2.3 (bỏ cạnh `CheckpointWriter → SessionRepository`), `LD_LiveCheckpoint_UC_001`, `LD_LiveSessionEnd_UC_001_SQ_005`; A-F10-209 | Chỉ `LiveEngine` ghi pha: `LiveEngine` thử lại `updatePhase(ENDED)`, `CheckpointWriter` chỉ thử lại `markEnded` |
| S09 | Medium | Request | Đã sửa | `LD_LivePrecheck_UC_002_SQ_008` (bước `startLiveWithoutAsr`, `ChooseFixedPace`), 2.4 #176; A-F10-210 | Nhánh chấp nhận lời đề nghị cuộn đều có đủ bước, dùng `ref` với giới hạn bước |
| S10 | Medium | Request | Đã sửa | 2.1, 2.2.1.15, 2.3, 2.4 #71 (`TechLogStore.append`), 2.4.1 (bỏ `TechLogEntry`), INIT (bỏ bước dọn log), các sequence ghi log; A-F10-211, A-F10-233 | Bỏ `tech_log`, `appendLog`, `purgeLogsOlderThan`, `insertLog`, `deleteLogsBefore`; `live_runs` có `sync = false` |
| S02 | Serious | Defect | Đã sửa | 2.1 (`CMP-CORE-LSH` `LiveStateHolder`), 2.3, 2.4 #15, #16, #24, #25, #72, INIT, mọi sequence đọc pha; A-F10-200 | Engine đọc pha qua `LiveStateReader`, `LiveEngine` ghi bằng `LiveStateWriter.publish`; không engine hay repository nào inject `LiveEngine`; `InterruptionHandler` gửi yêu cầu qua `requests()` |
| S03 | Serious | Request | Đã sửa | 2.1, 2.2.2 #3 và #36, 2.3, 2.4 #1, #3, #14, #21–#23, #142, `LD_LiveCheckpoint_UC_002`, `LD_LiveInterruption_UC_003_SQ_002`; A-F10-212, A-F10-235 | Theo SAD F02 v1.0.3: `SessionListViewModel` gọi `recoverableSession` và `declineResume`; "Tiếp tục phiên" mở route `prelive` kèm sessionId, `PreLiveViewModel` xin quyền micro rồi gọi `resume`; không còn `SetupViewModel` gọi nền tảng |
| S04 | Serious | Defect | Đã sửa | 2.2.1.25 (`FgsController`, CMP-LIVE-LSL-FGSCTL), 2.4 #55, #56, #82, #83, #152–#155, manifest FOREGROUND_SERVICE_MICROPHONE, `LD_LivePrecheck_UC_002_SQ_001` bước 7–9; A-F10-206 | `ServiceCompat.startForeground` với loại microphone; `suspend start(): Result<Unit>` dùng `CompletableDeferred`, hạn 2 giây, lỗi ánh xạ vào `LiveStartError.ServiceRefused`; thêm dòng vào `registry_additions` |
| S11 | Medium | Defect | Đã sửa | 2.4 #1, #3, #16, #21–#23, #63, #98, #142, 2.1/2.3; A-F10-201 | Cột Consumer khớp bên gọi thật |
| S12 | Medium | Question | Đã quyết | 2.4.1 `LiveStartError` (`GuardianUnavailable`, `AsrStartFailed`, `StorageFailed`, `ServiceRefused`, `MicPermissionMissing`), `LD_LivePrecheck_UC_002_SQ_001` bước 12, 14, 16, 18, 31, 32; A-F10-203, A-F10-217 | `arm` lỗi = hủy bắt đầu, giữ PRECHECK, `StartFailed`; lỗi Teleprompter hoặc DirectorClock = phiên vẫn LIVE, pane không dùng được, ghi `TechLogStore` |
| S13 | Medium | Request | Đã sửa | 2.2.1.19 (`<queries>` TTS_SERVICE), 2.4 #139, #140, #183–#188, 2.4.1 `TtsEvent.Error`, INIT (`TextToSpeech.create`, `onInit`, hủy đăng ký); A-F10-213 | Mỗi đăng ký có dòng hủy tương ứng |
| S14 | Medium | Request | Đã sửa | `LD_LivePrecheck_UC_002_SQ_001` bước 17 và các sequence ASR hệ thống (note của `startListening`); A-F10-214 | Intent có `EXTRA_LANGUAGE_MODEL`, `EXTRA_LANGUAGE` vi-VN, `EXTRA_PARTIAL_RESULTS`, `EXTRA_PREFER_OFFLINE` |
| S15 | Medium | Confirm | Đã sửa | 2.2.1.18 (không `MODIFY_AUDIO_SETTINGS`), 2.4 #68, #69, 2.4.1 `AudioBackup`, 2.4 #139/#140, 3.1.6; A-F10-215 | Ứng dụng không gọi `setMode`; chỉ khôi phục âm lượng media |
| S16 | Medium | Request | Đã sửa | 2.4: 15 dòng Origin → `ANDROID` (API level trong Purpose); A-F10-216 | Các dòng quyết định thiết kế vẫn giữ A-F10-121..124 ở Purpose; ghi "not verified on a device" |
| D05 | Medium | Request | Đã sửa | Ma trận `LD_LivePrecheck_UC_002_SC_ALTERNATE_002..005`, `LD_LiveInterruption_UC_003_SC_EXCEPTION_001`, `LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001/002`, `LD_LiveSessionEnd_UC_001_SC_MAIN_001`, `LD_Rehearsal_UC_001_SC_ALTERNATE_001`, `LD_Rehearsal_UC_002_SC_ALTERNATE_002`; A-F10-218 | Dòng Output State có pha, FGS, ASR, màn hình (nêu trong ô `LiveEngine` khi chỉ có `ref`); `ref` đều có `Step n` nên biết Output nào do `ref` tạo |
| D06 | Medium | Request | Đã sửa | INIT: bước 2–3 (`LiveStateHolder`), 7.1.2.2–7.1.2.3 (thu `AudioFocusMonitor.signals`, `TtsReader.events`), bước 10–12 (rời S10, hủy collector, gỡ listener nhiệt), bước 15 (`unregisterReceiver`); A-F10-219 | Matrix INIT sinh lại; `ref` INIT chỉ dùng `Steps 1 to 5 only` |
| D01 | Serious | Confirm | Đã sửa | `LD_LivePrecheck_UC_002_SQ_001` (viết lại, 32 bước): FGS và focus → `arm` → Teleprompter → DirectorClock → `AsrEngine.start` → `updatePhase(LIVE)` + `publish`; và các `ref` của `SQ_003..008`, `LD_LiveCheckpoint_UC_002_SQ_002`; A-F10-203 | Khớp A-SP-54; F09 không gọi lại `DirectorClock.start` |
| D02 | Serious | Question | Đã quyết | `LD_LivePrecheck_UC_002_SQ_001` bước 12, 14, 16, 18, 31, 32; 2.4.1 `LiveStartError`; A-F10-203, A-F10-217 | Xem S12; Q-beh-F10-21 đóng |
| D07 | Medium | Confirm | Đã sửa | `LD_LivePrecheck_UC_002_SQ_001` bước 26–27 và `LD_LiveCheckpoint_UC_002_SQ_002`; A-F10-220 | S10 mở SAU CÙNG (sau `updatePhase(LIVE)` và `publish`); Input State hai bên đã sửa |
| D08 | Medium | Confirm | Đã sửa | `LD_LiveSessionEnd_UC_001_SQ_001/005` (bước `disarm`), 2.4 #102; A-F10-221 | `disarm` thả chỉ mục luật |
| D09 | Medium | Defect | Đã sửa | `LD_LiveSessionEnd_UC_001_SQ_002/003`, `LD_LivePrecheck_UC_002_SQ_001` bước 24–25; A-F10-222 | Hủy job ở `endLive`, kiểm pha khi job chạy, `endLive` idempotent |
| D10 | Medium | Question | Đã quyết | `LD_LiveInterruption_UC_002_SQ_001/002/004`, 2.4 #44 (+ `InterruptionHandler`), 2.4.1 `AsrEvent`; A-F10-223 | Im lặng = hết phiên nhận dạng, không phải lỗi; handler bỏ qua lỗi của chính lần `start`; vòng thử lại có lối ra |
| D11 | Medium | Question | Đã quyết | `LD_LiveSessionEnd_UC_001_SQ_005`, 3.2 (ENDED); A-F10-224, A-F10-209 | Thứ tự thử lại thống nhất; thử lại dừng khi `CheckpointWriter.start` của phiên mới; app chết giữa hai lần thử được chấp nhận (xử lý như crash lần mở sau) |
| D12 | Medium | Request | Đã sửa | `LD_Rehearsal_UC_002_SQ_001` (`onDone` mỗi câu, chỉ câu cuối `abandonFocus` + `uiState`), `_SQ_002` (sự kiện TTS muộn bị bỏ qua), `_SQ_005` (`abandonFocus`), INIT; A-F10-225 | `RehearsalViewModel` dùng `TeleprompterEngine.position()` |
| D13 | Medium | Request | Đã sửa | Toàn SAD: callback Android ghi `async` (10 hàng đổi), đọc `.value` của StateFlow ghi kiểu `StateFlow<…>` (`ConsentStore.state`, `TeleprompterEngine.sentences`); A-F10-226 | Đăng ký ghi `sync` với `StateFlow`, lần phát ghi `async` với kiểu phần tử |
| D14 | Medium | Request | Đã sửa | 20 hàng `ref` (INIT `Steps 1 to 5 only`; `LD_LivePrecheck_UC_002_SQ_001` `Steps 3 to 16`, `18 to 30`, `27 to 30`; `Step 1 only` cho Checkpoint, SessionEnd, Interruption `Steps 2 to 5`, `4 to 5`, Rehearsal); A-F10-227 | Không tách sequence; ghi rõ bước dùng lại |
| D03 | Serious | Confirm | Đã sửa | `LD_LiveSessionEnd_UC_001_SQ_001/005`: đọc `GuardianEngine.mandatoryStatus` và chụp `sentences()` + vị trí cuối TRƯỚC khi phát ENDED, rồi `disarm`, rồi `EndedHandover`; 2.4 #189; A-F10-202 | `ReportRepository.createFor` suy ra MISSED từ `mandatoryStatus` |
| D04 | Serious | Confirm | Đã sửa | `LD_LivePrecheck_UC_002_SQ_001` bước 21, `LD_LiveInterruption_UC_002_SQ_001/002/004`, 3.2 (FALLBACK); A-F10-204, A-F10-223 | `LiveEngine` ghi FALLBACK + `publish` rồi mới `AsrEngine.stop()`; VOICE trong FALLBACK → `AsrEngine.start` ≤ 2 s (thành công ghi LIVE, lỗi giữ FALLBACK); `InterruptionHandler` đọc pha qua `LiveStateReader` và thoát vòng khi FALLBACK. Không thêm scenario mới vì SRS không có |
| D15 | Medium | Question | Đã quyết | `LD_LivePrecheck_UC_002_SQ_001` bước 1 (luôn đọc `snapshot()` có quyền micro và foreground), `LD_LiveCheckpoint_UC_002_SQ_002/005`; A-F10-228 | `startLive` kiểm quyền micro, trả `MicPermissionMissing` như `resume` |
| D16 | Medium | Question | Đã quyết | `LD_LiveSessionEnd_UC_001_SQ_002/003` (snackbar `free_limit_reached` có hành động "Nâng cấp" → `AppNavHost.navigate("plan", null)`), 2.4.1 (`LiveUiEvent.SnackbarAction`, `ShowSnackbar(messageKey, actionKey?)`); A-F10-229 | Chỉ điều hướng sau khi phiên đã ENDED (A-SP-53) |

**Tổng:** 32 phát hiện — Đã sửa 25, Đã quyết 7 (S07, S12, D02, D10, D11, D15, D16), Chưa sửa 0.

## Câu hỏi đã trả lời

| Câu hỏi | Quyết định | Trạng thái |
|---|---|---|
| Q-spec-F10-17 (mục thứ sáu của checklist) | Không có mục thứ sáu; tối ưu pin là dòng phụ (A-F10-134) | Closed |
| Q-spec-F10-18 (engine ASR mặc định) | Mặc định Sherpa-ONNX, SpeechRecognizer dự phòng (A-F10-231); **chờ chủ dự án xác nhận** | Open |
| Q-spec-F10-19 (bộ đếm sau crash) | Lấy từ sự kiện đã lưu (A-F10-144) | Closed |
| Q-spec-F10-20 (hạn mức Free sau "Tiếp tục") | Tính theo thời gian đã trôi qua của phiên gồm phần khôi phục (A-F10-147, A-F10-222) | Closed |
| Q-spec-F10-21 (ai cài tệp model, dung lượng) | Mô hình tải một lần qua Wi-Fi, kiểm sha256 (A-F10-231); **chờ chủ dự án xác nhận** nơi lưu và dung lượng | Open |
| Q-spec-F10-22 (chuỗi chưa có trong SRS) | Chuỗi tiếng Việt ngắn kèm khóa, ghi "string chưa có trong SRS" (A-F10-232) | Closed |
| Q-spec-F10-23 (NFR-THERM-001) | Thể hiện bằng `DeviceStatusMonitor.thermal` và `ThermalHint` (A-F10-123) | Closed |
| Q-if-F10-02 (wrapper nền tảng) | Wrapper do F10 sở hữu (A-F10-164) | Closed |
| Q-des-F10-03 (mốc bắt đầu cho DirectorClock) | F10 gọi `DirectorClock.start` duy nhất (A-SP-54); F09 nhận mốc từ `CheckpointStore.latest` (A-F10-144, A-F10-203) | Closed |
| Q-des-F10-07 (bên gọi recovery ở F02) | `SessionListViewModel` gọi `recoverableSession` và `declineResume`; `PreLiveViewModel` gọi `resume` (A-F10-212, A-F10-235) | Closed |
| Q-des-F10-09 (kiểu của bốn pane) | Giữ `state()` đúng kiểu và thêm `render`/`onVolumeKey` (A-F10-153, A-F10-208) | Closed |
| Q-beh-F10-20 (từ chối tiếp tục: có báo cáo không) | Không tạo báo cáo (A-F10-145) | Closed |
| Q-beh-F10-21 (lỗi sau khi ghi `started_at`) | Hoàn tác, giữ PRECHECK, `StartFailed` (A-F10-127, A-F10-203) | Closed |
| Q-beh-F10-22 (thoát S09 không bắt đầu) | Phiên ở lại PRECHECK (A-F10-125) | Closed |
| Q-beh-F10-23 (Kết thúc khi đang thử lại ASR) | `endLive` thắng, idempotent (A-F10-146, A-F10-222) | Closed |

Hai câu hỏi Open (Q-spec-F10-18, Q-spec-F10-21) liên quan chi phí cố định (dung lượng tệp mô hình): Phản hồi ghi "Mặc định đã chọn (A-F10-231), chờ chủ dự án xác nhận". Q-if-F10-04 và Q-des-F10-01 vốn đã Closed, được ghi thêm cập nhật (hộp xác nhận từ UiState, cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED).

Các quyết định A-F10-114, -128, -130, -136, -143, -145, -146, -147, -148, -151, -162, -168 được ghi thêm "Cập nhật 2026-12-21" trong QA Log.

## Chưa sửa và lý do

- Không có phát hiện nào còn nguyên. Các việc còn mở nằm ngoài tệp của F10:
  - Q-spec-F10-18 và Q-spec-F10-21 chờ chủ dự án (mô hình ASR mặc định, nơi lưu và dung lượng tệp).
  - Cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED (A-F10-205) cần được ghi vào bảng chuyển pha của `SessionRepository` (SP-03); `shared_ports.md` chưa sửa theo yêu cầu của F10 (không sửa tệp chung).
  - D04: không thêm scenario FALLBACK riêng cho F10 vì SRS của F10 không có scenario đó; hành vi nằm ở `LD_LivePrecheck_UC_002_SQ_001` bước 21 và 3.2.
  - API Android chưa chạy thử trên máy thật (A-F10-216): kiểm ở POC.
  - Số liệu ở 3.4 vẫn là ngân sách thiết kế, chưa đo (A-F10-161).

## Thông tin điều phối đã áp dụng

- **Từ F07 v1.0.3:** TIMER_FALLBACK → ghi FALLBACK, `LiveStateWriter.publish`, rồi `AsrEngine.stop()`; VOICE trong FALLBACK → `AsrEngine.start` tối đa 2 giây (thành công ghi LIVE, lỗi hoặc quá hạn giữ FALLBACK); `publish` sau MỌI lần ghi pha; `TeleprompterEngine.start` lỗi = phiên vẫn LIVE, pane UNAVAILABLE; chụp `sentences()` và vị trí cuối làm `blockProgress` trước khi dừng engine; `markInterrupted` cả từ PAUSED_MANUAL (nay là `InterruptionRequest.Pause`); `CheckpointWriter` và `RehearsalViewModel` dùng `TeleprompterEngine.position()`; `LiveScreen` chuyển phím âm lượng qua `onPreviewKeyEvent` vào `TeleprompterPane.onVolumeKey`. (A-F10-204, -205, -208, -209)
- **Từ F08 v1.0.3:** đọc `GuardianEngine.mandatoryStatus` trước khi phát ENDED để điền `EndedHandover.mandatoryStatus`; `suspend disarm()`; bỏ câu "Guardian records missed" (`missed` do `ReportRepository.createFor` suy ra). (A-F10-202, -221)
- **Từ F02 v1.0.3:** `SessionListViewModel` (không còn `SetupViewModel`) gọi `recoverableSession` và `declineResume`; "Tiếp tục" mở route `prelive` kèm sessionId, `PreLiveViewModel` xin quyền rồi gọi `resume`; `RecoverableOffer.elapsedSec`. (A-F10-212, -235; thêm `CMP-UI-SES-LISTVM` vào `registry_additions`)
- **`AppStartGate.await()`:** không áp dụng, vì F10 không có lời gọi nào đóng dấu `ownerId` trực tiếp (chỉ đọc `SessionRepository.get`).

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| `DirectorClock.stop` là `suspend`, chờ ghi xong kết quả mốc | 1, 2.4 No. 108, ghi chú hai sequence | A-SP-10, A-F10-236 |
| `saveExecutionRate` thêm bên gọi `ReportViewModel` (module `ui`) | 2.4 No. 28 | A-SP-27 |
| Đề nghị đổi SRS: cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED | QA Log | Q-spec-F10-25 (Open) |
