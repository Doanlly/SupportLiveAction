# Dynamic Design Review — LD_SWE2_SAD_LiveDirectorClock.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveDirectorClock.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveDirectorClock_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveDirectorClock_QA_Log.md (30 assumptions A-F09-101..130, 18 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_LiveDirectorClock_static_review_20261217.md (9 finding static F01..F09; bảng static mới hơn SAD nên còn hiệu lực) |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveDirectorClock/dynamic/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 0 | 0 | 0 |
| Medium | 1 | 0 | 1 | 5 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 1 | 0 | 1 | 5 | 7 |

Phạm vi: INIT cộng 26 scenario SRS (27 ma trận, 27 T-SEQ, 349 dòng `MAP-`, 0 placeholder); 308 trong 349 dòng DD-02 được kết luận "Đúng". Luồng đếm 1 giây từ mốc đơn điệu, công bố mốc, trả lời "Xong" / "Bỏ qua", tín hiệu REPEAT / PRODUCT_CHANGE cho Guardian, nạp ba nút panic, mở / đóng popup và lưu văn bản panic ở S07 khớp ma trận và T-SEQ; `due`, `nextAfter`, `FeedbackPolicy.decide` và đường ghi `milestone_results` không có bước nào thiếu. Các điểm yếu nằm ở ba chỗ: thứ tự INIT của F09 ngược với F10 (F07), hai vòng đời không được thiết kế kín (F06 race lúc ENDED; F03 `DirectorClock.start` lỗi không có nhánh) và các `ref` của T-SEQ (F04, F05) không dựng đúng điều kiện đầu cho 26 sequence.

Điểm nặng nhất: F07 là Defect: T-SEQ của F09 mở S10 và đăng ký collector trước khi phiên chuyển PRECHECK → LIVE, trong khi F10 công bố LIVE và gọi `DirectorClock.start` rồi mới điều hướng sang S10 (cả đường bắt đầu và đường tiếp tục phiên), và SRS ghi màn hình đầu vào là S09. F06 là race giữa việc xử lý ENDED trên Default và `PanicController.open` trên Main, có thể để popup mở sau khi nút đã bị xoá. F04 và F05 là một khuyết điểm của cách dùng `ref`: LD_LiveDirectorClock_INIT_SQ_001 kết thúc ở trạng thái "đã gỡ" còn các sequence dùng nó với nhãn "đã gắn", và trạng thái cuối của sequence được ref không khớp Input State của sequence gọi.

Các lựa chọn đã có giả định ghi trong Q-… Open (đồng hồ đơn điệu Q-beh-F09-09, `SharedFlow` replay Q-beh-F09-13, hướng màn hình Q-beh-F09-14, Ting khi bị tắt tiếng không báo lỗi A-F09-108 / SRS Q12, PAUSED_MANUAL và FALLBACK không có scenario riêng Q1) không bị báo là lỗi.

## Đã báo ở static review

- F05 (static) — `PanicController` thu `LiveEngine.state` trên Default nhưng không có scope hay dispatcher nào được khai báo — ảnh hưởng 2 step / 1 sequence (STP-0007, STP-0016; SEQ-01)
- F07 (static) — Danh sách rỗng từ `scanText` bị hiểu là "không có cụm severity 3" khi chỉ mục luật chưa sẵn sàng — ảnh hưởng 4 step / 2 sequence (STP-0319, STP-0320, STP-0340, STP-0341; SEQ-25, SEQ-27)
- F08 (static) — Gói Free / Pro được đọc một lần khi vào LIVE nhưng giá trị có thể chưa giải quyết khi tiếp tục phiên sau crash — ảnh hưởng 16 step / 8 sequence (STP-0031, STP-0038, STP-0241, STP-0243, STP-0253, STP-0255, STP-0286, STP-0288, STP-0304, STP-0306, STP-0319, STP-0322, STP-0331, STP-0333, STP-0340, STP-0343; SEQ-02, SEQ-19, SEQ-20, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27)
- F09 (static) — `MilestoneResultRepository.record` trả `Unit`, chạy trong coroutine riêng và không có kênh lỗi — ảnh hưởng 4 step / 2 sequence (STP-0119, STP-0120, STP-0128, STP-0129; SEQ-08, SEQ-09)
- F01, F02, F03, F04, F06 (static): quan hệ 2.3, chữ ký 2.4, ranh giới sở hữu và nguồn thời gian; không gắn với `MAP-` nào hoặc không đổi luồng step, không ảnh hưởng step.

## Kết quả kiểm các việc static chuyển sang

- **`scanText` rỗng bị lưu PASSED (static F07, SD-F6, SD-H7):** xác nhận bằng step / sequence, không có finding mới (DD2). `PreCheckService.scanText` chỉ xuất hiện ở `LD_PanicButtons_UC_003_SQ_001` #2.1.1.3 (L1978) và `LD_PanicButtons_UC_003_SQ_003`; #2.1.1.4 (L1979) kết luận "no hit with severity 3" thành PASSED và #2.1.1.5 lưu bản ghi. Không có sequence LIVE nào (SEQ-02 .. SEQ-24) gọi `scanText`: `PanicController` chỉ đọc trạng thái đã lưu (A-F09-115; `LD_PanicButtons_UC_001_SQ_001` #2.1.1.3, `LD_PanicButtons_UC_002_SQ_002` #2.1.1.3), nên LIVE không quét lại và một PASSED sai sẽ được dùng nguyên ở S10 cho tới khi người dùng sửa và lưu lại. Mở S07 (INIT #2, `PanicEditorViewModel` gắn) không có bước chờ chỉ mục sẵn sàng. F04 trả danh sách rỗng khi chỉ mục đang nạp (SAD F04 2.4 #14 L425 và #2 L413, `RuleIndexHolder.current()` null); phần "giữ / treo `ensure`" của F04 chỉ áp cho các trigger quét (L249, L2060), không cho `scanText`. Chỉ mục dựng cho gói Free vẫn giữ cụm severity 3 (SAD F05 3.2 L2505, A-F05-128), nên rủi ro chỉ nằm ở cửa sổ "chưa nạp xong" (sau khởi động, hoặc lúc F04 dựng lại chỉ mục; chưa đo). Khi sửa static F07 (trả trạng thái "chưa sẵn sàng" thay cho danh sách rỗng), cần thêm nhánh vào SEQ-25 và SEQ-27; LIVE không cần đổi. Điểm CNC-06 (DD-07) ghi tranh chấp tương ứng.
- **Gói Free / Pro đọc `.value` một lần (static F08, SD-H1, SD-H3):** xác nhận phần PanicController, hiệu chỉnh phần đồng hồ; giữ static F08 là Question, không finding mới. F09 đọc `EntitlementRepository.current()` ở `LD_DirectorClock_UC_001_SQ_001` #2.1.7 (L845), `LD_PanicButtons_UC_001_SQ_001` #2.1.1.2 (L1643) và `LD_PanicButtons_UC_002_SQ_002` #2.1.1.2, mỗi nơi một lần. Đường tiếp tục phiên (SRS T-STM dòng 10, RECOVERABLE → LIVE) trong F10 chạy `DirectorClock.start` ở #7 (L3269) rồi mới mở S10 ở #13 (L3275); F13 giữ giá trị Free đến lần giải quyết đầu (SAD F13 L487, INIT #1.4 L657, A-F13-117 "vài mili giây"). Người dùng phải chạm "Tiếp tục phiên" ở S03 sau khởi động nên khoảng thời gian thực tế lớn hơn nhiều so với lần giải quyết đầu, nhưng SAD của F09, F10 và F13 không có bảo đảm thứ tự. Với đồng hồ, #2.1.7 không đổi kết quả: SAD F05 3.2 (A-F05-128) giữ cụm severity 3 và câu bắt buộc cho cả gói Free, và F09 truyền danh sách riêng rỗng, nên hậu quả "luật hiệu lực của đồng hồ" ở static F08 không xảy ra (nếu A-F05-128 đổi thì điểm này phải xét lại). Với `PanicController`, giá trị Free lúc nạp làm ba nút dùng mẫu hệ thống dù Pro đã lưu văn bản tự soạn đã qua tiền kiểm; nút chỉ nạp một lần cho cả phiên (LFC-10). F10 kiểm lại gói ở lúc job hạn mức Free chạy (SAD F10 L3501), F09 không có bước tương đương. CNC-07 (DD-07) và STM-17 (DD-05) ghi cùng kết luận.
- **Collector pha của `PanicController` trên Default không liên hệ AppDispatchers (static F05, SD-H3, SD-H4):** xác nhận bằng sequence. Trong mục 3.1, `AppDispatchers.default()` chỉ xuất hiện một lần, ở `LD_DirectorClock_UC_001_SQ_001` #2.1.1 (L839) cho vòng đếm. Các sequence của `PanicController` (INIT #1.1.5.2.1 L777; `LD_PanicButtons_UC_001_SQ_001` #2.1; `LD_PanicButtons_UC_002_SQ_001` #4) chỉ ghi "thread=Dispatchers.Default" trong Note, không có message tới AppDispatchers; cột AppDispatchers của ma trận INIT chỉ có "Provide the Main dispatcher". Collector được đăng ký bởi bên thu đầu tiên và không có message huỷ: INIT #4 chỉ huỷ collector của presenter (L795), còn #3.2.1 (L788) chỉ xoá nút khi ENDED (LFC-05). Phần mới của dynamic là hệ quả lúc chạy: collector trên Default và `open` / `close` trên Main chạm cùng trạng thái, thành finding F06.

## E. Scenario coverage

### F01 — Input State của ma trận và T-SEQ thiếu dữ kiện mà SRS Given nêu ở 11 scenario: cờ sound của mốc, gói và hướng màn hình, màn hình và nút đã hiện, trạng thái DRAFT

Dữ liệu: SCN-003, SCN-006, SCN-007, SCN-014, SCN-019, SCN-020, SCN-023, SCN-024, SCN-025, SCN-026, SCN-027, STP-0054, STP-0092, STP-0105, STP-0194, STP-0243, STP-0255, STP-0286, STP-0294, STP-0304, STP-0312, STP-0317, STP-0338, SEQ-03, SEQ-06, SEQ-07, SEQ-14, SEQ-19, SEQ-20, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27, STM-07

```text
Severity: Medium
Type: Request
Description: [SD-E1] Input States của 11 scenario không ghi một phần Given / Input Data của SRS (cờ sound của mốc, gói và hướng ngang, "3 nút đã hiện", session state DRAFT), nên sequence không chứng minh được điều kiện mà scenario cần; ở SEQ-23 và SEQ-24 điều kiện đầu còn ngược với SRS.
  Chi tiết: (a) Cờ sound: SRS Given của `LD_DirectorClock_UC_001_SC_ALTERNATE_001`, `LD_DirectorClock_UC_001_SC_EDGE_002`, `LD_DirectorClock_UC_002_SC_MAIN_001`, `LD_DirectorClock_UC_002_SC_EDGE_001` nêu mốc "with the sound enabled"; Input States của SEQ-03 (L895), SEQ-06 (L1036), SEQ-07 (L1100), SEQ-14 (L1401) chỉ ghi mốc và giây, không ghi cờ, trong khi SEQ-10 .. SEQ-13 và SEQ-15 ghi rõ "sound on" / "sound off" (L1228 .. L1447). Quyết định "Ting yes" ở `FeedbackPolicy.decide` (STP-0105, STP-0194) dựa trên cờ này (SRS PROP-01/B5). (b) `LD_PanicButtons_UC_001_SC_MAIN_001` và `LD_PanicButtons_UC_001_SC_ALTERNATE_001`: SRS Given nêu hướng ngang; Input States của SEQ-19 (L1635) và SEQ-20 (L1680) không có hướng màn hình và không có EntitlementRepository, trong khi T-SEQ #2.1.1.2 (L1643) dùng "plan Free" (STP-0243, STP-0255 trả `Entitlement`). (c) `LD_PanicButtons_UC_002_SC_ALTERNATE_001` và `LD_PanicButtons_UC_002_SC_EXCEPTION_001`: SRS Given là "session in LIVE", Input Data UI "3 panic buttons displayed"; Input States của SEQ-23 (L1839) và SEQ-24 (L1902) ghi "No buttons displayed", "No buttons loaded", và T-SEQ #1 rồi #2 (L1842, L1843) chạy lại PRECHECK → LIVE; STP-0286 và STP-0304 là bước nạp nút. Input States vừa ghi "TeleprompterEngine = Following at sentence 5" trước LIVE, trong khi F10 đặt vị trí ở câu đầu khi vào LIVE (#1.1.4.14). (d) `LD_PanicButtons_UC_003_SC_MAIN_001`, `LD_PanicButtons_UC_003_SC_ALTERNATE_001`, `LD_PanicButtons_UC_003_SC_EXCEPTION_001`: SRS Input State "Session state = DRAFT"; Input States của SEQ-25 (L1969), SEQ-26 (L2012), SEQ-27 (L2056) không ghi (STP-0317, STP-0338 là bước thu văn bản và lưu).
  Vị trí: ma trận và Input States của SEQ-03, SEQ-06, SEQ-07, SEQ-14, SEQ-19, SEQ-20, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27 (dòng nêu trên); T-SEQ SEQ-19 #2.1.1.2 (L1643), SEQ-23 #1 .. #2 (L1842, L1843).
  Bằng chứng: SRS `LD_DirectorClock_UC_001_SC_ALTERNATE_001` (Given: milestones at 10:00 and 20:00 with the sound enabled), `LD_DirectorClock_UC_001_SC_EDGE_002`, `LD_DirectorClock_UC_002_SC_MAIN_001`, `LD_PanicButtons_UC_001_SC_MAIN_001` (Given: landscape), `LD_PanicButtons_UC_002_SC_ALTERNATE_001` và `LD_PanicButtons_UC_002_SC_EXCEPTION_001` (Given: session in LIVE; In.UI: 3 panic buttons displayed), `LD_PanicButtons_UC_003_SC_MAIN_001` (In.State: DRAFT). Quy ước DD5 (điều kiện chung "LIVE / offline") không áp dụng vì các dữ kiện trên khác nhau giữa các scenario.
  Hậu quả runtime: tester dựng test từ Input State sẽ thiếu cờ sound (không phân biệt được Ting phải phát hay không), thiếu gói Free và hướng ngang của S10; kịch bản kiểm popup Pro / NOT_PASSED sẽ bắt đầu từ PRECHECK thay vì từ S10 đang LIVE với ba nút đã hiện, nên điều kiện SRS (popup mở từ trạng thái LIVE ổn định, 300 ms) không được dựng.
Suggestion: Bổ sung vào Input States (ma trận và T-SEQ) của từng scenario: cờ sound của mốc (SEQ-03, SEQ-06, SEQ-07, SEQ-14); EntitlementRepository = Plan Free và hướng màn hình (SEQ-19, SEQ-20); LiveEngine = Session in LIVE, PanicPanel = Three buttons displayed, PanicController = three buttons loaded và bỏ #2 PRECHECK → LIVE ở SEQ-23 và SEQ-24 (nạp ba nút Pro nằm ở một bước nạp riêng hoặc trong Input State); SessionRepository = Session state DRAFT (SEQ-25, SEQ-26, SEQ-27).
```

### F02 — Trạng thái cuối của ma trận khác Output State của SRS ở ba scenario (`LD_DirectorClock_UC_001_SC_ALTERNATE_002`, `LD_DirectorClock_UC_003_SC_MAIN_001`, `LD_PanicButtons_UC_002_SC_MAIN_001`)

Dữ liệu: SCN-004, SCN-016, SCN-022, SEQ-04, SEQ-16, SEQ-22, STM-04, STM-14

```text
Severity: Medium
Type: Question
Description: [SD-E2] Output State cuối của ma trận ở ba scenario đi xa hơn (hoặc khác) Output State của SRS: phiên đã quay về LIVE, đã có tín hiệu thứ hai, popup đã đóng; chưa rõ các bước thêm là hành vi bắt buộc hay minh hoạ.
  Chi tiết: `LD_DirectorClock_UC_001_SC_ALTERNATE_002`: SRS Out.State "Session state = PAUSED_INTERRUPTED, Clock = Running"; ma trận kết thúc ở step 3 với "Session back in LIVE, Running, elapsed 722 s" (L956; STC-030 trong DD-03) sau khi chạy #5 "the microphone returns" và #6 (L938-L945); AC 2 của SRS có nói tới lúc quay về LIVE nên bước thêm có cơ sở một phần. `LD_DirectorClock_UC_003_SC_MAIN_001`: SRS Out.Data "One signal sent to the Guardian ... next occurrence at 1,800 seconds"; T-SEQ chạy thêm tick 1,800 s (#4 .. #4.3.1) và ma trận ghi "Two REPEAT signals" (AC 3 của SRS có nêu tín hiệu kế ở 30:00 nên cũng có cơ sở một phần). `LD_PanicButtons_UC_002_SC_MAIN_001`: SRS Out.State "Panic popup = Displayed"; ma trận chạy thêm step 3 "Receive the close" (STP-0279) nên Output State cuối là popup đã đóng, trong khi SRS không có bước hay AC nào cho việc đóng popup trong scenario này (việc đóng popup thuộc F07, FR-LIVE-011).
  Vị trí: SEQ-04 (L931-L984, `→ Output State` ở L956); SEQ-16 (L1501-L1548, #4 .. #4.3.1 L1523-L1530); SEQ-22 (L1771-L1835, step 3 đóng popup).
  Bằng chứng: SRS `LD_DirectorClock_UC_001_SC_ALTERNATE_002` (Output Data State; Acceptance Criteria 1 và 2), `LD_DirectorClock_UC_003_SC_MAIN_001` (Output Data; AC 3), `LD_PanicButtons_UC_002_SC_MAIN_001` (Output Data State = Displayed); DD-03 (STC-030).
  Hậu quả runtime: nếu các bước thêm là hành vi cần có, SRS thiếu scenario (tester của F09 sẽ chạy một đường mà SRS không phủ); nếu chỉ minh hoạ, ma trận kết thúc ở trạng thái không phải Out.State nên tester lấy Output State sai làm tiêu chí đạt.
Suggestion: Câu hỏi cho tác giả: các bước thêm (quay về LIVE, tick 1,800 s, đóng popup) có phải hành vi F09 phải bảo đảm không? Nếu có, báo SWE.1 thêm vào Out.State hoặc thành scenario riêng (đóng popup do F07); nếu không, cắt ma trận và T-SEQ ở Output State của SRS, hoặc đánh dấu rõ các step sau Output State là minh hoạ.
```

## F. Step realization

### F03 — `DirectorClock.start` trả `Result<Unit>` nhưng không sequence nào có nhánh thất bại, và F10 chỉ xử lý nhánh thành công

Dữ liệu: STP-0030, STP-0031, SCN-002, SEQ-02, STM-08, STM-09

```text
Severity: Medium
Type: Request
Description: [SD-F6] `start` đọc ba nguồn (Timeline, SessionConfig, Products) và trả `Result<Unit>`, nhưng T-SEQ chỉ vẽ đường thành công; không step nào nói cái gì xảy ra khi `start` trả lỗi, và F10 không xử lý lỗi đó.
  Chi tiết: 2.4 #1 (L610): `suspend DirectorClock.start(sessionId: String): Result<Unit>`. `LD_DirectorClock_UC_001_SQ_001` #2.1 (L838) và các bước đọc #2.1.2 .. #2.1.9 (STP-0031: `TimelineRepository.items`, `SessionRepository.config`, `ProductRepository.products`) không có `alt` cho lỗi; #2.1.14 (L855) đặt Running. QA Log Q-if-F09-01 đã đóng bằng A-SP-30: quyết định xử lý lỗi thuộc `LiveEngine`; A-F09-102 và A-F09-106 ghi đồng hồ ở Stopped và phiên vẫn tiếp tục. F10 chỉ có nhánh thành công: `startLive` #1.1.4.15 (L2209, "Output: DirectorClock = Started"), ma trận (L2151) và đường tiếp tục phiên `DirectorClock.start` ở #7 (L3269); không step nào kiểm giá trị trả về.
  Vị trí: 2.4 #1 (L610); `LD_DirectorClock_UC_001_SQ_001` #2.1 (L838), #2.1.14 (L855); SAD F10 (LD_SWE2_SAD_LiveSessionLifecycle.md) L2151, L2209, L3269.
  Bằng chứng: QA Log Q-if-F09-01 (closed, A-SP-30), A-F09-102, A-F09-106; SAD F10 như trên.
  Hậu quả runtime: nếu đọc timeline hoặc cấu hình lỗi (Room), phiên vào LIVE không có đồng hồ, không mốc, không banner và không tín hiệu REPEAT cho Guardian; ClockBar không có dữ liệu và người dùng không được báo; không có log kỹ thuật nào mô tả nguyên nhân.
Suggestion: Thêm `alt [start trả lỗi]` vào `LD_DirectorClock_UC_001_SQ_001` (đồng hồ Stopped, một dòng log kỹ thuật, ClockBar hiện trạng thái không có đồng hồ) và đề nghị F10 xử lý `Result` ở hai đường vào LIVE (tiếp tục phiên, không chặn phiên, có thông báo ngắn). Cập nhật 2.4 #1 và A-SP-30.
```

## G. Sequence (T-SEQ)

### F04 — `ref [LD_LiveDirectorClock_INIT_SQ_001]` được ghi nhãn "Panes attached, collectors registered" nhưng sequence đích kết thúc bằng trạng thái "đã gỡ" (Detached, Stopped, cleared)

Dữ liệu: SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27

```text
Severity: Medium
Type: Request
Description: [SD-G3] Mọi sequence trừ SEQ-01 gọi LD_LiveDirectorClock_INIT_SQ_001 bằng `ref` với nhãn "đã gắn", nhưng LD_LiveDirectorClock_INIT_SQ_001 gồm cả phần gắn (#1, #2) lẫn phần gỡ (#3 .. #5) và các `Output:` của nó đều là trạng thái sau khi gỡ, nên trạng thái cuối của ref mâu thuẫn với nhãn và với Input State của sequence gọi.
  Chi tiết: 26 `ref` (23 nhãn "Panes attached, collectors registered", ví dụ L836, L898, L1842, 3 nhãn "Panes attached, editor section attached", ví dụ L2059). LD_LiveDirectorClock_INIT_SQ_001 (L759-L799) có #1 và #2 là gắn pane (không có `Output:` ở phần này), rồi #3.1 `Output: DirectorClock = Stopped` (L784), #3.2.1 `Output: PanicController = no buttons, popup closed` (L788), #4.1.1.1 `Output: ClockPresenter = Detached` (L793), #4.1.2.1 `Output: PanicPresenter = Detached` (L795), #5.1.1.1 `Output: PanicEditorViewModel = Detached` (L799). Nếu `ref` được hiểu là chạy cả sequence thì phiên kết thúc trước khi scenario bắt đầu; nếu hiểu là chỉ phần gắn thì phần gắn không có `Output:`. Ghi chú "collector registered in INIT" ở nhiều bước (ví dụ L1642, L1672) đúng với phần gắn nhưng không có trạng thái nào xác nhận. Các sequence S07 (SEQ-25, SEQ-26, SEQ-27) ghi "editor section attached" trong khi `Output:` cuối là PanicEditorViewModel = Detached.
  Vị trí: LD_LiveDirectorClock_INIT_SQ_001 L759-L799; các `ref` ở L836, L898, L936, L991, L1039, L1103, L1144 .. L2059 (26 dòng); DD-04 các dòng ARW liên quan.
  Bằng chứng: viewpoint SD-G3 (`ref` end-state khớp Input State của sequence gọi); mô tả INIT L744 ("At the end the clock stops, the panic buttons clear and the panes detach").
  Hậu quả runtime: tester và tác giả code khó biết điều kiện đầu thật của 26 sequence (pane đã gắn hay chưa; DirectorClock Stopped hay Running); công cụ kiểm tự động tính `Output:` của ref là "Detached / Stopped", nên mọi Input State của sequence gọi bị coi là lệch.
Suggestion: Tách LD_LiveDirectorClock_INIT_SQ_001 thành hai sequence (gắn pane; gỡ pane lúc ENDED và rời màn hình) hoặc giới hạn `ref` theo step ("Steps 1 to 2" của INIT, công cụ đọc phần giới hạn từ Note), và đặt `Output:` ở cuối phần gắn (ClockPresenter = Attached, PanicPresenter = Attached, PanicController = phase collector registered; editor section: PanicEditorViewModel = Attached). Phần gỡ chỉ được gọi bởi sequence ENDED.
```

### F05 — Trạng thái cuối của các sequence được `ref` (`LD_DirectorClock_UC_001_SQ_001`, `LD_DirectorClock_UC_002_SQ_001`, `LD_PanicButtons_UC_001_SQ_001`) không khớp Input State của sequence gọi

Dữ liệu: SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-21, SEQ-22, SCN-003, SCN-004, SCN-005, SCN-006, SCN-007, SCN-010, SCN-014, SCN-016, SCN-017, SCN-018, SCN-021, SCN-022

```text
Severity: Medium
Type: Request
Description: [SD-G3] `ref` tới ba sequence dùng chung cho kết quả mà sequence gọi không chấp nhận: giây đã trôi, kế hoạch mốc, cờ sound, và pane đã vẽ; sequence được ref còn thiếu `Output:`.
  Chi tiết: (a) Giây đã trôi: `LD_DirectorClock_UC_001_SQ_001` kết thúc ở "Running, elapsed 0 s of 3,600 s" (#2.1.14, L855), trong khi SEQ-03 .. SEQ-07 và SEQ-10 .. SEQ-15 gọi nó ở #2 rồi bắt đầu với elapsed 599 s, 720 s, 899 s, 1,199 s hoặc 3,599 s (L895, L933, L988, L1036, L1100, L1228 .. L1447, L1503, L1552, L1586); không có step "thời gian trôi" nào giữa ref và step đầu. (b) Kế hoạch mốc: ref dựng một mốc 600 s, sound on, không mốc REPEAT, không product tín hiệu (L833, L852); SEQ-03 / SEQ-04 / SEQ-14 cần thêm mốc 1,200 s, SEQ-10 cần sound off (L1228), SEQ-16 cần mốc REPEAT 900 s (L1503), SEQ-17 / SEQ-18 cần product tín hiệu (L1552, L1586); Note của ref ở L1556 và L1590 nói "plan built with the signal products" trái với L852. (c) `LD_DirectorClock_UC_002_SQ_001` (SEQ-07) không có `Output:` nên SEQ-08, SEQ-09, SEQ-14 gọi nó mà không có trạng thái cuối để so (SEQ-14 còn cần thêm mốc 1,200 s). (d) `LD_PanicButtons_UC_001_SQ_001` kết thúc "PanicController = three buttons with the system texts" (L1648) nhưng SEQ-21 (`LD_PanicButtons_UC_001_SC_ALTERNATE_002`, Input States "LiveScreen = S10 in landscape; PanicPanel = Three buttons at the right edge", L1723) cần pane đã vẽ, mà ref không có `Output:` cho LiveScreen / PanicPanel; SEQ-22 (L1777, L1778) ref hai sequence liên tiếp (đồng hồ rồi panic) và cả hai đều bắt đầu từ PRECHECK → LIVE, nên chạy hai lần chuyển pha. Tổng cộng 58 dòng ARW của DD-04 là các dòng "Output State của X không có `Output:` trong T-SEQ".
  Vị trí: `LD_DirectorClock_UC_001_SQ_001` L831-L871 (L833, L852, L855); `LD_DirectorClock_UC_002_SQ_001` L1098-L1137; `LD_PanicButtons_UC_001_SQ_001` L1633-L1656 (L1648); các `ref` ở L899, L937, L992, L1040, L1104, L1145, L1186, L1232, L1275, L1319, L1362, L1405, L1451, L1507, L1556, L1590, L1727, L1777, L1778.
  Bằng chứng: viewpoint SD-G3; các Input States nêu trên; DD-04 (ARW) và DD-03 (STM-09: elapsed 599 s .. 3,599 s so với 0 s).
  Hậu quả runtime: tester dựng test theo T-SEQ không biết cách đưa đồng hồ tới 599 s hoặc kế hoạch tới hai mốc / mốc REPEAT; trạng thái cuối của ref lệch Input State nên không dùng được như bước dựng điều kiện; ở SEQ-22 người đọc phải bỏ một lần chuyển pha để khớp với Input States.
Suggestion: Thêm `Output:` cho `LD_DirectorClock_UC_002_SQ_001` và `LD_PanicButtons_UC_001_SQ_001` (pane đã vẽ); tham số hoá ref (ví dụ "ref [LD_DirectorClock_UC_001_SQ_001] with elapsed 599 s, milestones at 600 s and 1,200 s, sound on") hoặc thêm một step "thời gian trôi tới N s" và ghi kế hoạch mốc trong Input States của sequence gọi; cho SEQ-22 chỉ ref một sequence chuyển pha, sequence còn lại bắt đầu từ trạng thái LIVE. Có thể gộp sửa với F04.
```

## H. Tương tác giữa các scenario

### F06 — Xử lý ENDED trên Default và `PanicController.open` trên Main không có đồng bộ: popup có thể mở sau khi nút đã bị xoá

Dữ liệu: STP-0007, STP-0016, STP-0025, STP-0241, STP-0253, STP-0266, STP-0279, STP-0286, STP-0297, STP-0304, STP-0315, SEQ-01, SEQ-19, SEQ-20, SEQ-22, SEQ-23, SEQ-24, CNC-03, LFC-05, LFC-10, LFC-11, STM-14, SGR-05, TRX-05

```text
Severity: Medium
Type: Request
Description: [SD-H3] Khi phiên chuyển ENDED, collector pha của `PanicController` (Default) xoá nút và đóng popup, trong khi `open(buttonCode)` chạy trên Main đọc danh sách nút rồi cập nhật trạng thái popup; hai trạng thái là hai StateFlow, nên kết quả có thể là popup `open = true` sau khi danh sách nút đã rỗng.
  Chi tiết: INIT #3.2 (L787) nhận ENDED với "thread=Dispatchers.Default", #3.2.1 (L788) xoá nút và đóng popup trong bộ nhớ, không gọi `holdForPopup`. `open` chạy trên Main (3.3 L2103) và có `alt [the code is known and the popup is closed]`: SEQ-22 #4.1.1.1 (L1782), SEQ-23 #3.1.1.1 (L1864); phép kiểm "code known" đọc `buttons()`, phép cập nhật ghi `popup()`. 3.3 (L2102-L2103) chỉ bảo đảm mỗi lần `update` của một StateFlow là nguyên tử; việc đọc `buttons()` rồi ghi `popup()` không nguyên tử và không có khoá. ENDED có thể đến không do người dùng: job hết hạn mức Free 30 phút của F10 (SAD F10 #1.1.4.20 L2220, L3501). Hệ quả: `open` đánh giá trước khi ENDED xoá nút và cập nhật popup sau khi ENDED đóng popup, nên `popup().open` = true với `buttons()` rỗng; `holdForPopup(true)` xếp hàng cho một teleprompter đã dừng cùng phiên; 3.2 "Panic Hidden" đòi `buttons()` rỗng và `popup().open` false, và không step nạp nút của phiên sau (STP-0241, STP-0253, STP-0286, STP-0304) đặt lại popup về đóng.
  Vị trí: INIT #3.2, #3.2.1 (L787-L788); SEQ-22 L1782; SEQ-23 L1864; 3.2 "Panic Hidden", "Panic Popup Open" (L2088-L2090); 3.3 L2102-L2103; F10 L2220, L3501.
  Bằng chứng: SAD 3.3 (hai hàng Default (panic load) và Main (panic tap)); static F05 (collector pha trên Default, không có scope); DD-07 CNC-03; DD-08 LFC-10, LFC-11.
  Hậu quả runtime: khoảng vài mili giây quanh lúc kết thúc phiên (hiếm với người dùng chạm, nhưng khả dĩ khi hết hạn mức Free, vì không có thao tác người dùng nào báo trước); lỗi hiện thành popup panic còn nằm trên S10 hoặc S11 sau khi phiên đã kết thúc, hoặc popup mở sẵn ở phiên kế.
Suggestion: Gộp `buttons` và `popup` vào một trạng thái duy nhất do một nguồn cập nhật (`MutableStateFlow<PanicState>` với `update` kiểm "code known and popup closed" và ghi trong cùng một lần), hoặc chạy collector pha, `open` và `close` trên cùng một dispatcher / hàng đợi; ghi vào 3.3 và vào INIT #3.2. Nạp nút của phiên mới nên đặt popup đóng, và `open` sau ENDED phải bị bỏ qua (kiểm phase trong cùng bước kiểm "code known"). Liên quan static F05.
```

### F07 — Thứ tự trong INIT của F09 (mở S10 và đăng ký collector trước PRECHECK → LIVE) ngược với F10 (LIVE và `DirectorClock.start` trước, rồi mới mở S10), và SRS ghi màn hình đầu vào là S09

Dữ liệu: STP-0001, STP-0002, STP-0003, STP-0004, STP-0005, STP-0006, STP-0007, STP-0008, STP-0030, STP-0240, STP-0252, STP-0285, STP-0303, SCN-001, SCN-002, SCN-019, SCN-020, SCN-023, SCN-024, SEQ-01, SEQ-02, SEQ-19, SEQ-20, SEQ-23, SEQ-24, TRX-01, TRX-06, STM-03, STM-18, LFC-03, CNC-08, SGR-01, SGR-02

```text
Severity: Medium
Type: Defect
Description: [SD-H6] T-SEQ và ma trận của F09 giả định S10 đã mở và collector của hai pane đã đăng ký khi phiên chuyển PRECHECK → LIVE, nhưng trong F10 (và trong đường tiếp tục phiên) phiên đã LIVE và đồng hồ đã chạy rồi S10 mới mở; SRS ghi In.UI = S09 cho các scenario này.
  Chi tiết: F09: INIT mô tả "S10 opens for a session that is about to go LIVE" (L744); INIT #1 mở S10, #1.1.3.2 / #1.1.3.3 đăng ký collector `DirectorClock.state()` và `notices()`, #1.1.5.2.1 (L777) đăng ký collector pha của `PanicController`; mọi sequence gọi `ref` INIT ở #1 rồi "the session changes from PRECHECK to LIVE" ở #2 (L836-L837, L1639, L1684, L1843, L1906), với Note "collector registered in INIT". F10 (LD_SWE2_SAD_LiveSessionLifecycle.md), sequence vào LIVE sau tiền kiểm: #1.1.4.12 công bố LIVE (L2208), #1.1.4.15 `DirectorClock.start` (L2209), #1.1.5 / #1.1.5.1 `AppNavHost.navigate("live")` (L2217-L2218, "S09 left, S10 opened"); sequence tiếp tục phiên của F10: `DirectorClock.start` ở #7 (L3269), mở S10 ở #13 (L3275). SRS: `LD_DirectorClock_UC_001_SC_MAIN_001`, `LD_PanicButtons_UC_001_SC_MAIN_001` có Input UI = S09 và Output UI = S10; T-SEQ lại bắt đầu từ INIT với S10 đã mở. Trình tự thật làm khác F09 ở ba điểm: (1) `ClockPresenter` và `PanicPresenter` đăng ký sau trạng thái đầu của đồng hồ và sau khi `PanicController` có pha LIVE; chỉ dùng được nhờ `StateFlow` phát giá trị hiện tại và `SharedFlow` replay = 1 (Q-beh-F09-13 còn Open, API thử nghiệm); (2) `PanicController` thu pha ở lần đăng ký đầu (INIT #1.1.5.2.1 "the current phase arrives at once"): ba nút được nạp lúc S10 mở chứ không phải lúc LIVE được công bố, nên "ba nút trong 1 s sau LIVE" (L1656) và "trạng thái đầu trong 1 s sau LIVE" (A-F09-104) được tính từ một thời điểm khác với T-SEQ, và `EntitlementRepository.current()` của đồng hồ (lúc `start`) và của panic (lúc S10 mở) được đọc ở hai thời điểm khác nhau; (3) nhánh khôi phục `alt` ở `LD_DirectorClock_UC_001_SQ_001` #2.1.10 chưa có sequence nào chạy: Input States của `LD_DirectorClock_UC_001_SQ_001` ghi "No checkpoint" (L833), mà đường RECOVERABLE → LIVE (SRS T-STM dòng 10, Q2 Open, A-F09-002) là đường duy nhất dùng nhánh này và nó chạy theo thứ tự "start trước, S10 sau".
  Vị trí: INIT mô tả L744, #1 .. #1.1.5.3 (L764-L777); các `ref` (26 dòng) và #2 của mỗi sequence; `LD_DirectorClock_UC_001_SQ_001` #2.1.10 (L850); F10 L2208-L2218, L3269, L3275.
  Bằng chứng: SRS `LD_DirectorClock_UC_001_SC_MAIN_001` và `LD_PanicButtons_UC_001_SC_MAIN_001` (Input Data UI: S09; Output Data UI: S10); SRS T-STM dòng 1 và dòng 10; QA Log Q-beh-F09-13 (Open), A-F09-104, A-F09-113; SAD F10 như trên.
  Hậu quả runtime: nếu đúng thứ tự F10 thì ba nút và trạng thái đồng hồ đến S10 qua giá trị hiện tại của StateFlow; sẽ đúng khi mọi luồng là StateFlow hoặc replay; nếu một luồng chuyển sang `SharedFlow` replay = 0 hoặc `resetReplayCache()` chạy sớm thì banner / nút đầu bị mất mà T-SEQ không chạm tới. Người dùng tiếp tục phiên sau crash là trường hợp duy nhất đi nhánh khôi phục, không có sequence kiểm.
Suggestion: Sửa INIT và các sequence LIVE theo thứ tự F10: scenario LIVE bắt đầu từ S09 → PRECHECK → LIVE (`startLive`), rồi S10 mở và presenter đăng ký (INIT phần gắn, xem F04), với Note rằng trạng thái đầu và ba nút đến bằng giá trị hiện tại của StateFlow; ghi `notices()` replay = 1 thành điều kiện bắt buộc (đóng Q-beh-F09-13). Thêm một sequence cho RECOVERABLE → LIVE chạy `alt` #2.1.10 (thứ tự start trước, S10 sau) và đề nghị SWE.1 thêm scenario (Q2). Phối hợp F10 nếu chọn đổi thứ tự bên F10.
```

Các viewpoint khác của nhóm H: SD-H1 (DD-05, 18 giá trị trạng thái), SD-H2 (DD-06, 14 trigger), SD-H4 (DD-08, 11 tài nguyên), SD-H5 (cột "Nhất quán với scenario khác" của DD-02), SD-H6 (DD-09: SGR-01 .. SGR-08 đều có đường vào và đường ra; riêng đường tiếp tục phiên SGR-02 báo ở F07) không có finding riêng ngoài các điểm đã nêu (cửa sổ `scanText` và gói Free: kết quả ở mục "Kết quả kiểm các việc static chuyển sang"; ghi kết quả đã báo static F09).

## Không kiểm tra được

- Hành vi thật của `TeleprompterEngine.holdForPopup` khi ENDED đã dừng engine (F06): thuộc SAD F07 và F14, chỉ nhận một lệnh xếp hàng theo SP-09.
- Độ trễ thật của `AudioCuePlayer.playTing` và `HapticPlayer.pulse` (F14 trả ngay, Ting tối đa 2 s theo LFC-08): chỉ có hợp đồng, không đo.
- Thời gian thật để F04 dựng chỉ mục (cửa sổ `scanText` rỗng, mục "Kết quả kiểm các việc static chuyển sang" điểm 1) và độ trễ thật của lần giải quyết đầu của F13 (A-F13-117 ghi "vài ms", điểm 2): chưa đo.
- Cách F10 xử lý `DirectorClock.start` trả lỗi (F03): SAD F10 chỉ có nhánh thành công; nếu F10 sửa thì F03 cần cập nhật.
- Tính đơn điệu thật của `TimeSource.elapsedNanos` trên mọi OEM (Q-beh-F09-09 Open) và hành vi xoay màn hình thật của Compose (Q-beh-F09-14): thuộc static "Không kiểm tra được" của SAD này.
- SAD F04, F05, F10 và F13 chỉ được đọc theo dòng cho các điểm giao với F09; kiểm đầy đủ thuộc dynamic của từng function.
- Sau khi tác giả sửa F04 và F05 (ref và `Output:`), F01, F07 và DD-02 / DD-03 cần chạy lại (số step bị ảnh hưởng thay đổi).
