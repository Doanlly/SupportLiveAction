# Dynamic Design Review — LD_SWE2_SAD_LiveSessionLifecycle.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveSessionLifecycle.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveSessionLifecycle_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveSessionLifecycle_QA_Log.md + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveSessionLifecycle/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_LiveSessionLifecycle_static_review_20261217.md (+ bảng static trong ../../docs/REVIEW/LD_SWE2_SAD_LiveSessionLifecycle/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 3 | 1 | 0 | 4 |
| Medium | 1 | 2 | 4 | 5 | 12 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 1 | 5 | 5 | 5 | 16 |

Luồng live của F10 (48 scenario, 48 T-SEQ, 1168 step) đủ ma trận và sequence, không có placeholder. Điểm nặng nằm ở thứ tự và thời gian: ASR chạy trước `arm` và các consumer (F01), không có nhánh lỗi sau `updatePhase(LIVE)` (F02), `disarm` không chờ Guardian ghi `missed` trước khi bàn giao báo cáo (F03), và `AsrEngine.stop()` của F07 tranh với vòng khởi động lại ASR của F10 (F04). Tám điểm coordinator giao đã được kiểm bằng step 3.1 của F10: điểm 1 → F07; điểm 2 và 5 → F01, F02; điểm 3 → F03; điểm 4 → F04; điểm 6 (PAUSED_MANUAL → PAUSED_INTERRUPTED) chỉ có ở static F07, DD-05 STM-005 và DD-06 TRX-002, không báo lại; điểm 7 → F08; điểm 8 → F16 (route `report` không `sessionId` thuộc F11 / F13, F10 luôn truyền `sessionId`). 66 trong 82 dòng `ARW-` là do tool tách nhầm nhiều `Output:` trong một ghi chú và không báo.

## Đã báo ở static review

- F01 (static) — ảnh hưởng 2 step / 1 sequence (STP-0906 … STP-0907; SEQ-34)
- F02 (static) — ảnh hưởng 46 step / 11 sequence (STP-0004 … STP-0005, STP-0023 … STP-0024, STP-0434 … STP-0435, STP-0596 … STP-0603, STP-0617 … STP-0624, STP-0636 … STP-0637, STP-0645 … STP-0652, STP-0663 … STP-0664, STP-0691 … STP-0692, STP-0703 … STP-0704, STP-0738 … STP-0739, STP-0752 … STP-0753, STP-0766 … STP-0767, STP-0839 … STP-0840; SEQ-01, SEQ-10, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-23, SEQ-26, SEQ-27, SEQ-28, SEQ-30)
- F03 (static) — ảnh hưởng 38 step / 14 sequence (STP-0085 … STP-0086, STP-0100 … STP-0101, STP-0126 … STP-0127, STP-0162 … STP-0163, STP-0177 … STP-0178, STP-0232 … STP-0233, STP-0247 … STP-0248, STP-0271, STP-0273, STP-0332 … STP-0333, STP-0347 … STP-0348, STP-0373 … STP-0374, STP-0431 … STP-0432, STP-0837 … STP-0838, STP-0888 … STP-0889, STP-0928 … STP-0929, STP-0940 … STP-0941, STP-0956 … STP-0957, STP-0992 … STP-0993, STP-1060, STP-1062; SEQ-02, SEQ-03, SEQ-04, SEQ-06, SEQ-07, SEQ-09, SEQ-10, SEQ-30, SEQ-33, SEQ-34, SEQ-35, SEQ-37, SEQ-38, SEQ-43)
- F04 (static) — ảnh hưởng 5 step / 1 sequence (STP-0395 … STP-0397, STP-0400 … STP-0401; SEQ-10)
- F07 (static) — ảnh hưởng 4 step / 2 sequence (STP-0592 … STP-0593, STP-0613 … STP-0614; SEQ-18, SEQ-19)
- F08 (static) — ảnh hưởng 40 step / 15 sequence (STP-0082 … STP-0083, STP-0097 … STP-0098, STP-0159 … STP-0160, STP-0174 … STP-0175, STP-0229 … STP-0230, STP-0244 … STP-0245, STP-0329 … STP-0330, STP-0344 … STP-0345, STP-0411 … STP-0412, STP-0592, STP-0594, STP-0613, STP-0615, STP-0641, STP-0643, STP-0795 … STP-0796, STP-0817 … STP-0818, STP-0862 … STP-0863, STP-0878 … STP-0879, STP-0897 … STP-0898, STP-0968 … STP-0969, STP-0999 … STP-1000, STP-1010 … STP-1011; SEQ-02, SEQ-04, SEQ-06, SEQ-09, SEQ-10, SEQ-18, SEQ-19, SEQ-20, SEQ-29, SEQ-30, SEQ-31, SEQ-32, SEQ-34, SEQ-38, SEQ-39)
- F10 (static) — ảnh hưởng 17 step / 5 sequence (STP-0001 … STP-0003, STP-0462 … STP-0464, STP-0697 … STP-0699, STP-0710 … STP-0711, STP-0780 … STP-0782, STP-0986 … STP-0988; SEQ-01, SEQ-12, SEQ-23, SEQ-28, SEQ-38)
- F11 (static) — ảnh hưởng 90 step / 23 sequence (STP-0004 … STP-0005, STP-0023 … STP-0024, STP-0409 … STP-0410, STP-0434 … STP-0435, STP-0472 … STP-0473, STP-0499 … STP-0500, STP-0533 … STP-0534, STP-0588 … STP-0589, STP-0596 … STP-0603, STP-0611 … STP-0612, STP-0617 … STP-0624, STP-0636 … STP-0638, STP-0640, STP-0645 … STP-0652, STP-0663 … STP-0666, STP-0671 … STP-0672, STP-0691 … STP-0694, STP-0703 … STP-0706, STP-0738 … STP-0739, STP-0752 … STP-0753, STP-0766 … STP-0767, STP-0792 … STP-0793, STP-0804 … STP-0805, STP-0823 … STP-0824, STP-0839 … STP-0840, STP-0846 … STP-0847, STP-0869 … STP-0870, STP-0904 … STP-0905, STP-0975 … STP-0976, STP-1005 … STP-1006, STP-1028 … STP-1029, STP-1051 … STP-1052, STP-1136 … STP-1137; SEQ-01, SEQ-10, SEQ-13, SEQ-14, SEQ-15, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-23, SEQ-26, SEQ-27, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32, SEQ-34, SEQ-38, SEQ-39, SEQ-40, SEQ-42, SEQ-46)
- F12 (static) — ảnh hưởng 30 step / 9 sequence (STP-0376 … STP-0377, STP-0414 … STP-0419, STP-0460 … STP-0461, STP-0467 … STP-0468, STP-0490 … STP-0491, STP-0515 … STP-0516, STP-0549 … STP-0550, STP-0567 … STP-0568, STP-0799 … STP-0800, STP-0820 … STP-0823, STP-0826 … STP-0827, STP-0881 … STP-0882; SEQ-10, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-30, SEQ-33)
- F13 (static) — ảnh hưởng 30 step / 11 sequence (STP-0013 … STP-0014, STP-0038 … STP-0039, STP-0050, STP-0135 … STP-0136, STP-0213, STP-0215, STP-0288, STP-0290, STP-0305 … STP-0306, STP-0405 … STP-0408, STP-0478 … STP-0479, STP-0503 … STP-0504, STP-0555 … STP-0556, STP-1075, STP-1077, STP-1098 … STP-1100, STP-1106 … STP-1107; SEQ-01, SEQ-03, SEQ-05, SEQ-07, SEQ-08, SEQ-10, SEQ-13, SEQ-14, SEQ-16, SEQ-43, SEQ-44)
- F14 (static) — ảnh hưởng 6 step / 2 sequence (STP-0539 … STP-0540, STP-0543 … STP-0544, STP-0673 … STP-0674; SEQ-15, SEQ-21)
- F15 (static) — ảnh hưởng 12 step / 3 sequence (STP-0524 … STP-0525, STP-0531 … STP-0532, STP-0720 … STP-0723, STP-0733 … STP-0736; SEQ-15, SEQ-24, SEQ-25)
- F16 (static) — ảnh hưởng 42 step / 10 sequence (STP-0036 … STP-0039, STP-0050 … STP-0057, STP-0407 … STP-0408, STP-0494 … STP-0495, STP-0519 … STP-0520, STP-0535 … STP-0536, STP-0574 … STP-0575, STP-0687 … STP-0688, STP-1097 … STP-1100, STP-1106 … STP-1107, STP-1112, STP-1114, STP-1121 … STP-1122, STP-1147 … STP-1152, STP-1163 … STP-1164; SEQ-01, SEQ-10, SEQ-14, SEQ-15, SEQ-17, SEQ-22, SEQ-44, SEQ-45, SEQ-47, SEQ-48)

## E. Scenario coverage

### F05 — Output State cuối của nhiều ma trận thiếu hoặc chỉ có qua `ref`, nên không so được với Out của SRS

Dữ liệu: SCN-012, SCN-013, SCN-014, SCN-015, SCN-018, SCN-019, SCN-020, SCN-021, SCN-023, SCN-025, SCN-029, SCN-030, SCN-034, SCN-041, SCN-044, SCN-046, ARW-003, ARW-019, ARW-031, ARW-033, ARW-036, ARW-039, ARW-043, ARW-045, ARW-050

```text
Severity: Medium
Type: Request
Description: [SD-E2] Then / Out.State của SRS không có Output State trong ma trận (chỉ qua `ref` hoặc không có), T-SEQ và ma trận lệch Output (7 ARW thật), và hai scenario đếm lỗi lệch số của SRS.
  Chi tiết: (a) Qua `ref`, ma trận không có Output State của FGS, ASR, pha, màn hình: `LD_LivePrecheck_UC_002_SC_ALTERNATE_002`, `LD_LivePrecheck_UC_002_SC_ALTERNATE_003`, `LD_LivePrecheck_UC_002_SC_ALTERNATE_004`, `LD_LivePrecheck_UC_002_SC_ALTERNATE_005` (Then "LIVE, S10"), `LD_LiveInterruption_UC_003_SC_EXCEPTION_001` (RECOVERABLE chỉ do `ref`), `LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001` (không có STP cho start FGS / ASR, nhảy STP-0816 → STP-0817), `LD_LiveSessionEnd_UC_001_SC_MAIN_001` (xoá checkpoint qua `ref` L3481), `LD_Rehearsal_UC_001_SC_ALTERNATE_001`, `LD_Rehearsal_UC_002_SC_ALTERNATE_002`. (b) T-SEQ có `Output:` mà ma trận không có Output State: ARW-031, ARW-033 (`LD_LiveInterruption_UC_001_SC_MAIN_001`), ARW-036, ARW-039 (`LD_LiveInterruption_UC_001_SC_ALTERNATE_001`), ARW-043 (`LD_LiveInterruption_UC_002_SC_MAIN_001`), ARW-050 (`LD_LiveCheckpoint_UC_002_SC_MAIN_001`); ngược lại ARW-003, ARW-019 (ConsentStore), ARW-045 (`LD_LiveInterruption_UC_002_SC_ALTERNATE_001`). (c) `LD_LiveInterruption_UC_002_SC_ALTERNATE_001` / `LD_LiveInterruption_UC_002_SC_EXCEPTION_001`: SRS "lỗi ASR trong 60 giây = 1", ma trận "no error yet" / "0 failed starts", không có Output State số đếm. (d) `LD_Rehearsal_UC_002_SC_MAIN_001`: Output cuối "Reading finished / Idle", SRS Out "running / Dừng" (xem F12). 66 ARW còn lại là do tool tách nhầm nhiều `Output:` trong một ghi chú, không báo.
  Vị trí: DD-01, DD-03, DD-04 (ARW-).
  Bằng chứng: SRS Out.State của các scenario trên; SAD L2217, L3481, T-SEQ tương ứng.
  Hậu quả runtime: Thiếu dữ kiện để kiểm Then "Output State cuối khớp Then" (SD-E2) và để scenario sau (`LD_LiveInterruption_UC_002_SC_MAIN_001`, `LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001`) chứng minh Input State do scenario trước tạo ra.
Suggestion: Thêm Output State (pha, ASR, FGS, màn hình, bộ đếm) vào các ma trận trên; ghi `Step n` ở `ref` để biết Output nào do `ref` tạo (F14).
```

### F06 — Initialization: không có bước huỷ collector của LiveViewModel / LiveActivityGate và không có bước đăng ký thu `TtsReader.events` / `AudioFocusMonitor.signals`

Dữ liệu: SCN-001, SEQ-01, STP-0004, STP-0005, STP-0020, STP-0021, STP-0023, STP-0025, STP-0027, STP-0029, STP-0031, STP-0033, STP-0035, STP-0040, STP-0043, STP-0044, STP-0049, STP-0050, STP-0069, STP-0070

```text
Severity: Medium
Type: Request
Description: [SD-E3] INIT đăng ký 10 collector của S10 / LiveViewModel và một collector của LiveActivityGate nhưng chỉ vẽ phần huỷ cho PreLiveViewModel và RehearsalViewModel; RehearsalController không có bước thu hai luồng sự kiện mà scenario sau dùng.
  Chi tiết: `LD_LiveSessionLifecycle_INIT_SQ_001`: STP-0020 … STP-0044 đăng ký collector `LiveEngine.state`, bốn `Presenter.state`, `AsrEngine.state`, `DeviceStatusMonitor.thermal`, `LiveEngine.endEvents`, `effects`; STP-0004 / STP-0005 `LiveActivityGate.isLive`. Phần "Leave the screens" (#7 … #11, L1515–1517, STP-0069, STP-0070) chỉ huỷ collector của PreLiveViewModel và RehearsalViewModel; không có "leave S10". Input State `LD_LivePrecheck_UC_002_SQ_001` L2174 cho LiveViewModel "Created, collectors registered" trong khi LiveScreen chưa hiện, nghĩa là LiveViewModel sống qua phạm vi đồ thị phiên, không theo màn hình. `TtsReader.events` (`LD_Rehearsal_UC_002_SQ_001` #2.1, #3.1) và `AudioFocusMonitor.signals` (`LD_Rehearsal_UC_002_SQ_005` #1.1.2) tới RehearsalController không có bước đăng ký ở INIT. `registerReceiver` pin và `addThermalStatusListener` không có bước gỡ: đã báo ở static F13.
  Vị trí: 3.1.1 `LD_LiveSessionLifecycle_INIT_SQ_001` L1465–1520; DD-08 LFC-007, LFC-015.
  Bằng chứng: SRS không yêu cầu; viewpoint SD-E3.
  Hậu quả runtime: Nếu LiveViewModel sống qua nhiều phiên, collector cũ có thể xử lý trùng sự kiện ở phiên kế; nếu theo màn hình thì SAD phải nói.
Suggestion: Thêm "leave S10" ở INIT với huỷ collector (hoặc ghi phạm vi `viewModelScope`), thêm bước đăng ký thu `TtsReader.events` / `AudioFocusMonitor.signals` cho RehearsalController.
```

## F. Step realization

### F01 — `startLive` bật ASR trước khi `arm` Guardian và khởi động Teleprompter / DirectorClock

Dữ liệu: SCN-010, SCN-030, SEQ-10, SEQ-30, STP-0409, STP-0410, STP-0411, STP-0413, STP-0414, STP-0415, STP-0416, STP-0417, STP-0418, STP-0419, STP-0439, STP-0441, STP-0820, STP-0821, STP-0822, STP-0826, STP-0827

```text
Severity: Serious
Type: Confirm
Description: [SD-F3] Trong `startLive`, `AsrEngine.start` (1.1.4.10) chạy trước `GuardianEngine.arm` (1.1.4.13), `TeleprompterEngine.start` và `DirectorClock.start`; partial đầu có thể đến khi chưa có chỉ mục luật và chưa có bên nhận. Resume giống thế.
  Chi tiết: T-SEQ `LD_LivePrecheck_UC_002_SQ_001`: `AsrEngine.start` ở 1.1.4.10 (L2204), `updatePhase(LIVE)` 1.1.4.11 (L2205), công bố LIVE 1.1.4.12 (L2206), rồi `GuardianEngine.arm` 1.1.4.13 (L2207), `TeleprompterEngine.start` 1.1.4.14 (L2208), `DirectorClock.start` 1.1.4.15 (L2209). `arm` "load the rules, build the index, register collectors" (SAD F08 2.4 #1, L441); SAD F05 L2500 ghi `buildIndex` Ready trong 1 giây cho 300 từ "(not measured)". Partial đầu chỉ được vẽ ở #2.3 / #2.4 (L2223–2224, STP-0439 … STP-0442) sau cả bước điều hướng, nên T-SEQ không thể hiện khoảng giữa STP-0410 và STP-0415. Đường resume cũng vậy: `ref` tới `LD_LivePrecheck_UC_002_SQ_001` (L3262, khởi chạy ASR) rồi mới `arm` (L3265), `TeleprompterEngine.start` (L3266), `DirectorClock.start` (L3269) ở `LD_LiveCheckpoint_UC_002_SQ_002`.
  Vị trí: 3.1.4 `LD_LivePrecheck_UC_002_SQ_001` L2204–2209; `LD_LiveCheckpoint_UC_002_SQ_002` L3262–3269.
  Bằng chứng: A-F10-127 (QA Log L92) chọn thứ tự "`AsrEngine.start` → `updatePhase(LIVE)` → gắn Guardian, Teleprompter, DirectorClock" để lỗi trước `updatePhase(LIVE)` giữ PRECHECK; lý do đó không đòi `arm` đứng sau ASR. Đã báo ở dynamic review SAD F05 / F08: ASR chạy trước `arm`.
  Hậu quả runtime: Partial đầu phiên có thể rơi: Guardian chưa `arm` (trạng thái Disarmed: `alerts` / `mandatoryStatus` im lặng, SAD F08 L2014) nên bỏ sót cụm bắt buộc ở những giây đầu; Teleprompter chưa nhận partial nên đoạn mở đầu không cuộn theo giọng, vượt ngân sách 300 ms của NFR-PERF-001 khi `buildIndex` chậm.
Suggestion: Gọi `arm`, `TeleprompterEngine.start`, `DirectorClock.start` trước `AsrEngine.start` (giữ `updatePhase(LIVE)` sau ASR nếu cần), `disarm` khi ASR lỗi; hoặc nêu rõ `AsrEngine.partials` có đệm / replay và ghi vào A-F10-127. Hỏi tác giả F08 / F05 thời gian `arm` thực tế.
```

### F02 — Không có nhánh lỗi khi `arm`, `TeleprompterEngine.start`, `DirectorClock.start` thất bại sau `updatePhase(LIVE)`

Dữ liệu: SCN-010, SCN-030, SEQ-10, SEQ-30, STP-0414, STP-0415, STP-0416, STP-0417, STP-0418, STP-0419, STP-0820, STP-0821, STP-0822, STP-0823, STP-0826, STP-0827

```text
Severity: Serious
Type: Question
Description: [SD-F6] Ba lời gọi trả `Result<Unit>` ở 1.1.4.13 … 1.1.4.15 chỉ có nhánh thành công; phiên đã LIVE, ASR và FGS đang chạy mà không có hoàn tác hay thông báo khi một lời gọi thất bại.
  Chi tiết: `LD_LivePrecheck_UC_002_SQ_001` L2207–2209 và `LD_LiveCheckpoint_UC_002_SQ_002` L3265–3269: các step ma trận chỉ ghi "Arm and return success", "Start and return success" (STP-0415, STP-0417, STP-0419); không có `alt`, không có bước trả `LiveStartError`. A-F10-127 chỉ phủ lỗi "trước `updatePhase(LIVE)`" (giữ PRECHECK, dọn FGS / ASR); Q-beh-F10-21 (Open) nói rõ "chưa có scenario" cho lỗi sau `markStarted`. `arm` thất bại để Guardian ở Disarmed (SAD F08 L2014: không phát cảnh báo, không ghi sự kiện) với `GuardianError.RulesUnavailable` (SAD F08 L505). `DirectorClock.start` thất bại: SAD F09 L610 trả `Result<Unit>`, F10 không xử lý nhánh lỗi (T-SEQ của SAD F09 L838).
  Vị trí: 3.1.4 `LD_LivePrecheck_UC_002_SQ_001` L2207–2209; `LD_LiveCheckpoint_UC_002_SQ_002` L3265–3269; QA Log Q-beh-F10-21.
  Bằng chứng: Static F12 đã báo `LiveStartError` thiếu biến thể (khía cạnh kiểu lỗi); phần này là nhánh step và trạng thái kết thúc, nên không trùng. Q-beh-F10-21 Open có giả định A-F10-127 cho nửa trước, vì vậy Type = Question.
  Hậu quả runtime: Phiên chạy "câm": LIVE, S10 mở, đồng hồ hoặc Guardian không chạy mà người dùng không biết; không có state xác định (SD-F6).
Suggestion: Hỏi chủ dự án / tác giả: lỗi `arm` có làm `startLive` thất bại và quay PRECHECK (kèm `disarm`, dừng ASR / FGS) hay tiếp tục LIVE kèm thông báo? Vẽ `alt` ở 1.1.4.13 … 1.1.4.15 và ở resume, thêm scenario, mở rộng `LiveStartError` (static F12).
```

### F07 — F10 công bố LIVE và start đồng hồ trước khi mở S10, trong khi F09 giả định S10 mở trước

Dữ liệu: SCN-010, SEQ-10, STP-0413, STP-0418, STP-0419, STP-0431, STP-0432, STP-0433, STP-0434, STP-0435, STP-0436

```text
Severity: Medium
Type: Confirm
Description: [SD-F3] `LD_LivePrecheck_UC_002_SQ_001` công bố LIVE (1.1.4.12) và `DirectorClock.start` (1.1.4.15) rồi mới điều hướng S10 (1.1.5); T-SEQ của F09 vẽ ngược lại: panes đã gắn, collector đã đăng ký trước khi LIVE.
  Chi tiết: `LD_LivePrecheck_UC_002_SQ_001`: Input State L2174 "LiveScreen = Not shown"; LIVE được công bố ở L2206, `DirectorClock.start` ở L2209, effect `Navigate("live")` 1.1.5 và `AppNavHost.navigate` 1.1.5.1 chỉ sau khi `startLive` trả về (L2217–2218, STP-0431 … STP-0433), sau đó mới `LiveEngine.state()` tới LiveViewModel (L2219, STP-0434) và `Window.addFlags` (L2222). T-SEQ của SAD F09 L828–L838: bước 1 `ref` INIT "Panes attached, collectors registered" đứng trước bước 2 "PRECHECK → LIVE" và `DirectorClock.start`; mô tả scenario F09 L744: "S10 opens for a session that is about to go LIVE"; A-F09-104: trạng thái đầu trong 1 giây sau LIVE.
  Vị trí: 3.1.4 `LD_LivePrecheck_UC_002_SQ_001` L2174, L2206–2222.
  Bằng chứng: Đã báo ở dynamic review SAD F09 (thứ tự khởi động). Kiểm bằng step 3.1 của F10: xác nhận F10 mở S10 sau cùng.
  Hậu quả runtime: Trạng thái đầu và mốc t = 0 của đồng hồ được công bố khi chưa có màn hình; chỉ ổn nếu `DirectorClock.state()` là StateFlow có giá trị hiện tại; khung S10 đầu tiên đã trễ đến vài giây (ngân sách start ≤ 5 giây, A-F10-127).
Suggestion: Thống nhất một thứ tự: mở S10 ngay sau `markStarted` (như F09) hoặc ghi vào F09 rằng đồng hồ start khi S10 chưa hiện và `state()` giữ giá trị hiện tại; sửa Input State của hai bên.
```

### F08 — Chỉ mục luật (F05) không được thả ở ENDED

Dữ liệu: SCN-034, SCN-038, SEQ-34, SEQ-38, STP-0414, STP-0415, STP-0906, STP-0907

```text
Severity: Medium
Type: Confirm
Description: [SD-F5] Chuỗi kết thúc chỉ gọi `GuardianEngine.disarm()` (huỷ collector); không bước nào thả chỉ mục luật như `LD_NFR_RESOURCE_151` (AC2) yêu cầu khi phiên ENDED.
  Chi tiết: `LD_LiveSessionEnd_UC_001_SQ_001` L3454–3486 và `LD_LiveSessionEnd_UC_001_SQ_005`: các bước dừng gồm `CheckpointWriter.stop`, `unwatch`, `AsrEngine.stop`, `disarm`, `TeleprompterEngine.stop`, `DirectorClock.stop`, FGS, `abandonFocus`, `AudioSettingsGuard.restore`; không có bước nào chạm chỉ mục luật hoặc DictionaryStore. `disarm()` chỉ "cancel its collectors" (SAD F08 L442). `LD_NFR_RESOURCE_151` AC2: "rule index released when session state becomes ENDED" (SRS F05 L1869).
  Vị trí: 3.1.9 `LD_LiveSessionEnd_UC_001_SQ_001` L3469; `LD_LiveSessionEnd_UC_001_SQ_005`.
  Bằng chứng: Đã báo ở dynamic review SAD F05 (không step nào thả chỉ mục tại ENDED); phía F10 xác nhận: `endLive` không có bước này.
  Hậu quả runtime: Chỉ mục giữ đến lần `arm` kế tiếp, vi phạm yêu cầu tài nguyên; nếu F05 mong F10 báo hiệu thì không ai thả.
Suggestion: Quy định bên thả (F08 `disarm` thả chỉ mục, hoặc F05 tự nghe `LiveEngine.state()`), ghi vào hợp đồng 2.4 `disarm` và thêm step vào `LD_LiveSessionEnd_UC_001_SQ_001` / `LD_LiveSessionEnd_UC_001_SQ_005`.
```

### F09 — Job hạn mức Free không bị huỷ khi phiên kết thúc và không kiểm pha khi chạy; `endLive` không loại trừ lẫn nhau

Dữ liệu: SCN-010, SCN-030, SCN-034, SCN-035, SCN-037, SEQ-10, SEQ-30, SEQ-34, SEQ-35, SEQ-37, STP-0430, STP-0836, STP-0892, STP-0897, STP-0933, STP-0934, STP-0935, STP-0949, STP-0950, STP-0951

```text
Severity: Medium
Type: Defect
Description: [SD-F7] A-F10-147 nói job một lần "bị hủy khi ENDED", nhưng không step nào huỷ nó; khi job chạy (L3518 …) `LiveEngine` quyết định kết thúc không kiểm pha và gọi `endLive` song song với nút "Kết thúc".
  Chi tiết: Job lập ở 1.1.4.20 (L2216, STP-0430) và ở resume (L3274, STP-0836). `LD_LiveSessionEnd_UC_001_SQ_001` (STP-0892 … STP-0932) không có bước huỷ job. `LD_LiveSessionEnd_UC_001_SQ_002` L3518–3521: job chạy, đọc `liveLimitMinutes`, "Decide to end" (STP-0935) rồi `ref` `LD_LiveSessionEnd_UC_001_SQ_001`, không kiểm pha. A-F10-147 (QA Log L112): cột "Công việc bị hủy khi ENDED"; 3.2 L4180: "One one-shot job". Cả job và nút "Kết thúc" chạy `endLive` trên Default (L3461, L3518) không có Mutex.
  Vị trí: 3.1.4 L2216, L3274; 3.1.9 `LD_LiveSessionEnd_UC_001_SQ_001` L3461, `LD_LiveSessionEnd_UC_001_SQ_002` L3518–3521, `LD_LiveSessionEnd_UC_001_SQ_004` L3588–3591.
  Bằng chứng: Tự mâu thuẫn trong SAD: giả định của chính tác giả (A-F10-147) không có step; không phải câu hỏi Open nên Type = Defect.
  Hậu quả runtime: Người dùng chạm "Kết thúc" ở giây 1.799–1.800: `endLive` hai lần, `updatePhase(ENDED)` và `ReportRepository.createFor` hai lần; hoặc job chạy sau ENDED cho phiên đã đóng.
Suggestion: Thêm bước "cancel limit job" đầu `endLive`, điều kiện pha (LIVE / PAUSED_* / FALLBACK) ở bước chạy job, và làm `endLive` idempotent (kiểm pha ENDED hoặc Mutex).
```

### F10 — Khởi động lại ASR sau "lỗi": lượt nói ngừng bị đếm như lỗi, lỗi start phát lại trên `AsrEngine.errors`, vòng thử lại không có lối ra

Dữ liệu: SCN-021, SCN-023, SEQ-21, SEQ-23, STP-0655, STP-0656, STP-0657, STP-0658, STP-0659, STP-0660, STP-0665, STP-0666, STP-0671, STP-0672, STP-0696, STP-0702, STP-0705, STP-0706, STP-0708

```text
Severity: Medium
Type: Question
Description: [SD-F7] `LD_LiveInterruption_UC_002_SQ_002` coi kết thúc lượt nhận dạng sau khi người nói ngừng là lỗi "recoverable" mà F07 đếm; lỗi start của chính InterruptionHandler lại phát trên luồng mà nó đang thu; vòng 2 giây không có lối ra khi start thành công.
  Chi tiết: (a) `LD_LiveInterruption_UC_002_SQ_002` #1 "the platform recognizer ends the listening after a pause" (ERROR_NO_MATCH / ERROR_SPEECH_TIMEOUT, L2797) → `AsrEngine.errors` tới InterruptionHandler và TeleprompterEngine (L2799–2800, STP-0659): người nói ngừng ba lần trong 60 giây thì F07 hiện đề nghị cuộn đều (A-F10-140). (b) Mỗi lần ngừng phải `stop` + `destroy` + tạo lại recognizer (STP-0665 … STP-0674); ngân sách "within 2 s" là ngưỡng của PAUSED_INTERRUPTED, không phải khoảng trống nhận dạng cho đường ≤ 300 ms. (c) `LD_LiveInterruption_UC_002_SQ_004` #1.2.1 (L2898): mỗi lần start lỗi "is also published as an AsrError" (STP-0696, STP-0708), trong khi InterruptionHandler là bên thu `AsrEngine.errors` (STP-0655); T-SEQ không nói handler bỏ qua lỗi do chính nó gây ra, nên có thể có đường khởi động lại thứ hai song song với STP-0702. (d) Vòng "every 2 seconds while the start fails" (L2903 …) không vẽ nhánh start thành công (`markRecovered`) hay thoát khi ENDED / FALLBACK.
  Vị trí: 3.1.5 `LD_LiveInterruption_UC_002_SQ_002` L2797–2812; `LD_LiveInterruption_UC_002_SQ_004` L2896–2912.
  Bằng chứng: A-F10-140 (QA Log L105) là giả định không có câu hỏi Open đi kèm, và static F14 / DYN-06 đã nêu khía cạnh `SpeechRecognizer` một lượt mỗi `startListening`.
  Hậu quả runtime: Cảnh báo cuộn đều sai với người nói có nhịp ngắt; khoảng trống nhận dạng sau mỗi lần ngừng; có thể thử khởi động ASR chồng nhau.
Suggestion: Phân loại lỗi: kết thúc do im lặng không phát trên `errors` (hoặc kind riêng F07 bỏ qua); nói rõ handler bỏ qua lỗi từ chính `start`; vẽ lối ra thành công và lối ra khi pha đổi; hỏi tác giả F07 về cách đếm.
```

### F11 — Lỗi lưu dữ liệu kết thúc: thử lại đảo thứ tự, process chết giữa hai lần thử để lại phiên LIVE, sequence bỏ qua các bước dừng

Dữ liệu: SCN-038, SEQ-38, STP-0968, STP-0969, STP-0982, STP-0983, STP-0984, STP-0985, STP-0989, STP-0997, STP-0998, STP-0999, STP-1000

```text
Severity: Medium
Type: Question
Description: [SD-F6] Khi `updatePhase(ENDED)` và `saveEnd` đều lỗi, DB giữ pha LIVE; thử lại 5 giây đảo thứ tự (`markEnded` rồi `updatePhase`) và process chết khiến lần mở sau mời "Tiếp tục phiên" cho phiên người dùng đã kết thúc.
  Chi tiết: `LD_LiveSessionEnd_UC_001_SQ_005` 1.1.1.3 (L3646): `updatePhase(ENDED)` lỗi, "the end continues from memory"; 1.1.1.9 … 1.1.1.9.3 (L3654–3659): `markEnded` lỗi, giữ trong bộ nhớ, thử lại. Vòng #3 (L3665 …): `markEnded` (STP-0997) rồi `updatePhase` (STP-0999), ngược thứ tự lần đầu; không có message `LifecycleDao.endRun` ở lần thử lại (STP-0998). Điều kiện dừng duy nhất "until the save succeeds or the app is closed". A-F10-148 (QA Log L113): nếu app đóng trước khi ghi được, "lượt chạy còn mở và được xử lý như crash lần mở sau" tức là offer RECOVERABLE (`LD_LiveCheckpoint_UC_002_SQ_001`). Ghi chú 1.1.1.9.3: "the other stops of the main sequence also run: Guardian, teleprompter, clock, audio focus, audio restore" nhưng không vẽ message nào, và không thấy ràng buộc việc thử lại với phiên mới dùng chung CheckpointWriter.
  Vị trí: 3.1.9 `LD_LiveSessionEnd_UC_001_SQ_005` L3636–3666; QA Log A-F10-148.
  Bằng chứng: A-F10-148 là giả định đã được tác giả chọn có chủ ý; câu hỏi là hành vi sản phẩm, nên Type = Question.
  Hậu quả runtime: Người dùng thấy lời mời tiếp tục một phiên đã kết thúc và báo cáo đã được tạo từ dữ liệu bộ nhớ; thử lại không rõ có bị huỷ khi phiên mới bắt đầu.
Suggestion: Chủ dự án xác nhận chấp nhận hành vi crash; nếu không, lưu cờ "đã kết thúc" ở nơi ghi được; thống nhất thứ tự thử lại; vẽ (hoặc `ref` đúng step) các bước dừng bị bỏ ở `LD_LiveSessionEnd_UC_001_SQ_005`; nói thử lại bị huỷ thế nào khi `CheckpointWriter.start` của phiên mới.
```

### F12 — Rehearsal "Nghe thử": không có `uiState` sau `onDone`, `onDone` mỗi câu, mất focus không `abandonFocus`, sự kiện TTS muộn

Dữ liệu: SCN-044, SCN-045, SCN-046, SCN-048, SEQ-44, SEQ-45, SEQ-48, STP-1101, STP-1104, STP-1105, STP-1110, STP-1111, STP-1112, STP-1114, STP-1115, STP-1116, STP-1158, STP-1162, STP-1163, STP-1164, STP-1165, STP-1166, STP-1167, STP-1168

```text
Severity: Medium
Type: Request
Description: [SD-F3] Ở `LD_Rehearsal_UC_002_SQ_001` sau `onDone` cuối chỉ có `progress()` tới ViewModel mà không có `uiState()` tới màn hình; `LD_Rehearsal_UC_002_SQ_005` dừng đọc mà không `abandonFocus`; không có bước chống sự kiện TTS đến sau `stop`.
  Chi tiết: `LD_Rehearsal_UC_002_SQ_001`: #2.1.1.2 (L3994) mang "Output: RehearsalScreen = … control Nghe thử after the reading" ngay ở câu 1; #3 / #3.1 (L3995–3996) `onDone` chỉ vẽ một lần dù vòng #1.1.1.6.2 xếp 20 câu và không nói chỉ `onDone` của câu cuối mới `abandonFocus` (#3.1.1, L3997); #3.1.2 (L3999) kết thúc ở ViewModel, thiếu `uiState()` (ma trận cũng không có dòng RehearsalScreen ở bước 4). `LD_Rehearsal_UC_002_SQ_005` #1.1.2.1 (L4160): "audio silent within 1 s; no automatic resume, the focus is not taken back"; không có `AudioFocusMonitor.abandonFocus`, yêu cầu focus và listener vẫn đăng ký khi Idle. Sự kiện `TtsReader.events` / `onDone` của câu đang đọc có thể đến sau `TextToSpeech.stop()` mà không có bước huỷ hay bỏ qua (CNC-005). Output cuối của `LD_Rehearsal_UC_002_SC_MAIN_001` "finished / Idle" khác Out SRS "running / Dừng" (F05).
  Vị trí: 3.1.12 `LD_Rehearsal_UC_002_SQ_001` L3994–3999; `LD_Rehearsal_UC_002_SQ_005` L4150–4166.
  Bằng chứng: SRS LD_Rehearsal_UC_002 AC2, Out.UI "control Dừng"; DD-07 CNC-005.
  Hậu quả runtime: Nút "Nghe thử" không trở lại sau khi đọc hết; focus vẫn giữ sau khi mất; `abandonFocus` hoặc đánh dấu câu hai lần.
Suggestion: Thêm `uiState()` sau `onDone` cuối, điều kiện "câu cuối" ở #3, `abandonFocus` ở `LD_Rehearsal_UC_002_SQ_005`, và nói RehearsalController bỏ qua sự kiện sau khi Idle.
```

## G. Sequence (T-SEQ)

### F13 — Kind và kiểu trả về của luồng state / callback Android không thống nhất giữa các sequence

Dữ liệu: SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-39, SEQ-43, SEQ-44, SEQ-48, ARW-018, ARW-040, ARW-044, ARW-046, ARW-047, ARW-059, ARW-072, STP-0632, STP-0636, STP-0664, STP-1003, STP-1087, STP-1159

```text
Severity: Medium
Type: Request
Description: [SD-G2] Callback Android không trả giá trị (`onAudioFocusChange`, `onAudioDevicesRemoved/Added`, `onRecordingConfigChanged`, `onStart`) ghi `sync` ở nhiều sequence còn `onStart/onDone` của TTS ghi `async`; `LiveEngine.state()`, `ConsentStore.state()`, `TeleprompterEngine.sentences()` ghi `sync` với kiểu thường, lệch 2.4 (StateFlow).
  Chi tiết: ARW-018 (`ConsentStore.state()`, `LD_LivePrecheck_UC_002_SQ_001` #5.1 L2226), ARW-040 (`LD_LiveInterruption_UC_002_SQ_001` #1.1.2.2 L2746), ARW-044 (`LD_LiveInterruption_UC_002_SQ_002` #3 L2802), ARW-046 / ARW-047 (`LD_LiveInterruption_UC_002_SQ_004` #1.1 L2896, #1.5.1 L2904), ARW-059 (`LD_LiveSessionEnd_UC_002_SQ_001` #1.2 L3713), ARW-072 (`LD_Rehearsal_UC_002_SQ_001` #1.1.1.2 L3978): `Args → Return` ghi kiểu thường, 2.4 là `StateFlow<…>` (#15, #171, #173). Cùng interface `LiveEngine.state()` được vẽ `async` (thu phase) ở `LD_LiveInterruption_UC_001_SQ_001`, `LD_LiveInterruption_UC_001_SQ_002`, `LD_LiveInterruption_UC_002_SQ_001`. Callback `sync` kèm `thread=Main` ở `LD_LiveInterruption_UC_001_SQ_001` #1.1, `LD_LiveInterruption_UC_001_SQ_002` #1.1 / #2.1, `LD_LiveInterruption_UC_002_SQ_001` #1.1, `LD_LiveInterruption_UC_002_SQ_003` #1.1 / #2.1, `LD_Rehearsal_UC_001_SQ_004` #4 (`onStart`), `LD_Rehearsal_UC_002_SQ_005` #1.1 (L4157).
  Vị trí: DD-04 ARW-018 … ARW-072.
  Bằng chứng: Quy ước T-SEQ: callback không trả giá trị là `async` kèm `thread=`.
  Hậu quả runtime: Đọc nhầm đồng bộ / bất đồng bộ khi dựng bước thật; không nhất quán gây khó cho verify_sequence và cho người cài đặt.
Suggestion: Thống nhất: callback → `async`; đọc giá trị hiện tại của StateFlow ghi `LiveEngine.state().value` trong Note hoặc thêm dòng 2.4 cho lần đọc đồng bộ.
```

### F14 — `ref` không giới hạn step (mẫu chung) và nhiều `ref` toàn bộ sequence làm lặp step, state cuối của đích khác điều kiện giả định

Dữ liệu: SEQ-02, SEQ-04, SEQ-06, SEQ-09, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-19, SEQ-22, SEQ-25, SEQ-28, SEQ-30, SEQ-34, SEQ-35, SEQ-37, SEQ-41, SEQ-46

```text
Severity: Medium
Type: Request
Description: [SD-G3] Cả 20 hàng `ref` của F10 không ghi `Step n` vào Note; đích toàn bộ sequence làm step lặp (ref `LD_LivePrecheck_UC_002_SQ_001` hai lần trong cùng một sequence) và state cuối của đích (Idle / Cleared) khác state scenario giả định.
  Chi tiết: Mẫu chung nhiều SAD, sửa cơ học được bằng cách ghi `Step 1` / `Steps 1 to n` vào Note của hàng `ref`; đề nghị coordinator sửa hàng loạt. Cụ thể ở F10: (a) `ref` INIT ở `LD_LivePrecheck_UC_001_SQ_001` L1607, `LD_LivePrecheck_UC_001_SQ_003` L1757, `LD_LivePrecheck_UC_001_SQ_005` L1896, `LD_LivePrecheck_UC_001_SQ_008` L2094 (#2): đích kết thúc ở LiveEngine Idle / PreLiveViewModel Cleared (INIT #8 / #10) trong khi scenario giả định READY / Created. (b) `ref` toàn bộ `LD_LivePrecheck_UC_002_SQ_001` ở `LD_LivePrecheck_UC_002_SQ_003` L2299, `LD_LivePrecheck_UC_002_SQ_004` L2339 và L2351, `LD_LivePrecheck_UC_002_SQ_005` L2395, L2406, `LD_LivePrecheck_UC_002_SQ_006` L2457, L2467, `LD_LiveCheckpoint_UC_002_SQ_002` L3262, và `ref` `LD_Rehearsal_UC_002_SQ_001` ở `LD_Rehearsal_UC_002_SQ_003` L4076: đích chứa `startLive`, `markStarted`, FGS, `updatePhase(LIVE)`, `arm`, `Navigate` nên đọc máy móc sẽ lặp các step mà sequence gọi đã vẽ (ví dụ `LD_LivePrecheck_UC_002_SQ_004` #1.1.2 và #3 `AsrEngine.start`; hai `ref` cùng đích trong một sequence). Ghi chú bằng lời đã mô tả phần dự định nhưng tool không đọc được. (c) `ref` tới `LD_LiveSessionEnd_UC_001_SQ_001` ở `LD_LiveSessionEnd_UC_001_SQ_002` L3521 / `LD_LiveSessionEnd_UC_001_SQ_004` L3591 và `LD_LiveSessionEnd_UC_002_SQ_001` L3481.
  Vị trí: 20 hàng `ref` (L1607 … L4076).
  Bằng chứng: Brief mục 8 (mẫu chung); DD-04 cột `ref`.
  Hậu quả runtime: Không xác định được Output State do `ref` tạo ra; tool và người đọc có thể đếm trùng step.
Suggestion: Thêm `Step n` / `Steps n to m` vào Note các hàng `ref`; tách `LD_LivePrecheck_UC_002_SQ_001` thành đoạn dùng lại được (khởi chạy dịch vụ và ASR) hoặc ghi rõ phần được dùng.
```

## H. Tương tác giữa các scenario

### F03 — `endLive` gọi `disarm()` ngay sau khi công bố ENDED và bàn giao báo cáo không chờ Guardian ghi `missed`

Dữ liệu: SCN-034, SCN-038, SCN-039, SEQ-34, SEQ-38, SEQ-39, STP-0897, STP-0898, STP-0899, STP-0906, STP-0907, STP-1001, STP-1009, STP-1016

```text
Severity: Serious
Type: Confirm
Description: [SD-H3] `disarm()` đồng bộ chạy ngay sau ENDED (L3469), còn Guardian ghi `missed` bất đồng bộ ở chế độ Finished; `eventsFor` của bàn giao (L3712) và xoá checkpoint có thể chạy trước khi `missed` được ghi.
  Chi tiết: T-SEQ `LD_LiveSessionEnd_UC_001_SQ_001`: `endLive` chạy trên Default (L3461), `updatePhase(ENDED)` (L3464), công bố ENDED (L3465), `CheckpointWriter.stop`, `unwatch`, `AsrEngine.stop`, rồi `GuardianEngine.disarm()` đồng bộ (L3469), sau đó `ref` `LD_LiveSessionEnd_UC_002_SQ_001` (L3481). Ở `LD_LiveSessionEnd_UC_002_SQ_001` bước 1.1 `ViolationRepository.eventsFor` (L3712) đọc số vi phạm, 1.5 `ReportRepository.createFor`, rồi xoá checkpoint (STP-1001, STP-1009, STP-1016). A-F08-130 (QA Log SAD F08, L85): Guardian vào chế độ Finished khi thấy ENDED, `tracker.finish()` xếp `missed`, "LiveEngine gọi `disarm` sau đó", `ViolationLogger` có scope riêng. `disarm()` "cancel its collectors" (SAD F08 L442). F10 không có bước chờ tín hiệu Finished. `LD_LiveSessionEnd_UC_001_SQ_005` còn không vẽ `disarm` (ghi chú L3659).
  Vị trí: 3.1.9 `LD_LiveSessionEnd_UC_001_SQ_001` L3461–3481; 3.1.10 `LD_LiveSessionEnd_UC_002_SQ_001` L3712–3718; 2.4 #102.
  Bằng chứng: Static F01 đã báo F10 mô tả `disarm` là nơi ghi `missed` (sai hợp đồng, STP-0906, STP-0907). Điểm mới của dynamic: thứ tự thời gian và việc bàn giao đọc `eventsFor` ngay sau đó (STP-1001), điều static không thấy.
  Hậu quả runtime: `violationCount` của `EndedHandover` thiếu các `missed`, báo cáo F11 sai số vi phạm / cụm bắt buộc bị bỏ sót; checkpoint bị xoá nên không khôi phục được; collector pha bị huỷ trước khi `finish` chạy thì `missed` không bao giờ được ghi.
Suggestion: `endLive` chờ tín hiệu "Guardian finished" (hoặc `suspend` hoàn tất của `finish`) trước `disarm` và trước `eventsFor`; thêm bước tương ứng vào `LD_LiveSessionEnd_UC_001_SQ_001` và `LD_LiveSessionEnd_UC_001_SQ_005`; thống nhất với tác giả F08.
```

### F04 — Đua giữa `AsrEngine.stop()` của F07 khi vào FALLBACK và vòng khởi động lại ASR của InterruptionHandler

Dữ liệu: SCN-021, SCN-023, SEQ-21, SEQ-23, STP-0420, STP-0421, STP-0663, STP-0664, STP-0665, STP-0666, STP-0671, STP-0672, STP-0692, STP-0693

```text
Severity: Serious
Type: Confirm
Description: [SD-H3] F07 dừng ASR khi vào FALLBACK trước khi F10 ghi và công bố pha FALLBACK, nên InterruptionHandler đọc pha LIVE và khởi động lại ASR; "không khởi động lại khi FALLBACK" chỉ đúng sau khi pha đã đổi.
  Chi tiết: `LD_LiveInterruption_UC_002_SQ_002`: InterruptionHandler đọc `LiveEngine.state()` (#3, L2802), chỉ khi pha là FALLBACK mới bỏ qua (alt L2803–2804), nếu không thì `AsrEngine.stop()` (#5) rồi `AsrEngine.start` (#6) (STP-0663 … STP-0672). 3.2 L4176: ở FALLBACK handler không khởi động lại và bỏ qua ASR state IDLE "vì F07 dừng recognizer khi vào FALLBACK". F10 suy ra pha từ `TeleprompterEngine.position().mode` (STP-0420, STP-0421, L2210) và `updatePhase` ghi Room trước khi công bố (L2205 ghi chú "written before it is published"). T-SEQ của SAD F07 L1235: `AsrEngine.stop()` ngay khi chọn cuộn đều; L1375 / L1501–1503: `AsrEngine.start` khi trở lại giọng nói, có bước huỷ start trễ "so the ASR does not run behind FALLBACK". Chuỗi: F07 `stop()` → ASR IDLE → handler thấy IDLE khi pha vẫn LIVE → khởi động lại ASR → pha FALLBACK được ghi sau.
  Vị trí: 3.1.5 `LD_LiveInterruption_UC_002_SQ_002` L2802–2812; `LD_LiveInterruption_UC_002_SQ_004` L2904; 3.2 L4176; T-SEQ của SAD F07 L1235, L1375, L1501–1503.
  Bằng chứng: Đã báo ở dynamic review SAD F07: `AsrEngine.stop()` ở FALLBACK trước khi pha FALLBACK được ghi. Phía F10 xác nhận qua L2802 / L2205 / L4176 (không có step nào làm cho `updatePhase(FALLBACK)` xảy ra trước `stop()`).
  Hậu quả runtime: Micro bật trong FALLBACK trái ý người dùng đã chọn cuộn đều, Guardian tiếp tục chạy, phiên có thể dao động LIVE ↔ FALLBACK; ngược lại khi trở về giọng nói, `start` của F07 chạy trong lúc pha vẫn FALLBACK.
Suggestion: Cho F07 yêu cầu F10 ghi FALLBACK trước rồi mới `stop()`, hoặc cho InterruptionHandler đọc `TeleprompterEngine.position().mode` / cờ "dừng có chủ đích" thay vì chỉ `LiveEngine.state()`; thêm scenario FALLBACK cho F10.
```

### F15 — `DeviceStatusMonitor.snapshot()` đọc nguồn khác nhau theo scenario; `startLive` không đọc quyền micro

Dữ liệu: SCN-010, SCN-030, SCN-033, SCN-043, SEQ-10, SEQ-30, SEQ-33, SEQ-43, STP-0379, STP-0380, STP-0381, STP-0801, STP-0802, STP-0883, STP-0884, STP-0885, STP-1076, STP-1077

```text
Severity: Medium
Type: Question
Description: [SD-H5] `snapshot()` (IFC-036) ở `startLive` và resume chỉ đọc `Lifecycle.getCurrentState`, ở resume bị thiếu quyền chỉ đọc `checkSelfPermission`; `startLive` không có nhánh `MicPermissionMissing`.
  Chi tiết: `LD_LivePrecheck_UC_002_SQ_001` L2187–2188 và `LD_LiveCheckpoint_UC_002_SQ_002` L3251–3252: `snapshot()` chỉ `Lifecycle.getCurrentState` (RESUMED), dù STP-0380 ghi "microphone granted". `LD_LiveCheckpoint_UC_002_SQ_005` (STP-0883 … STP-0885): chỉ `ContextCompat.checkSelfPermission`, trả MicPermissionMissing (STP-0886). `LD_Rehearsal_UC_001_SQ_004`: đọc quyền sau `onStart` (STP-1076, STP-1077). `LiveStartError.MicPermissionMissing` có ở 2.4.1 (L1344) nhưng không step nào của `startLive` trả nó; các Given của SRS đều nêu "permission granted".
  Vị trí: 2.4 #36; 3.1.4 L2187; 3.1.8 L3251, `LD_LiveCheckpoint_UC_002_SQ_005`.
  Bằng chứng: DD-02 cột "Nhất quán với scenario khác" (IFC-036).
  Hậu quả runtime: Quyền micro bị thu hồi giữa S09 và lúc chạm "Bắt đầu Live" làm FGS / ASR chạy hỏng thay vì dừng ở PRECHECK.
Suggestion: Quy định `snapshot()` luôn đọc cả hai nguồn; xác nhận `startLive` có kiểm quyền hay không; nếu có thì thêm nhánh `MicPermissionMissing` giống resume.
```

### F16 — Hết hạn mức Free: snackbar `free_limit_reached` không có hành động và không có cạnh S10 → S13

Dữ liệu: SCN-035, SCN-037, SEQ-35, SEQ-37, STP-0938, STP-0939, STP-0940, STP-0941, STP-0942, STP-0954, STP-0955, STP-0956, STP-0957, STP-0958

```text
Severity: Medium
Type: Question
Description: [SD-H6] Sau FREE_LIMIT, F10 hiện snackbar không hành động rồi `Navigate("report", sessionId)`; không có cạnh tới S13 trong đồ thị F10.
  Chi tiết: `LD_LiveSessionEnd_UC_001_SQ_002` L3524–3525: `ShowSnackbar(free_limit_reached)` (A-F10-130, không có action) rồi `Navigate("report", sessionId)`; A-F10-150. `LD_LiveSessionEnd_UC_001_SQ_004` giống. SRS F10 không có yêu cầu điều hướng sang S13; DT-01 static TRN-11 đã ghi "không có step". Dynamic review SAD F13 nêu S13 không có đường vào từ SAD / SRS nào. Phần route `report` không `sessionId` (F11 / F13) không thuộc F10: F10 luôn truyền `sessionId` (L3485, L3526).
  Vị trí: 3.1.9 `LD_LiveSessionEnd_UC_001_SQ_002` L3518–3525; DD-09 SGR-010, SGR-011.
  Bằng chứng: A-F10-150; static TRN-11.
  Hậu quả runtime: Người dùng Free chạm trần không có đường nâng cấp tự nhiên từ lúc hết hạn mức; S13 chỉ vào được bằng đường khác.
Suggestion: Hỏi chủ dự án / tác giả F13: ai mở S13 sau `free_limit_reached`? Nếu là F10, thêm action "Nâng cấp" vào snackbar và cạnh S10 / S11 → S13 (kèm SRS).
```

## Không kiểm tra được

- Thời gian thực (2 giây, 5 giây, 1 giây, 300 ms) và việc `AsrEngine.partials` có đệm / replay hay không: không có dữ liệu đo, SAD không nói; F01, F07 phụ thuộc điều này.
- Việc `CheckpointWriter.stop()` có chờ lần ghi đang chạy không (CNC-008).
- Hợp đồng bên trong F05 / F07 / F08 / F09 chỉ kiểm bằng Grep các dòng đã nêu, không đọc toàn bộ SAD của function khác.
- Một số ô T-SEQ / SRS bị cắt "…" trong pack: chỉ đối chiếu lại các ô dùng làm bằng chứng; phần còn lại chưa đối chiếu.
- Back / app ra nền / tắt màn hình khi LIVE: SRS F10 không có scenario nên không kiểm được (TRX-016).
- Không chạy mã; threading chỉ theo ghi chú `thread=` của T-SEQ.
