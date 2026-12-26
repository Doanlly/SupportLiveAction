# Static Design Review — LD_SWE2_SAD_PreCheck.md

| Item | Value |
|---|---|
| SAD | docs/SWE.2/LD_SWE2_SAD_PreCheck.md (v1.0.1, hiệu lực 16-Dec-2026, Function PreCheck F04) |
| SRS | docs/SWE.1/LD_SWE1_PreCheck_SRS.md (v0.2; 4 UC, 27 scenario) |
| QA Log | docs/SWE.2/QA/PreCheck_QA_Log.md (A-F04-101..A-F04-128; còn Open: Q-spec-F04-16, Q-beh-F04-10, Q-beh-F04-11) và docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..A-SP-47) |
| Viewpoints | rules/SWE2_Static_Design_Review_Viewpoints.md, nhóm A (A.1, A.2), B, C (phần static; không làm dynamic) |
| Intermediate data | docs/REVIEW/LD_SWE2_SAD_PreCheck/static/ (DT-00..DT-13, `_progress.md`) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 2 | 1 | 0 | 0 | 3 |
| Medium | 0 | 0 | 2 | 5 | 7 |
| Cosmetic | 0 | 0 | 0 | 1 | 1 |
| Tổng | 2 | 1 | 2 | 6 | 11 |

- Nặng nhất: F03 (`scanText` trả danh sách rỗng khi chỉ mục chưa nạp và F09 coi rỗng là PASSED rồi lưu), F02 (F04 và F02 lệch nhau về lúc lưu văn bản đang gõ nên trigger `USER_EDIT` không phát khi gõ), F01 (chưa có hợp đồng vẽ dấu lên text của block do F02 giữ).
- Mô hình 2.1 ↔ 2.3 ↔ 2.4 khớp nhau (40 quan hệ, 47 interface, 47/47 `DESIGNED A-nnn` đều có trong QA Log, không dòng `ANDROID`); phần lệch nằm ở hợp đồng giữa các SAD, vòng đời `open` / `close` và đường lỗi.
- Gợi ý của người giao việc: (a) `ReportRepository` không có trong SAD này; (b) không có vòng Hilt với `LiveEngine` (chỉ `LiveEngine` → `PreCheckService`); (c) không có chỗ Data gọi hàm của Domain (Data → Domain chỉ bằng Flow, `SessionRepository.observePhase` là ngoại lệ A-SP-24 đã đóng); (d) không có đại lượng lẻ bị ép `Int`; (e) có: F03 (`scanText`) và F07 (hộp đọc "giá trị hiện tại" của `Flow` khi dịch vụ `Closed`); `scanSession` và `gate` thì đợi chỉ mục đúng như 3.2.
- Không báo lại các quyết định đã đóng (D1..D10, A-SP-24/28/38/43, hộp xác nhận do `TimelineScreen` dựng) và các câu hỏi còn Open đã có giả định (chỉ báo mức Request / Question).

## A.1 Xác định đủ block

### F04 — `AppDispatchers` (CMP-CORE-DISP) được dùng nhưng không có trong mô hình
Dữ liệu: NEED-13, DEP-07, BLK-24, RSP-15, REL-41, REL-42, REL-43, INIT-08, IFC-50

```text
Severity: Medium
Type: Request
Description: [ST-A1] `AppDispatchers` được dùng ở 3.2, 3.3, A-F04-105, A-F04-114 và ghi chú 2.4 #22 nhưng không có ở 2.1, 2.3, 2.4; SAD của F01, F14 có.
  Chi tiết: 3.3 đặt toàn bộ quét, chỉ mục, timer của `PreCheckService`, `ScanScheduler`, `RuleIndexHolder` lên `AppDispatchers.default` và store lên `AppDispatchers.io`; mô tả `RuleIndexHolder` cũng ghi "builds the index on `AppDispatchers.default`". Block và quan hệ phụ thuộc tương ứng (PreCheckService, RuleIndexHolder, ScanScheduler → AppDispatchers) vắng ở T-CMP, 2.3 và 2.4.
  Vị trí: SAD F04 2.1 (dòng 125..147), 2.3 (dòng 367..406), 2.4 #22 (dòng 433), 3.3 (dòng 2074..2080); QA Log A-F04-105, A-F04-114.
  Bằng chứng: tìm `AppDispatchers` trong SAD F04 chỉ có 8 lần, đều ở mô tả, 2.4 #22, 2.4.1 và 3.2/3.3; SAD F01 (AccountPrivacy) khai `CMP-CORE-DISP` ở T-CMP (dòng 208) và đưa vào cột phụ thuộc của từng component dùng nó; SAD F14 ghi `AppDispatchers.main()` thành bước T-SEQ (dòng 1061).
  Hậu quả runtime: người hiện thực không thấy `AppDispatchers` trong danh sách phụ thuộc của `RuleIndexHolder` / `ScanScheduler` nên có thể dựng index hoặc timer trên `Dispatchers.Default` cứng hoặc trên Main; không kiểm thử được bằng dispatcher giả.
Suggestion: Thêm `AppDispatchers` (RELATED, Core) vào 2.1 và 2.2 của F04, thêm ba quan hệ `UseCase Dependency` ở 2.3 và interface dùng ở 2.4 theo đúng cách SAD F01 / F14 đã ghi.
```

## A.2 Đúng chức năng nhiệm vụ

### F01 — Chưa có hợp đồng vẽ dấu đánh dấu lên text của block do F02 giữ
Dữ liệu: NEED-14, DEP-06, RSP-12, BLK-01, BLK-14, REL-34, REL-44, IFC-45, IFC-49, IF-45, SCR-01

```text
Severity: Serious
Type: Confirm
Description: [ST-A11] F04 phải tô nền đỏ lên chữ trong block do F02 giữ, nhưng hai bên chỉ chung `sessionId`; không có kênh truyền dấu (A-F04-107 ghi chưa kiểm chứng).
  Chi tiết: SRS yêu cầu cụm cấm được tô nền đỏ ngay trong block (`LD_PreLiveCheck_UC_001_SC_ALTERNATE_001`: Output UI "background Red #DC2626 with text #FFFFFF" ở S07, FR-PRE-002). `PreCheckPanel` chỉ nhận `render(sessionId)`; mô tả T-CMP nói "vẽ đánh dấu ... trên lớp tiền kiểm". Chữ nằm trong ô nhập và danh sách block của `ScriptEditorScreen` (F02) nên F04 không có chỗ để vẽ lên. F02 lại tự có gợi ý trong dòng từ `scanText` (`ScriptEditorUiState.hint`), tức là có hai cơ chế đánh dấu chồng nhau mà không bên nào nói bên nào là chủ.
  Vị trí: SAD F04 2.1 dòng 125, 2.3 #34 (dòng 400), 2.4 #45 (dòng 456), 2.4.1; QA Log F04 A-F04-107 (dòng 57); SAD F02 mô tả `ScriptEditorScreen` (dòng 403) và 2.3 R-81 (dòng 264); QA Log F02 A-F02-139 (dòng 102), A-F02-144 (dòng 107).
  Bằng chứng: A-F04-107 viết "Chưa kiểm chứng: cách vẽ đánh dấu theo khoảng ký tự bằng AnnotatedString trên trình soạn thảo do F02 chọn"; A-F02-139 viết "hai bên chỉ chung sessionId và ScriptRepository.savedEvents". Với Compose, chữ trong `TextField` / `BasicTextField` chỉ tô được bằng `AnnotatedString` hoặc `VisualTransformation` do chủ ô nhập truyền vào, hoặc bằng lớp phủ dựa trên `TextLayoutResult` do ô nhập phát ra; một Composable khác không tự tô được (chưa thử trên thiết bị nên để Confirm).
  Hậu quả runtime: hai nhóm hiện thực mỗi bên tự đoán; nhiều khả năng dấu đỏ không hiện trong block (AC 3 của `LD_PreLiveCheck_UC_001_SC_ALTERNATE_001` không đạt) hoặc F02 phải đọc `PreCheckViewModel.uiState` mà SAD không ghi; gợi ý của F02 và dấu của F04 có thể chồng lên nhau.
Suggestion: Chọn một chủ vẽ và ghi thành interface ở cả hai SAD, ví dụ F04 phát `marks` theo `blockId` (StateFlow) và F02 dựng `AnnotatedString` / `VisualTransformation` cho từng block; bỏ hoặc gộp `hint` của F02; làm một bản thử Compose ngắn để bỏ chữ "chưa kiểm chứng" ở A-F04-107.
```

### F05 — Hai chủ cho lần quét khi mở S07; `ScanTrigger.OPENED`, `TEMPLATE` và `GATE` không bao giờ được dùng
Dữ liệu: NEED-02, TRG-03, RSP-16, BLK-02, BLK-07, REL-03, REL-10, REL-11, IF-01, IF-09, STA-02

```text
Severity: Medium
Type: Question
Description: [ST-A12] Mô tả và A-F04-104 giao việc quét lúc mở S07 cho `ScanScheduler` (`OPENED`), nhưng T-SEQ để ViewModel gọi `scanSession`; `OPENED`, `TEMPLATE`, `GATE` không được `submit` ở đâu.
  Chi tiết: mô tả `ScanScheduler` nói "the opening of S07 is due at once"; A-F04-104 ánh xạ mở S07 thành `OPENED` và TEMPLATE thành `TEMPLATE`. Nhưng `LD_PreLiveCheck_UC_001_SQ_008` (dòng 1026, kịch bản mẫu) cho `PreCheckViewModel` gọi `PreCheckService.scanSession` sau `open`, còn `LD_PreCheck_INIT_SQ_001` (dòng 568..572) chỉ `open` mà không có `scanSession` hay `submit(OPENED)`. Quét bằng script trên toàn bộ T-SEQ: `ScanScheduler.submit` chỉ nhận `AI_RESULT`, `IMPORTED`, `USER_EDIT`; ba giá trị `OPENED`, `TEMPLATE`, `GATE` có ở 2.4.1 (dòng 472) nhưng không bao giờ được truyền. Câu hỏi: lần quét khi mở S07 do bên nào khởi động (scheduler hay ViewModel)?
  Vị trí: SAD F04 mô tả `ScanScheduler` (dòng 229), mô tả `PreCheckService` (dòng 212), 2.4 #1 (dòng 412), #9 (dòng 420), 2.4.1; QA Log A-F04-104 (dòng 54).
  Bằng chứng: các dòng trên và `LD_PreLiveCheck_UC_001_SQ_008` dòng 1024..1026.
  Hậu quả runtime: người hiện thực có thể làm hai lần quét khi mở S07 (một qua `due(OPENED)`, một qua `scanSession`) hoặc không lần nào (đi theo INIT); `READY` chỉ ghi được ở lần quét đầu nên nút Bắt đầu có thể không bật.
Suggestion: Chốt một đường (khuyến nghị: ViewModel gọi `scanSession` như `LD_PreLiveCheck_UC_001_SQ_008`; bỏ `OPENED`, `TEMPLATE`, `GATE` khỏi enum và khỏi mô tả scheduler) và thêm bước đó vào `LD_PreCheck_INIT_SQ_001`.
```

### F06 — Độ phủ câu bắt buộc được đo trên văn bản toàn kịch bản nối lại, SRS nói theo "một câu"
Dữ liệu: NEED-04, CND-07, RSP-04, BLK-09, BLK-15, REL-27, IFC-16, IFC-24

```text
Severity: Medium
Type: Question
Description: [ST-A8] A-F04-106 đo `Matcher.coverage` trên các block nối liền; cửa sổ tìm tới 2 lần độ dài câu có thể bắc qua hai câu hoặc hai block, còn SRS điều kiện 14 và 15 nói "một câu".
  Chi tiết: SRS §3.1 điều kiện 14: "No sentence of the script contains the full TPBVSK mandatory phrase (all 17 syllables in order)"; điều kiện 15 tương tự. `ScriptScanner` nối mọi block theo thứ tự (A-F04-106) rồi gọi `Matcher.coverage`; A-F05-114 cho phép tìm các âm tiết đúng thứ tự trong đoạn dài tối đa 2 lần độ dài câu (34 âm tiết cho 17). Đoạn đó có thể gồm đuôi của block này và đầu của block sau, hoặc nhiều chữ chen giữa.
  Vị trí: SAD F04 mô tả `ScriptScanner` (dòng 269), 2.4 #16 (dòng 427), #24 (dòng 435); QA Log A-F04-106 (dòng 56); SAD F05 A-F05-114 (QA Log F05 dòng 60); SRS §3.1 điều kiện 14, 15 (dòng 201..202).
  Bằng chứng: các trích dẫn trên; A-F04-106 không nói ký tự nối giữa các block; không sequence nào trong nhóm (`LD_PreLiveCheck_UC_003_SQ_001`, `LD_PreLiveCheck_UC_003_SQ_002`, `LD_PreLiveCheck_UC_003_SQ_003`, `LD_PreLiveCheck_UC_003_SQ_004`) có trường hợp âm tiết của câu rải qua hai block; `LD_PreLiveCheck_UC_003_SQ_001` dòng 1521 chỉ ghi "whole script text against the 17 syllables; 7 of 17 found".
  Hậu quả runtime: câu TPBVSK có thể bị coi là "đủ" khi các âm tiết rải ở hai câu cạnh nhau; cảnh báo thiếu câu bắt buộc bị tắt và `gate` không chặn. Câu hỏi: phạm vi đo là toàn kịch bản liền hay từng câu / block? Nếu toàn kịch bản thì có chèn ký tự ngắt không-âm-tiết giữa các block, và F05 có xác nhận cửa sổ không vượt qua ký tự ngắt không?
Suggestion: Ghi quyết định thành A-nnn kèm một scenario biên (câu vắt hai block); nếu đo theo câu thì tách văn bản theo câu / block trước khi gọi `Matcher.coverage`.
```

## B. Quan hệ

### F02 — F04 và F02 lệch nhau về lúc lưu văn bản đang gõ: trigger `USER_EDIT` không phát khi gõ
Dữ liệu: NEED-01, TRG-04, RSP-11, STA-09, BLK-03, BLK-05, REL-15, REL-32, IFC-32, IFC-33, IFC-40, MAP-0080, MAP-0081, MAP-0347, MAP-0348, MAP-0356, MAP-0357

```text
Severity: Serious
Type: Defect
Description: [ST-B7] A-F04-104 giả định F02 lưu và phát `ScriptSavedEvent` ở mỗi lần gõ; SAD F02 chỉ lưu khi bấm Lưu, gõ chỉ gọi `scanText` cho gợi ý không lưu.
  Chi tiết: `LD_PreLiveCheck_UC_001_SQ_002` và `LD_PreLiveCheck_UC_001_SQ_011` của F04 cho `ScriptEditorViewModel` gọi `ScriptEditor.saveBlock` ngay sau mỗi lần gõ ("every edit is stored locally (A-F04-104)"), nên `savedEvents` phát một sự kiện MANUAL mỗi lần và `ScanScheduler` giữ debounce 300 ms. SAD F02 nói khác: gõ chỉ cập nhật UiState, chờ 300 ms rồi gọi `PreCheckService.scanText` ("inline hint only, nothing is stored"); `saveBlock` chỉ chạy khi bấm Lưu (bước "2. Tap save"). Q-if-F04-03 vốn hỏi đúng điều này, được đóng bằng A-SP-31 với ghi chú "A-F04-104 giữ nguyên, scenario không đổi" mà F02 không đổi theo. Phụ: A-SP-31 nói F04 đọc kịch bản hiện tại qua `observeScript` khi mở panel, còn SAD F04 dùng `ScriptRepository.blocks` (2.4 #32).
  Vị trí: SAD F04 `LD_PreLiveCheck_UC_001_SQ_002` dòng 698, `LD_PreLiveCheck_UC_001_SQ_011` dòng 1202 và 1207, 2.3 #32 (dòng 398), 2.4 #32, #33, #40 (dòng 443, 444, 451); QA Log F04 A-F04-104 (dòng 54), Q-if-F04-03 (dòng 28); SharedPorts QA Log A-SP-31 (dòng 47); SAD F02 mapping dòng 2244..2249, T-SEQ F02 dòng 2265 và 2267..2269; QA Log F02 A-F02-144 (dòng 107); SRS `LD_PreLiveCheck_UC_001_SC_ALTERNATE_001` AC 1 (dòng 287) và `LD_PreLiveCheck_UC_001_SC_EDGE_001`.
  Bằng chứng: dòng F02 2244 "Send the BlockTextChanged event ... restart the 300 ms debounce", dòng 2245 "Request an inline scan of the typed text", dòng 2247 "2. Tap save"; A-F02-144: "kết quả chỉ là gợi ý, không lưu"; phương án bị loại trong A-F02-144 gồm "quét lúc lưu".
  Hậu quả runtime: khi gõ, không có `ScriptSavedEvent` nên `ScanScheduler.submit(USER_EDIT)` không chạy; báo cáo, cảnh báo câu bắt buộc, trạng thái nút Bắt đầu của F04 chỉ cập nhật sau khi bấm Lưu (cộng 300 ms); yêu cầu "quét bắt đầu 300..350 ms sau lần sửa cuối, đánh dấu đỏ" của SRS chỉ còn được thực hiện bằng gợi ý của F02. Ngược lại nếu F02 làm theo F04 thì mỗi lần gõ ghi Room và gửi yêu cầu đồng bộ (SAD F02 dòng 2249, bước 5 "Request a sync after the write"), trái A-F02-144.
Suggestion: Chọn một: (1) F02 lưu nháp sau khi ngừng gõ khoảng 300 ms qua `ScriptEditor.saveBlock` (không đồng bộ mỗi lần) và F04 giữ debounce, bỏ `scanText` gợi ý; hoặc (2) F04 nhận văn bản đang gõ qua `scanText` và cập nhật báo cáo, sửa `LD_PreLiveCheck_UC_001_SQ_002` và `LD_PreLiveCheck_UC_001_SQ_011`. Cập nhật A-F04-104 và A-F02-144, ghi một A-SP mới thay cho phần "giữ nguyên" của Q-if-F04-03.
```

### F07 — Vòng đời `open` / `close` chưa kín với cổng bắt đầu ở S08
Dữ liệu: NEED-09, NEED-15, TRG-01, TRG-12, CND-10, STA-01, STA-05, PAIR-07, PAIR-08, INIT-09, REL-03, REL-04, REL-09, REL-35, REL-36, SCR-02, SCR-03, TRN-01, TRN-04, TRN-11, IFC-03, IFC-06, IFC-07, MAP-0559, MAP-0560, MAP-0571, MAP-0572

```text
Severity: Medium
Type: Request
Description: [ST-B6] 3.2 chế độ `Closed` nói `gate` và `scanText` không màn nào gọi và `latestReport` trả null, nhưng S08 gọi `gate` và hộp đọc "giá trị hiện tại" của `Flow`; `close` chỉ khi back.
  Chi tiết: (1) `ScreenClosed` chỉ gửi khi back (INIT dòng 573); chuyển tiếp S07 sang S08, xoay màn hình, khôi phục sau khi tiến trình bị thu hồi, vào S08 mà chưa qua S07 trong tiến trình này không được mô tả (TRN-04). (2) Khi `Closed`, 3.2 viết `latestReport` trả `null` và "`gate` are not called by any screen", mâu thuẫn với các sequence của cổng bắt đầu (`LiveEngine.beginPrecheck` gọi `gate` từ S08, 2.3 #9; ví dụ `LD_PreLiveCheck_UC_004_SQ_001`); A-F04-128 chỉ nói `gate` quét theo yêu cầu, Q-beh-F04-11 còn Open. (3) Hộp xác nhận lấy số đếm bằng "read the current value of the report Flow" (`LD_PreLiveCheck_UC_004_SQ_001` dòng 1733, `LD_PreLiveCheck_UC_004_SQ_006` dòng 1984) trong khi `latestReport` có kiểu `Flow` (2.4 #3), không có "giá trị hiện tại"; khi `Closed` giá trị là null nên số đếm trong hộp có thể sai. (4) `open` không ghi tính idempotent; scope tạo ở `open` (A-F04-114) nên gọi hai lần có thể tạo hai bộ thu `savedEvents`. (5) `gate` khi `Closed` gọi `ensure` dựng chỉ mục (khoảng 1 giây, chưa đo) nhưng `release` chỉ nằm trong `close` nên chỉ mục không được thả (PAIR-08). (6) SRS đặt kết quả AI đến khi đang ở S06 (`LD_PreLiveCheck_UC_001_SC_MAIN_001`, Input UI), còn SAD giả định S07 đã mở (Input State dòng 603); khi S07 chưa mở không có bộ thu `savedEvents` (SharedFlow không phát lại) nên `READY` chỉ được ghi ở lần quét lúc mở S07 (TRN-01).
  Vị trí: SAD F04 3.2 `Closed` (dòng 2059), INIT dòng 568..580, 2.4 #3, #6, #7 (dòng 414, 417, 418), `LD_PreLiveCheck_UC_004_SQ_001` dòng 1733, `LD_PreLiveCheck_UC_004_SQ_006` dòng 1984; QA Log A-F04-101 (dòng 51), A-F04-128 (dòng 78), Q-beh-F04-11 (dòng 43); SRS `LD_PreLiveCheck_UC_001_SC_MAIN_001`.
  Bằng chứng: các dòng trên; Q-beh-F04-11 chỉ đặt câu hỏi cho `gate`, không nói hộp đọc từ đâu.
  Hậu quả runtime: nếu người dùng vào S08 từ danh sách phiên hoặc sau khi tiến trình bị thu hồi rồi chạm Bắt đầu, hộp xác nhận có thể hiện số cụm cấm sai hoặc không hiện; mỗi lần quay lại S07 có thể có thêm bộ thu `savedEvents`; chỉ mục 3 MB giữ lại đến lần `close` sau.
Suggestion: Ghi rõ `gate` khi `Closed` tự mở phiên tạm rồi thả chỉ mục sau khi quyết định, và để `gate` trả kèm số đếm (hoặc cho hộp đọc báo cáo bằng `first()` của kết quả `gate`) thay vì đọc "giá trị hiện tại" của `Flow`; ghi `open` idempotent theo `sessionId`; gắn `close` với vòng đời ViewModel / phiên thay vì chỉ back; thêm một scenario cho vào S08 khi S07 chưa mở.
```

### F08 — `RuleIndexHolder` đọc `.value` của `StateFlow` đầu vào mà không có bảo đảm đã nạp, và không quét lại khi đầu vào đổi
Dữ liệu: NEED-03, TRG-11, CND-12, CND-13, STA-10, INIT-02, REL-22, REL-23, REL-45, IFC-30, IFC-31, MAP-0226, MAP-0228

```text
Severity: Medium
Type: Request
Description: [ST-B6] `ensure` đọc `.value` của gói và từ khóa riêng (có thể còn giá trị khởi đầu) và chỉ so lại khi được gọi; không có bộ thu hay trigger quét lại khi từ điển, gói, từ khóa riêng đổi.
  Chi tiết: SAD F13 2.4 #1 ghi `EntitlementRepository.current()` là `Free` cho tới lần giải quyết đầu khi khởi động; SAD F14 chỉ mô tả việc `PersonalKeywordStore` thu bảng `personal_keywords` như một phần của việc `SettingsViewModel` thu `current()` (dòng 1068..1070), không chỗ nào nói store nạp sẵn lúc khởi động. `RuleIndexHolder.ensure` đọc `.value` của cả hai (`LD_PreLiveCheck_UC_001_SQ_007` dòng 975..977 ghi "StateFlow value") nên có thể dựng chỉ mục theo gói Free hoặc danh sách từ khóa rỗng. Việc dựng lại chỉ diễn ra ở lần `ensure` kế (mô tả dòng 249); 3.2 `Idle` liệt kê "a rule input changes" làm điều kiện thoát nhưng không có bộ thu nào. `PreCheckReport.dictVersion` được ghi và không ai so sánh; `gate` quyết định theo báo cáo cuối (A-F04-109).
  Vị trí: SAD F04 mô tả `RuleIndexHolder` (dòng 249), 2.3 #21..#23 (dòng 387..389), 2.4 #28, #30, #31 (dòng 439, 441, 442), 2.4.1 `PreCheckReport` (dòng 466), 3.2 `Idle` và `Plan FREE` (dòng 2061, 2068); SAD F13 2.4 #1 (dòng 487); SAD F14 dòng 1068..1070; QA Log A-F04-105 (dòng 55), Q-beh-F04-10 (dòng 42).
  Bằng chứng: các dòng trên; scenario `LD_PreLiveCheck_UC_001_SC_ALTERNATE_009` (từ khóa riêng mức 3) và `LD_PreLiveCheck_UC_001_SC_ALTERNATE_002` / `LD_PreLiveCheck_UC_001_SC_ALTERNATE_003` (Pro) đều đặt fixture "đã nạp".
  Hậu quả runtime: nếu S07 mở trước khi gói hoặc từ khóa riêng nạp xong thì chủ gói Pro chỉ thấy dấu severity 3 và từ khóa riêng mức 3 không được đánh dấu; sau khi đổi từ khóa riêng ở S12 rồi quay lại và chạm Bắt đầu mà không sửa kịch bản, `gate` dùng báo cáo cũ nên có thể ALLOWED với cụm vừa bị cấm.
Suggestion: `ensure` đợi tín hiệu đã nạp của hai store (hoặc dùng `first()` sau khi store báo sẵn sàng); thu `activeVersion`, `current()` của gói và từ khóa riêng để `submit` lại lần quét khi đổi; `gate` so `dictVersion`, `plan`, `personalFingerprint` của báo cáo với đầu vào hiện hành và quét lại khi khác.
```

### F09 — `gate` không đợi lần quét đang chạy dở
Dữ liệu: NEED-09, CND-09, STA-02, STA-04, STA-06, PAIR-09, INIT-05, REL-09, REL-10, IFC-04, MAP-0561, MAP-0562, MAP-0663, MAP-0664

```text
Severity: Medium
Type: Request
Description: [ST-B6] `gate` chỉ xử lý trigger còn chờ trong `ScanScheduler`; trigger đã `due` và đang quét không còn ở đó, nên `gate` quyết định theo báo cáo cũ.
  Chi tiết: A-F04-109 và 2.4 #4: `gate` gọi `takePending()` (có trigger chờ thì quét ngay), "quét nếu chưa có báo cáo hiện hành", rồi quyết định theo báo cáo cuối và token `scannedAtMs`. Khi lần quét đã bắt đầu (trigger đã được `due` phát), `takePending()` trả null và báo cáo cũ vẫn tồn tại, nên theo mô tả `gate` không quét lại và không đợi lần quét đó. A-F04-114 dùng `Mutex` để các lần quét chạy lần lượt và bảo vệ trigger chờ, token; SAD không ghi `gate` lấy cùng `Mutex`, và 3.2 `Scanning` không nêu `gate`.
  Vị trí: SAD F04 2.4 #4 (dòng 415), `LD_PreLiveCheck_UC_004_SQ_001` dòng 1727, `LD_PreLiveCheck_UC_004_SQ_006` dòng 1973, 3.2 `Scanning` (dòng 2063); QA Log A-F04-109 (dòng 59), A-F04-114 (dòng 64).
  Bằng chứng: các bước `takePending` trong `LD_PreLiveCheck_UC_004_SQ_001` ("none pending") và `LD_PreLiveCheck_UC_004_SQ_006` chỉ xét timer; không sequence nào có "trigger đã due, lần quét đang chạy".
  Hậu quả runtime: nếu chạm Bắt đầu trong khoảng tối đa 500 ms (ngân sách quét) sau khi lần quét bắt đầu, `gate` có thể trả ALLOWED theo báo cáo trước khi người dùng thêm cụm severity 3; khoảng này hẹp nhưng `gate` là cổng an toàn của FR-PRE-004.
Suggestion: Cho `gate` lấy cùng `Mutex` (hoặc `join` job quét đang chạy) trước khi đọc báo cáo, rồi so `scannedAtMs`; thêm một bước vào `LD_PreLiveCheck_UC_004_SC_EDGE_001`.
```

### F10 — Không có đường lỗi khi dựng chỉ mục, đọc Room hoặc quét: Bắt đầu có thể treo
Dữ liệu: NEED-03, NEED-09, STA-06, INIT-03, REL-12, IFC-01, IFC-04, IFC-13, MAP-0383, MAP-0384

```text
Severity: Medium
Type: Request
Description: [ST-B6] `scanSession`, `gate`, `ensure` trả kiểu trần, không `Result`; không có T-SEQ cho dựng chỉ mục hoặc đọc block lỗi; chỉ mục không bao giờ sẵn sàng làm `gate` đợi mãi.
  Chi tiết: 2.4 #1, #4, #13 trả `PreCheckReport`, `GateDecision`, `ScanRules`; lỗi chỉ được xét ở `recordOverride` (`Result<Unit>`) và ghi log. A-F04-118: lúc chỉ mục chưa sẵn sàng "không hiện lỗi"; scenario `LD_PreLiveCheck_UC_001_SC_EXCEPTION_001` chỉ phủ "chỉ mục đang nạp", không phủ nạp thất bại hay quá hạn. `gate` đợi `ensure` (3.2 `Index loading`) nên một lần dựng không bao giờ xong sẽ làm `LiveEngine.beginPrecheck` không trả.
  Vị trí: SAD F04 2.4 #1, #4, #13 (dòng 412, 415, 424), 3.2 `Index loading` (dòng 2060); QA Log A-F04-118 (dòng 68); `LD_PreLiveCheck_UC_001_SQ_012` (dòng 1261).
  Bằng chứng: trong 28 sequence (27 scenario và INIT) chỉ có hai nhánh lỗi: ghi `TechLogStore` thất bại (`LD_PreLiveCheck_UC_004_SQ_007`, dòng 2038..2039) và giữ lần quét lúc chỉ mục đang nạp (`LD_PreLiveCheck_UC_001_SQ_012`, dòng 1270); không bước nào xử lý lỗi của `ensure`, `ScriptRepository.blocks` hay `ScriptScanner.scan`. Viewpoint ST-C4 yêu cầu lỗi trả qua `Result` / sealed type, không ném qua biên module.
  Hậu quả runtime: nếu `ensure` hoặc đọc Room lỗi thì SAD không nói điều gì xảy ra với bộ thu `due`, với `scanSession` trong ViewModel và với nút Bắt đầu; nếu chỉ mục không xong, nút Bắt đầu không phản hồi và không có thông báo.
Suggestion: Trả `Result` hoặc sealed (`Ready` / `Failed` / `Timeout`) cho `scanSession`, `gate`, `ensure`; đặt thời hạn cho việc đợi chỉ mục (ví dụ vài giây) và trạng thái "chưa kiểm tra được" cho người dùng; thêm một sequence cho nhánh lỗi.
```

## C. Interface

Các dòng của 2.4 có gốc lỗi ở A hoặc B đã gộp vào finding tương ứng (F01: IFC-45, IFC-49; F02: IFC-32, IFC-33, IFC-40; F04: IFC-50; F07: IFC-03, IFC-06; F08: IFC-30, IFC-31; F09, F10: IFC-01, IFC-04, IFC-13). Phần còn lại của 47 dòng 2.4 (Origin `DESIGNED A-nnn` đều có trong QA Log, không dòng `ANDROID`) kết luận "Đúng" ở `static/13_interface_check.md`.

### F03 — `scanText` trả danh sách rỗng khi chỉ mục chưa nạp và F09 coi "không có hit" là PASSED
Dữ liệu: NEED-11, TRG-09, TRG-10, CND-05, INIT-04, RSP-09, STA-03, BLK-10, REL-07, REL-08, REL-12, REL-18, IFC-02, IFC-14, IFC-25, IFC-48, IF-02, IF-14

```text
Severity: Serious
Type: Defect
Description: [ST-C4] `scanText` trả `emptyList()` cả khi không có hit lẫn khi chỉ mục chưa nạp hoặc dịch vụ `Closed`; F09 `PanicTextComposer.save` coi rỗng là PASSED rồi lưu.
  Chi tiết: 2.4 #2 và A-F04-118: "an empty list while the index loads". 3.2 `Closed`: không có chỉ mục. `scanText` không có nhánh đợi hay báo trạng thái; `RuleIndexHolder.current()` (2.4 #14, 2.3 #12) và `PreCheckService` → `Matcher` (2.3 #18) không có bước nào trong T-SEQ của F04. F05 đã thêm `Matcher.indexStatus` đúng để phân biệt "index not ready" với "no match" (SAD F05 2.4 #5, A-F05-101) và F04 chỉ dùng nó ở `ScriptScanner` (2.4 #25), không dùng ở `scanText`. Bên gọi F09: `save` "sets the status passed when no hit has severity 3 ... stores the record in both cases"; A-F09-130 loại phương án để `PanicController` quét lại lúc LIVE. `scanSession` và `gate` thì đợi `ensure` (đúng như 3.2); chỉ `scanText` không đợi.
  Vị trí: SAD F04 2.4 #2 (dòng 413), #14 (dòng 425), #25 (dòng 436), 2.3 #12, #18 (dòng 378, 384), 3.2 `Closed` và `Index loading` (dòng 2059, 2060); QA Log F04 A-F04-118 (dòng 68), A-F04-122 (dòng 72); SAD F09 (LiveDirectorClock) mô tả `PanicTextComposer` dòng 432, T-SEQ F09 dòng 1978..1979 và 2065; QA Log F09 A-F09-130 (dòng 94); SAD F05 2.4 #5 (dòng 311), A-F05-101.
  Bằng chứng: các dòng trên; giá trị trả về của 2.4 #2 là `List<MatchHit>`, không mang `IndexStatus`, và 2.4.1 không có kiểu trạng thái nào cho `scanText`.
  Hậu quả runtime: nếu người dùng lưu nội dung nút panic trong lúc chỉ mục chưa sẵn sàng (trong giây đầu sau khi mở S07, thời gian dựng 1 giây chưa đo, A-F04-116; hoặc khi `current()` là null), cụm severity 3 không bị phát hiện, trạng thái PASSED được lưu và không có lần quét lại ở LIVE; nút panic có thể đọc to cụm bị cấm. Với F02, gợi ý trong dòng chỉ im lặng.
Suggestion: Đổi kết quả `scanText` thành sealed (`Ready(hits)` / `NotReady`) hoặc cho `scanText` đợi `ensure` như `scanSession` và trả `Result`; F09 coi `NotReady` là "chưa kiểm", không PASSED; dùng `Matcher.indexStatus` ở nhánh này và thêm một sequence cho nhánh đó.
```

### F11 — Cột Consumer của `DictionaryStore`, `EntitlementRepository`, `PersonalKeywordStore` ở SAD F12 / F13 / F14 không khớp với 2.4 của F04
Dữ liệu: REL-21, REL-22, REL-23, IFC-27, IFC-28, IFC-30, IFC-31

```text
Severity: Cosmetic
Type: Request
Description: [ST-C2] F04 2.4 ghi `RuleIndexHolder` là Consumer của `snapshot`, `activeVersion`, `current`; F12 và F14 ghi `PreCheckService`, F13 không ghi `RuleIndexHolder`.
  Chi tiết: F04 2.4 #27, #28, #30, #31 có Consumer `RuleIndexHolder`; SAD F12 2.4 #1 và #2 liệt kê `PreCheckService`, SAD F14 2.4 #37 liệt kê `SettingsViewModel, PersonalKeywordEditor, PreCheckService`, SAD F13 2.4 #1 liệt kê `SetupViewModel, PanicController, LiveEngine, SettingsViewModel, PlanViewModel` và không có `RuleIndexHolder`.
  Vị trí: SAD F04 2.4 #27, #28, #30, #31 (dòng 438, 439, 441, 442); SAD F12 (DictionarySync) 2.4 #1, #2 (dòng 421, 422); SAD F13 (BillingEntitlement) 2.4 #1 (dòng 487); SAD F14 (AppSettings) 2.4 #37 (dòng 811).
  Bằng chứng: các dòng trên.
  Hậu quả runtime: không có; chỉ làm việc theo dõi ai dùng interface khó khăn khi đổi chữ ký.
Suggestion: Khi cập nhật chung, đổi cột Consumer ở F12, F13, F14 cho khớp với F04 (`RuleIndexHolder` thay cho `PreCheckService` ở F12, F14; thêm `RuleIndexHolder` ở F13).
```

## Không kiểm tra được

- F01: khả năng vẽ dấu lên `TextField` của F02 bằng `AnnotatedString`, `VisualTransformation` hoặc lớp phủ `TextLayoutResult` chưa được thử trên thiết bị; kết luận dựa trên hiểu biết API Compose, trong repo không có tài liệu API (không có dòng `ANDROID` ở 2.4, ST-C1 không áp dụng).
- Số đo thời gian: 500 ms p95 cho 300 câu (LD_NFR_PERFORMANCE_141), 1 giây dựng chỉ mục cho 300 mục, 3 MB RAM (A-F04-115, A-F04-116) chưa có số đo nên không đánh giá được.
- Hành vi của SAD khác chỉ kiểm bằng đọc các dòng liên quan (F02, F09, F05, F12, F13, F14): không đọc toàn bộ SAD F06 và F10 nên chưa xác nhận được S08 có thể mở mà chưa qua S07 hay không (F07 mục 2), cũng như S07 có bị đóng khi chuyển tiếp sang S08 hay không (TRN-04).
- Tệp QA SWE.1 riêng của F04: SAD mục 1.4 (dòng 102) liệt kê `PreCheck_QA.md` nhưng tệp này không có trong docs/SWE.1/QA; các điều SRS Q1..Q25 chỉ được đọc qua phần SRS trích lại.
- `check_sad` và `verify_sequence` đã PASS theo brief nên không kiểm lại cú pháp và độ phủ ID.
