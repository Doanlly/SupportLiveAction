# Static Design Review — LD_SWE2_SAD_LiveTeleprompter.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveTeleprompter.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveTeleprompter_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveTeleprompter_QA_Log.md (29 assumption A-F07-101..129, 22 câu hỏi Q-…: 16 Open, 6 Closed) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveTeleprompter/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 1 | 0 | 0 | 2 |
| Medium | 0 | 1 | 1 | 4 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 1 | 2 | 1 | 4 | 8 |

Static design của LiveTeleprompter khá chặt: 23 block khớp registry và component_index.md (DT-08), 37 quan hệ của 2.1 khớp từng dòng với 2.3 (DT-12), mọi `A-F07-nnn` và `A-SP-nn` ở Origin đều có dòng trong QA Log, 23 trong 26 dòng có Origin `A-SP-nn` trùng nguyên văn chữ ký trong shared_ports.md (3 dòng còn lại, 2.4 #28 .. #30, là cổng pane A-SP-21, không có trong shared_ports.md) và 4 dòng `ANDROID` (2.4 #24 .. #27) đúng class / method / API level (DT-02, DT-13). Không có quyền Android nào cần thêm (DT-11).

Hai điểm Serious: bên thu `TeleprompterEngine.position()` bị ghi sai (ReportRepository ở `core` gọi lên `live-engine`, trong khi CheckpointWriter và RehearsalViewModel không có) (F01), và giải mã phím media bỏ qua ACTION_DOWN / ACTION_UP nên mỗi lần bấm có thể tính hai lần (F02).

Sáu điểm Medium: không ai gọi `TeleprompterPane.onVolumeKey` (F03), quy tắc tách câu hỏng với giá "199.000đ" và viết tắt (F04), vòng phụ thuộc LiveEngine <-> TeleprompterEngine (F05), đường bắt đầu ở cuộn đều khi ASR hỏng thiếu ở INIT (F06), chiều của Callback Dependency (F07), luồng gọi `MediaSession.setCallback` (F08).

Các Q-… còn Open (Q-beh-F07-09, Q-beh-F07-10, Q-beh-F07-14, Q-des-F07-03 ...) đều đã có giả định `A-F07-nnn`; chỉ dùng làm cơ sở cho Request hoặc mục "Không kiểm tra được", không có Defect nào dựa vào chúng. Điểm không thuộc phạm vi static được chuyển cho phần dynamic ở cuối báo cáo.

## A.1 Xác định đủ block

### F03 — Phím âm lượng của máy: không có block nào bắt KeyEvent và gọi `TeleprompterPane.onVolumeKey`

Dữ liệu: BLK-09, BLK-26, REL-40, PAIR-14, IFC-52, IF-32, NEED-17, TRG-12, CND-14, DEP-02, PLT-02, RSP-26, MAP-0328, MAP-0339

```text
Severity: Medium
Type: Question
Description: [ST-A5] SAD giao việc bắt phím âm lượng cho key dispatch của LiveScreen, nhưng SAD F10 không có hook hay interface gọi `TeleprompterPane.onVolumeKey`; chưa rõ ai bắt phím.
  Chi tiết: 2.4 #32, 2.2.2 #1 và T-SEQ LD_HandsFree_UC_001_SQ_005, LD_HandsFree_UC_001_SQ_006 cho LiveScreen (F10) nhận KeyEvent "trong key dispatch của màn hình foreground" rồi gọi `TeleprompterPane.onVolumeKey`. SAD F10 mô tả LiveScreen chỉ phụ thuộc LiveViewModel, AppNavHost và PLT-WINDOW, không có interface hay bước nhận KeyEvent, và registry không có block cho điểm móc này. QA Log ghi "cách móc phím do F10 chọn (chưa kiểm chứng)" (A-F07-102, A-F07-116) nhưng không có Q-… Open nào gửi cho F10. Trên Android, Compose chỉ nhận KeyEvent khi có focus (onKeyEvent / onPreviewKeyEvent); phím âm lượng không bị chặn ở Activity thì hệ thống xử lý trước, nên chọn Activity hay Composable quyết định phím có tới pane hay không. Câu hỏi: ai là bên bắt phím (Activity.dispatchKeyEvent hay modifier ở LiveScreen) và interface nào gọi `onVolumeKey`?
  Vị trí: 2.2.2 #1 (L355); 2.4 #32 (L448); 3.1.7 T-SEQ LD_HandsFree_UC_001_SQ_005 (L2002) và LD_HandsFree_UC_001_SQ_006 (L2046); 2.3 #21 / 2.1 R-21 chỉ có `render`.
  Bằng chứng: QA Log A-F07-102, A-F07-116; SRS 5.2.2 (Impact Description: dùng key event dispatch của màn hình Live Mode foreground); SAD LiveSessionLifecycle 2.1 dòng CMP-UI-LIVE (L137), không có `onVolumeKey` hay KeyEvent trong cả tài liệu (tìm "volume", "KeyEvent", "key dispatch" chỉ ra AudioManager của AudioSettingsGuard, không liên quan).
  Hậu quả runtime: LD_HandsFree_UC_001_SC_ALTERNATE_004 không chạy được: bấm Volume Down vẫn đổi âm lượng media, hoặc chỉ chạy khi pane đang có focus; LD_HandsFree_UC_001_SC_ALTERNATE_005 (tùy chọn TẮT) không bị ảnh hưởng.
Suggestion: Hỏi tác giả F10 và F07 để chốt một bên giữ điểm móc: nếu F10 giữ thì thêm dòng 2.4 và bước trong SAD F10 (LiveScreen nhận KeyEvent rồi gọi `onVolumeKey`) và đóng A-F07-102 bằng Q-if tương ứng; nếu F07 giữ thì thêm block RELATED (Activity key dispatch) vào 2.1 / 2.2.2 và một dòng 2.4.
```

## A.2 Đúng chức năng nhiệm vụ

### F04 — Quy tắc tách câu của SentencePlanner không xử lý dấu chấm trong số và viết tắt tiếng Việt

Dữ liệu: RSP-19, BLK-04, IF-10, IFC-10, NEED-02, CND-06

```text
Severity: Medium
Type: Request
Description: [ST-A8] SentencePlanner tách câu tại mọi `.`, `!`, `?` và xuống dòng; giá "199.000đ", số "3.5", "TP.HCM" bị cắt giữa chừng nên câu hiện tại và số từ sai.
  Chi tiết: A-F07-104, 2.4 #10 và 2.2.1.4 chỉ nêu tách theo dấu câu kết thúc (`.`, `!`, `?`, xuống dòng) và cắt câu dài hơn 200 ký tự ở khoảng trắng gần nhất; không nói dấu kết thúc phải đứng trước khoảng trắng hoặc cuối khối. Kịch bản bán hàng tiếng Việt chứa giá "199.000đ", số thập phân "3.5", viết tắt "TP.HCM", "v.v." và "...". `ScriptBlock.text` là chuỗi tự do (không có mảng câu sẵn), nên SentencePlanner là nơi duy nhất quyết định "câu"; `sentences()` lại là nguồn câu duy nhất cho ScriptAligner, pane, cuộn đều, diễn tập (A-SP-30) và `blockProgress` (A-SP-44).
  Vị trí: 2.2.1.4 (L254..L271); 2.4 #10 (L426); QA Log A-F07-104 (L63).
  Bằng chứng: A-F07-104; SRS định nghĩa "câu" là phần tử của `sentences`, tối đa 200 ký tự (Q8, Q15); shared_ports.md ScriptBlock chỉ có `text` (L253).
  Hậu quả runtime: câu "Giá chỉ 199.000đ cho một hộp" thành hai câu "Giá chỉ 199." và "000đ cho một hộp."; pane hiện hai dòng sai, ScriptAligner nhận hai SentenceUnit không khớp lời nói, cuộn đều tính thời gian theo số từ sai; AC-LIVE-002 (cuộn đúng câu) khó đạt với kịch bản có giá.
Suggestion: Ghi quy tắc vào A-F07-104 và 2.2.1.4: dấu kết thúc chỉ tách khi đứng sau không phải chữ số hoặc chữ viết tắt trong danh sách và theo sau là khoảng trắng hoặc hết khối; "...", "?!" tính một dấu; thêm vào bộ kiểm thử của SentencePlanner các mẫu "199.000đ", "3.5", "TP.HCM", "v.v.", "?!".
```

## B. Quan hệ

### F01 — Bên thu `TeleprompterEngine.position()` sai: ReportRepository (core) gọi lên `live-engine`, thiếu CheckpointWriter và RehearsalViewModel

Dữ liệu: REL-03, REL-04, REL-38, REL-39, IFC-03, IFC-50, IFC-51, BLK-19, BLK-24, BLK-25, NEED-24, RSP-28, RSP-29, STA-01

```text
Severity: Serious
Type: Defect
Description: [ST-B4] ReportRepository (core) được ghi là bên thu `TeleprompterEngine.position()`, trái A-SP-26 và A-SP-44, trong khi CheckpointWriter và RehearsalViewModel, bên thu thật, không có ở 2.1, 2.3, 2.4.
  Chi tiết: 2.1 R-04, 2.3 #4 (Flow Subscription, "Domain to Data"), 2.4 #3 (Consumers: TeleprompterPresenter, LiveEngine, ReportRepository), 2.2.2 #10 và dòng CMP-CORE-RPT của 2.1 cho ReportRepository thu vị trí để làm báo cáo, "xuất hiện trong không sequence nào". Gốc là ô Consumers của SP-09 trong shared_ports.md mà SAD chép lại. ReportRepository nằm ở `core` (CMP-CORE-RPT); A-SP-26 cấm `core` gọi lên module nào khác, nên một collector của ReportRepository trên `live-engine` là phụ thuộc `core` -> `live-engine` (vòng Gradle). A-SP-44 đã bác phương án "F11 đọc trực tiếp TeleprompterEngine (core gọi lên live-engine)" và đặt nguồn `blockProgress` ở LiveEngine; SAD PostLiveReport 1.0.2 không dùng `position()`. Ngược lại bên thu thật theo SAD F10 là CheckpointWriter (ghi checkpoint 5 giây, R-142) và RehearsalViewModel (S14, R-143); 2.4 #106 của F10 liệt kê LiveEngine, CheckpointWriter, RehearsalViewModel; chính QA Log A-F07-123 cũng nêu CheckpointWriter. Hai bên thu này không có ở 2.1, 2.2.2, 2.3, 2.4 của F07.
  Vị trí: 2.1 R-04 (L151) và dòng CMP-CORE-RPT (L138); 2.2.2 #10 (L364); 2.3 #4 (L378); 2.4 #3 (L419).
  Bằng chứng: shared_ports.md SP-09 (L90); SharedPorts_QA_Log A-SP-26 (L42), A-SP-44 (L60); QA Log A-F07-123 (L82); SAD LiveSessionLifecycle R-141..R-143 (L337..L339), 2.4 #106 (L1236), T-SEQ CheckpointWriter gọi `position()` (L3051), RehearsalViewModel (L1511); SAD PostLiveReport 1.0.2 (L67).
  Hậu quả runtime: người hiện thực theo SAD hoặc thêm phụ thuộc `core` -> `live-engine` (vòng Gradle, không build được) hoặc tự đặt interface ngược không có spec; đồng thời hợp đồng `position()` (câu, độ lệch âm tiết, mode) không nêu hai bên thu thực, nên khi F07 đổi mode / thứ tự phát (ví dụ HELD, 3.2) không biết checkpoint và S14 bị ảnh hưởng.
Suggestion: Bỏ ReportRepository khỏi R-04, 2.3 #4, 2.4 #3, mô tả 2.2.2 #10 và dòng CMP-CORE-RPT của 2.1 (bỏ luôn block RELATED nếu không còn quan hệ khác); thêm CheckpointWriter (CMP-LIVE-LSL-CKPTW) và RehearsalViewModel (CMP-UI-REHEARSEVM) làm bên thu `position()` ở 2.1 / 2.2.2 / 2.3 / 2.4. Điều phối viên sửa ô Consumers của SP-09; ô Consumers của SP-10 (`DirectorClock.state`) cũng có ReportRepository, cần kiểm tra cùng lý do.
```

### F05 — Vòng phụ thuộc LiveEngine <-> TeleprompterEngine trong đồ thị Hilt

Dữ liệu: REL-01, REL-03, REL-24, REL-33, INIT-06, IFC-01, IFC-03, IFC-38, BLK-03, BLK-11

```text
Severity: Medium
Type: Confirm
Description: [ST-B6] 2.1 ghi LiveEngine phụ thuộc TeleprompterEngine và ngược lại (R-01, R-03, R-24, R-33); nếu cả hai nhận nhau qua constructor thì Hilt báo vòng, SAD không nêu cách cắt.
  Chi tiết: 2.1 cột "Phụ thuộc" của CMP-LIVE-TPR có CMP-LIVE-ENGINE (L122) và của CMP-LIVE-ENGINE có CMP-LIVE-TPR (L130). LiveEngine -> TeleprompterEngine: R-01 (`start`), R-03 (thu `position`), R-33 (thu `sentences`); TeleprompterEngine -> LiveEngine: R-24 (thu `LiveEngine.state`). Hai engine đều là đối tượng sống suốt phiên; INIT 2.1.9 (L569) đòi TeleprompterEngine thu `LiveEngine.state()` ngay lúc `start`, còn LiveEngine gọi `start` ở INIT 2.1 (L560). SAD không ghi cách cắt vòng (interface do `core` sở hữu, `Provider<>` / `Lazy<>`, hoặc truyền flow vào `start`). Cùng mẫu có ở các cặp LiveEngine với GuardianEngine và DirectorClock (SP-02, SP-08, SP-10 đã đóng băng), nên cần quyết định chung. Gắn Confirm vì SAD không nêu constructor injection: tác giả có thể đã định cách khác.
  Vị trí: 2.1 (L122, L130, R-01 L148, R-03 L150, R-24 L171, R-33 L180); 2.3 #1, #3, #24, #33 (L375, L377, L398, L407).
  Bằng chứng: shared_ports.md SP-02 (`LiveEngine.state()` có bên dùng engine), SP-09; A-SP-29, A-SP-44 (LiveEngine thu `position` và `sentences`).
  Hậu quả runtime: nếu hiện thực bằng constructor injection hai chiều, Hilt báo "cyclic dependency" khi build; nếu cắt bằng `Lazy` mà không định thứ tự thì engine thu `LiveEngine.state()` trước khi LiveEngine dựng xong.
Suggestion: Chọn và ghi một cách cắt vòng ở 2.1 / 2.3, ví dụ interface chỉ đọc `LiveSessionStateSource` do `core` sở hữu mà LiveEngine cài, TeleprompterEngine chỉ phụ thuộc interface đó; điều phối viên áp dụng cùng cách cho Guardian và DirectorClock.
```

### F06 — Đường bắt đầu ở cuộn đều khi ASR hỏng (A-SP-46) không có bước ở INIT và thiếu quy tắc bỏ qua `LiveEngine.state()` đầu tiên

Dữ liệu: INIT-03, INIT-04, RSP-16, STA-02, STA-07, TRG-18, CND-17, NEED-22, TRN-28, REL-37, IFC-01, IFC-49, SCR-03

```text
Severity: Medium
Type: Request
Description: [ST-B6] Bắt đầu ở cuộn đều khi `AsrEngine.state()` là FAILED (A-SP-46) không có bước ở INIT và không có quy tắc bỏ qua giá trị LIVE đầu tiên của `LiveEngine.state()`.
  Chi tiết: 2.4 #1, #49, 2.3 #37 và 3.2 (Stopped, FixedPace) nói `start` đọc `AsrEngine.state()` và bắt đầu ở TIMER_FALLBACK, không gọi `AsrEngine.start`; QA Log A-F07-129 xác nhận không có matrix hay T-SEQ vì SRS không có scenario. Hệ quả có hai chỗ hở. (1) LD_LiveTeleprompter_INIT_SQ_001 không có bước đọc `AsrEngine.state()`, không có nhánh chọn mode ban đầu, và vẫn đăng ký `AsrEngine.partials` / `errors` và `SmartPauseMonitor.restart` (2.1.6 .. 2.1.15), nên người hiện thực không có bản mẫu cho nhánh này; 2.4 #49 không được T-SEQ nào dùng. (2) INIT 2.1.9 thu `LiveEngine.state()` và nhận ngay giá trị LIVE (phiên vừa vào LIVE); 3.2 liệt kê "return to LIVE from FALLBACK" là điều kiện vào Following còn lối ra của FixedPace chỉ là lựa chọn của người dùng, và quy tắc bỏ echo của A-F07-112 chỉ áp cho yêu cầu do engine tự gửi. Không câu nào nói bỏ qua giá trị LIVE đầu tiên khi đã bắt đầu ở TIMER_FALLBACK.
  Vị trí: 2.4 #1 (L417), #49 (L465); 2.3 #37 (L411); 3.2 Stopped (L2067) và FixedPace (L2072); INIT 2.1.6 .. 2.1.15 (L566..L577).
  Bằng chứng: QA Log A-F07-129 (L88), A-F07-112 (L71); SharedPorts_QA_Log A-SP-46 (L62).
  Hậu quả runtime: người bán đã chấp nhận cuộn đều ở S09 rồi vào LIVE: engine có thể chạy theo INIT thông thường (đăng ký ASR, Smart Pause 3 giây) hoặc coi LIVE đầu tiên là "quay về giọng nói" và gọi `AsrEngine.start` trên engine đã hỏng, đưa lỗi lặp lại và đề xuất cuộn đều hiện lại.
Suggestion: Thêm vào INIT (hoặc ghi chú ở 2.1.5) nhánh `alt [AsrEngine.state() = FAILED]`: đọc `AsrEngine.state()` (2.4 #49), đặt run FIXED_PACE, mode TIMER_FALLBACK, không gọi `AsrEngine.start`, không `SmartPauseMonitor.restart`; ghi ở 3.2 rằng giá trị LIVE đầu tiên của `LiveEngine.state()` không đưa FixedPace về Following.
```

### F07 — 2.3 #16 / 2.1 R-16 ghi Callback Dependency From MediaKeyHandler, ngược quy ước

Dữ liệu: REL-15, REL-16, IFC-27, IF-27, PAIR-08

```text
Severity: Medium
Type: Request
Description: [ST-B7] 2.3 #16 ghi Callback Dependency từ MediaKeyHandler sang MediaSession, ngược quy ước (Source là bên gọi callback) và ngược T-SEQ của LD_HandsFree_UC_001_SQ_001.
  Chi tiết: 2.3 #15 (Platform API Dependency, `setCallback`) và #16 (Callback Dependency, `onMediaButtonEvent`) cùng viết From MediaKeyHandler To MediaSession. Theo quy ước định dạng của 2.3 (Callback Dependency: Source = bên gọi callback) #16 phải là MediaSession -> MediaKeyHandler, đúng như T-SEQ LD_HandsFree_UC_001_SQ_001 bước 2.1 (From MediaSession, To MediaKeyHandler) và cách SAD F10 viết callback của SpeechRecognizer. Dòng 2.4 #27 (Provider MediaKeyHandler, Consumer MediaSession) đúng quy ước riêng của 2.4, nên chỉ 2.3 / 2.1 lệch. Cột lớp "Data to Platform" của #16 cũng phải thành "Platform to Data".
  Vị trí: 2.3 #16 (L390); 2.1 R-16 (L163); T-SEQ LD_HandsFree_UC_001_SQ_001 (L1833).
  Bằng chứng: rules/sad-text-format.md (Callback Dependency: Source = bên gọi callback); SAD LiveSessionLifecycle 2.3 #104 (SpeechRecognizer -> SpeechRecognizerAdapter, L1101), #108 (AudioManager -> AudioFocusMonitor, L1105); DT-12 REL-16 (T-SEQ ghi chiều ngược).
  Hậu quả runtime: không đổi mã chạy (tool kiểm tra chấp nhận một dòng cho mỗi cặp ở cả hai chiều); kiểm tra phân tầng ST-B4 và sơ đồ phụ thuộc đọc #16 như app gọi vào Platform thay vì Platform gọi callback vào Data; hai dòng cùng From / To dễ bị coi là trùng.
Suggestion: Sửa R-16 và 2.3 #16 thành Source MediaSession, Target MediaKeyHandler, Callback Dependency, "Platform to Data".
```

## C. Interface

### F02 — Giải mã phím media bỏ qua ACTION_DOWN / ACTION_UP và chỉ có ba keycode

Dữ liệu: IF-06, IF-27, IF-32, IFC-06, IFC-27, IFC-32, NEED-16, NEED-17, TRG-11, TRG-12, RSP-23, MAP-0295, MAP-0306, MAP-0317, MAP-0324, MAP-0329

```text
Severity: Serious
Type: Confirm
Description: [ST-C1] `onMediaButtonEvent` nhận cả ACTION_DOWN và ACTION_UP nhưng `MediaKeyEvent`, `VolumeKey` không có trường hành động; mỗi lần bấm có thể bước hai câu hoặc đảo giữ rồi bỏ giữ.
  Chi tiết: A-F07-115 và T-SEQ mô tả "giải mã KeyEvent của intent: KEYCODE_MEDIA_NEXT cho NEXT ..." rồi phát `MediaKeyEvent(key, receivedAtNanos)`; 2.4.1 không có trường hành động (DOWN / UP) hay `repeatCount`. Theo API Android, `MediaSession.Callback.onMediaButtonEvent(Intent)` được gọi cho từng KeyEvent của nút tai nghe, thường là ACTION_DOWN rồi ACTION_UP; chỉ bản cài đặt mặc định của Callback mới lọc ACTION_DOWN trước khi gọi `onSkipToNext`, `onPlay`..., còn SAD tự ghi đè nên mất bước lọc. Hệ quả: Next / Previous bước hai câu mỗi lần bấm, Play/Pause bật giữ rồi bỏ giữ ngay. `VolumeKey` (UP, DOWN) cùng thiếu hành động và lặp: giữ phím gửi ACTION_DOWN lặp (`repeatCount` > 0) sẽ bước nhiều câu và cần tiêu thụ cả ACTION_UP khi tùy chọn BẬT. Thêm nữa bảng chỉ có ba keycode (PLAY_PAUSE, NEXT, PREVIOUS); nhiều tai nghe gửi KEYCODE_MEDIA_PLAY, KEYCODE_MEDIA_PAUSE hoặc KEYCODE_HEADSETHOOK cho nút giữa nên bị bỏ. Gắn Confirm vì kiến thức Android ở đây chưa kiểm trên thiết bị.
  Vị trí: 2.4 #6 (L422), #27 (L443), #32 (L448); 2.4.1 `MediaKeyEvent` (L473), `VolumeKey` (L474); T-SEQ giải mã ở L1834, L1878, L1919, L1960; ánh xạ VolumeKey ở L2002, L2046.
  Bằng chứng: QA Log A-F07-115 (L74); SRS 5.2.1, 5.2.2, AC-LIVE-012; MediaSession.Callback.onMediaButtonEvent (API Android, từ kiến thức, chưa tra mạng).
  Hậu quả runtime: LD_HandsFree_UC_001_SC_MAIN_001 và LD_HandsFree_UC_001_SC_ALTERNATE_001 bước hai câu thay vì một; LD_HandsFree_UC_001_SC_ALTERNATE_002 và LD_HandsFree_UC_001_SC_ALTERNATE_003: Play/Pause đảo giữ rồi bỏ giữ nên teleprompter không dừng; LD_HandsFree_UC_001_SC_ALTERNATE_004 bước nhiều câu khi giữ phím.
Suggestion: Ghi ở 2.2.1.8, A-F07-115 và 2.4.1: chỉ nhận ACTION_DOWN với `repeatCount` = 0, trả `true` cho cả DOWN và UP của phím đã xử lý (hoặc thêm trường `action` vào `MediaKeyEvent` và `VolumeKey`); chốt danh sách keycode (thêm PLAY, PAUSE, HEADSETHOOK nếu chủ dự án muốn); với phím âm lượng nói rõ chỉ DOWN không lặp bước câu và UP bị tiêu thụ khi tùy chọn BẬT.
```

### F08 — `MediaKeyHandler.activate()` gọi `MediaSession.setCallback` từ luồng Default, không có bước chuyển sang Main

Dữ liệu: IFC-22, IFC-23, IFC-24, IFC-25, IFC-53, IFC-54, INIT-05, INIT-08, REL-14, REL-15, PAIR-08, STA-09, PRM-02

```text
Severity: Medium
Type: Request
Description: [ST-C1] `MediaKeyHandler.activate()` gọi từ vòng engine trên Default, còn `setCallback` ghi thread=Main và dùng Looper của luồng gọi; không có bước chuyển luồng nên có thể ném RuntimeException.
  Chi tiết: 2.4 #22 và #23 là hàm thường (`activate(): Unit`, `deactivate(): Unit`), bên gọi TeleprompterEngine; INIT 2.1.13 gọi từ vòng engine, chạy trên Default (A-F07-122, 2.1.1), rồi INIT 2.1.13.1 ghi `MediaSession.setCallback(callback)` "thread=Main". `MediaSession.setCallback(Callback)` (API 21) đặt Handler theo Looper của luồng gọi; luồng Default của coroutine không có Looper, nên gọi tại đó ném RuntimeException ("Can't create handler inside thread that has not called Looper.prepare()"). Cần `setCallback(callback, Handler(Looper.getMainLooper()))` hoặc hop sang Main trước; vì `activate` không phải `suspend` nên SAD phải nói bên nào làm việc đó. Đi kèm: A-F07-108 chỉ dùng `setCallback` và `setActive(true)`; Q-beh-F07-09 (Open, High) chưa rõ hệ thống có chuyển phím tới phiên khi chưa có PlaybackState; `setPlaybackState`, `setFlags` (FLAG_HANDLES_MEDIA_BUTTONS, API 28..32) và constructor `MediaSession(Context, tag)` không có dòng 2.4 (IFC-53, IFC-54). Phần này không kiểm được ở review nên chỉ là Request.
  Vị trí: 2.4 #22, #23 (L438, L439), #24 (L440); INIT 2.1.13, 2.1.13.1 (L573, L574); 3.3 dòng "Main (framework callback)" (L2085).
  Bằng chứng: QA Log A-F07-108 (L67), A-F07-122 (L81), Q-beh-F07-09 (L46); MediaSession.setCallback (API Android, từ kiến thức, chưa tra mạng).
  Hậu quả runtime: app crash ngay lúc `TeleprompterEngine.start` (INIT bước 4) trên mọi phiên LIVE; nếu callback đã ở Main nhưng phiên không nhận phím thì HandsFree không chạy (đã có Q-beh-F07-09).
Suggestion: Ghi ở 2.4 #22, #24 và INIT 2.1.13.1: `activate` gọi được từ Default và tự tạo `MediaSession` rồi `setCallback(callback, Handler(Looper.getMainLooper()))` (hoặc chuyển sang Main bằng `withContext`); thêm dòng 2.4 cho `MediaSession.setPlaybackState` và `setFlags` nếu Q-beh-F07-09 xác nhận cần.
```

## Không kiểm tra được

- Android có chuyển phím media của tai nghe / remote tới `MediaSession` đang `setActive(true)` nhưng chưa phát âm thanh và chưa có PlaybackState hay không, trên API 28..35 (Q-beh-F07-09, Open, High); `FLAG_HANDLES_MEDIA_BUTTONS` có cần trên API 28..32 hay không ("không chắc").
- Mỗi tai nghe / remote cụ thể có gửi cả ACTION_DOWN và ACTION_UP, và dùng KEYCODE_MEDIA_PLAY / PAUSE / HEADSETHOOK hay không (liên quan F02): chưa đo trên thiết bị tham chiếu.
- Hành vi nhận KeyEvent của Compose theo focus và việc Activity chặn phím âm lượng (liên quan F03): không có mã.
- Phím âm lượng của tai nghe Bluetooth có tới app hay không (SRS Q20, A-F07-116); phím media khi S10 ở nền (Q-beh-F07-10, Open).
- Các ngân sách 500 ms, 200 ms, 150 ms (A-F07-120, A-F07-124) chỉ là ước lượng chưa đo; ngưỡng chạm giữ 500 ms bằng bộ đếm riêng so với ngưỡng nhấn giữ mặc định của Compose (A-F07-120) chưa kiểm chứng.
- Hilt scope và constructor injection của các block: SAD không ghi, nên ST-A15 chỉ kiểm được tên, package, layer, Component ID (F05 vì vậy ở mức Confirm).
- Chuyển cho phần dynamic, không xét ở đây: (1) trong LD_ScrollFallback_UC_001_SQ_001, `AsrEngine.stop()` (bước 3.1.1, L1235) chạy trước khi `position(TIMER_FALLBACK)` tới LiveEngine (bước 3.1.8, L1242) và pha FALLBACK được ghi (3.1.8.2), có khoảng pha vẫn là LIVE trong khi ASR đã dừng để vòng khởi động lại ASR của F10 chen vào; (2) quy tắc bỏ echo (A-F07-112) khi người dùng đổi chế độ liên tiếp nhanh; (3) nhánh bắt đầu ở cuộn đều (F06) khi đã có T-SEQ.
