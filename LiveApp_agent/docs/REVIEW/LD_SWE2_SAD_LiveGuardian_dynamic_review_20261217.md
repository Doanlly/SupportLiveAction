# Dynamic Design Review — LD_SWE2_SAD_LiveGuardian.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveGuardian_QA_Log.md (47 assumptions A-F08-101..147, 15 Q-… còn Open đều đã có giả định, 3 Closed) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_LiveGuardian_static_review_20261217.md (9 finding static F01..F09) |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveGuardian/dynamic/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 1 | 0 | 0 | 2 |
| Medium | 1 | 0 | 2 | 5 | 8 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 1 | 2 | 5 | 10 |

Phạm vi: INIT cộng 27 scenario SRS (28 ma trận, 28 T-SEQ, 457 dòng `MAP-`, 0 placeholder); 390 trong 457 dòng DD-02 được kết luận "Đúng". Luồng cảnh báo chính (tra chỉ mục, chống lặp, banner, viền, ghi sự kiện, ngoại lệ FALLBACK / PAUSED_INTERRUPTED) và luồng câu bắt buộc khớp ma trận và T-SEQ. Các lỗi nặng nằm ở chỗ F08 nối với F10 ở hai đầu phiên: `arm` thất bại không có nhánh nào và LIVE được công bố trước `arm` (F01); `disarm` không chuyển sang luồng matcher và không dọn state (F02). Sáu điểm Medium là thứ tự khởi động, chống lặp 10 s với partial cộng dồn, rung đồng bộ trước `alerts()`, step hết hạn timer thiếu, `Output:` thiếu ở 26 T-SEQ và `ref` tới INIT không giới hạn step, cộng hai điểm ở biên với F11 (ghi `missed` bất đồng bộ, mốc 0 của `elapsedSec`).

## Đã báo ở static review

- F01 (static) — Ghi `missed` lúc ENDED có thể mất vì `disarm` huỷ collector pha trước khi `finish` chạy — ảnh hưởng 4 step / 2 sequence (STP-0026, STP-0027, STP-0399, STP-0400; SEQ-01, SEQ-24)
- F04 (static) — Log kỹ thuật 30 ngày chỉ được dọn ở đầu lần ghi — ảnh hưởng 2 step / 1 sequence (STP-0250, STP-0251; SEQ-13)
- F07 (static) — GuardianTechLog là kho log riêng trong khi A-SP-32 gom về `TechLogStore` — ảnh hưởng 2 step / 1 sequence (STP-0250, STP-0251; SEQ-13)
- F08 (static) — Hàng đợi mốc và hàng đợi ghi sự kiện không có bước bắt đầu và dừng bên nhận — ảnh hưởng 2 step / 1 sequence (STP-0024, STP-0027; SEQ-01)
- F09 (static) — `arm` và AlertDispatcher đọc `.value` của StateFlow mà không có điều kiện đã nạp xong — ảnh hưởng 21 step / 10 sequence (STP-0009, STP-0012, STP-0013, STP-0039, STP-0041, STP-0100, STP-0102, STP-0121, STP-0123, STP-0144, STP-0146, STP-0165, STP-0167, STP-0208, STP-0210, STP-0241, STP-0243, STP-0268, STP-0270, STP-0294, STP-0296; SEQ-01, SEQ-02, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-10, SEQ-13, SEQ-15, SEQ-17)
- F02, F03, F05, F06 (static): quan hệ 2.3 và chữ ký 2.4, không gắn với `MAP-` nào, không ảnh hưởng step.

## Kết quả kiểm các điểm static chuyển sang dynamic

- **Ghi `missed` lúc ENDED và `disarm` (static F01, SD-H7):** kiểm bằng sequence. `LD_MandatoryPhrase_UC_001_SQ_006` (L1798-L1826) cho ENDED đi qua collector pha trên luồng matcher (bước 2.1 .. 2.1.1.6) và không có `disarm`; `LD_LiveGuardian_INIT_SQ_001` bước 3 .. 3.1.2 (L604-L607) gọi `disarm` rồi huỷ collector, không có bước chờ Finished. T-SEQ kết thúc phiên của SAD F10 (L3461-L3469) chạy `endLive` trên Dispatchers.Default: công bố ENDED (#1.1.1.4), sau đó `CheckpointWriter.stop`, `InterruptionHandler.unwatch`, `AsrEngine.stop`, rồi `GuardianEngine.disarm()` (#1.1.1.8) có ghi chú "the Guardian records missed"; ma trận F10 L3437 ghi "Disarm and write the missed events". Kết luận: điểm static F01 được xác nhận từ cả hai phía và F10 mô tả ngược A-F08-130 ở hai chỗ (không có thứ tự bảo đảm, không đổi mức của F01). Phần mới của dynamic là luồng thực thi của `disarm` (F02 bên dưới); F10 cần cập nhật L3437 và #1.1.1.8 khi F01 được chọn hướng sửa.
- **Tranh chấp luồng `AppDispatchers.matcher` (SD-H3, SD-H7):** không tranh chấp theo SAD. Chỉ GuardianEngine, MandatoryPhraseTracker, AlertDispatcher dùng matcher (3.3 L2027); F07 chạy engine trên `AppDispatchers.default` (A-F07-122, SAD F07 L55) và F09 chạy đồng hồ trên Default. Còn một mâu thuẫn ngoài F08: SAD F05 (3.3 L2514, T-SEQ thứ hai của F05 ở L484) ghi TeleprompterEngine gọi `ScriptAligner` trên matcher; F07 đã theo dõi bằng `Q-if-F07-09` (Open). Không tạo finding riêng cho F08; nếu F05 thắng, đường 300 ms của Guardian dùng chung một luồng với căn chỉnh Teleprompter, cần quyết định ở F05 / F07.
- **Cooldown với partial cộng dồn (SD-F7):** thành finding F04.
- **SAD F10 gọi `disarm()` và ghi "records missed" trái A-F08-130:** xác nhận ở trên; không có finding mới (DD2).

## E. Scenario coverage

### F03 — Thứ tự khởi động của F10 khác INIT của F08: ASR chạy trước `arm`, `arm` xong trước khi pane S10 gắn

Dữ liệu: STP-0003, STP-0006, STP-0024, SEQ-01, TRX-01, TRX-02, LFC-01, LFC-06

```text
Severity: Medium
Type: Request
Description: [SD-E3] INIT của F08 gắn pane rồi mới `arm`, nhưng startLive của F10 bật ASR và công bố LIVE trước `arm`, và `arm` xong trước khi S10 mở; văn bản và cảnh báo trong khoảng đó không được đánh giá hoặc không có nơi hiển thị.
  Chi tiết: F08 INIT ma trận bước 1 rồi bước 2 (L557-L558) và T-SEQ LD_LiveGuardian_INIT_SQ_001 #1 rồi #2 (L575, L583); DT-01 TRN-01 cũng chép thứ tự "S10 mở, rồi arm". F10 (LD_SWE2_SAD_LiveSessionLifecycle.md L2204-L2207, A-F10-127): #1.1.4.10 `AsrEngine.start`, #1.1.4.11 `updatePhase(LIVE)`, #1.1.4.12 công bố LIVE, #1.1.4.13 `GuardianEngine.arm`, rồi `TeleprompterEngine.start` (đọc Room), `DirectorClock.start`, ... và chỉ sau đó #1.1.5 điều hướng sang S10. Hai hệ quả. (a) Collector `AsrEngine.partials` / `finals` / `LiveEngine.state` của Guardian được đăng ký ở cuối `arm` (T-SEQ INIT #2.1.14 .. #2.1.16, L600-L602), sau khi đọc Room (#2.1.10.2) và dựng chỉ mục (#2.1.9; 3.4 ước tính dưới 1 s, A-F08-141); 3.2 hàng Arming chấp nhận "no text is evaluated before the index is ready" nhưng ASR đã chạy từ #1.1.4.10. (b) `GuardianEngine.alerts()` là SharedFlow có bộ đệm bổ sung, không phát lại (2.4 #3, 3.3 hàng Main), và GuardianPresenter chỉ thu khi nhận `PaneAttached` ở S10 (INIT #1.1.3.2); cảnh báo phát từ lúc `arm` xong tới lúc S10 gắn pane (Teleprompter đọc Room, điều hướng, khung hình đầu) không có bên thu.
  Vị trí: INIT ma trận bước 1, 2, 5 (L557, L558, L561); T-SEQ INIT #1 .. #2.1.16 (L575-L602); 3.2 hàng Arming (L2015); 2.4 #3 (L441); F10 L2204-L2207.
  Bằng chứng: SRS LD_GuardianAlert_UC_001_SC_MAIN_001 (Given: phiên LIVE, When: nhận partial của ASR; Source reference FR-LIVE-005: tra từng partial / final); QA Log A-F10-127; A-F08-141.
  Hậu quả runtime: từ cấm nói ngay khi vừa bấm Bắt đầu không được cảnh báo, hoặc rung / ghi sự kiện chạy nhưng viền và banner không hiện; chỉ lộ ra ở máy chậm hoặc khi người bán nói ngay lúc vào LIVE; phần văn bản không được đánh giá cũng không có trong báo cáo.
Suggestion: Chọn một và ghi vào INIT, 3.2 và startLive của F10: (1) LiveEngine gọi `arm` trước `AsrEngine.start` (arm chỉ cần sessionId; collector pha đọc giá trị hiện tại rồi chuyển Listening khi LIVE); hoặc (2) giữ thứ tự F10 và ghi vào 3.2 rằng khoảng từ `AsrEngine.start` tới hết `arm` không được đánh giá là chấp nhận được. Với (b): cho GuardianPresenter dựng thẻ / banner đang hiệu lực từ trạng thái khi gắn pane, hoặc đổi INIT cho khớp thứ tự thật (arm trước, gắn pane sau) và nêu cách xử lý cảnh báo phát trước khi có bên thu.
```

## F. Step realization

### F01 — `arm` thất bại không có nhánh nào, trong khi LIVE đã công bố trước `arm`, trái A-F08-139

Dữ liệu: STP-0006, STP-0007, STP-0024, SEQ-01, IFC-01, TRN-01

```text
Severity: Serious
Type: Defect
Description: [SD-F6] `arm` có thể trả `Result.failure` và A-F08-139 giao LiveEngine quyết định có vào LIVE không, nhưng LIVE đã được đặt trước `arm` và cả INIT lẫn startLive của F10 không có nhánh nào xử lý lỗi.
  Chi tiết: 2.4.1 `GuardianError` (RulesUnavailable, SessionNotFound) là kết quả lỗi của `arm` (L505); 3.2 hàng Arming: thất bại trả `Result.failure(GuardianError)` và về Disarmed (L2015); A-F08-139: "lỗi đọc trả Result.failure(GuardianError) và engine giữ chế độ Disarmed; LiveEngine quyết định có vào LIVE không". INIT ma trận bước 2 (L558, STP-0006): LiveEngine "1. Move the session to LIVE and arm the Guardian", tức LIVE trước `arm`; T-SEQ LD_LiveGuardian_INIT_SQ_001 #2 .. #2.1 (L583-L584) không có fragment cho Failure và #2.1.17 đặt Listening không điều kiện (L603). F10 (LD_SWE2_SAD_LiveSessionLifecycle.md L2204-L2207; A-F10-127): `AsrEngine.start`, `updatePhase(LIVE)`, công bố LIVE rồi `GuardianEngine.arm`, không fragment; chỉ "lỗi trước updatePhase(LIVE) giữ PRECHECK". Đã tìm ở: ma trận INIT, T-SEQ INIT, 2.4.1, 3.2, SRS F08 (không có scenario lỗi arm), SAD F10 (mọi chỗ gọi `GuardianEngine.arm`: L329, L2149, L2207, L3227, L3265, đều không có nhánh lỗi), QA Log F10 (grep "arm": chỉ A-F10-127 và A-F10-146). Không có Q-… Open nào về đúng điểm này (Q-beh-F10-21 chỉ nói FGS bị từ chối hoặc `AsrEngine.start` lỗi).
  Vị trí: 2.4.1 (L505); 3.2 (L2015); INIT ma trận bước 2 (L558); T-SEQ INIT #2.1 (L584), #2.1.17 (L603); F10 L2207.
  Bằng chứng: QA Log A-F08-139, A-F10-127; DT-07 CND-14 ("arm thất bại thì trả Result.failure và về Disarmed"); SRS FR-LIVE-005, FR-LIVE-006, FR-LIVE-007 (Guardian là chức năng của đường LIVE).
  Hậu quả runtime: nếu `arm` lỗi (Room đọc lỗi, thiếu `SessionConfig`) thì phiên đã ở LIVE, ASR và S10 chạy bình thường, nhưng GuardianEngine ở Disarmed: không có cảnh báo từ cấm và không có nhắc câu bắt buộc, người bán không biết; hoặc LiveEngine bỏ qua `Result` và hành vi tuỳ người hiện thực.
Suggestion: Chọn một và ghi vào INIT (thêm fragment `alt [arm trả Failure]`), 3.2 và startLive của F10: (a) LiveEngine gọi `arm` trước `updatePhase(LIVE)` và coi lỗi `arm` như lỗi trước LIVE (giữ PRECHECK, dọn như A-F10-127); hoặc (b) cho phép LIVE không có Guardian: LiveEngine phát một thông báo ở S10 ("Guardian không chạy"), thử `arm` lại và ghi `tech_log`. Sửa A-F08-139 theo hướng đã chọn và báo F10 cập nhật #1.1.4.13.
```

### F04 — Chống lặp 10 s không xử lý partial cộng dồn trong câu nói dài: cùng một lần nói báo lại và ghi sự kiện thứ hai ở mốc 10 s

Dữ liệu: STP-0033, STP-0038, STP-0058, STP-0063, STP-0261, STP-0293, SEQ-02, SEQ-03, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-10, SEQ-15, SEQ-17, SEQ-21, SEQ-22, SEQ-26, IFC-39, IFC-45

```text
Severity: Medium
Type: Question
Description: [SD-F7] Chống lặp theo entry với cửa sổ 10 s không làm mới thời điểm khi hit bị chặn và `AsrPartial` không có mã utterance, nên khi một câu nói kéo dài hơn 10 s sau từ cấm, partial cộng dồn vẫn chứa từ đó sẽ báo lại và ghi thêm sự kiện.
  Chi tiết: A-F08-123: thời điểm báo cuối lưu theo `entryId`, chặn khi 0 ≤ t < 10 s, "hit bị chặn không ghi sự kiện và không đổi thời điểm báo". T-SEQ LD_GuardianAlert_UC_001_SQ_001: #2.1.1 đọc `elapsedNanos` cho mọi text (L654), #2.1.2 `Matcher.findForbidden(text, index)` nhận toàn bộ text (L655), #2.1.3 bỏ entry trong cooldown (L656), #2.1.3.1 chỉ ghi thời điểm khi hit được báo (L657); cùng khuôn ở mọi sequence cảnh báo. `AsrPartial(text, receivedAtNanos)` không có mã utterance (shared_ports.md L248), còn Q-beh-F08-15 nêu rõ partial của ASR tăng dần. Với partial cộng dồn, từ cấm xuất hiện ở partial đầu của câu và còn nằm trong mọi partial sau; tại partial đầu tiên có t ≥ 10 s tính từ lần báo, hit không còn bị chặn nên báo lần hai (viền, rung, banner) và ghi sự kiện thứ hai. Phía câu bắt buộc: A-F08-127 (gắn với Q-beh-F08-15, Open) ghi thêm một sự kiện `said` mỗi lần đạt 80 % ngoài cửa sổ 10 s (sequence LD_MandatoryPhrase_UC_001_SQ_003 và LD_MandatoryPhrase_UC_001_SQ_004 có `alt` điều kiện 10 s), cùng cơ chế. Q-beh-F08-13 (Open) chỉ hỏi cửa sổ có áp cho mức 1 và từ khoá riêng không, không hỏi trường hợp câu dài.
  Vị trí: T-SEQ LD_GuardianAlert_UC_001_SQ_001 #2.1.1 .. #2.1.3.1 (L654-L657) và các sequence cảnh báo còn lại; INIT ma trận (không có step đặt lại, xem F02); QA Log A-F08-123 (L78), Q-beh-F08-15 (L46).
  Bằng chứng: SRS LD_GuardianAlert_UC_001_SC_ALTERNATE_003 AC3 (L342: đúng 1 sự kiện vi phạm); SRS LD_GuardianAlert_UC_001_SC_MAIN_001 Input Data (không có cảnh báo cho từ này trong 10 s trước); SRS LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 / LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 (đúng 1 sự kiện `said`); QA Log A-F08-123, A-F08-127, Q-beh-F08-13, Q-beh-F08-15.
  Hậu quả runtime: người bán nói một câu dài chứa từ cấm ở đầu câu (trên 10 s) bị cảnh báo hai lần cho một lần nói và báo cáo sau live đếm hai vi phạm; với câu bắt buộc, `said` ghi hai lần. Cần xác nhận mức độ thật của hành vi cộng dồn trên SpeechRecognizer và Sherpa-ONNX (không kiểm tra được ở đây).
Suggestion: Tác giả trả lời: (a) cửa sổ chống lặp là cửa sổ trượt: hit bị chặn vẫn làm mới thời điểm của entry, nên một entry còn nằm trong các partial liên tiếp thì chỉ báo một lần và chỉ báo lại sau khi vắng ít nhất 10 s (ghi `A-F08-nnn`, sửa A-F08-123 và step #2.1.3 / #2.1.3.1); hay (b) giữ cửa sổ cố định và ghi nhận rằng câu nói dài hơn 10 s sau từ cấm sẽ báo lại, kèm sửa AC của SRS ("đúng 1 sự kiện"). Áp cùng quyết định cho `said` của câu bắt buộc (A-F08-127).
```

### F05 — Rung (`HapticPlayer.pulse`) đồng bộ trên luồng matcher, đứng trước lúc phát `GuardianEngine.alerts()` trên đường 300 ms

Dữ liệu: STP-0039, STP-0042, STP-0100, STP-0103, STP-0121, STP-0124, STP-0144, STP-0147, STP-0165, STP-0208, STP-0211, STP-0241, STP-0244, STP-0268, STP-0271, STP-0294, STP-0297, SEQ-02, IFC-06, IFC-42, CNC-08

```text
Severity: Medium
Type: Request
Description: [SD-F7] Ở mọi sequence cảnh báo mức 3, `AlertSink.dispatch` gọi `HapticPlayer.pulse` đồng bộ trên luồng matcher trước khi GuardianEngine phát `alerts()`, nên khung cảnh báo đầu tiên phải chờ lời gọi rung.
  Chi tiết: T-SEQ LD_GuardianAlert_UC_001_SQ_001: #2.1.3.2 `AlertSink.dispatch(alert)` chạy trên luồng matcher (L658), #2.1.3.2.2.1 `HapticPlayer.pulse(level)` Kind sync, `HapticLevel → Unit` (L661), rồi mới #2.1.3.3 `GuardianEngine.alerts()` (L663) và ngân sách 300 ms kết thúc ở #3.1.2.1 (L669-L675). `Vibrator.vibrate` là lời gọi binder tới dịch vụ hệ thống, thời gian không được bảo đảm và khác theo OEM. A-F08-137 chọn "coi `pulse` là không chặn" (Q-if-F08-05 còn Open, đã có giả định); 3.4 chia 300 ms với phần phản hồi thiết bị tối đa 20 ms (ước tính A-F08-141). Cùng khuôn ở 8 sequence mức 3: LD_GuardianAlert_UC_001_SQ_001, LD_GuardianAlert_UC_001_SQ_004, LD_GuardianAlert_UC_001_SQ_005, LD_GuardianAlert_UC_001_SQ_006, LD_GuardianAlert_UC_001_SQ_009, LD_GuardianAlert_UC_001_SQ_012, LD_GuardianAlert_UC_002_SQ_002, LD_GuardianAlert_UC_002_SQ_004.
  Vị trí: T-SEQ LD_GuardianAlert_UC_001_SQ_001 #2.1.3.2 .. #2.1.3.3 (L658-L663) và các sequence nêu trên; 3.4 (đoạn đầu); QA Log A-F08-137 (L92).
  Bằng chứng: SRS LD_GuardianAlert_UC_001_SC_MAIN_001 AC1, AC3 (viền và rung trong 300 ms p95); NFR-PERF-001; QA Log A-F08-137, A-F08-141, Q-if-F08-05 (Open).
  Hậu quả runtime: nếu `pulse` mất vài chục ms trên một OEM chậm thì viền và banner trễ tương ứng và vỡ NFR-PERF-001 trên máy đó; thứ tự hiện tại cũng đặt phần "nhìn thấy" sau phần "rung" trong khi cả hai cùng có ngưỡng 300 ms.
Suggestion: Đổi thứ tự trong các sequence mức 3: GuardianEngine phát `alerts()` (và để Presenter bắt đầu vẽ) trước, rồi mới gọi `AlertSink.dispatch` cho phần rung; hoặc để AlertDispatcher chuyển `pulse` sang một coroutine khác luồng matcher. Ghi lựa chọn vào A-F08-137 và Q-if-F08-05.
```

### F06 — Nhiều sequence có bước khởi động timer hiển thị nhưng không có bước hết hạn; một sequence gộp hai timer vào một bước

Dữ liệu: STP-0108, STP-0129, STP-0152, STP-0172, STP-0216, STP-0226, STP-0249, STP-0276, STP-0302, STP-0441, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-10, SEQ-13, SEQ-15, SEQ-17, SEQ-26, TRX-13, LFC-08

```text
Severity: Medium
Type: Request
Description: [SD-F7] Tám sequence có bước "start the display timers" hoặc "start the 3 s removal timer" mà không có bước hết hạn nào, trong khi các sequence còn lại có; và một sequence gộp hết hạn của viền 3 s và banner 5 s vào một bước.
  Chi tiết: Có bước hết hạn: LD_GuardianAlert_UC_001_SQ_001 (#5, #6: L679, L684), LD_GuardianAlert_UC_001_SQ_002 (L744), LD_GuardianAlert_UC_001_SQ_008 (L1071), LD_MandatoryPhrase_UC_001_SQ_003 (#5: L1686). Không có bước hết hạn: LD_GuardianAlert_UC_001_SQ_004 (khởi động timer L835, kết thúc ở #4.2.4 L846), LD_GuardianAlert_UC_001_SQ_005 (L890), LD_GuardianAlert_UC_001_SQ_006 (L951), LD_GuardianAlert_UC_001_SQ_007 (L1006), LD_GuardianAlert_UC_001_SQ_012 (L1258), LD_GuardianAlert_UC_002_SQ_002 (khởi động lại timer L1363), LD_GuardianAlert_UC_002_SQ_004 (L1453), LD_MandatoryPhrase_UC_001_SQ_008 ("start the 3 s removal timer" L1926). LD_GuardianAlert_UC_001_SQ_009 chỉ có một step "after 3 s clear the border and after 5 s clear the banner" (L1132) với một lần phát `AlertUiState`, khác LD_GuardianAlert_UC_001_SQ_001 (hai step, hai lần phát: viền bỏ ở 3 s, banner còn tới 5 s). Không có step nào nêu việc huỷ timer khi `PaneDetached` hoặc ENDED (INIT #4.1.1.1 chỉ huỷ collector). 2.2.1.2 giao timer cho GuardianPresenter (một owner, điều kiện dừng là hết hạn hoặc thay banner), nên đây là chỗ mô tả không đều chứ không phải thiếu owner.
  Vị trí: các sequence và dòng nêu trên; ma trận tương ứng (cột GuardianPresenter, hàng Output State: AlertUiState không có giá trị trống); 2.2.1.2 (L214-L232).
  Bằng chứng: SRS LD_GuardianAlert_UC_001_SC_ALTERNATE_003 AC2 (viền 3 s, banner 5 s) và Output Data của các scenario cảnh báo; DT-07 TRG-12; QA Log A-F08-120 (trạng thái Alerting là `AlertUiState` khác rỗng trong 3 s hoặc 5 s).
  Hậu quả runtime: người hiện thực theo sequence thiếu bước hết hạn có thể không xoá viền / banner / thẻ ở các scenario đó (viền đỏ nhấp nháy mãi, thẻ tick không gỡ ở LD_MandatoryPhrase_UC_001_SC_EDGE_002); theo sequence gộp của LD_GuardianAlert_UC_001_SC_ALTERNATE_008 thì viền bỏ cùng lúc với banner (5 s thay vì 3 s).
Suggestion: Thêm vào các sequence thiếu hai step hết hạn như LD_GuardianAlert_UC_001_SQ_001 (hoặc một `ref` tới một sequence con "hết hạn hiển thị" dùng chung) và tách step gộp của LD_GuardianAlert_UC_001_SQ_009 thành hai step; ghi rõ timer bị huỷ khi `PaneDetached`.
```

## G. Sequence (T-SEQ)

### F07 — `Output:` của T-SEQ bỏ nhiều trạng thái mà ma trận ghi ở 26 trong 28 sequence

Dữ liệu: ARW-001 .. ARW-048, SEQ-01 .. SEQ-10, SEQ-13 .. SEQ-28

```text
Severity: Medium
Type: Request
Description: [SD-G2] 48 trạng thái đầu ra của ma trận (ViolationRepository 18, GuardianEngine 11, AlertOverlay 11, MandatoryPhraseTracker 3, GuardianPresenter 2, Matcher, LiveScreen, GuardianTechLog mỗi nơi 1) không có dòng `Output:` tương ứng trong T-SEQ của 26 sequence; chỉ LD_GuardianAlert_UC_001_SQ_010 và LD_GuardianAlert_UC_001_SQ_011 đủ.
  Chi tiết: ARW-001 .. ARW-048 của DD-04 (công cụ đối chiếu Output State của hàng "→ Output State" với các `Output:` trong cột Note). Ví dụ LD_GuardianAlert_UC_001_SQ_001: ma trận có "One violation event stored" (ViolationRepository), "Listening, cooldown of the entry runs for 10 s" (GuardianEngine), "AlertUiState empty after the timers" (GuardianPresenter) nhưng T-SEQ không có `Output:` cho ba component này (ARW-004 .. ARW-006). Đã tìm ở: mọi message của từng T-SEQ, kể cả các `ref` (INIT là sequence duy nhất có `Output:` cho GuardianEngine, GuardianPresenter).
  Vị trí: xem DD-04 (ARW-001 .. ARW-048); ví dụ T-SEQ LD_GuardianAlert_UC_001_SQ_001 (L646-L690).
  Bằng chứng: rules dynamic SD-G2 (`Output:` / `Input States:` khớp Output / Input State của ma trận); DD1 (ma trận là bản thiết kế, T-SEQ phải bám theo).
  Hậu quả runtime: SWE.3 / SWE.4 lấy trạng thái cuối mong đợi từ T-SEQ nên thiếu căn cứ để kiểm tra việc lưu sự kiện, cooldown, trạng thái pane; không ảnh hưởng hành vi nếu người hiện thực đọc ma trận.
Suggestion: Bổ sung `Output:` vào Note của message cuối tạo ra từng trạng thái (ví dụ #4.2.4 cho ViolationRepository, #2.1.3.1 cho GuardianEngine, #6.1.2.1 cho AlertOverlay) theo danh sách ARW-001 .. ARW-048; hoặc bỏ trạng thái khỏi ma trận nếu không cần kiểm.
```

### F08 — `ref [LD_LiveGuardian_INIT_SQ_001]` không giới hạn step, kéo theo cả bước thoát nên điều kiện đầu của 27 sequence bị phủ định

Dữ liệu: SEQ-02 .. SEQ-28, SCN-002 .. SCN-028

```text
Severity: Medium
Type: Defect
Description: [SD-G3] Cả 27 sequence mở bằng `ref [LD_LiveGuardian_INIT_SQ_001]` không giới hạn step với ghi chú "Pane attached, Guardian armed, collectors registered", nhưng sequence đích còn có bước 3 và 4 làm Guardian Disarmed và pane Detached trước khi scenario chạy.
  Chi tiết: `LD_LiveGuardian_INIT_SQ_001` gồm vào (#1 .. #2.1.17) và thoát (#3 .. #4.1.1.1: `disarm`, huỷ collector, `PaneDetached`) với `Output:` cuối là `GuardianEngine = Disarmed` và `GuardianPresenter = Detached` (L605, L611). Ghi chú của `ref` cho thấy chỉ cần bước vào; công cụ chỉ giới hạn step khi Note có dạng "Steps 1 to 2", ở đây không có (DD-04 ghi `LD_LiveGuardian_INIT_SQ_001 (tồn tại, #1)`). Hậu quả rõ nhất ở LD_MandatoryPhrase_UC_001_SQ_006 (L1798): `ref` INIT rồi bước 2 "the user ends the live session" lại kết thúc phiên lần nữa, trong khi INIT #3.1 đã `disarm` và huỷ collector pha mà bước 2.1 giả định còn sống. Input States của các scenario đều là Armed and Listening / Collecting alerts, trái Output của sequence được `ref`. Đã tìm: 27 dòng `ref` (L651 .. L2000, grep `ref [LD_LiveGuardian_INIT_SQ_001]`), 28 `Input States:`.
  Vị trí: 27 hàng #1 của các sequence (L651, L719, L775, L819, L874, L930, L990, L1046, L1104, L1168, L1204, L1242, L1310, L1347, L1400, L1437, L1490, L1540, L1599, L1657, L1718, L1768, L1803, L1852, L1909, L1963, L2000); INIT T-SEQ #3 .. #4.1.1.1 (L604-L611).
  Bằng chứng: rules dynamic SD-G3 (so `Input States:` hiện tại với `Output:` của đích; Medium); DD1; INIT #3 ghi "exit sequence".
  Hậu quả runtime: người đọc T-SEQ để dựng test (SWE.4) sẽ chạy cả bước thoát trước khi vào scenario; trình tạo test dùng `ref` như tiền điều kiện sẽ dựng Guardian ở trạng thái đã disarm.
Suggestion: Ghi Note của mỗi `ref` là "Steps 1 to 2" (hoặc tách INIT thành INIT vào và INIT thoát có ID riêng; sequence ENDED chỉ `ref` phần vào). Cùng một sửa cho cả 27 sequence.
```

## H. Tương tác giữa các scenario

### F02 — `disarm` (không `suspend`) chạy trên luồng của LiveEngine, không có step chuyển sang luồng matcher và không có step đặt lại state

Dữ liệu: STP-0026, STP-0027, STP-0007, SEQ-01, IFC-02, STM-04, STM-09, STM-10, CNC-02, CNC-03, LFC-09, LFC-10

```text
Severity: Serious
Type: Confirm
Description: [SD-H3] State của engine bị khoá vào luồng matcher (A-F08-125) và `arm` đi qua luồng đó, nhưng `disarm` là hàm thường do F10 gọi trên Dispatchers.Default và không có step nào chuyển sang luồng matcher hay đặt lại chỉ mục, tracker, cooldown.
  Chi tiết: 2.4 #2 `GuardianEngine.disarm(): Unit` "cancel its collectors" (L442). `arm` có step vào luồng matcher (T-SEQ LD_LiveGuardian_INIT_SQ_001 #2.1.1, L585: "engine state and the hot path are confined to this single-thread dispatcher"); `disarm` thì không: ma trận INIT bước 6 (L562, STP-0027) chỉ "Stop evaluating / Cancel the ASR collectors / Cancel the phase collector" và T-SEQ #3.1 .. #3.1.2 (L605-L607) không có `AppDispatchers.matcher`. F10 `endLive` "main-safe; the work moves to Dispatchers.Default" (SAD F10 L3461) rồi gọi `GuardianEngine.disarm()` đồng bộ (L3469). A-F08-125: "Mọi truy cập trạng thái phải ở luồng matcher ... không dùng khoá". `AppDispatchers.matcher` là `Default.limitedParallelism(1)` (shared_ports.md L184): chỉ tuần tự hoá các coroutine chạy trên chính dispatcher đó, không tuần tự hoá mã gọi từ luồng khác. 3.2 hàng Disarmed ghi "holds no rules and no collector" (L2014) nhưng không step nào giải phóng `ForbiddenIndex` (INIT Output State vẫn "Index built once for the session"), đặt lại tracker hay bộ nhớ cooldown (A-F08-123 giữ trong RAM theo `entryId`, không nói đặt lại ở `arm` hay `disarm`). Thứ tự `finish` so với `disarm` đã báo ở static F01; finding này chỉ về luồng thực thi và dọn state, và cho thấy cách sửa F01 phải đi qua luồng matcher.
  Vị trí: 2.4 #2 (L442); INIT ma trận bước 6 (L562); T-SEQ INIT #3.1 .. #3.1.2 (L605-L607) so với #2.1.1 (L585); 3.2 (L2014-L2018); 3.3 hàng Matcher (L2027); F10 L3461, L3469.
  Bằng chứng: QA Log A-F08-125, A-F08-123, A-F08-130; shared_ports.md SP-18 (L184); API Kotlin: `CoroutineDispatcher.limitedParallelism(1)` chỉ giới hạn đồng thời trong chính view của nó.
  Hậu quả runtime: nếu `disarm` ghi trực tiếp `mode`, chỉ mục hoặc tracker từ luồng Default trong lúc collector đang đánh giá một text trên luồng matcher thì có data race (đọc chế độ cũ, dùng chỉ mục đã bỏ, hoặc cảnh báo sau khi đã Disarmed); nếu `disarm` chỉ `launch` sang luồng matcher rồi trả về thì LiveEngine không biết khi nào xong và thứ tự `finish` (static F01) vẫn không bảo đảm; phiên mới bắt đầu trong vòng 10 s có thể bị chặn cảnh báo đầu bởi cooldown của phiên trước nếu `arm` không đặt lại.
Suggestion: Tác giả cho biết `disarm` thực hiện thế nào và ghi vào 2.4 #2, INIT bước 6 và T-SEQ: hoặc đổi `disarm` thành `suspend` chạy `withContext(matcher)`, hoặc gửi một lệnh Disarm vào cùng hàng đợi như `onMilestone`. Trên luồng matcher đó chạy theo thứ tự: `finish` (nếu mode là Listening hoặc Paused) → huỷ collector → đặt Disarmed → giải phóng chỉ mục, tracker và cooldown; `arm` luôn đặt lại các state này. Cách này giải quyết luôn static F01.
```

### F09 — Sự kiện `missed` và vi phạm cuối phiên được ghi bất đồng bộ, không có tín hiệu ghi xong khi F11 đọc một lần

Dữ liệu: STP-0401, STP-0404, STP-0405, STP-0406, SEQ-24, CNC-07, STM-14, STM-16

```text
Severity: Medium
Type: Request
Description: [SD-H3] Việc ghi `missed` (và sự kiện vi phạm cuối phiên) chỉ xếp vào hàng đợi và trả về ngay, còn F11 đọc một lần khi S11 mở; không có điểm đồng bộ nào bảo đảm hàng đợi đã ghi xong.
  Chi tiết: T-SEQ LD_MandatoryPhrase_UC_001_SQ_006 #2.1.1.3 `ViolationLogger.recordMandatory(event)` "queue only and return at once" (L1809), #4 writer coroutine thread=Dispatchers.IO (L1819) và #4.2 .. #4.2.4 (L1822-L1826); 2.4 #7, #8 "returns at once, the write happens on IO" (L447-L448); A-F08-130: ViolationLogger "có phạm vi riêng nên vẫn ghi hết hàng đợi". Phía đọc: F11 gọi `ViolationRepository.eventsFor` và `mandatoryEventsFor` một lần (`suspend ... List<...>`, SAD F11 L556-L557, 2.4 #11, #12) sau khi F10 bàn giao và mở S11 (SAD F10 L3470 .. L3475: sau `disarm` còn dừng FGS, trả audio focus, ghi dữ liệu kết thúc, phát sự kiện kết thúc). Khoảng giữa thường đủ dài, nhưng không có Flow quan sát bảng, không có hàm "flush", không có sự kiện "ghi xong". Đã tìm: 2.4 #7 .. #19, 3.3 hàng IO, SAD F10 endLive, SAD F11 INIT và scenario đọc sự kiện.
  Vị trí: T-SEQ LD_MandatoryPhrase_UC_001_SQ_006 #2.1.1.3, #4 .. #4.2.4 (L1809, L1819-L1826); 2.4 #7, #8, #11, #12 (L447-L448, L457-L458); 3.3 hàng IO (L2029); F11 L556-L557.
  Bằng chứng: SRS LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 AC1 (đúng 1 sự kiện `missed` cho mỗi cụm REMINDED); QA Log A-F08-130, A-F08-126; DT-12 (R-08: ReportRepository đọc qua ViolationRepository).
  Hậu quả runtime: trên máy chậm hoặc khi Room đang bận (checkpoint cuối của F10 cùng ghi), báo cáo mở ra thiếu một số sự kiện `missed` hoặc vi phạm cuối; người dùng thấy báo cáo ít hơn thực tế và không có lỗi nào được báo.
Suggestion: Chọn một: (a) hàm hoặc cổng "ghi xong" (ví dụ `ViolationLogger.flush()` do LiveEngine hoặc F11 chờ trước khi đọc, hoặc `Flow` quan sát bảng ở F11); hoặc (b) ghi vào 3.3 và A-F08-130 rằng khoảng thời gian giữa ENDED và đọc của F11 là đủ và nêu cận trên; báo F11 và F10 cập nhật tương ứng.
```

### F10 — `elapsedSec` tính từ lúc `arm`, F11 dùng mốc đầu phiên cho các kết quả khác; sau khi khôi phục mốc 0 bị đặt lại

Dữ liệu: STP-0016, STP-0021, STP-0038, STP-0048, STP-0049, STM-19, LFC-11, TRX-17

```text
Severity: Medium
Type: Question
Description: [SD-H7] `ViolationEvent.elapsedSec` và `MandatoryEvent.elapsedSec` đếm từ lúc `arm` (đếm lại sau khôi phục), trong khi F11 xếp hạng và dựng timeline bằng giây tính từ đầu phiên cho kết quả mốc của F09.
  Chi tiết: 2.4.1 `ViolationEvent`: "elapsedSec: Int (seconds since the Guardian was armed)" (L498); INIT T-SEQ #2.1.12 `TimeSource.elapsedNanos()` "arm time, start of the elapsed-seconds counter" (L598); A-F08-142 / Q-spec-F08-15 (Open, Low): "sau khi phiên được khôi phục thì đếm lại từ lần arm mới". SAD F11 (LD_SWE2_SAD_PostLiveReport.md L426): `MilestoneResult.elapsedSec` là "seconds since the start of the session"; L420 `TermStat.firstElapsedSec`; L87: top 3 xếp theo "earliest elapsed second" (A-F11-110). F10 `arm` lại khi tiếp tục phiên (SAD F10 L3265); `startLive` gọi `arm` sau khi đã ghi `started_at` (L2204-L2207), nên mốc 0 của F08 lệch cả ở phiên thường (bằng thời gian ASR bắt đầu tới `arm` xong) và lệch nhiều ở phiên khôi phục.
  Vị trí: 2.4.1 (L498-L499); T-SEQ INIT #2.1.12 (L598); QA Log Q-spec-F08-15 (L18), A-F08-142 (L97); F11 L87, L420, L426.
  Bằng chứng: SRS LD_GuardianAlert_UC_001_SC_MAIN_001 Output Data ("elapsed seconds"); SRS 7.1 không nêu mốc 0 (Q-spec-F08-15); QA Log A-F11-110.
  Hậu quả runtime: báo cáo của một phiên đã khôi phục có sự kiện sau khôi phục mang giây nhỏ hơn sự kiện trước khôi phục, sai thứ tự "earliest elapsed second" và lệch với các mốc đồng hồ đạo diễn cùng trục thời gian; phiên thường lệch vài trăm ms tới 1 s.
Suggestion: Tác giả (cùng F11 / F10) chọn mốc 0 chung của phiên: (a) `arm` nhận hoặc đọc mốc đầu phiên từ F10 (`sessionStartElapsedMs` của `LiveEngine`) và tính `elapsedSec` theo đó, kể cả sau khôi phục; hoặc (b) giữ mốc `arm` và ghi vào F11 rằng giây của sự kiện F08 không cùng trục với mốc F09. Sửa A-F08-142 và Q-spec-F08-15.
```

Các viewpoint khác của nhóm H: SD-H1 (DD-05, 21 giá trị), SD-H2 (DD-06, 17 dòng), SD-H4 (DD-08, 14 tài nguyên), SD-H5 (cột "Nhất quán với scenario khác" của DD-02), SD-H6 (DD-09: pane không có màn hình hay popup riêng, không nút nào không tới được) không có finding riêng ngoài những điểm đã nêu (thiếu bên nhận mốc / bên ghi sự kiện đã báo ở static F08; điều kiện sẵn sàng đã báo ở static F09).

## Không kiểm tra được

- Hành vi cộng dồn thực tế của partial trên `SpeechRecognizer` và Sherpa-ONNX, và độ dài câu nói thực của người bán (F04 dựa vào Q-beh-F08-15; không tra mạng).
- Thời gian thật của `Vibrator.vibrate` (lời gọi binder) trên các OEM và của `arm` (ước tính dưới 1 s theo A-F08-141, chưa đo): ảnh hưởng F03, F05.
- Hành vi lập lịch thực của `Dispatchers.Default.limitedParallelism(1)` khi nhóm luồng Default bận (F07 và F09 chạy trên Default): không thấy tranh chấp theo SAD, chưa có số đo.
- Dispatcher thật mà `endLive` của F10 dùng để gọi `disarm` (SAD F10 chỉ ghi "the work moves to Dispatchers.Default"): F02 dựa vào mô tả này.
- SAD F05 và SAD F07 mâu thuẫn về dispatcher của TeleprompterEngine (`Q-if-F07-09` Open): không thuộc F08.
- SAD F09, F10, F11 chỉ được đọc theo dòng / grep cho các điểm giao với F08; kiểm đầy đủ thuộc dynamic của từng function.
- Sau khi tác giả sửa theo static F01 (thứ tự `finish` / `disarm`), F02 và F09 của dynamic cần chạy lại cùng nhóm state / tài nguyên đó.
