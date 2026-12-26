# Dynamic Design Review — LD_SWE2_SAD_TimelinePlanner.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_TimelinePlanner.md (version 1.0.2, 17-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_TimelinePlanner_SRS.md (version 0.1) |
| QA Log | ../../docs/SWE.2/QA/TimelinePlanner_QA_Log.md (48 assumptions A-F06-101..148, 9 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_TimelinePlanner/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_TimelinePlanner_static_review_20261217.md (bảng DT-01, 03, 07, 08, 10, 12, 13 trong ../../docs/REVIEW/LD_SWE2_SAD_TimelinePlanner/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 0 | 0 | 0 |
| Medium | 2 | 1 | 0 | 2 | 5 |
| Cosmetic | 0 | 0 | 1 | 0 | 1 |
| Tổng | 2 | 1 | 1 | 2 | 6 |

Phần hiện thực scenario của TimelinePlanner khá chặt: 20 scenario (19 của SRS và INIT) đều có ma trận và T-SEQ đầy đủ, không có placeholder; Given, When, Then của 19 scenario khớp Input State, bước 1 và Output State của ma trận; 418 message đều có owner và quan hệ đúng ST-B4 (hai quan hệ Presentation đọc Flow của repository đã có ngoại lệ A-SP-24, A-F06-134). Các scenario hiện thực đúng luồng nhánh chính, nhánh phụ, biên và lỗi kiểm tra giá trị của SRS.

Điểm đáng chú ý nhất nằm ở hai chỗ chung cho mọi scenario: INIT công bố UiState đầu trước khi nhận pha và danh sách (F01), và mọi sequence dùng `ref` tới INIT không giới hạn step nên kéo theo cả bước thoát S08 (F04). Thứ ba là các đường lỗi đã khai báo ở 2.4.1 và 3.2 (`StorageFailed`, `NotFound`, `repeat_no_phrase`, chuỗi giờ sai) không có step nào (F02). F03 (Input States của T-SEQ bỏ trạng thái của ma trận) và F05 (bảng `timeline_items` còn bị `UserTableDao` của AccountPrivacy ghi) là yêu cầu bổ sung và điểm cần xác nhận. F06 là câu hỏi nhỏ về đóng biểu mẫu không lưu. Không có finding Fatal hay Serious; không có finding nào chạm quyết định đã chốt DD1 .. DD5.

## Đã báo ở static review

- F01 (static) — Danh sách loại hành động theo loại phiên không có một nguồn duy nhất — ảnh hưởng 7 step / 7 sequence (STP-0006, STP-0158, STP-0180, STP-0214, STP-0236, STP-0258, STP-0280; SEQ-01, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14)
- F02 (static) — Ô "Related Use Cases" của DirectorClock gán cho LD_TimelinePlan_UC_001 một việc mà UC đó không có — không ảnh hưởng step nào (chỉ là mô tả ở 2.2.2, không có message trong 3.1)

## E. Scenario coverage

SD-E1 và SD-E2 đã xét đủ 20 dòng của DD-01 (SCN-001 .. SCN-020): mỗi scenario SRS có ma trận và T-SEQ cùng ID, Given khớp Input State, When khớp bước 1 (thành phần và interface), Then khớp Output State cuối; điều kiện của scenario (khoảng giờ, trùng giờ, chu kỳ, một mốc lặp mỗi câu) được kiểm ở step của component có dữ liệu; điều kiện chung của SRS (pha DRAFT hoặc READY) không bị báo thiếu theo DD5. Các giá trị ví dụ của SRS (10:00, 25:00, 60:00, 61:00, 15 / 20 / 10 / 1 / 61 phút) giữ nguyên trong ma trận và sequence. SD-E3 (Initialization) có một finding.

### F01 — INIT đăng ký collector pha và danh sách nhưng không có bước nhận giá trị đầu, UiState đầu được công bố trước khi có pha

Dữ liệu: SCN-001, STP-0009, STP-0011, STP-0015, STC-002, STC-003, SEQ-01, INIT-01, PAIR-04, PAIR-05

```text
Severity: Medium
Type: Defect
Description: [SD-E3] INIT đăng ký collector pha và danh sách mốc rồi công bố ngay UiState "editable" mà không có bước nhận giá trị đầu của hai Flow.
  Chi tiết: Ở LD_TimelinePlanner_INIT_SQ_001, #1.1.3 (`SessionRepository.observePhase`) và #1.1.4 (`TimelineRepository.observe`) chỉ ghi "collector registered" và không có message nào trả giá trị đầu; ngay sau đó #1.1.5 "publish the first TimelineUiState: editable, form closed, control Bắt đầu shown by phase" dùng pha mà chưa step nào nhận. Output State cuối của INIT là "ViewModel Ready (collectors registered)", không có danh sách đã hiển thị, trong khi 19 sequence sau đó dùng `ref [LD_TimelinePlanner_INIT_SQ_001]` và giả định "S08 open, collectors registered" với danh sách mốc đã có (ví dụ "Timeline = 2 milestones" ở LD_TimelinePlan_UC_001_SC_ALTERNATE_001). Đường S09 về S08 ở pha PRECHECK (S08 phải ở mode Locked) làm giá trị "editable" của UiState đầu thành sai.
  Vị trí: 3.1.1.1 INIT bước 3 và 4 (L509-L511); T-SEQ LD_TimelinePlanner_INIT_SQ_001 #1.1.3, #1.1.4, #1.1.5 (L533-L537).
  Bằng chứng: QA Log A-F06-127 (ViewModel đặt editable = false khi pha không phải DRAFT / READY), A-F06-145 (startVisible theo pha READY hoặc PRECHECK, PRECHECK khóa sửa); SAD 3.2 mode Locked (S08 mở khi pha không phải DRAFT hoặc READY); SRS 2.3 Q1 (timeline khóa từ PRECHECK); quy tắc SD-E3 (dùng phụ thuộc trước khi sẵn sàng).
  Hậu quả runtime: khi S08 mở lại ở pha PRECHECK (hoặc muộn hơn), khung hình đầu cho phép sửa và hiện nút theo giá trị mặc định cho tới khi Flow phát; một sự kiện ghi đến trong khoảng đó bị chấp nhận trái A-F06-127; danh sách có thể chớp rỗng trước khi có hàng.
Suggestion: Thêm vào INIT hai step nhận giá trị đầu (`observePhase` trả pha, `observe` trả danh sách) trước #1.1.5 và cho UiState đầu lấy `editable`, `startVisible` từ pha thật; hoặc đổi #1.1.5 thành UiState "đang tải" (editable = false, chưa có danh sách) và công bố UiState thật ở step nhận giá trị. Sửa Output State của INIT thành "ViewModel Ready, UiState phản ánh pha và danh sách đầu".
```

## F. Step realization

SD-F1 đến SD-F7 đã xét trên DD-02 (418 dòng STP, chia ba pack 147, 144, 127 dòng): owner của step khớp BLK- / RSP- của static, layer đúng ST-A9 (Presentation gọi UseCase và thu Flow repository đúng ngoại lệ A-SP-24; Domain không gọi Android; Data không quyết định nghiệp vụ), các cặp gọi đều nằm trong ma trận ST-B4 không có ô "Cấm" ngoài hai ngoại lệ đã nêu, chuỗi nhân quả nhận / phát khớp (`TimelineDao.observe` → `TimelineRepository.observe` → `TimelineViewModel`), Output State của step khớp Input State của step sau. Không có finding về policy luồng (không mạng, không micro, không consent: F06 hoạt động hoàn toàn offline). Một finding về xử lý bất thường ở SD-F6; các step chịu ảnh hưởng của static F01 chỉ được ghi tham chiếu ở DD-02.

### F02 — Các đường lỗi mà 2.4.1 và 3.2 đã định nghĩa không có step nào ở 3.1

Dữ liệu: SCN-002, SCN-005, SCN-009, SCN-015, STP-0027, STP-0036, STP-0042, STP-0091, STP-0096, STP-0159, STP-0165, STP-0293, STP-0310, STP-0319, STP-0407 và 42 dòng STP- có "F02" ở cột "Kết luận F1 … F7" của DD-02

```text
Severity: Medium
Type: Request
Description: [SD-F6] Các đường lỗi mà 2.4.1 và 3.2 đã định nghĩa (ghi lỗi, mốc không còn, thiếu câu bắt buộc, chuỗi giờ / phút sai) không có step nào trong 3.1.
  Chi tiết: (1) `TimelineRepository.upsert`, `delete`, `replaceNonRepeat` trả `Result<Unit>` và 2.4.1 có `TimelineError.StorageFailed`, `NotFound`, `TimelineUiEffect.ShowSnackbar` và khóa `storage_failed`; nhưng mọi T-SEQ ghi chỉ có nhánh thành công, ví dụ LD_TimelinePlan_UC_001_SQ_001 #2.1.2.3.1 rồi #2.1.3 "close the form and clear busy"; không step nào giữ form mở, xóa busy kèm thông báo hoặc phát `ShowSnackbar`, trong khi 3.2 hàng "Command in progress" nói "a failure keeps the form open and shows the message". (2) `TimelineRepository.delete` trả `NotFound` khi `softDelete` trả 0 (A-F06-117) nhưng LD_TimelinePlan_UC_001_SQ_004 #2.1.1.1 không có nhánh; LD_TimelinePlan_UC_001_SQ_003 #2.1.1.2 có `alt [milestone found]` mà không có `else`. (3) `RepeatMilestoneService.defaults` trả null và snackbar `repeat_no_phrase` (A-F06-129) nhưng LD_TimelinePlan_UC_003_SQ_001 #2.1.1 không có nhánh. (4) `timeText` và `intervalText` là String do ViewModel phân tích ở #2.1.1 của mọi sequence ghi; chuỗi không phân tích được không có `TimelineError` hay `messageKey` (bảng thông báo L467-L476 chỉ có khóa cho khoảng giá trị và trùng).
  Vị trí: 2.4 #9, #13, #14, #15 (L411, L415-L417); 2.4.1 TimelineError, TimelineUiEffect và bảng thông báo (L455, L462, L467-L476); 3.2 hàng "Command in progress" (L1577); LD_TimelinePlan_UC_001_SQ_001 #2.1.1, #2.1.3 (L591, L605); LD_TimelinePlan_UC_001_SQ_004 #2.1.1.1 (L746); LD_TimelinePlan_UC_003_SQ_001 #2.1.1 (L1292).
  Bằng chứng: QA Log A-F06-123 (use case trả `Result.failure`, `StorageFailed` thành `ShowSnackbar("storage_failed")`, form giữ mở), A-F06-117 (NotFound), A-F06-129 (`repeat_no_phrase`); Q-spec-F06-13 và Q-spec-F06-16 còn Open (tác giả chủ động không thêm scenario vì SRS không có, nên đây là yêu cầu bổ sung ở mức thiết kế, không phải lỗi so với SRS).
  Hậu quả runtime: mã dựng từ 3.1 sẽ đóng form và xóa busy cả khi ghi lỗi, người dùng mất nội dung vừa nhập mà không được báo; `ShowSnackbar` không bao giờ được phát; chuỗi giờ như "abc" không có đường xử lý nên có thể làm hàm `parse` ném ngoại lệ trên luồng Main.
Suggestion: Bổ sung ở 3.1.1 (hoặc dưới ma trận ghi dùng chung) một khối "Failure paths": (a) `Result.failure(StorageFailed)` từ `upsert` / `delete` / `replaceNonRepeat` thì giữ form, xóa busy, phát `ShowSnackbar("storage_failed")`; (b) `NotFound` thì làm mới danh sách, không báo lỗi; (c) `defaults` = null thì phát `ShowSnackbar("repeat_no_phrase")` và không mở form; (d) chuỗi giờ / phút không phân tích được thì thêm `TimelineError` kèm `messageKey` (hoặc dùng lại `time_out_of_range`, `interval_out_of_range`) hay ghi rõ UI chỉ nhận chữ số và dấu hai chấm. Nếu tác giả giữ quyết định ở Q-spec-F06-13 (không thêm scenario) thì chỉ cần ghi ở 3.1.1 rằng các nhánh này thuộc kiến trúc và không có sequence riêng.
```

## G. Sequence (T-SEQ)

SD-G1 (participant) và SD-G4 (fragment) đã xét ở DD-04 (SEQ-01 .. SEQ-20): participant của 20 T-SEQ khớp cột của ma trận và 2.2, thứ tự trái sang phải đúng, mọi `alt / else / end` cân bằng, mọi `ref` trỏ tới sequence có thật (LD_TimelinePlanner_INIT_SQ_001). Lỗi cú pháp T-SEQ thuộc `verify_sequence`, không báo lại. Hai finding ở SD-G2 và SD-G3.

### F03 — Dòng `Input States:` và `Output:` của T-SEQ bỏ các trạng thái có trong ma trận

Dữ liệu: SEQ-01, SEQ-02, SEQ-10, SEQ-15, ARW-001, ARW-003, ARW-004 và toàn bộ ARW-001 .. ARW-053 (SEQ-01 .. SEQ-20)

```text
Severity: Medium
Type: Request
Description: [SD-G2] Dòng `Input States:` và `Output:` của cả 20 T-SEQ thiếu các trạng thái mà ma trận 3.1 tương ứng ghi cho màn hình và các repository đọc.
  Chi tiết: DD-04 ghi 53 chỗ lệch (ARW-001 .. ARW-053), có ở cả 20 sequence. Ví dụ LD_TimelinePlan_UC_001_SQ_001: `Input States:` (L585) chỉ nêu TimelineViewModel và TimelineRepository, còn Input State của ma trận (L568) có thêm TimelineScreen ("Add form open: 10:00, Body, SP1, sound on") và SessionRepository ("Planned duration = 3,600 s"); ở INIT, Output State của PreLiveViewModel không có `Output:` (ARW-001). Các sequence của LD_TimelinePlan_UC_002 và LD_TimelinePlan_UC_003 bỏ thêm ProductRepository, DictionaryStore, EntitlementRepository, ScriptRepository (ARW-017 .. ARW-053).
  Vị trí: dòng `Input States:` của 20 T-SEQ (ví dụ L523, L585, L641, L692) so với dòng "Input State" và "→ Output State" của ma trận tương ứng (ví dụ L568, L577).
  Bằng chứng: DD1 của quy tắc dynamic (ma trận là bản thiết kế, T-SEQ phải bám theo); SD-G2 (Output / Input States khớp ma trận); các điều kiện step dựa vào các trạng thái bị bỏ, ví dụ "time within 0 to 3,600 s" ở LD_TimelinePlan_UC_001_SQ_001 #2.1.2.3 cần "Planned duration = 3,600 s".
  Hậu quả runtime: Input States của T-SEQ là nguồn dựng điều kiện đầu của test; thiếu thời lượng dự kiến, sản phẩm, từ điển và gói thì test của scenario không đặt đủ trạng thái và có thể cho kết quả khác ma trận.
Suggestion: Thêm vào `Input States:` và `Output:` của từng T-SEQ các trạng thái còn thiếu theo danh sách ARW- ở DD-04; hoặc nếu tác giả coi chúng là điều kiện chung thì ghi quy ước đó một lần ở đầu 3.1 và áp dụng đồng nhất cho 20 sequence.
```

### F04 — `ref` tới INIT không giới hạn step nên kéo theo cả bước thoát S08 (ViewModel = Cleared)

Dữ liệu: SEQ-02 .. SEQ-20, SCN-002 .. SCN-020, SEQ-01

```text
Severity: Medium
Type: Defect
Description: [SD-G3] Mỗi sequence của UC mở bằng `ref [LD_TimelinePlanner_INIT_SQ_001]` không giới hạn step, nên bao gồm cả bước rời S08 làm ViewModel = Cleared trước khi chạy scenario.
  Chi tiết: 19 sequence từ LD_TimelinePlan_UC_001_SQ_001 .. LD_TimelinePlan_UC_001_SQ_007, LD_TimelinePlan_UC_002_SQ_001 .. LD_TimelinePlan_UC_002_SQ_006 và LD_TimelinePlan_UC_003_SQ_001 .. LD_TimelinePlan_UC_003_SQ_006 đều có hàng #1 `ref [LD_TimelinePlanner_INIT_SQ_001]` với Note "S08 open, collectors registered". LD_TimelinePlanner_INIT_SQ_001 gồm #1 .. #1.3 (mở, đăng ký) rồi #2 .. #2.2 (rời S08; #2.1.2 ghi "Output: TimelineViewModel = Cleared"). Đọc `ref` nguyên văn thì scenario chạy sau khi ViewModel đã bị hủy, mâu thuẫn Note và Input State của ma trận ("Editable").
  Vị trí: hàng #1 của 19 T-SEQ (L588, L644, L695, L742, L789, L841, L883, L939, L997, L1057, L1111, L1164, L1215, L1289, L1354, L1406, L1460, L1512, L1554); INIT #2 .. #2.2 (L540-L545); Output State INIT (L515).
  Bằng chứng: DD1 (T-SEQ phải bám theo ma trận); ma trận INIT: "ViewModel Ready (collectors registered); after exit Cleared"; ma trận của từng UC có Input State "Editable".
  Hậu quả runtime: người dựng test từ sequence sẽ chạy cả đường thoát trước scenario; hoặc phải tự đoán đoạn nào của INIT thuộc `ref`, dễ chạy scenario trên ViewModel đã hủy.
Suggestion: Ghi ở cột Note của hàng `ref` "Step 1" (tức #1 và các bước con #1.1 .. #1.3) để #2 .. #2.2 (rời S08) không nằm trong `ref`; hoặc tách LD_TimelinePlanner_INIT_SQ_001 thành khối vào và khối thoát.
```

## H. Tương tác giữa các scenario

Đã xét các nhóm sau trên DD-05 .. DD-09 và DD-02 (không lập từng cặp scenario):

- SD-H1 (DD-05, STM-01 .. STM-19): mọi giá trị state được giả định đều có scenario đặt hoặc tạo được bằng cách lặp scenario thêm mốc (các scenario của function là ví dụ độc lập); pha PRECHECK và mode Locked không có scenario xử lý tiếp, đã có Q-beh-F06-07 Open nên là quyết định của chủ sở hữu, không phải lỗi.
- SD-H4 (DD-08, LFC-01 .. LFC-09): collector và ViewModel có đủ cặp tạo / hủy ở INIT (F01 lo phần nhận giá trị đầu); F06 không dùng FGS, `AudioRecord`, audio focus, wake lock, timer.
- SD-H5 (cột "Nhất quán với scenario khác" của DD-02): luồng con "kiểm tra → lưu → đóng form" và "đọc items → ghi" giống nhau ở các scenario cùng loại; không scenario nào thiếu một bước so với scenario cùng luồng.
- SD-H6 (DD-09, SGR-01 .. SGR-13): đồ thị S07, S08 (Editable, Locked), S09 và hộp xác nhận khớp TRN-01 .. TRN-07 của DT-01; không có nút không tới được; đường đóng biểu mẫu không lưu ở F06.

### F05 — Bảng `timeline_items` còn bị `UserTableDao` của AccountPrivacy ghi, trái giả định "chỉ TimelineRepository ghi"

Dữ liệu: STA-01, STM-14, CNC-03, CNC-04, STP-0032, STP-0053, STP-0072, STP-0107, STP-0128, STP-0141, STP-0187, STP-0315, STP-0336, STP-0357, STP-0378, STP-0399, STP-0412

```text
Severity: Medium
Type: Confirm
Description: [SD-H3] `timeline_items` còn bị `UserTableDao` của AccountPrivacy ghi, trái giả định "chỉ TimelineRepository ghi", và luật trùng giờ / mốc lặp chỉ được kiểm bằng đọc rồi ghi.
  Chi tiết: SAD TimelinePlanner mô tả TimelineRepository là "single access point" (2.2.1.5), 3.3 hàng IO ghi "every write passes through TimelineRepository" và A-F06-114 ghi "Bảng chỉ truy cập qua DAO của kho". SAD AccountPrivacy (F01) đưa `timeline_items` vào danh sách bảng đồng bộ và `UserTableDao` (2.4 #105 .. #112) có `reassignOwnerless`, `deleteOwnedBy`, `applyRemote`, `markSynced` ghi các bảng đó, không qua TimelineRepository. Trong F06, `TimelineEditor.save`, `RepeatMilestoneService.save` và `TemplateFramePlanner.apply` đọc `TimelineRepository.items` rồi mới ghi (hai lời gọi riêng) để kiểm "không trùng giờ" và "mỗi câu bắt buộc một mốc lặp"; chỉ `replaceNonRepeat` có transaction; không có ràng buộc duy nhất ở mức DB. Trong một ViewModel, cờ busy tuần tự hóa các lệnh này, nhưng một `applyRemote` chạy giữa đọc và ghi (đồng bộ nền chạy ngoài LIVE) làm cả hai kiểm tra dựa trên dữ liệu cũ. Thêm nữa `markSynced(table, ids)` chỉ nhận id, nên một lần sửa của F06 giữa `dirtyRows` và `markSynced` của cùng lượt đồng bộ có thể mất cờ dirty.
  Vị trí: 2.2.1.5 (L303); 3.3 hàng IO (L1587); LD_TimelinePlan_UC_001_SQ_001 #2.1.2.2, #2.1.2.3.1 (L594, L597); LD_TimelinePlan_UC_003_SQ_001 #3.1.2.2 (L1306); SAD AccountPrivacy 2.4 #105 .. #112 (L1293-L1300) và danh sách bảng đồng bộ (L1397).
  Bằng chứng: QA Log A-F06-114, A-F06-126 (transaction cho `replaceNonRepeat`); SRS LD_TimelinePlan_UC_003_SC_EXCEPTION_002 (mỗi câu một mốc lặp) và LD_TimelinePlan_UC_001_SC_EXCEPTION_002 (không trùng giờ); SD-H3, SD-H7; SAD AccountPrivacy A-F01-124 và A-SP-20 (cột `owner_id`, `updated_at`, `deleted_at`, `dirty`).
  Hậu quả runtime: nếu hai lần ghi của F06 và đồng bộ đan xen, danh sách có thể có hai mốc cùng giờ hoặc hai mốc lặp cho một câu, và người dùng chỉ thấy lỗi khi sửa lại; một lần sửa trùng lượt đồng bộ có thể không lên server cho tới lần sửa sau. Xác suất thấp, chưa xác nhận được vì phụ thuộc thiết kế của F01.
Suggestion: Hỏi tác giả: (1) F01 ghi `timeline_items` bằng `UserTableDao` là chủ ý đúng không? Nếu đúng, sửa 2.2.1.5, 3.3 và A-F06-114 thành "mọi lệnh ghi của F06 đi qua TimelineRepository; đồng bộ của F01 ghi bằng UserTableDao", và ghi ở 3.3 rằng hai luật trùng giờ / mốc lặp được kiểm ở Domain trước khi ghi nên `applyRemote` có thể vượt qua. (2) Có cần bảo đảm ở DB không? Nếu có, thêm ràng buộc duy nhất ở Room hoặc kiểm lại sau `applyRemote`; nếu không, ghi chấp nhận rủi ro ở A-F06-nnn mới. (3) Hỏi tác giả F01: `markSynced` có bảo vệ bằng `updated_at` của dòng đã gửi không; nếu có, ghi vào 2.4 #110.
```

### F06 — Đóng biểu mẫu mà không lưu (`DismissForm`, Back) không có step và SRS không nêu

Dữ liệu: TRG-07, TRN-07, TRX-16, SGR-13

```text
Severity: Cosmetic
Type: Question
Description: [SD-H2] Sự kiện `DismissForm` có trong `TimelineUiEvent` nhưng không step nào dùng, và không rõ Back khi biểu mẫu đang mở đóng biểu mẫu hay rời S08.
  Chi tiết: 2.4.1 khai `DismissForm`; mọi scenario của SRS bắt đầu từ biểu mẫu đã mở và kết thúc bằng lưu hoặc biểu mẫu mở có thông báo; không scenario nào đóng biểu mẫu không lưu. INIT #2 chỉ có "leave S08 (back)" và không xét trường hợp biểu mẫu đang mở. QA Log không có mục nào về việc này (Q-beh-F06-07 chỉ nói về pha đổi khi biểu mẫu đang mở).
  Vị trí: 2.4.1 TimelineUiEvent (L461); INIT #2 (L540); DT-01 TRN-07.
  Bằng chứng: SRS LD_TimelinePlan_UC_001, LD_TimelinePlan_UC_002, LD_TimelinePlan_UC_003 (không có yêu cầu hủy hay đóng biểu mẫu); DT-07 của static review (TRG-07 Back, TRG-08 pha đổi khi S08 mở).
  Hậu quả runtime: hai người cài đặt có thể làm khác nhau: Back thoát S08 và mất nội dung đang nhập, hoặc Back đóng biểu mẫu; không có test nào bắt lỗi này.
Suggestion: Hỏi tác giả: khi biểu mẫu đang mở, Back hệ thống (và nút đóng, nếu có) làm gì? Nếu đóng biểu mẫu trước (khuyến nghị), ghi một dòng ở 3.1.1 hoặc một A-F06-nnn "Back khi biểu mẫu mở gửi `DismissForm`, không rời S08"; nếu cần scenario thì chuyển thành Question cho SWE.1.
```

## Không kiểm tra được

- Mục 3.2, 3.3, 3.4 (nhóm I) — ngoài phạm vi lượt dynamic review này; DD-05, DD-07, DD-08 đã chuẩn bị sẵn cho lượt đó.
- Các scenario nút "Bắt đầu" và hộp xác nhận cổng tiền kiểm — thuộc SAD của F10 và F04; chỉ kiểm bằng grep rằng SAD hai function đó có hiện thực (không có step của TimelineRepository trong hai SAD), không đọc từng step.
- Ngữ nghĩa `UserTableDao.markSynced` (F05) — chỉ đọc chữ ký và mô tả ở SAD AccountPrivacy, không đọc hết sequence đồng bộ.
- Hành vi lệnh ghi khi ViewModel bị hủy giữa chừng (Lưu rồi Back ngay) — SAD không nêu scope coroutine của lệnh ghi (DD-07 CNC-08, DD-08 LFC-07).
- Ngân sách 1 giây từ chạm tới danh sách mới (SRS) — là tham số kiểm thử, không đo được ở mức thiết kế.
