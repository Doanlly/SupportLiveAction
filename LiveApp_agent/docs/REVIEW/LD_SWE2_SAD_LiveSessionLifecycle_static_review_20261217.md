# Static Design Review — LD_SWE2_SAD_LiveSessionLifecycle.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveSessionLifecycle.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveSessionLifecycle_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveSessionLifecycle_QA_Log.md (73 assumptions A-F10-101..173, 26 câu hỏi Q-…: 15 Open đều đã có giả định, 11 Closed) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveSessionLifecycle/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 2 | 1 | 0 | 1 | 4 |
| Medium | 2 | 2 | 2 | 6 | 12 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 4 | 3 | 2 | 7 | 16 |

Phần tĩnh của LiveSessionLifecycle chặt về định danh và nhất quán nội bộ: 56 block khớp registry (DT-08), 236 quan hệ `R-nnn` của 2.1 khớp 128 dòng 2.3 theo cặp From / To và mọi interface của chúng có ở 2.4 (DT-12), 176 dòng 2.4 đều có Origin với `A-nnn` có thật (DT-02), chữ ký thuộc SP-nn khớp từng chữ với shared_ports.md. Bốn điểm nặng nhất: (1) F02 vòng phụ thuộc Hilt giữa LiveEngine và cả năm engine con (GuardianEngine, TeleprompterEngine, DirectorClock, InterruptionHandler, CheckpointWriter), mẫu chung nhiều SAD, F10 là đầu mối của mọi vòng; (2) F04 hợp đồng bắt đầu dịch vụ nền: `Service.startForeground` bản ba tham số cần API 29 trong khi minSdk 28, và `start(): Result<Unit>` đồng bộ không nhận được lỗi của `startForeground`; (3) F01 `disarm` được F10 mô tả là nơi ghi `missed`, trái A-F08-130; (4) F03 SetupViewModel (Presentation) gọi thẳng `RuntimePermissionApi` và `AppNavHost` ở 2.1 / 2.3 / 2.4. Mẫu chung (a) `ReportRepository` là Consumer của cổng engine: không có ở F10 (kiểm DT-12, DT-13: `ReportRepository` chỉ là Provider của `createFor` và Consumer của `SessionRepository.updatePhase`). Các điểm thuộc luồng thời gian (thứ tự khởi động, `arm` thất bại, đua `AsrEngine.stop` ở FALLBACK) ghi ở mục "Chuyển cho dynamic".

## A.1 Xác định đủ block

Đã xét BLK-01 .. BLK-56 (DT-08): 56 block đều có ở 2.1 và 2.2, ID / Layer khớp registry; 24 MAIN ở 2.2.1 và 32 RELATED ở 2.2.2. BLK-57 .. BLK-61 là block kỳ vọng nhưng vắng (bốn Composable pane và điểm bắt phím âm lượng, báo ở F05); BLK-62 (`TechLogStore`) báo ở F10. Platform: mọi API Android đi qua adapter Data hoặc block RELATED `PLT-*` (DEP-01 .. DEP-16, PLT-01 .. PLT-15), ngoại lệ SetupViewModel (F03). Quyền Android (DT-11): RECORD_AUDIO, FOREGROUND_SERVICE, FOREGROUND_SERVICE_MICROPHONE đúng; POST_NOTIFICATIONS thiếu bước xin (F06); MODIFY_AUDIO_SETTINGS và `<queries>` của TTS thiếu (F13, F15).

### F05 — LiveScreen là host của bốn pane nhưng 2.1 / 2.3 / 2.4 của F10 không có quan hệ tới pane và không có điểm móc phím âm lượng

Dữ liệu: BLK-02, BLK-57, BLK-58, BLK-59, BLK-60, BLK-61, REL-241, REL-242, REL-243, REL-244, REL-245, IFC-185, IFC-186, IFC-187, IFC-188, IFC-189, NEED-28, SCR-03, TRG-13, PLT-13, RSP-22

```text
Severity: Medium
Type: Defect
Description: [ST-A5] 2.2.1.2 ghi LiveScreen là host của pane F07, F08, F09, nhưng F10 không có quan hệ LiveScreen tới TeleprompterPane, AlertOverlay, ClockBar, PanicPanel và không có hook nhận phím âm lượng.
  Chi tiết: 2.2.1.2 (L460–478) nói LiveScreen "host of the panes of F07, F08 and F09". Nhưng 2.1 L137 chỉ cho LiveScreen phụ thuộc CMP-UI-LIVEVM, CMP-UI-NAV, PLT-WINDOW; quan hệ của LiveScreen là R-06, R-07, R-08, R-17, R-213, R-214 (2.3 #5, #6, #14, #119); 2.4 chỉ có #4–#6, #14, #157, #158. Ngược lại, các SAD cung cấp pane đều ghi LiveScreen là Consumer: T-SEQ và 2.4 của SAD F07 (#31 `TeleprompterPane.render`, #32 `TeleprompterPane.onVolumeKey`, L447–448), 2.4 #28 của SAD F08 (`AlertOverlay.render`, L468), 2.4 #32 / #33 của SAD F09 (`ClockBar.render`, `PanicPanel.render`, L641–642; PanicPanel còn nhận hướng màn hình do LiveScreen đọc). LiveViewModel ghép đủ bốn `state()` (R-12 .. R-15, A-F10-153), nên phía state có đủ, phía Composable và phím thì thiếu. Q-des-F10-09 (Open) chỉ hỏi kiểu của `state()`, không hỏi Composable. SAD F07 đã nêu phía F07 của cùng lỗ hổng (báo cáo static F07, phím âm lượng).
  Vị trí: 2.1 L137; 2.2.1.2 L460–478; 2.3 #5, #6, #14, #119; 2.4 #4–#6, #14, #157, #158; QA Log Q-des-F10-09, A-F10-153.
  Bằng chứng: SAD F07 2.4 #31, #32 (L447–448); SAD F08 2.4 #28 (L468); SAD F09 2.4 #32, #33 (L641–642) và R-26, R-27 (L187–188); không có từ khóa `onVolumeKey`, `KeyEvent`, `render` trong SAD F10.
  Hậu quả runtime: người hiện thực chỉ theo F10 không biết LiveScreen phải gọi bốn Composable, truyền `onEvent` và hướng màn hình, và ai bắt phím âm lượng; pane không hiện đúng hoặc phím âm lượng vẫn đổi âm lượng media thay vì cuộn.
Suggestion: Thêm vào 2.1 / 2.2.2 bốn block RELATED (TeleprompterPane, AlertOverlay, ClockBar, PanicPanel), bốn quan hệ UI → UI ở 2.3 / 2.1 và dòng 2.4 có Consumer LiveScreen; cùng tác giả F07 chốt bên bắt phím (Activity hay modifier Compose) và ghi một dòng 2.4 cho điểm móc.
```

### F06 — POST_NOTIFICATIONS được ghi là "requested on S09" nhưng không có event, effect hay step xin quyền

Dữ liệu: PRM-04, PLT-02, NEED-04, BLK-01, BLK-04, BLK-13, IFC-190, TRN-06, RSP-24

```text
Severity: Medium
Type: Request
Description: [ST-A16] 2.2.1.13 nói POST_NOTIFICATIONS được xin ở S09 trước khi bắt đầu, nhưng mọi event, effect và step xin quyền chỉ có RECORD_AUDIO; `PermissionResult` không mang mã quyền.
  Chi tiết: L707 liệt kê `android.permission.POST_NOTIFICATIONS` (runtime, API 33+) và L709 ghi "Runtime permissions RECORD_AUDIO and POST_NOTIFICATIONS are requested on S09 before the start". Nhưng T-SEQ `LD_LivePrecheck_UC_001_SQ_006` (L1946–1949) và `LD_Rehearsal_UC_001_SQ_004` (L3909–3910) chỉ có `RequestPermission(RECORD_AUDIO)`; `PreLiveUiEvent.PermissionResult(granted: Boolean)` (2.4.1 L1312) không cho biết kết quả của quyền nào; SRS 5.2.7 chỉ yêu cầu thông báo FGS, không yêu cầu xin quyền (Q30). A-F10-135 chỉ nói "bị từ chối thì dịch vụ vẫn chạy". Từ API 33, không xin quyền thì thông báo thường trực của FGS không hiện trong khay thông báo (FG-3 của rules/android-api-constraint.md: notification bắt buộc hiển thị).
  Vị trí: 2.2.1.13 L707, L709; 2.4.1 L1312, L1318; T-SEQ `LD_LivePrecheck_UC_001_SQ_006` L1946–1949.
  Bằng chứng: A-F10-135; SRS 5.2.7; rules/android-api-constraint.md FG-3; không có step nào gọi `ActivityResultLauncher.launch` với POST_NOTIFICATIONS (DT-03 chỉ có RECORD_AUDIO).
  Hậu quả runtime: trên Android 13+ người dùng không thấy thông báo "đang thu micro" của app, hoặc người hiện thực tự thêm bước xin quyền ở chỗ không được thiết kế (có thể ở nền, vi phạm C-3).
Suggestion: Hoặc thêm bước / effect xin POST_NOTIFICATIONS ở S09 (và cho `PermissionResult` mang mã quyền, ghi hành vi khi từ chối), hoặc bỏ câu "requested on S09" và ghi POST_NOTIFICATIONS là không xin trong F10.
```

## A.2 Đúng chức năng nhiệm vụ

Đã xét NEED-01 .. NEED-30, RSP-01 .. RSP-25, STA-01 .. STA-12, TRN-01 .. TRN-34 (DT-04, DT-09, DT-10, DT-01). Owner của từng trách nhiệm đúng layer; state có một owner trừ hai ngoại lệ (F08, F10). Không báo: S13 (route `plan`): SAD F10 không nhắc và SRS F10 không có yêu cầu điều hướng khi hết hạn mức Free (chỉ thông báo `free_limit_reached` rồi S11, A-F10-147, A-F10-150).

### F01 — F10 mô tả `GuardianEngine.disarm` là nơi ghi sự kiện `missed`, trái A-F08-130 và hợp đồng `disarm` của F08

Dữ liệu: BLK-07, BLK-33, RSP-17, REL-134, IFC-102, STA-01, TRN-30, NEED-22, MAP-0906, MAP-0907

```text
Severity: Serious
Type: Confirm
Description: [ST-A10] Ma trận và T-SEQ kết thúc phiên của F10 nói `disarm` "ghi các sự kiện missed", còn A-F08-130 để Guardian ghi `missed` ở chế độ Finished và loại phương án "ghi missed trong disarm".
  Chi tiết: Ma trận `LD_LiveSessionEnd_UC_001_SC_MAIN_001` ô GuardianEngine: "Disarm and write the missed events" (L3437, MAP-0907); T-SEQ `LD_LiveSessionEnd_UC_001_SQ_001` bước 1.1.1.8: "the Guardian records missed for the mandatory sentences that were reminded and not said" (L3469). A-F08-130 (QA Log LiveGuardian) quy định: khi pha là ENDED, engine vào chế độ Finished, gọi `tracker.finish()` và xếp sự kiện `missed`, "LiveEngine gọi `disarm` sau đó"; phương án bị loại là "ghi `missed` trong `disarm`". SAD F08 2.4 #2 định nghĩa `disarm` chỉ là "cancel its collectors" (L442). F10 2.4 #102 (L1232) ghi "Disarm the Guardian at ENDED", `disarm(): Unit` không suspend và không có tín hiệu hoàn tất. A-F10-146 (thứ tự `endLive`) ghi `updatePhase(ENDED)`, phát trạng thái, rồi một chuỗi dừng engine gồm `GuardianEngine.disarm` ngay sau đó, không chờ Guardian xong `finish`. Hai SAD mô tả hai cơ chế khác nhau cho cùng một việc; cùng gốc với F01 của báo cáo static LiveGuardian. Phần thứ tự thời gian chuyển dynamic (DYN-03).
  Vị trí: 3.1.9 ma trận L3437; T-SEQ `LD_LiveSessionEnd_UC_001_SQ_001` bước 1.1.1.8 (L3469); 2.4 #102 (L1232); QA Log A-F10-146; SAD F08 2.4 #2 (L442).
  Bằng chứng: QA Log LiveGuardian A-F08-130; SRS F10 mục 1 (L197: ghi `mandatory_events`, FR-LIVE-007, thuộc LiveGuardian; Guardian chỉ phản ứng với trạng thái phiên do F10 phát); SRS F10 mục 2.3 dòng 10 (L222, ENDED: "Dừng ASR, dừng FGS, thả giữ sáng, khôi phục âm lượng", không nói disarm hay ghi `missed`).
  Hậu quả runtime: nếu `disarm` huỷ collector pha của Guardian trước khi `finish` chạy, hoặc F10 coi `disarm` là bên ghi nên không chờ, sự kiện `missed` không được ghi và báo cáo (F11) thiếu các cụm bắt buộc bị bỏ sót.
Suggestion: Chốt một bên ghi `missed` (theo A-F08-130: Guardian ghi ở chế độ Finished khi thấy ENDED) và sửa mô tả ở ma trận / T-SEQ của F10; thêm vào hợp đồng 2.4 #102 điều kiện "chỉ sau khi Finished hoàn tất" hoặc để `endLive` chờ tín hiệu Finished trước khi `disarm`; hỏi tác giả F08.
```

### F07 — Không có cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED (và FALLBACK → PAUSED_INTERRUPTED)

Dữ liệu: TRN-27, TRN-28, TRN-29, STA-01, RSP-12, CND-09, CND-10, NEED-16, BLK-08, IFC-024

```text
Severity: Medium
Type: Question
Description: [ST-A13] `markInterrupted` chỉ nhận khi pha là LIVE (A-F10-107); mất mic khi đang PAUSED_MANUAL không có pha, banner hay cách xử lý, và SAD không nói ASR có đang chạy ở pha đó không.
  Chi tiết: SRS mục 2.3 (L216–220, dòng 4, 6, 8) chỉ có LIVE → PAUSED_MANUAL, LIVE → PAUSED_INTERRUPTED, LIVE → FALLBACK; không có chuyển giữa PAUSED_MANUAL / FALLBACK và PAUSED_INTERRUPTED. A-F10-107: `LiveEngine` kiểm điều kiện "chỉ khi pha đang LIVE hoặc PAUSED_INTERRUPTED". Phần FALLBACK là có chủ ý của SRS: A-F10-012 (Q-beh-F10-04, Open; SRS L824) ghi việc xử lý gián đoạn "chỉ áp dụng khi ASR đang chạy (LIVE), ở FALLBACK không có ASR nên không có gì để tạm dừng"; 3.2 L4176 theo đó cho FALLBACK: `InterruptionHandler` không khởi động lại ASR và bỏ qua ASR state IDLE (A-SP-29). Phần PAUSED_MANUAL thì không có câu trả lời: 3.2 L4175 không nói ASR còn chạy hay không, trong khi `InterruptionHandler` vẫn `watch` suốt phiên (R-35) và `AudioFocusMonitor.signals` vẫn phát; nếu ASR còn chạy khi tạm dừng cuộn bằng tay (chế độ MANUAL chỉ đổi cách cuộn), thì mất focus hoặc mic ở đó bị `markInterrupted` từ chối và không ai báo "Mất micro". Vì liên quan câu hỏi Open có giả định nên chỉ báo Question; phần diễn biến theo thời gian chuyển dynamic (DYN-07).
  Vị trí: 2.4 #24 (L1154); 3.2 L4174–4176; QA Log A-F10-107, A-F10-162; SRS L824 (A-F10-012).
  Bằng chứng: SRS F10 mục 2.3 bảng trạng thái (L211–228, dòng 4, 6, 8, 14); không có từ khóa nào trong SAD F10 mô tả mất mic ở PAUSED_MANUAL.
  Hậu quả runtime: người bán đang tạm dừng cuộn bằng tay bị mất mic (cuộc gọi đến) nhưng app không hiện banner "Mất micro" và không tự khôi phục ASR khi cuộc gọi xong, rồi quay lại LIVE mà ASR đã chết.
Suggestion: Hỏi tác giả SRS / SAD: ở PAUSED_MANUAL ASR có chạy không; nếu có, thêm cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED và đường quay về (hoặc ghi bỏ qua có chủ ý); cập nhật 2.4 #24 và 3.2 theo quyết định.
```

### F08 — CheckpointWriter gọi `SessionRepository.updatePhase`, trong khi 1.1, 3.2 và A-SP-27 nói chỉ LiveEngine ghi pha

Dữ liệu: BLK-11, BLK-36, REL-129, IFC-098, STA-01, RSP-06, NEED-15, CND-14, MAP-0999

```text
Severity: Medium
Type: Confirm
Description: [ST-A13] CheckpointWriter là Consumer thứ hai của `SessionRepository.updatePhase` (thử lại ghi ENDED), trái 1.1 L63, 3.2 L4168 và A-SP-27 (bên gọi cho mọi pha từ PRECHECK chỉ là LiveEngine).
  Chi tiết: 1.1 L63: "LiveEngine is the only writer of the session phase through `SessionRepository.updatePhase`"; 3.2 L4168 lặp lại. A-SP-27: bên gọi mọi pha từ PRECHECK trở đi chỉ là `LiveEngine`. Nhưng R-129 (2.1 L325), 2.3 #70 (L1067) và 2.4 #98 (L1228) có CheckpointWriter gọi `updatePhase`; T-SEQ `LD_LiveSessionEnd_UC_001_SQ_005` bước 3.2 (L3667) và MAP-0999 (`LD_LiveSessionEnd_UC_001_SC_EXCEPTION_001` bước 5): "Write the phase ENDED that could not be written". Q-if-F10-01 nêu đúng điểm này nhưng được đóng bằng A-SP-26, vốn chỉ nói cột Consumers của shared_ports là chỉ dẫn; A-SP-26 không bàn quy tắc một bên ghi pha. Hai bên ghi cùng một state (ENDED) nên ai thắng khi `endLive` và vòng thử lại cùng chạy không được định (phần thời gian: DYN-05).
  Vị trí: 1.1 L63; 3.2 L4168; 2.1 R-129 (L325); 2.3 #70 (L1067); 2.4 #98 (L1228); T-SEQ `LD_LiveSessionEnd_UC_001_SQ_005` bước 3.2 (L3667).
  Bằng chứng: QA Log SharedPorts A-SP-27, A-SP-26; QA Log F10 Q-if-F10-01 (Closed), A-F10-107, A-F10-148, A-F10-162.
  Hậu quả runtime: hai nơi ghi pha; nếu CheckpointWriter ghi ENDED lại sau khi phiên đã sang REPORTED (F11 ghi), `updatePhase` phải từ chối nhưng F10 chưa mô tả kết quả; người hiện thực có thể tạo vòng thử lại vô hạn.
Suggestion: Hỏi điều phối viên xác nhận A-SP-27 có cho phép ngoại lệ này không; nếu không, để vòng thử lại chỉ lưu `markEnded` (CheckpointWriter) còn `updatePhase(ENDED)` do LiveEngine gọi khi `endLive`, và bỏ cạnh R-129.
```

### F09 — `LiveEngine.startLiveWithoutAsr` và sự kiện `ChooseFixedPace` không có step nào ở 3.1

Dữ liệu: BLK-04, BLK-07, REL-236, IFC-176, NEED-07, TRN-04, TRN-22, TRG-20, RSP-25

```text
Severity: Medium
Type: Request
Description: [ST-A11] Đường chấp nhận đề nghị cuộn đều ở S09 (A-SP-46) được thiết kế ở 1.1, 2.4 #176 và 3.2 nhưng không có step nào ở 3.1 dùng `startLiveWithoutAsr`.
  Chi tiết: `LiveEngine.startLiveWithoutAsr` (2.4 #176, L1306; R-236, L432; 2.3 #23) và `PreLiveUiEvent.ChooseFixedPace` (2.4.1 L1312) được mô tả ở 1.1 L64 và 3.2 L4172–4173 (chấp nhận thì vào LIVE như thường, pha ghi là LIVE, `TeleprompterEngine.start` thấy `AsrEngine.state` FAILED và bắt đầu ở TIMER_FALLBACK, 2.1 L169). T-SEQ `LD_LivePrecheck_UC_002_SQ_008` (L2548–2565) kết thúc ở việc hiện thông báo và đề nghị; ô bước 1.1.3 tự ghi "a path that no SRS scenario describes". DT-03 không có `MAP-` nào dùng `startLiveWithoutAsr` (DT-13: IFC-176 duy nhất không có `MAP-`). SRS `LD_LivePrecheck_UC_002_SC_EXCEPTION_002` chỉ yêu cầu hiện đề nghị; Q-spec-F10-24 đã đóng bằng A-SP-46. Phần phối hợp với F07 (`TeleprompterEngine.start` bắt đầu ở TIMER_FALLBACK) cũng chưa có step ở bên F10.
  Vị trí: 1.1 L64; 2.1 R-236 (L432); 2.4 #176 (L1306); 2.4.1 L1312; 3.2 L4172–4173; T-SEQ `LD_LivePrecheck_UC_002_SQ_008` bước 1.1.3 (L2565).
  Bằng chứng: QA Log F10 A-F10-173, Q-spec-F10-24 (Closed bởi A-SP-46); SRS `LD_LivePrecheck_UC_002_SC_EXCEPTION_002`.
  Hậu quả runtime: nhánh chấp nhận đề nghị không có thứ tự gọi (kiểm tiền cảnh, FGS, `markStarted`, `updatePhase(LIVE)`, khởi động ba engine với ASR hỏng) được xác định ở đâu; người hiện thực phải tự suy, dễ bỏ FGS hoặc checkpoint.
Suggestion: Thêm một sequence (hoặc ghi rõ ở T-SEQ `LD_LivePrecheck_UC_002_SQ_008` + ref `LD_LivePrecheck_UC_002_SQ_001`) cho nhánh chấp nhận, hoặc ghi rõ đây là đường thiết kế ngoài SRS không có scenario (như A-SP-46 đã nêu) kèm thứ tự bước.
```

### F10 — F10 dùng kho log kỹ thuật riêng (`CheckpointStore.appendLog`, bảng `tech_log`), trong khi A-SP-32 gom log kỹ thuật vào `TechLogStore.append` của F01

Dữ liệu: BLK-14, BLK-15, BLK-62, IFC-071, IFC-072, IFC-082, IFC-083, STA-08, RSP-23, NEED-26, MAP-0462, MAP-0463, MAP-0697, MAP-0698

```text
Severity: Medium
Type: Request
Description: [ST-A12] F10 tự giữ `tech_log` (Room), `CheckpointStore.appendLog` và dọn 30 ngày, còn A-SP-32 gom log kỹ thuật vào cổng chung `TechLogStore.append` của F01 và loại phương án "mỗi Function tự có kho log".
  Chi tiết: 2.4 #71, #72 (L1201–1202), #82, #83 (L1212–1213); A-F10-117, A-F10-118 (bảng `tech_log`); INIT dọn log quá 30 ngày (MAP-0001); ghi log ghi đè của PreCheck (`LD_LivePrecheck_UC_002_SC_ALTERNATE_002`, MAP-0462, MAP-0463) và log khởi động lại ASR (`LD_LiveInterruption_UC_002_SC_EXCEPTION_001`, MAP-0697, MAP-0698). A-SP-32 (SharedPorts_QA_Log L48): `TechLogStore.append(source, message)` của F01 là cổng chung (SP-20), "mỗi Function tự có kho log" là phương án bị loại. SAD F10 không nhắc `TechLogStore` (tìm không có). Hệ quả: hai kho log, hai chỗ dọn 30 ngày, và dòng ghi đè của F04 (qua `TechLogStore`) tách khỏi dòng "các mục đã ghi đè" của F10 (MAP-0462). Cùng mẫu với F07, F08 của các báo cáo khác (kho log riêng của chức năng).
  Vị trí: 2.4 #71, #72, #82, #83 (L1201–1202, L1212–1213); 2.2.1.14, 2.2.1.15; QA Log F10 A-F10-117, A-F10-118, A-F10-165.
  Bằng chứng: SharedPorts_QA_Log A-SP-32; shared_ports.md SP-20 (L200); MAP-0462, MAP-0463, MAP-0001.
  Hậu quả runtime: hai bảng log với hạn 30 ngày khác nhau; người dùng / hỗ trợ không có một nơi xem log kỹ thuật của phiên; dung lượng tăng gấp đôi.
Suggestion: Chuyển các ghi log của F10 sang `TechLogStore.append(source, message)` (thêm F10 vào Consumers của SP-20) và bỏ `tech_log` / `appendLog` / `purgeLogsOlderThan` / `insertLog` / `deleteLogsBefore`; nếu cần giữ riêng thì ghi lý do và Q-… hỏi điều phối viên.
```

## B. Quan hệ

Đã xét REL-001 .. REL-245, PAIR-01 .. PAIR-18, INIT-01 .. INIT-05 (DT-12). 2.1 ↔ 2.3 ↔ 2.4 nhất quán (script). Ô ST-B4: 6 dòng UI → Platform là API gắn UI; 3 dòng Presentation → Data (R-48, R-50, R-131) là interface do Domain sở hữu (A-SP-24) nên được; hai dòng vi phạm ở F03. Mẫu chung (a) (`ReportRepository` là Consumer của cổng engine): không có ở F10.

### F02 — Vòng phụ thuộc Hilt giữa LiveEngine và GuardianEngine, TeleprompterEngine, DirectorClock, InterruptionHandler, CheckpointWriter (mẫu chung nhiều SAD)

Dữ liệu: BLK-07, BLK-08, BLK-11, BLK-33, BLK-34, BLK-35, REL-020, REL-021, REL-022, REL-024, REL-033, REL-034, REL-035, REL-036, REL-037, REL-085, REL-086, REL-087, REL-133, REL-134, REL-137, REL-139, REL-141, REL-142, REL-144, REL-145, REL-146, REL-227, REL-234, REL-239, IFC-015, IFC-016, CND-08, INIT-01, INIT-02

```text
Severity: Serious
Type: Defect
Description: [ST-B6] LiveEngine inject cả năm engine con và cả năm lại inject LiveEngine (qua `LiveEngine.state` hoặc lời gọi ngược): đồ thị Hilt có vòng; thêm một vòng ẩn qua `LiveActivityGate`.
  Chi tiết: Mẫu chung nhiều SAD (đã gặp ở F07, F08, F09; F10 là đầu mối chung của các vòng đó), đề nghị điều phối viên quyết một lần. Cặp tạo vòng (REL- ứng với R-nnn): LiveEngine ↔ GuardianEngine: REL-020 (Guardian thu `LiveEngine.state`) với REL-133, REL-134 (LiveEngine gọi `arm`, `disarm`); LiveEngine ↔ TeleprompterEngine: REL-021 với REL-137, REL-139, và REL-141, REL-234 (LiveEngine thu `position()`, `sentences()`); LiveEngine ↔ DirectorClock: REL-022 với REL-144, REL-145; LiveEngine ↔ InterruptionHandler: REL-033, REL-034, REL-037 với REL-035, REL-036; LiveEngine ↔ CheckpointWriter: REL-024 với REL-085, REL-086, REL-087, và REL-142 (CheckpointWriter thu `TeleprompterEngine.position`). Bằng chứng ở hai phía: 2.1 cột Phụ thuộc của LiveEngine liệt kê InterruptionHandler, CheckpointWriter, GuardianEngine, TeleprompterEngine, DirectorClock (L142) và từng engine liệt kê CMP-LIVE-ENGINE (L143, L146, L168, L169, L170); 2.3 có hai dòng ngược chiều cho mỗi cặp (#17 / #74, #18 / #77 / #79, #19 / #82, #21 / #57, #26 / #27 / #28). Không có cơ chế phá vòng nào (`Provider`, `Lazy`, cổng state tách riêng) ở 2.1–2.3 hay 3.x (tìm "Provider", "Lazy", "cycle" không có kết quả). Vòng ẩn thứ hai: LiveEngine cài interface `LiveActivityGate` của core (REL-227, 2.3 #124) và inject EntitlementRepository (REL-146, 2.3 #83); EntitlementRepository của F13 lại thu `LiveActivityGate.isLive` (SAD F13 R-24, 2.4 #7; REL-239), nên khi Hilt gắn interface vào LiveEngine thì LiveEngine → EntitlementRepository → LiveActivityGate → LiveEngine; tương tự qua `SessionRepository` (REL-126, REL-127) và SyncEngine (SAD F02 R-38; R-25 của F10).
  Vị trí: 2.1 L142–146, L168–170, L216–220, L229–233, L281–283, L329–341, L423; 2.3 #17–#19, #21, #26–#28, #57, #74, #77, #79, #82, #83, #124; 2.4 #15, #16.
  Bằng chứng: brief mục 7 mẫu (b); DT-12 INIT-01, INIT-02; không có `Provider` / `Lazy` trong SAD F10.
  Hậu quả runtime: Hilt / Dagger báo "dependency cycle" khi biên dịch nếu tất cả inject bằng constructor; ứng dụng không build, hoặc người hiện thực phá vòng mỗi chỗ một kiểu, làm thứ tự khởi tạo của phiên LIVE không xác định.
Suggestion: Điều phối viên chốt một cách phá vòng chung cho F07, F08, F09, F10 (ví dụ cổng `LiveEngine.state` là interface riêng do LiveEngine cài và bind một lần, hoặc `Provider` / `Lazy` phía engine con); F10 cập nhật cột Phụ thuộc ở 2.1 và 2.3 theo quyết định đó.
```

### F03 — SetupViewModel (Presentation) gọi thẳng `RuntimePermissionApi` và `AppNavHost` ở 2.1 / 2.3 / 2.4

Dữ liệu: BLK-27, BLK-49, REL-019, REL-198, IFC-014, IFC-142, TRN-06, TRN-13, NEED-04, NEED-19, DEP-05, PLT-09, MAP-0888, MAP-0889

```text
Severity: Serious
Type: Request
Description: [ST-B4] R-198 / 2.3 #113 / 2.4 #142 cho SetupViewModel gọi `ActivityResultLauncher.launch` (Presentation → Platform, ô cấm D2 / D8); R-19 cho nó gọi `AppNavHost.navigate`; T-SEQ lại ghi launcher do màn hình S03 gọi từ effect.
  Chi tiết: R-198 (L394), 2.3 #113 (L1110) "Presentation to Platform", 2.4 #142 (L1272) Consumer gồm SetupViewModel; R-19 (L215), 2.3 #16 (L1013, ghi `UseCase Dependency` cho cặp Presentation → UI), 2.4 #14 (L1144). T-SEQ `LD_LiveCheckpoint_UC_002_SQ_005` bước 2 (L3405, MAP-0888, MAP-0889) ghi cột From là SetupViewModel nhưng Note: "launched by the S03 screen of F02 from the effect RequestPermission": ý đồ là SetupViewModel phát effect, màn hình S03 gọi launcher, đúng mẫu của PreLiveViewModel / RehearsalViewModel (2.2.1.1 L454, R-196, R-197). Q-des-F10-07 (Open, A-F10-143) đã nêu việc này với F02 ("F02 cần ... nhận effect xin quyền") nhưng A-F10-143 chỉ ghi Consumer của `recoverableSession`, `resume`, `declineResume` và `AppNavHost.navigate`, không ghi `launch`; nên chỗ lệch giữa quan hệ (2.1 / 2.3 / 2.4) và ý đồ (T-SEQ) chưa được tài liệu hóa. Ma trận ST-B4: Presentation → Platform cấm; Presentation → UI không thuộc ô nào. Là câu hỏi Open có giả định nên chỉ báo Request.
  Vị trí: 2.1 dòng SetupViewModel (L162, Phụ thuộc CMP-UI-NAV, CMP-LIVE-ENGINE, PLT-PERM), R-19 (L215), R-198 (L394); 2.3 #16 (L1013), #113 (L1110); 2.4 #14 (L1144), #142 (L1272); T-SEQ `LD_LiveCheckpoint_UC_002_SQ_005` bước 2 (L3405).
  Bằng chứng: QA Log F10 Q-des-F10-07 (L46), A-F10-143 (L108); 2.2.1.1 L454; 2.2.2 dòng 3 (L963).
  Hậu quả runtime: người hiện thực theo 2.3 / 2.4 sẽ giữ `ActivityResultLauncher` trong ViewModel (không có Activity để đăng ký `registerForActivityResult`), hoặc sai tầng; S03 có hai cách xin quyền khác nhau giữa các màn hình.
Suggestion: Sửa 2.1 / 2.3 / 2.4: Consumer của `ActivityResultLauncher.launch` là màn hình S03 (thêm block RELATED của F02) và SetupViewModel chỉ phát effect `RequestPermission` / `Navigate`; ghi vào A-F10-143 và trả lời Q-des-F10-07 với F02.
```

## C. Interface

Đã xét IFC-001 .. IFC-192, IF-001 .. IF-176 (DT-13, DT-02): 38 dòng `ANDROID` tự kiểm theo ba nhóm (speech / audio; thiết bị / nền; FGS / cửa sổ / TTS), mỗi dòng ghi "chắc" hoặc "không chắc"; kết quả: 37 dòng đúng chữ ký và API level (nhiều dòng chắc), ngoại lệ ở F04 (`Service.startForeground` ba tham số API 29) và hai dòng cần xác nhận ở F15; không có API `@hide` hoặc deprecated còn dùng. Không dùng subagent (38 dòng đủ nhỏ). Khoảng trống chung: IFC-177 .. IFC-192 (F13, F14).

### F04 — Hợp đồng bắt đầu dịch vụ nền: `Service.startForeground` ba tham số cần API 29 (minSdk 28) và `start(): Result<Unit>` đồng bộ không nhận được lỗi của `startForeground`

Dữ liệu: BLK-13, BLK-48, REL-208, REL-209, IFC-055, IFC-152, IFC-153, IFC-191, NEED-09, PLT-01, DEP-04, MAP-0395, MAP-0396, MAP-0397, MAP-0400, MAP-0401

```text
Severity: Serious
Type: Defect
Description: [ST-C1] `Service.startForeground(id, notification, type)` bản ba tham số chỉ có từ API 29 trong khi minSdk 28, và `LiveForegroundService.start(): Result<Unit>` gộp lời gọi từ Context với việc `startForeground` chạy sau trong chính Service.
  Chi tiết: (1) 2.4 #153 (L1283), R-209 (L405) dùng `Service.startForeground(id, notification, foregroundServiceType)` với hằng loại microphone: bản ba tham số có từ API 29, hằng `FOREGROUND_SERVICE_TYPE_MICROPHONE` từ API 30; SAD không có phương án cho API 28 (và 29), ví dụ `ServiceCompat.startForeground` của androidx.core; 2.2.1.13 và A-F10-135 không nhắc mức API. (2) 2.4 #55 (L1185): `LiveForegroundService.start(sessionId): Result<Unit>` đồng bộ, Consumer là LiveEngine, A-F10-114 "bọc `ContextCompat.startForegroundService` rồi `startForeground`"; nhưng #152 (L1282) và R-208 (L404) ghi Consumer của `ContextCompat.startForegroundService(context, intent)` là chính LiveForegroundService, tức Service tự khởi chạy mình. Thực tế `startForegroundService` do bên có Context gọi, còn `startForeground` chạy sau đó trong `onStartCommand` / `onCreate` của Service (T-SEQ `LD_LivePrecheck_UC_002_SQ_001` bước 1.1.4.8.1 đến 1.1.4.8.3, L2197–2199, đặt cả ba trong cùng một lời gọi đồng bộ). Do đó kết quả `Result<Unit>` chỉ có thể phản ánh việc yêu cầu khởi chạy, không phản ánh lỗi của `startForeground` (`SecurityException` / `MissingForegroundServiceTypeException` ở API 34 nếu thiếu FOREGROUND_SERVICE_MICROPHONE hoặc loại ở manifest, `RemoteServiceException` nếu không gọi trong khoảng 5 giây, FG-3). `LiveStartError.ServiceRefused(cause)` (2.4.1 L1344) có biến thể nhưng không có đường nào truyền được lỗi bất đồng bộ về.
  Vị trí: 2.4 #55 (L1185), #152 (L1282), #153 (L1283); 2.1 R-208, R-209 (L404–405); 2.2.1.13 (L684–712); T-SEQ `LD_LivePrecheck_UC_002_SQ_001` bước 1.1.4.8 .. 1.1.4.8.3 (L2195–2199); 2.4.1 L1344.
  Bằng chứng: QA Log A-F10-114, A-F10-129, A-F10-135; rules/android-api-constraint.md FG-3; minSdk 28 (brief mục 3); không có `ServiceCompat` hay mức API trong SAD (tìm "ServiceCompat", "API 29" ở mục FGS không có kết quả).
  Hậu quả runtime: trên Android 9 (API 28) lời gọi ba tham số ném `NoSuchMethodError` và phiên LIVE sập ở bước khởi động; trên các API khác, lỗi `startForeground` không về LiveEngine nên phiên vẫn công bố LIVE trong khi dịch vụ không chạy hoặc app bị hệ thống dừng ở nền (C-3 và FR-LIVE-014 không được đảm bảo).
Suggestion: Ghi `ServiceCompat.startForeground` (androidx.core) cho mọi API 28–34; tách hai phần: lớp gọi (LiveEngine dùng `ForegroundServiceApi` có Context để `startForegroundService`) và Service (`onStartCommand` gọi `startForeground`); thêm cách báo kết quả khởi động có thời hạn ≤ 5 giây (ack qua StateFlow hoặc bound service) và ánh xạ lỗi vào `LiveStartError.ServiceRefused`.
```

### F11 — Cột Consumer của năm dòng 2.4 thiếu bên gọi thật mà SAD khác và shared_ports đã ghi

Dữ liệu: BLK-20, BLK-24, BLK-34, BLK-35, REL-237, REL-238, REL-239, REL-240, IFC-015, IFC-016, IFC-039, IFC-040, IFC-063, STA-01, STA-03, STA-04

```text
Severity: Medium
Type: Defect
Description: [ST-C2] 2.4 #15, #16, #39, #40, #63 do F10 sở hữu hoặc ghi chữ ký nhưng thiếu Consumer thật: PanicController, EntitlementRepository, TeleprompterEngine, DirectorClock.
  Chi tiết: #15 `LiveEngine.state` (L1145): Consumer thiếu PanicController (SAD F09 R-45 L206, 2.4 #46 L655). #16 `LiveActivityGate.isLive` (L1146): chỉ ghi SyncEngine, trong khi shared_ports SP-02 (L28) liệt kê thêm TelemetryQueue, DictionarySyncManager, EntitlementRepository, AuthRepository, AppSettingsStore và SAD F13 (R-24 L164, 2.4 #7 L493) ghi EntitlementRepository thu `isLive`. #39 / #40 `AsrEngine.start` / `AsrEngine.stop` (L1169–1170): thiếu TeleprompterEngine (SAD F07 2.4 #36, #37, L452–453; A-SP-29: F07 tự dừng / khởi động ASR). #63 `CheckpointStore.latest` (L1193): chỉ LiveEngine, TeleprompterEngine, thiếu DirectorClock (shared_ports SP-21 L207; SAD F09 2.4 #40 L649). A-SP-26 cho phép Consumers của shared_ports chỉ là chỉ dẫn nhưng buộc SAD ghi bên gọi thật ở 2.4 (Q-if-F10-01); F10 làm vậy cho các dòng khác (ví dụ #98, #103) nhưng bỏ sót năm dòng này, nên 2.1 / 2.3 của F10 không có REL-237 .. REL-240 và người đọc F10 không thấy các đầu mút của vòng ở F02 và của đua `AsrEngine.stop` ở DYN-04.
  Vị trí: 2.4 #15, #16, #39, #40, #63 (L1145–1146, L1169–1170, L1193).
  Bằng chứng: SAD F09 R-45, 2.4 #40, #46; SAD F13 R-24, 2.4 #7; SAD F07 2.4 #36, #37; shared_ports.md SP-02 (L28), SP-21 (L207); SharedPorts_QA_Log A-SP-26.
  Hậu quả runtime: người đảm nhiệm F10 (owner của các cổng này) không biết các bên phải tương thích khi đổi chữ ký hoặc ngữ nghĩa (ví dụ `stop` bị gọi từ hai bên); công cụ kiểm Consumer ở bước dynamic cho kết quả thiếu.
Suggestion: Bổ sung Consumer vào năm dòng 2.4 và quan hệ tương ứng ở 2.1 / 2.3 (hoặc ghi rõ "Consumer ngoài function: xem SAD F07 / F09 / F13" ở cột Purpose).
```

### F12 — `LiveStartError` không có biến thể cho `GuardianEngine.arm`, `TeleprompterEngine.start`, `DirectorClock.start` dù cả ba trả `Result`

Dữ liệu: IFC-018, IFC-022, IFC-101, IFC-104, IFC-107, REL-133, REL-137, REL-144, NEED-13, NEED-29, INIT-03, TRG-04, MAP-0414, MAP-0415, MAP-0416, MAP-0417, MAP-0418, MAP-0419

```text
Severity: Medium
Type: Question
Description: [ST-C4] 2.4 #101, #104, #107 trả `Result<Unit>` nhưng `LiveStartError` (2.4.1) chỉ có 6 biến thể ở phía tiền cảnh / quyền / ASR / FGS / lưu, và mọi step của F10 chỉ có nhánh "success" cho ba lời gọi này.
  Chi tiết: 2.4.1 L1344: `LiveStartError` = NotForeground, MicPermissionMissing, NoAsrEngine, ServiceRefused, AsrStartFailed, StorageFailed, dùng làm `Result.failure` của `startLive`, `resume`, `startVoice`. `GuardianEngine.arm` (SP-08), `TeleprompterEngine.start` (SP-09), `DirectorClock.start` (SP-10) đều trả `Result<Unit>` (L1231, L1234, L1237), nhưng ma trận `LD_LivePrecheck_UC_002_SC_MAIN_001` (MAP-0414 .. MAP-0419) và `LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001` (MAP-0820 .. MAP-0826) chỉ có "Arm and return success", "Start and return success". Q-beh-F10-21 (Open, A-F10-127) trả lời "mọi lỗi trước `updatePhase(LIVE)` giữ PRECHECK", nhưng không nói thứ tự: nếu ba engine con được khởi động sau `updatePhase(LIVE)` thì lỗi xảy ra sau LIVE, ngoài phạm vi A-F10-127; và không nói lỗi nào ánh xạ vào biến thể nào. Là câu hỏi Open có giả định nên chỉ báo Question; phần hành vi thời gian chuyển dynamic (DYN-01).
  Vị trí: 2.4 #101, #104, #107 (L1231, L1234, L1237); 2.4.1 L1344; T-SEQ `LD_LivePrecheck_UC_002_SQ_001` bước 5.x (MAP-0414 .. MAP-0419).
  Bằng chứng: QA Log F10 A-F10-127, Q-beh-F10-21; shared_ports SP-08, SP-09, SP-10.
  Hậu quả runtime: kết quả thất bại của `arm` / `start` bị bỏ qua hoặc làm phiên LIVE chạy mà Guardian / Teleprompter / đồng hồ không chạy, mà S09 / S10 không hiện lỗi.
Suggestion: Hỏi điều phối viên / tác giả F10: khi một trong ba lời gọi thất bại thì phiên ở pha nào và hiện lỗi nào; thêm biến thể (hoặc một biến thể `EngineStartFailed(engine, cause)`) vào `LiveStartError` và ghi thứ tự gọi so với `updatePhase(LIVE)`.
```

### F13 — Thiếu các dòng đăng ký ↔ huỷ của API Android và khởi tạo / lỗi của TextToSpeech ở 2.4

Dữ liệu: BLK-16, BLK-17, BLK-19, BLK-23, IFC-126, IFC-132, IFC-135, IFC-147, IFC-148, IFC-151, IFC-165, IFC-168, IFC-177, IFC-178, IFC-179, IFC-180, IFC-181, IFC-182, IFC-183, IFC-184, PAIR-02, PAIR-03, PAIR-04, PAIR-05, PAIR-06, PAIR-08, PAIR-09, NEED-12, NEED-25, PRM-06, MAP-0013, MAP-0038, MAP-0050, MAP-0405, MAP-0407, MAP-1098

```text
Severity: Medium
Type: Request
Description: [ST-C2] 2.4 có `register` / `add` mà không có `unregister` / `remove` cho hai callback âm thanh, bộ nhận pin, listener nhiệt và observer vòng đời, và thiếu khởi tạo `TextToSpeech` và đường lỗi `UtteranceProgressListener.onError`.
  Chi tiết: ST-C2.1: có register thì có unregister. 2.4 #132 `registerAudioDeviceCallback` (L1262), #135 `registerAudioRecordingCallback` (L1265), #147 `addThermalStatusListener` (L1277), #148 `Context.registerReceiver` (L1278), #151 `DefaultLifecycleObserver.onStart` (L1281): không có `unregisterAudioDeviceCallback`, `unregisterAudioRecordingCallback`, `removeThermalStatusListener`, `unregisterReceiver`, `addObserver` / `removeObserver`. A-F10-137 nói hai callback âm thanh "hủy ở `abandonFocus`" nhưng 2.4 và T-SEQ `LD_LiveSessionEnd_UC_001_SQ_001` không có dòng huỷ; A-F10-165 nói `DeviceStatusMonitor` đăng ký ở INIT và sống cùng tiến trình nhưng không ghi vào 2.4. `AudioRecord` thiếu hàm tạo, `getMinBufferSize` và `stop()` trước `release()` (#126 .. #128). TTS: #160 .. #169 có `getVoices`, `setVoice`, `speak`, `stop`, `shutdown` nhưng không có hàm tạo `TextToSpeech(Context, OnInitListener)` / `OnInitListener.onInit` (bất đồng bộ; MAP-0050 INIT gọi `TtsReader.prepare` → `getVoices` mà không có bước chờ khởi tạo), `UtteranceProgressListener.onError` (abstract) và `TtsEvent` (2.4.1) không có biến thể lỗi; từ API 30 `<queries>` cho intent `android.intent.action.TTS_SERVICE` thường cần để thấy engine (khá chắc; Confirm). Q-if-F10-02 (Open) chỉ hỏi wrapper nền tảng, không bàn vấn đề này.
  Vị trí: 2.4 #126–#128, #132, #135, #147, #148, #151, #160–#169 (L1256–1258, L1262, L1265, L1277–1278, L1281, L1290–1299); 2.4.1 `TtsEvent`; 2.2.1.19 (L813).
  Bằng chứng: DT-12 PAIR-02 .. PAIR-06, PAIR-08, PAIR-09; QA Log A-F10-137, A-F10-165, A-F10-124.
  Hậu quả runtime: callback âm thanh còn sống sau ENDED (rò rỉ, tiếp tục báo `MIC_TAKEN` / `ROUTE` khi không còn phiên); "Nghe thử" treo không có phản hồi khi TTS khởi tạo lỗi hoặc đọc lỗi (không có sự kiện lỗi để RehearsalController dừng).
Suggestion: Thêm vào 2.4 các dòng huỷ tương ứng (hoặc ghi rõ "sống cùng tiến trình, không huỷ" cho `registerReceiver` / lifecycle), hàm tạo và `stop` của `AudioRecord`, hàm tạo `TextToSpeech` với `OnInitListener`, `UtteranceProgressListener.onError`, thêm biến thể lỗi cho `TtsEvent`, và khai `<queries>` cho TTS trong 2.2.1.19.
```

### F14 — Intent của `SpeechRecognizer.startListening` chỉ ghi `EXTRA_PREFER_OFFLINE`, thiếu `EXTRA_PARTIAL_RESULTS` nên `onPartialResults` không phát

Dữ liệu: BLK-21, IFC-120, IFC-123, IFC-192, NEED-30, MAP-0539, MAP-0540, MAP-0673, MAP-0674

```text
Severity: Medium
Type: Request
Description: [ST-C1] Intent của `startListening` ở 3.1 chỉ nêu `EXTRA_PREFER_OFFLINE`; không có `EXTRA_PARTIAL_RESULTS` (và `EXTRA_LANGUAGE_MODEL`, `EXTRA_LANGUAGE`) nên `AsrEngine.partials` có thể không bao giờ phát với engine SpeechRecognizer.
  Chi tiết: T-SEQ `LD_LivePrecheck_UC_002_SQ_006` bước 3.1.3 (L2462) và `LD_LiveInterruption_UC_002_SQ_002` bước 6.1.1 (L2812) ghi `SpeechRecognizer.startListening(recognizerIntent)` với "EXTRA_PREFER_OFFLINE = true" và không có extra khác (tìm `EXTRA_` chỉ ra hai dòng này). 2.4 #123 (L1253) khai `RecognitionListener.onPartialResults` là Origin ANDROID. Với `SpeechRecognizer`, kết quả từng phần chỉ về khi intent có `RecognizerIntent.EXTRA_PARTIAL_RESULTS = true`; `ACTION_RECOGNIZE_SPEECH` còn cần `EXTRA_LANGUAGE_MODEL` và nên có `EXTRA_LANGUAGE` (vi-VN) (chắc). Đường 300 ms của F07 / F08 (NFR-PERF-001) dùng `AsrEngine.partials` (SP-01); nếu không có kết quả từng phần thì chỉ có `onResults` ở cuối câu. A-F10-121 và A-F10-140 đã nêu `SpeechRecognizer` là một lượt nhận dạng mỗi lần `startListening` nhưng không nêu extra.
  Vị trí: T-SEQ `LD_LivePrecheck_UC_002_SQ_006` bước 3.1.3 (L2462); T-SEQ `LD_LiveInterruption_UC_002_SQ_002` bước 6.1.1 (L2812); 2.4 #120, #123 (L1250, L1253).
  Bằng chứng: QA Log A-F10-121, A-F10-140; shared_ports SP-01 (`partials`); DT-02 IF-120, IF-123.
  Hậu quả runtime: Guardian / Teleprompter chỉ nhận chữ ở cuối câu với engine SpeechRecognizer, trễ vượt 300 ms hoặc không cảnh báo kịp (NFR-PERF-001); lệch ngôn ngữ nếu không đặt `EXTRA_LANGUAGE`.
Suggestion: Ghi ở T-SEQ hoặc 2.4.1 các extra bắt buộc của intent (`EXTRA_LANGUAGE_MODEL`, `EXTRA_LANGUAGE`, `EXTRA_PARTIAL_RESULTS`, `EXTRA_PREFER_OFFLINE`) cho `SpeechRecognizerAdapter`.
```

### F15 — `AudioManager.setMode` chỉ xuất hiện ở bước khôi phục (SAD không nói khi nào app đổi chế độ), và MODIFY_AUDIO_SETTINGS không có ở 2.2.1.18

Dữ liệu: BLK-18, IFC-138, IFC-139, IFC-140, PRM-05, STA-06, NEED-11, PAIR-17, MAP-0524, MAP-0525, MAP-0722, MAP-0723, MAP-0735, MAP-0736

```text
Severity: Medium
Type: Confirm
Description: [ST-C1] `muteForRecognizer` chỉ đọc `getMode` và đổi `setStreamVolume`, nhưng bước khôi phục gọi `setMode`; và quyền MODIFY_AUDIO_SETTINGS (cần cho `setMode`) không có ở 2.2.1.18.
  Chi tiết: T-SEQ `LD_LivePrecheck_UC_002_SQ_006` bước 1.1.2.2.1 .. 1.1.2.2.5 (L2450–2456): đọc `getStreamVolume`, `getMode` (= MODE_NORMAL), lưu `audio_backup`, rồi chỉ `setStreamVolume`; không có `setMode`. Khôi phục sau crash (`LD_LiveInterruption_UC_003_SC_MAIN_001`, `LD_LiveInterruption_UC_003_SC_EXCEPTION_001`, MAP-0722, MAP-0723, MAP-0735, MAP-0736) lại gọi `AudioManager.setMode` để "restore the audio mode". A-F10-136 nói ghi "âm lượng và chế độ âm thanh gốc TRƯỚC khi gọi `setStreamVolume` / `setMode`". Vậy hoặc app thật sự đổi chế độ ở nơi SAD không mô tả, hoặc `setMode` khi khôi phục là thừa và có thể ghi đè chế độ do app khác đang giữ (cuộc gọi VoIP) bằng chế độ cũ đã lưu. `setMode` yêu cầu MODIFY_AUDIO_SETTINGS (normal; khá chắc) mà 2.2.1.18 không khai; `setStreamVolume` cho luồng media thì không chắc có cần hay không.
  Vị trí: 2.4 #138–#140 (L1268–1270); 2.2.1.18 (L793–812); T-SEQ `LD_LivePrecheck_UC_002_SQ_006` bước 1.1.2.2.x (L2450–2456); ma trận `LD_LiveInterruption_UC_003_SC_MAIN_001`.
  Bằng chứng: QA Log A-F10-136; DT-02 IF-138 .. IF-140; DT-11 PRM-05.
  Hậu quả runtime: nếu thiếu quyền thì `setMode` ném `SecurityException` hoặc không có tác dụng, làm bước khôi phục (≤ 1 giây, kịch bản khôi phục LD_LiveInterruption_UC_003_SC_MAIN_001) thất bại; nếu khôi phục `setMode(MODE_NORMAL)` khi người dùng đang trong cuộc gọi thì có thể phá chế độ cuộc gọi.
Suggestion: Xác nhận với tác giả: app có đổi `setMode` ở bước nào không; nếu không, bỏ `setMode` khỏi khôi phục và chỉ khôi phục âm lượng; nếu có, khai MODIFY_AUDIO_SETTINGS ở 2.2.1.18 và nói khi nào đổi.
```

### F16 — Mười lăm dòng API Android thật mang nhãn Origin `DESIGNED A-F10-121 .. A-F10-124` trong khi các dòng cùng nhóm là `ANDROID`

Dữ liệu: IFC-117, IFC-118, IFC-135, IFC-136, IFC-146, IFC-147, IFC-160, IFC-161, IFC-162, IFC-163, IFC-164, IFC-165, IFC-166, IFC-168, IFC-169, IF-117, IF-118, IF-135, IF-136, IF-146, IF-147

```text
Severity: Medium
Type: Request
Description: [ST-C3] 15 dòng 2.4 (#117, #118, #135, #136, #146, #147, #160–#166, #168, #169) là API Android thật nhưng mang nhãn `DESIGNED`, trong khi các hàng cùng class (`SpeechRecognizer`, `AudioManager`, `PowerManager`, `TextToSpeech`) mang nhãn `ANDROID`.
  Chi tiết: A-F10-121 .. A-F10-124 ghi "chưa kiểm chứng" vì `rules/android-api-constraint.md` không có các mục này (chỉ có `createOnDeviceSpeechRecognizer` API 31+, FGS). Đối chiếu bằng kiến thức của reviewer (không tra mạng): `SpeechRecognizer.createOnDeviceSpeechRecognizer(Context)` API 31; `isOnDeviceRecognitionAvailable(Context)` API 33; `AudioManager.registerAudioRecordingCallback` API 24 (`isClientSilenced` API 29); `PowerManager.getCurrentThermalStatus` / `addThermalStatusListener` API 29; các hàm `TextToSpeech` / `Voice` / `UtteranceProgressListener` ở API 15–21; chữ ký đúng cả (chắc). Nhãn `DESIGNED` cho API thật làm lẫn với interface tự thiết kế (ST-C3) và làm A-F10-121..124 như quyết định thiết kế chứ không phải kiểm tra API.
  Vị trí: 2.4 #117, #118, #135, #136, #146, #147, #160–#166, #168, #169 (L1247–1248, L1265–1266, L1276–1277, L1290–1296, L1298–1299); QA Log A-F10-121 .. A-F10-124.
  Bằng chứng: DT-02 cột "API level / permission / deprecated" của các dòng này (kết quả kiểm); ST-C3.
  Hậu quả runtime: không gây sai hành vi; làm sai nhãn kiểm tra API ở các bước sau và che việc còn cần POC (độ tin cậy `AudioRecordingCallback`, mục "Không kiểm tra được").
Suggestion: Đổi Origin của các dòng này thành `ANDROID` kèm API level; giữ A-F10-121 .. A-F10-124 chỉ cho phần quyết định thiết kế (phương án khi API không khả dụng).
```

## Chuyển cho dynamic

Các điểm thuộc luồng thời gian, không báo ở static (chỉ nêu phần cấu trúc ở finding tương ứng):

- DYN-01: `GuardianEngine.arm`, `TeleprompterEngine.start`, `DirectorClock.start` thất bại: các step 3.1 chỉ có nhánh success (MAP-0414 .. MAP-0419, MAP-0820 .. MAP-0826); thứ tự so với `updatePhase(LIVE)` (F12).
- DYN-02: thứ tự công bố LIVE / `DirectorClock.start` / điều hướng S10 trong `LD_LivePrecheck_UC_002_SQ_001` so với trình tự của F09 (F09 mở S10 rồi mới LIVE): kiểm trong T-SEQ của SAD F09 + số dòng.
- DYN-03: `endLive` gọi `disarm` ngay sau khi phát ENDED, không chờ Guardian chạy `finish`; collector pha của Guardian bị huỷ (F01).
- DYN-04: `AsrEngine.stop()` do F07 gọi khi vào FALLBACK, và vòng khởi động lại ASR mỗi 2 giây của InterruptionHandler; đếm 3 lỗi / 60 giây của F07 trên `AsrEngine.errors` (A-F10-140, A-SP-29) (F11 nêu phần Consumer).
- DYN-05: thứ tự `endLive` và vòng thử lại lưu dữ liệu kết thúc / `updatePhase(ENDED)` của CheckpointWriter, process chết giữa hai lần thử (A-F10-148) (F08).
- DYN-06: `SpeechRecognizer` một lượt mỗi `startListening`, khoảng trống giữa hai lượt (A-F10-140), bắt buộc gọi trên Main, so với đường 300 ms và với ngưỡng 2 giây của PAUSED_INTERRUPTED (F14).
- DYN-07: gián đoạn khi PAUSED_MANUAL / FALLBACK (F07) và ack khởi động FGS trong 5 giây (F04): chuỗi sự kiện theo thời gian.

## Không kiểm tra được

- Độ tin cậy của `AudioManager.registerAudioRecordingCallback` để phát hiện "micro bị app khác chiếm" (A-F10-122): không chắc app thường nhận cấu hình ghi âm của app khác; cần POC trên máy thật.
- Có cần MODIFY_AUDIO_SETTINGS cho `setStreamVolume` luồng media hay không: không chắc (với `setMode`: khá chắc, F15).
- `<queries>` cho `android.intent.action.TTS_SERVICE` từ API 30: khá chắc, chưa kiểm (F13).
- Thư viện sherpa-onnx và số liệu tài nguyên ở 3.4 (A-F10-161, A-F10-163): ước lượng của tác giả, không kiểm.
- Máy tham chiếu có gói nhận dạng on-device vi-VN và giọng TTS ngoại tuyến hay không (E.4, Q-beh-F10-17, Q-spec-F10-18: UNKNOWN).
- Nội dung và PendingIntent của thông báo FGS, hành vi khi chạm thông báo (SRS 5.2.7 Q30 im lặng; TRN-12, TRG-19).
- 38 dòng `ANDROID` và 15 dòng API thật mang nhãn `DESIGNED` được tự kiểm bằng kiến thức, không tra mạng, không có source code; mức "chắc" / "không chắc" ghi trong DT-02.
- Scope Hilt của từng block (2.2 không có cột scope): thuộc quy ước chung, không báo.
