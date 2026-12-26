# Static Design Review — LD_SWE2_SAD_LiveDirectorClock.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveDirectorClock.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveDirectorClock_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveDirectorClock_QA_Log.md (30 assumptions A-F09-101..130, 18 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveDirectorClock/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 2 | 0 | 0 | 0 | 2 |
| Medium | 0 | 0 | 1 | 6 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 0 | 1 | 6 | 9 |

Static design của LiveDirectorClock có cấu trúc nhất quán: 37 block khớp registry (DT-08), 56 quan hệ 2.1 khớp 2.3 và 54 dòng 2.4 đều là `DESIGNED` với `A-nnn` có thật, chữ ký các dòng SP khớp shared_ports.md (DT-02, DT-13), không có dòng `ANDROID`, không có quyền Android riêng (VIBRATE do F14 khai). Các quyết định đóng được tôn trọng: Presentation thu Flow của repository (A-SP-24, A-SP-21), `SyncEngine` giữ tên cho cổng `SyncRequester` (A-SP-14), Domain gọi `HapticPlayer`, `AudioCuePlayer`, `AppSettingsStore` của `core` (A-SP-15, A-SP-18), `PanicController` nạp nút theo bên thu đầu tiên (A-SP-38).

Hai điểm nặng nhất đều ở nhóm B (quan hệ). F01: `ReportRepository` (module `core`) được ghi là bên thu `DirectorClock.state` của `live-engine`, trái A-SP-26 và ô "Data → Domain" của D2; quan hệ này không có step nào và SAD của F11 không dùng. F02: `LiveEngine` và `DirectorClock` phụ thuộc lẫn nhau qua constructor (R-01 và R-44), tạo vòng trong đồ thị Hilt mà SAD không chỉ cách phá; cùng mẫu có ở SAD của F07 và F08, nên cần điều phối viên chọn một cách dùng chung.

Bảy điểm còn lại ở mức Medium, đều có thể xử lý bằng một câu bổ sung hoặc một quan hệ thêm: ranh giới sở hữu bộ panic với F02 (F03), package của `PanicTextComposer` (F04), scope và dispatcher của collector pha trong `PanicController` (F05), nguồn thời gian của `createdAtMs` (F06), danh sách rỗng từ `scanText` khi chỉ mục chưa sẵn sàng (F07), giá trị gói chưa giải quyết khi tiếp tục phiên (F08, `Type: Question` vì Q-if-F09-12 còn Open), và kênh lỗi của `MilestoneResultRepository.record` (F09). Các lựa chọn đã có giả định ghi trong Q-… Open (đồng hồ đơn điệu Q-beh-F09-09, `SharedFlow` replay Q-beh-F09-13, hướng màn hình Q-beh-F09-14, telemetry `milestone_done` Q-spec-F09-17) không bị báo là lỗi.

## A.1 Xác định đủ block

Không có finding riêng. Các dòng đã xét: BLK-01 .. BLK-37 (DT-08) đều "Đủ" (riêng BLK-32 `ReportRepository` ghi "Thừa trong F09", gộp vào F01 ở nhóm B); SCR-01 .. SCR-04, TRN-01 .. TRN-09 (DT-01), DEP-01 .. DEP-09 (DT-05), PLT-01 .. PLT-05 (DT-06) không đòi block Platform nào ngoài `HapticPlayer` và `AudioCuePlayer` của F14 (đã là RELATED); TRG-01 .. TRG-12 và CND-01 .. CND-15 (DT-07) đều có component phát hiện và component chuyển. Trigger hệ thống (TRG-12: Bluetooth nối, âm lượng alarm tắt) do hệ điều hành xử lý, F09 không cần phát hiện. Không có trigger vào trong kiểu media key hay notification FGS (TRN-09).

## A.2 Đúng chức năng nhiệm vụ

### F03 — Định nghĩa bộ panic theo loại phiên có hai nơi, không nói bên nào là nguồn duy nhất

Dữ liệu: BLK-14, RSP-15, STA-06

```text
Severity: Medium
Type: Request
Description: [ST-A10] F09 tự giữ bảng "loại phiên → bộ panic, mã nút, nhãn, thứ tự" trong khi F02 đã có `SessionTypeDefaults.panicSetCode` và `panicLabels`, và không SAD nào nói bên nào là nguồn gốc.
  Chi tiết: F09 liệt kê bộ `sales` và `share`, các mã nút `empty_room`, `price_objection`, `retain_newcomer`, `hard_question`, `change_topic`, thứ tự và nhãn "Phòng vắng", "Khách chê đắt"… ở 2.4.1 / mục chuỗi UI (L696-L711) và `PanicTemplateRepository.templatesFor(sessionType)` tự suy ra bộ từ loại phiên; QA Log chỉ ghi "mã bộ khớp `SessionTypeDefaults.panicSetCode` của F02" (A-F09-114). Ở phía F02, `SessionTypeCatalog` giữ `panicSetCode` và `panicLabels` như hằng số (A-F02-131) nhưng chỉ `SessionFormViewModel` dùng (SAD F02 2.3 #39). SRS của F09 (mục 1.2, 2.2) xếp bộ panic theo loại phiên (BR-002, FR-SES-002) vào SessionSetup và chỉ trích dẫn. Hai bản hằng số độc lập sẽ lệch khi thêm loại phiên hoặc đổi nhãn.
  Vị trí: SAD F09 2.2.1.14 (L480), 2.4.1 chuỗi UI (L696-L711), 2.4 #18 (L627); SAD F02 2.4.1 `SessionTypeDefaults` (L953), 2.4 #14 (L864).
  Bằng chứng: SRS F09 mục 1.2 ("BR-002 và FR-SES-002 (bộ panic theo loại phiên; SessionSetup)") và mục 2.2 Out of Scope; QA Log A-F09-114, Q-if-F09-08 (đóng bởi A-SP-38 chỉ cho việc nhúng `PanicEditorPane`, không nói về dữ liệu bộ); QA Log F02 A-F02-131; Viewpoints ST-A10 ("đúng một bên quyết định cuối").
  Hậu quả runtime: ba nút của S10 và ba hàng của trình soạn S07 có thể khác bộ / nhãn / thứ tự với bộ mà người dùng thấy lúc chọn loại phiên ở F02; bản ghi `panic_templates` theo mã nút có thể không khớp khi một bên đổi mã.
Suggestion: Ghi một nơi là nguồn duy nhất. Khuyến nghị: F09 sở hữu bảng "bộ panic → danh sách mã nút có thứ tự" và nhãn (đã có khóa chuỗi `panic_label_*`), `PanicTemplateRepository` đọc bảng đó; F02 chỉ giữ `panicSetCode` (mã bộ) và bỏ `panicLabels`, hoặc đọc nhãn qua cùng bảng. Nếu tác giả chọn F02 làm nguồn thì F09 nhận mã bộ và nhãn từ `SessionTypeCatalog.defaultsOf` thay vì tự suy ra từ `SessionType`. Cả hai cách chỉ cần bổ sung câu mô tả, không đổi chữ ký SP-10.
```

### F04 — `PanicTextComposer` (use case Domain) đặt cùng package với Pane và ViewModel, không theo quy ước `.domain` của A-SP-24

Dữ liệu: BLK-11

```text
Severity: Medium
Type: Request
Description: [ST-A15] `PanicTextComposer` là use case Domain thuần nhưng nằm ở `app.livedirector.ui.live.panic.editor` cùng `PanicEditorPane` và `PanicEditorViewModel`, không có gói `.domain` như các use case `ui` của function khác.
  Chi tiết: A-SP-24 đặt use case Domain ở module `ui` với gói `app.livedirector.<module>.<feature>.domain`; các SAD AccountPrivacy, SessionSetup, ScriptAI, PreCheck, TimelinePlanner, PostLiveReport và AppSettings dùng gói `….domain` (ví dụ `app.livedirector.ui.setup.domain`, `app.livedirector.ui.timeline.domain`). SAD F09 không có gói nào kết thúc bằng `.domain` (tìm "\.domain" trong SAD: 0 kết quả) và đặt `PanicTextComposer` ở gói chứa Composable và ViewModel (2.2.1.11 L430; 2.4 #22, #23 L631-L632). Registry khớp SAD, nên sửa gói cần sửa cả registry.
  Vị trí: 2.2.1.11 (L423-L440), 2.4 #22 (L631), #23 (L632).
  Bằng chứng: QA SharedPorts A-SP-24 (quy tắc đặt use case, gói `app.livedirector.<module>.<feature>.domain`); QA Log A-F09-120 ("use case Domain đặt ở module `ui` (A-SP-24)"); SAD F06 2.2.1 (gói `app.livedirector.ui.timeline.domain`).
  Hậu quả runtime: lint / kiểm tra phân tầng theo gói (Domain không import Android hoặc Compose) không áp được cho `PanicTextComposer`; người hiện thực dễ để use case nhập Composable hay ViewModel của cùng gói.
Suggestion: Đổi package của `PanicTextComposer` thành `app.livedirector.ui.live.panic.domain` (hoặc `app.livedirector.ui.live.panic.editor.domain`) ở 2.2.1.11, 2.4 #22 và #23, và cập nhật registry cho khớp. Nếu tác giả chủ ý giữ gói hiện tại thì ghi lý do ở A-F09-120.
```

## B. Quan hệ

### F01 — `ReportRepository` (module `core`) được ghi là bên thu `DirectorClock.state` của `live-engine`

Dữ liệu: BLK-32, REL-03, RSP-17, STA-01, INIT-06

```text
Severity: Serious
Type: Defect
Description: [ST-B4] 2.3 #3 (R-03) cho `ReportRepository` (Data, `core`) thu `DirectorClock.state` của `live-engine`, tức `core` gọi lên module trên nó, trái A-SP-26 và ô "Data → Domain" của D2; quan hệ không có step nào.
  Chi tiết: 2.1 R-03 và 2.3 #3 ghi "DirectorClock → ReportRepository, Flow Subscription, Domain to Data"; 2.1 CMP-CORE-RPT liệt kê CMP-LIVE-CLOCK làm phụ thuộc; 2.4 #3 ghi Consumer "ClockPresenter, ReportRepository"; 2.2.2 #17 tự ghi ReportRepository "appears in no sequence of this SAD". `ReportRepository` là `core` (CMP-CORE-RPT, Data) còn `DirectorClock` ở `live-engine`; đồ thị Gradle cho `live-engine` → `core`, không có chiều ngược lại. SAD F11 chỉ đọc kết quả mốc qua `MilestoneResultRepository.resultsFor` (SP-24) và nhận `EndedHandover` (có `actualSeconds`); tìm "DirectorClock" và "ClockState" trong SAD F11: chỉ xuất hiện như chủ sở hữu của `MilestoneResultRepository`, không có việc thu `DirectorClock.state`. Cột Consumers của SP-10 trong shared_ports.md có ghi `ReportRepository`, nhưng cột này chỉ chỉ dẫn; cùng mẫu có ở SP-08 (`GuardianEngine.mandatoryStatus`) và SP-09 (`TeleprompterEngine.position`).
  Vị trí: 2.1 L151 (CMP-CORE-RPT) và L164 (R-03); 2.2.2 #17 (L538); 2.3 #3 (L551); 2.4 #3 (L612).
  Bằng chứng: QA SharedPorts A-SP-26 ("`core` … KHÔNG gọi lên module nào khác"), A-SP-16 (`core` không gọi ngược lên `live-engine`; F10 giao `EndedHandover` cho `ReportRepository.createFor`), A-SP-27; Viewpoints ST-B4 hàng "Data → Domain: chỉ cài port của Domain hoặc phát Flow mà Domain thu; không gọi method Domain"; SAD F11 2.4 (chỉ `resultsFor`, `createFor(handover)`).
  Hậu quả runtime: người hiện thực theo R-03 sẽ thêm phụ thuộc `core` → `live-engine` (vòng Gradle với `live-engine` → `core`) hoặc kéo `ReportRepository` sang module khác; trong khi báo cáo không cần `ClockState` (Execution Rate lấy từ `resultsFor`, thời gian thực từ `EndedHandover.actualSeconds`).
Suggestion: Bỏ R-03 và 2.3 #3, bỏ `ReportRepository` khỏi Consumer của 2.4 #3, bỏ CMP-LIVE-CLOCK khỏi phụ thuộc của CMP-CORE-RPT ở 2.1, và ghi 2.2.2 #17 là "reads the results through `MilestoneResultRepository.resultsFor` (SP-24)". Cột Consumers của SP-10 (và của SP-08, SP-09) do điều phối viên cập nhật; chữ ký không đổi. Nếu F11 thật sự cần giá trị thời gian đã trôi qua thì lấy từ `EndedHandover`, không thu Flow của `DirectorClock`.
```

### F02 — Vòng phụ thuộc Hilt giữa `LiveEngine` và `DirectorClock`

Dữ liệu: BLK-07, BLK-19, REL-01, REL-44, INIT-05, PAIR-07

```text
Severity: Serious
Type: Defect
Description: [ST-B6] `LiveEngine` phụ thuộc `DirectorClock` (gọi `start`, `stop`) còn `DirectorClock` phụ thuộc `LiveEngine` (thu `LiveEngine.state`): đồ thị Hilt có vòng mà SAD không chỉ cách phá.
  Chi tiết: 2.1 L138 liệt kê CMP-LIVE-CLOCK trong phụ thuộc của CMP-LIVE-ENGINE (R-01, 2.3 #1: LiveEngine → DirectorClock.start); 2.1 L126 liệt kê CMP-LIVE-ENGINE trong phụ thuộc của CMP-LIVE-CLOCK (R-44, 2.3 #44: LiveEngine.state do DirectorClock thu; `LD_DirectorClock_UC_001_SQ_001` step 2.1.12 "DirectorClock → LiveEngine.state() collect"). Cả hai nối bằng constructor injection (ST-B5), nên Dagger / Hilt báo vòng phụ thuộc khi build. Đã xét `PanicController`: nó phụ thuộc `LiveEngine` (R-45) nhưng `LiveEngine` không phụ thuộc `PanicController` nên không vòng. Cùng mẫu có ở SAD F07 (CMP-LIVE-TPR ↔ CMP-LIVE-ENGINE, L122, L130) và F08 (CMP-LIVE-GUARD ↔ CMP-LIVE-ENGINE, L119, L128); chưa SAD nào ghi cách phá vòng.
  Vị trí: 2.1 L126, L138; R-01 (L162), R-44 (L205); 2.3 #1 (L549), #44 (L592); `LD_DirectorClock_UC_001_SQ_001` step 2.1.12 (L853), `LD_LiveDirectorClock_INIT_SQ_001` hàng 3.1.1 (L785).
  Bằng chứng: Viewpoints ST-B6 ("Đồ thị phụ thuộc (Hilt graph) không vòng … Có vòng → Defect"), ST-B5 (constructor injection); QA SharedPorts shared_ports.md SP-02 (`LiveEngine.state`) và SP-10 (`DirectorClock.start`, `stop`), hai cổng đã đóng băng nên không đổi chữ ký.
  Hậu quả runtime: build Hilt thất bại với "dependency cycle", hoặc mỗi người hiện thực tự phá vòng bằng `Lazy`, `Provider` hay setter khác nhau; nếu dùng setter thì `DirectorClock.start` có thể chạy trước khi `LiveEngine` được gắn.
Suggestion: Ghi một cách phá vòng ở 2.2.1.7 (DirectorClock) và 2.1, không đổi chữ ký SP-02 / SP-10, ví dụ: `DirectorClock` nhận `Lazy<LiveEngine>` và gọi `state()` bên trong `start` (sau khi `LiveEngine` dựng xong). Vì F07 và F08 có cùng mẫu, điều phối viên nên chọn một cách dùng chung (ví dụ một cổng chỉ-đọc pha phiên do `core` sở hữu, `LiveEngine` cài, giống `LiveActivityGate`), rồi cập nhật cả ba SAD.
```

### F05 — `PanicController` thu `LiveEngine.state` trên Default nhưng không có scope hay dispatcher nào được khai báo

Dữ liệu: BLK-10, REL-45, REL-57, IFC-55, PAIR-06, MAP-0007, MAP-0016

```text
Severity: Medium
Type: Request
Description: [ST-B1] T-SEQ ghi collector pha của `PanicController` chạy trên `Dispatchers.Default` do bên thu đầu tiên đăng ký, nhưng `PanicController` không có quan hệ tới `AppDispatchers` hay scope nào ở 2.1, 2.3, 2.4.
  Chi tiết: `LD_LiveDirectorClock_INIT_SQ_001` step 1.1.5.2.1 (L776) "collector registered by the first subscriber, thread=Dispatchers.Default" và step 3.2 (L787) "thread=Dispatchers.Default"; A-F09-113. 2.1 L129: CMP-LIVE-PANIC phụ thuộc CMP-CORE-CLK-PNC, CMP-CORE-SESS, CMP-BILL-ENT, CMP-LIVE-TPR, CMP-LIVE-ENGINE, không có CMP-CORE-DISP. 2.3 (56 dòng, cả hai chiều): không có dòng nào giữa PanicController và AppDispatchers; 2.4 #53 (L662) `AppDispatchers.default` chỉ có Consumer `DirectorClock`. `DirectorClock` thì có R-54 (L215) và step 2.1.1 (L839). Bên thu đầu tiên của `buttons()` là `PanicPresenter`, chạy trên Main (INIT step 1.1.5.1), và collector không có điểm huỷ riêng (INIT step 3.2 chỉ xóa nút).
  Vị trí: 2.1 L129; 2.3 (không có dòng); 2.4 #53 (L662); `LD_LiveDirectorClock_INIT_SQ_001` step 1.1.5.2.1 (L776), 3.2 (L787); `LD_PanicButtons_UC_001_SQ_001` step 2.1 (L1640).
  Bằng chứng: QA Log A-F09-113 ("bên thu đầu tiên … collector pha được đăng ký (trên Default …)"); QA SharedPorts A-SP-18 (biên luồng dùng `AppDispatchers`); Viewpoints ST-B1 (mỗi Flow có điểm bắt đầu và dừng thu), ST-B5 (biên luồng).
  Hậu quả runtime: người hiện thực không biết collector chạy trong CoroutineScope nào: dùng context của `PanicPresenter` thì đọc Room và dựng nút chạy trên Main, hard-code `Dispatchers.Default` thì trái A-SP-18; không có điểm huỷ nên collector sống qua nhiều phiên hoặc rò rỉ nếu `PanicController` không phải singleton.
Suggestion: Thêm CMP-CORE-DISP vào phụ thuộc của CMP-LIVE-PANIC, một R-nn và dòng 2.3 "PanicController → AppDispatchers (UseCase Dependency, Domain to Core)", thêm `PanicController` vào Consumer của 2.4 #53, và ghi ở 2.2.1.10 scope của collector (ví dụ scope singleton của `PanicController` sống đến hết process, hoặc scope do `LiveEngine` cấp cho một phiên) cùng lúc nó bị huỷ.
```

### F06 — `createdAtMs` của `MilestoneResultEntity` không có nguồn thời gian

Dữ liệu: BLK-12, REL-55, REL-58, IFC-56, RSP-09

```text
Severity: Medium
Type: Request
Description: [ST-B1] Entity `milestone_results` có cột `createdAtMs` nhưng `MilestoneResultRepository` không có quan hệ tới `TimeSource` và `MilestoneResult` không mang thời gian, nên không rõ ai điền.
  Chi tiết: 2.4.1 L677 `MilestoneResultEntity` có `createdAtMs: Long`, còn `MilestoneResult` (L676) chỉ có sessionId, milestoneId, outcome, elapsedSec. 2.1 L131: CMP-CORE-CLK-RES chỉ phụ thuộc CMP-CORE-CLK-RESDAO và CMP-CORE-DISP; 2.3 #50 (TimeSource) chỉ nối `PanicTemplateRepository`, #55 chỉ nối `MilestoneResultRepository` tới `AppDispatchers`; không dòng nào nối `MilestoneResultRepository` với `TimeSource` (đã xét cả hai chiều). Không nơi nào đọc `createdAtMs` (A-SP-45 lấy `endedAtMs` của phiên làm mốc dọn dữ liệu; `resultsFor` trả `MilestoneResult` không có trường này).
  Vị trí: 2.1 L131; 2.3 #50 (L598), #55 (L603); 2.4.1 (L676-L677); 2.4 #14 (L623), #51 (L660).
  Bằng chứng: QA Log A-F09-109 (cột của `milestone_results`, `createdAtMs`); QA SharedPorts A-SP-18 (`TimeSource` ở `core`), A-SP-35; Viewpoints ST-B1, ST-B7.
  Hậu quả runtime: người hiện thực dùng `System.currentTimeMillis()` trực tiếp trong repository (khó test, lệch `TimeSource`) hoặc để 0; cột thừa nếu không ai dùng.
Suggestion: Chọn một trong hai: (a) bỏ `createdAtMs` khỏi 2.4.1 nếu không có người dùng; (b) giữ cột và thêm CMP-CORE-TIME vào phụ thuộc của CMP-CORE-CLK-RES, một dòng 2.3 "MilestoneResultRepository → TimeSource (Data to Core)", Consumer `MilestoneResultRepository` cho 2.4 #51 và ghi `record` điền `createdAtMs = TimeSource.nowMs()`.
```

### F07 — Danh sách rỗng từ `scanText` bị hiểu là "không có cụm severity 3" khi chỉ mục luật chưa sẵn sàng

Dữ liệu: BLK-11, BLK-23, REL-46, INIT-04, IFC-47, RSP-14, STA-07, MAP-0319, MAP-0320, MAP-0340, MAP-0341

```text
Severity: Medium
Type: Request
Description: [ST-B6] `PanicTextComposer.save` đặt PASSED khi `scanText` không trả hit severity 3, nhưng F04 trả danh sách rỗng khi chỉ mục luật đang nạp; SAD F09 không có bước nào kiểm chỉ mục sẵn sàng.
  Chi tiết: 2.2.1.11 (L432) và A-F09-120: status passed khi không có hit severity 3; `LD_PanicButtons_UC_003_SQ_001` step 2.1.1.4 (L1979) "find no hit with severity 3, so the status is PASSED". SAD F04 2.4 #2 (L413): `scanText` "Scan one text with the index the service holds; an empty list while the index loads", và chế độ "Index loading" ở 3.2 (A-SP-12: chỉ mục nạp khi mở S07, ≤ 1 giây). Đã tìm "index", "ready", "indexReady", "indexStatus" trong SAD F09: không có. Ở LIVE `PanicController` không quét lại (A-F09-115, A-F09-130), nên bản ghi PASSED sai ở lại đến lần lưu kế tiếp.
  Vị trí: 2.2.1.11 (L432); 2.3 #46 (L594); 2.4 #47 (L656); `LD_PanicButtons_UC_003_SQ_001` step 2.1.1.3-2.1.1.4 (L1978-L1979); `LD_PanicButtons_UC_003_SQ_003` (EXCEPTION).
  Bằng chứng: SRS `LD_PanicButtons_UC_003_SC_EXCEPTION_001` (văn bản chứa cụm severity 3 phải được đánh dấu và trạng thái "chưa qua"), FR-LIVE-010 ("PHẢI đã qua tiền kiểm"); SAD F04 2.4 #2 (L413), `PreCheckReport.indexReady` (L466), `PreCheckService.latestReport` (L414); QA SharedPorts A-SP-12.
  Hậu quả runtime: nếu lưu trong cửa sổ chỉ mục đang nạp (sau khi mở S07, hoặc khi chỉ mục dựng lại vì luật đổi) thì văn bản có "trị dứt điểm" được lưu PASSED và hiện ở LIVE như đã qua tiền kiểm. Cửa sổ hẹp nên mức Medium, nhưng sai lệch tồn tại lâu vì không quét lại.
Suggestion: Trước khi quyết định PASSED, kiểm chỉ mục sẵn sàng bằng cổng có sẵn của F04 (`PreCheckReport.indexReady` qua `PreCheckService.latestReport(sessionId)`, hoặc `Matcher.indexStatus`); nếu chưa sẵn sàng thì trả kết quả mới cho UI (ví dụ `PanicSaveOutcome.NotReady`, giữ văn bản, cho lưu lại) hoặc lưu NOT_PASSED. Ghi vào 2.2.1.11 và T-SEQ `LD_PanicButtons_UC_003_SQ_001`. Cách khác: xin F04 cho `scanText` phân biệt "chưa sẵn sàng" với "không có hit" (đổi SP-12, cần điều phối viên).
```

### F08 — Gói Free / Pro được đọc một lần khi vào LIVE nhưng giá trị có thể chưa giải quyết khi tiếp tục phiên sau crash

Dữ liệu: BLK-28, REL-35, REL-36, REL-37, INIT-03, STA-08, IFC-39

```text
Severity: Medium
Type: Question
Description: [ST-B6] `DirectorClock` và `PanicController` đọc `EntitlementRepository.current().value` một lần khi vào LIVE, nhưng F13 giữ giá trị Free đến lần giải quyết đầu của ứng dụng; SAD không nói cách xử lý khi tiếp tục phiên ngay sau khởi động nguội.
  Chi tiết: 2.4 #39 (L648), A-F09-111, A-F09-113, A-F09-115 và Q-if-F09-12 (Open): "đọc giá trị hiện tại một lần khi vào LIVE"; `LD_DirectorClock_UC_001_SQ_001` step 2.1.7 (L845) và `LD_PanicButtons_UC_001_SQ_001` step 2.1.1.2 (L1643) đọc `current()` một lần. SAD F13 2.4 #1 (L487): "the value is Free until the first resolution at app start", 2.2.1 (L324): "resolves it at start and at every sign-in change". Đường "Tiếp tục phiên" (SRS 2.3 T-STM dòng 10, RECOVERABLE → LIVE) chạy ngay sau khởi động nguội nên có thể gặp giá trị chưa giải quyết. Đã xét `LiveEngine`: SAD F09 không nêu việc `LiveEngine` chờ giải quyết gói trước khi vào LIVE.
  Vị trí: 2.3 #35-#37 (L583-L585); 2.4 #39 (L648); `LD_DirectorClock_UC_001_SQ_001` step 2.1.7 (L845); `LD_PanicButtons_UC_001_SQ_001` step 2.1.1.2 (L1643).
  Bằng chứng: QA Log Q-if-F09-12 (Open, giả định A-F09-111, A-F09-113, A-F09-115); SAD F13 2.4 #1 (L487); SRS 2.3 T-STM dòng 10; SRS `LD_PanicButtons_UC_002_SC_ALTERNATE_001` (Pro dùng văn bản tự soạn đã qua tiền kiểm).
  Hậu quả runtime: một người dùng Pro tiếp tục phiên sau crash có thể thấy ba nút dùng mẫu hệ thống dù đã lưu văn bản tự soạn đã qua tiền kiểm; vì nút chỉ nạp một lần nên không tự sửa trong phiên. Luật hiệu lực của đồng hồ cũng được dựng theo gói đọc lúc `start`.
Suggestion: Câu hỏi cho tác giả: khi tiếp tục phiên sau khởi động nguội, F10 hoặc F13 có bảo đảm `EntitlementRepository` đã giải quyết xong trước khi `LiveEngine` chuyển sang LIVE không? Nếu có, ghi bảo đảm đó vào 2.2.1.7, 2.2.1.10 và T-SEQ. Nếu không, `PanicController` nên thu `current()` thay vì đọc `.value` một lần và nạp lại nút khi gói đổi trước lần mở popup đầu, còn `DirectorClock.start` chờ giá trị đã giải quyết.
```

## C. Interface

### F09 — `MilestoneResultRepository.record` trả `Unit`, chạy trong coroutine riêng và không có kênh lỗi

Dữ liệu: BLK-12, REL-09, IFC-14, RSP-09, MAP-0119, MAP-0120, MAP-0128, MAP-0129

```text
Severity: Medium
Type: Request
Description: [ST-C4] `record` là `suspend … : Unit` chạy "in its own coroutine" không rõ scope và không có kênh lỗi, nên lỗi ghi Room làm mất kết quả mốc không dấu vết hoặc làm sập coroutine trong LIVE.
  Chi tiết: 2.4 #14 (L623) `suspend MilestoneResultRepository.record(result: MilestoneResult): Unit`; `LD_DirectorClock_UC_002_SQ_002` và `LD_DirectorClock_UC_002_SQ_003` step 4.3 (L1157, L1198): "queue only: the record runs in its own coroutine and the loop is not blocked (A-F09-109)". SAD không nêu scope của coroutine, xử lý ngoại lệ (đĩa đầy, DB lỗi), hay việc có ghi log. Trong cùng function, `PanicTemplateRepository.saveCustom` trả `Result<PanicTemplate>` (2.4 #19, L628). SRS 5.4.2 chỉ nêu rủi ro mất bản ghi khi process bị kill, không nêu lỗi ghi.
  Vị trí: 2.4 #14 (L623), #19 (L628); 2.2.1.12 (L442); `LD_DirectorClock_UC_002_SQ_002` step 4.3 (L1157), `LD_DirectorClock_UC_002_SQ_003` step 4.3 (L1198).
  Bằng chứng: QA Log A-F09-109; SRS 5.4.2 (ghi kết quả mốc ngay khi ghi nhận; rủi ro chỉ do process kill), FR-RPT-001 (kết quả mốc là đầu vào của Execution Rate); Viewpoints ST-C4 (bất đồng bộ và lỗi: kết quả có thể lỗi thì trả `Result` hoặc có kênh lỗi).
  Hậu quả runtime: ngoại lệ chưa bắt trong coroutine không có handler có thể kết thúc process khi đang LIVE (phiên về RECOVERABLE), hoặc nếu bị nuốt thì mốc bị tính "chưa trả lời" trong báo cáo mà người dùng đã bấm "Xong".
Suggestion: Chọn một trong hai và ghi vào 2.4 #14 và 2.2.1.12: `record` trả `Result<Unit>` và `DirectorClock` chỉ ghi log khi lỗi (banner đã đóng, không báo người dùng); hoặc `record` tự bắt ngoại lệ và trả `Unit`, ghi rõ coroutine chạy trong scope nào của `DirectorClock` (scope có `SupervisorJob` và handler) và rằng lỗi ghi không bao giờ làm sập LIVE.
```

## Không kiểm tra được

- Hilt scope của 15 block MAIN (Singleton / ViewModelScoped / ActivityRetained) và cách `LiveViewModel` dựng `ClockPresenter`, `PanicPresenter` — SAD không ghi scope nên ST-A15 chỉ kiểm được tên, package, layer, Component ID (A-F09-101, A-F09-126(a)).
- `HapticPlayer`, `AudioCuePlayer`, `AppSettingsStore` là interface Kotlin hay lớp cụ thể (ảnh hưởng việc unit test `DirectorClock` bằng bản giả) — thuộc SAD F14 (RELATED); F09 chỉ gọi theo A-SP-15.
- Tuyến âm Ting qua tai nghe Bluetooth, bị Không làm phiền chặn, và việc micro thu lại Ting hoặc rung — phụ thuộc thiết bị và OEM (SRS Q10; A-F09-126(c), 126(e)).
- `MutableSharedFlow(replay = 1)` kèm `resetReplayCache()` là API thử nghiệm của `kotlinx.coroutines`; phiên bản thư viện của dự án chưa biết (Q-beh-F09-13 còn Open với giả định A-F09-107, A-F09-126(b)).
- `TimeSource.elapsedNanos()` cài bằng `SystemClock.elapsedRealtimeNanos` hay `System.nanoTime` và độ lệch khi máy ngủ sâu (Q-beh-F09-09 Open, A-F09-126(d)); thuộc SAD của `core`.
- Hành vi `LocalConfiguration.current.orientation` khi F10 / F14 khóa hướng hoặc Activity tự xử lý `configChanges` (Q-beh-F09-14 Open, A-F09-118, A-F09-126(a)).
- Nội dung sáu mẫu panic hệ thống và việc rà soát từ điển / pháp lý (Q-spec-F09-14 Open, quyết định của chủ dự án; A-F09-119).
