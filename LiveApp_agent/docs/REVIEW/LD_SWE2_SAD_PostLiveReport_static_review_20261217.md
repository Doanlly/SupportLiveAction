# Static Design Review — LD_SWE2_SAD_PostLiveReport.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_PostLiveReport.md (version 1.0.2, 17-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_PostLiveReport_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/PostLiveReport_QA_Log.md (37 assumptions A-F11-101..137, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_PostLiveReport/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 0 | 0 | 0 | 1 |
| Medium | 1 | 1 | 1 | 4 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 1 | 1 | 4 | 8 |

Static design của PostLiveReport (F11) khá chặt: 7 block MAIN và 10 block RELATED đều có Component ID, Layer, Package khớp registry; 2.1 R-01 .. R-31 khớp 2.3 (21 dòng) theo từng cặp From / To và theo cột "Phụ thuộc"; 29 dòng 2.4 đều `DESIGNED`, đủ `A-nnn` trong QA Log, và mọi interface `Class.method` ở T-SEQ đều có ở 2.4. DFS trên 2.1 và 2.3 không có vòng; kiểm theo gợi ý của điều phối viên: (a) không có (không dòng nào ghi `ReportRepository` là bên thu cổng của `live-engine`), (b) không có vòng Hilt với `LiveEngine` (chỉ `LiveEngine → ReportRepository`), (c) có, F05, (d) không có, (e) có, F06.

Điểm nặng nhất là F01 (Serious): Execution Rate chỉ được ghi vào `live_sessions.execution_rate` khi `LiveEngine` gọi `createFor`; mọi báo cáo hoàn tất qua `ensureReport` (thử lại, hàng PENDING, mở từ lịch sử) không có bên ghi, trái SRS 2.3 SM_REPORT_MODES. Medium đáng chú ý: lịch sử không có đường vào và không có step cho route `report` không `sessionId` (F02), hàng READY còn pha ENDED không có đường làm nốt (F03), báo cáo của phiên > 12 tháng mở lại hiện 0 vi phạm (F04), `ReportRepository` đọc nguồn ghi bất đồng bộ của F08 / F09 mà không có bước chờ (F07).

F05 (Data gọi hàm của Domain) là mẫu chung nhiều SAD; đề nghị điều phối viên quyết một lần cho cả nhóm. F06 (đọc `.value` của `ownerId` một lần) cũng là mẫu của gợi ý (e).

## A.1 Xác định đủ block

### F02 — Route `report` không có `sessionId` (mở lịch sử) không có step ở 3.1 và không màn nào điều hướng tới

Dữ liệu: SCR-03, TRN-02, NEED-24, RSP-25, BLK-18, REL-32, REL-33

```text
Severity: Medium
Type: Question
Description: [ST-A1] Route `report` không `sessionId` (mở lịch sử, A-SP-34) không có step ở 3.1, và SAD F02, F14 không có điều hướng tới route.
  Chi tiết: 2.4.1 đặt `ScreenShown(sessionId: String?)` và A-F11-134 nói `sessionId = null` mở thẳng chế độ lịch sử, `AppNavHost` nhận cả hai dạng. Nhưng mọi UiEvent `ScreenShown` ở T-SEQ đều mang `sessionId`, và cả 7 sequence của LD_ReportHistory_UC_001 bắt đầu từ "S11 shows the report of the last session" rồi `OpenHistory` (L1639, L1658). A-F11-122 ghi liên kết từ S03 chỉ là tùy chọn. Tìm trong SAD F02 và SAD F14 (grep "report"): không có dòng điều hướng tới route `report`. Vậy lịch sử chỉ vào được từ báo cáo của phiên vừa kết thúc, trong khi FR-RPT-003 là "lịch sử phiên và xu hướng qua các phiên".
  Vị trí: 2.4.1 `ReportUiEvent` (L406); 3.1.4 Input State của LD_ReportHistory_UC_001_SQ_001 (L1639) và LD_ReportHistory_UC_001_SQ_002 (L1658); QA Log A-F11-122, A-F11-134.
  Bằng chứng: SRS FR-RPT-003 và LD_ReportHistory_UC_001_SC_MAIN_001 (Input UI = S11 showing the report of the last session); SRS 2.1 IF-REPORT-INPUT (L126) "mở S11 sau live, mở lịch sử"; SharedPorts_QA_Log A-SP-34; Viewpoints ST-A1 ("transition SRS không scenario nào hiện thực → thiếu scenario / step").
  Hậu quả runtime: sau khi thoát S11 người dùng không còn cách mở lại lịch sử và xu hướng; nhánh `ScreenShown(null)` không có step nên không ai biết ViewModel phải làm gì với bản ghi chưa có `sessionId` (mở lịch sử ngay hay chờ `OpenHistory`).
Suggestion: Hỏi tác giả / điều phối viên: nút nào ở S03 hoặc S14 mở route `report` không `sessionId`? Nếu có thì thêm điều hướng vào SAD của màn đó và một step (INIT hoặc đầu LD_ReportHistory_UC_001) cho `ScreenShown(null)`; nếu lịch sử chỉ mở từ báo cáo vừa tạo thì ghi rõ vào 1.2 và bỏ dạng không `sessionId` khỏi A-F11-134.
```

## A.2 Đúng chức năng nhiệm vụ

### F01 — `live_sessions.execution_rate` không được ghi khi báo cáo hoàn tất qua `ensureReport`

Dữ liệu: NEED-12, RSP-14, STA-03, BLK-20, REL-34, PAIR-07, IFC-08, IFC-30, MAP-0339, MAP-0349, MAP-0641

```text
Severity: Serious
Type: Defect
Description: [ST-A11] Chỉ `LiveEngine` ghi `live_sessions.execution_rate`, sau `createFor`; báo cáo hoàn tất qua `ensureReport` (thử lại, hàng PENDING, từ lịch sử) không có bên ghi, trái SRS.
  Chi tiết: A-SP-27 giao cho `LiveEngine` lưu tỷ lệ bằng `CheckpointStore.saveExecutionRate` sau khi `createFor` trả về (SAD F11 L69, L331, L1192; SAD F10 2.4 #28 L1158 và T-SEQ kết thúc L3719); F11 ghi rõ không ghi cột này (L69). Nhưng báo cáo còn hoàn tất bằng đường không qua `LiveEngine`: (1) `createFor` lỗi đọc nên giữ hàng PENDING và pha ENDED (A-F11-118), người dùng bấm thử lại và `ensureReport` làm nốt; T-SEQ LD_ReportSummary_UC_001_SQ_010 bước 4 (L1131) chỉ nói phần còn lại "follow as in the main sequence", mà bước ghi tỷ lệ của chuỗi chính nằm ở `LiveEngine`; (2) người dùng chạm mục PENDING trong lịch sử (LD_ReportHistory_UC_001_SQ_003, L1756 trở đi); (3) `LiveEngine` chết giữa `createFor` và `saveExecutionRate`, và `ensureReport` trả hàng READY ngay (A-F11-104) nên không bù. `core` không gọi lên `live-engine` (A-SP-26) nên `ReportRepository` không tự gọi `CheckpointStore` được.
  Vị trí: SAD F11 1.2 (L69); 2.2.2 #1 (L331); 2.4 #8 (L379); 3.1.2 T-SEQ LD_ReportSummary_UC_001_SQ_010 (L1131); 3.1.4 T-SEQ LD_ReportHistory_UC_001_SQ_003 (L1756).
  Bằng chứng: SRS 2.3 SM_REPORT_MODES dòng 1 (L159: S11 được mở "sau khi live kết thúc, hoặc từ lịch sử" → "Tạo báo cáo, lưu `execution_rate`"); SRS LD_ReportSummary_UC_002_SC_MAIN_001 Acceptance Criteria 3 (L541: "the session shall store `execution_rate` 0.6"); SharedPorts_QA_Log A-SP-27, A-SP-26; QA Log A-F11-104, A-F11-107, A-F11-118.
  Hậu quả runtime: phiên có báo cáo hoàn tất sau thử lại hoặc mở từ lịch sử có `session_reports.executionRate` = 0,6 (S11 hiện 60%) nhưng `live_sessions.execution_rate` = null mãi mãi; hai bảng lệch nhau, và mọi nơi đọc cột của phiên (SRS 7.1) coi phiên là không có tỷ lệ.
Suggestion: Chọn một bên ghi cho mọi đường tạo báo cáo, ví dụ cổng do `core` sở hữu (một hàm ghi `execution_rate` cùng lúc `updatePhase(REPORTED)`, do `ReportRepository` gọi) hoặc bên gọi ở `ui` (`ReportViewModel`) gọi cổng đó sau `ensureReport`; cần đổi A-SP-27 và SAD F10 (`CheckpointStore` là Data của `live-engine`), nên đề nghị điều phối viên chọn một lần.
```

### F03 — Hàng READY còn pha ENDED (process chết giữa `upsert(READY)` và `updatePhase(REPORTED)`) không có đường làm nốt

Dữ liệu: RSP-12, STA-01, TRG-03, TRN-08, REL-18, IFC-08, IFC-18, MAP-0038, MAP-0039

```text
Severity: Medium
Type: Defect
Description: [ST-A13] SAD nói lần gọi sau "làm nốt" khi chết giữa ghi READY và đổi pha, nhưng `ensureReport` trả hàng READY ngay không kiểm pha, nên phiên kẹt ENDED.
  Chi tiết: 1.2 (L56) và A-F11-107 nói hàng READY được ghi trước `updatePhase`, nên process chết giữa hai bước thì "lần sau làm nốt từ hàng READY mà không tính lại". A-F11-104, 2.4 #8 và T-SEQ LD_ReportSummary_UC_001_SQ_001 (L570) lại nói hàng READY thì `ensureReport` "trả về ngay" và "no second write happens". Không step nào gọi `updatePhase` khi thấy hàng READY; đường lịch sử cho mục READY là `observe` chỉ đọc (LD_ReportHistory_UC_001_SQ_002). Hai câu của SAD mâu thuẫn nhau, và chỉ hàng PENDING có đường làm nốt (LD_ReportSummary_UC_001_SQ_010, LD_ReportHistory_UC_001_SQ_003).
  Vị trí: 1.2 (L56); T-SEQ LD_ReportSummary_UC_001_SQ_001 bước 2.1.1 (L570); 2.4 #8 (L379); QA Log A-F11-104, A-F11-107.
  Bằng chứng: SRS 2.3 SM_REPORT_MODES dòng 1 (ENDED → REPORTED khi S11 mở) và SRS 5.4.1 (rủi ro process bị kill trước khi ghi xong); SharedPorts_QA_Log A-SP-03 (bảng chuyển trạng thái).
  Hậu quả runtime: phiên đã có báo cáo READY nhưng pha vẫn ENDED mãi: S11 vẫn hiện báo cáo, nhưng mọi nơi đọc pha của phiên thấy phiên chưa REPORTED; mở lại S11 không sửa được.
Suggestion: Chốt một hành vi và ghi cho cả hai nơi: hoặc `ensureReport` gặp READY + pha ENDED thì gọi `updatePhase(REPORTED)` (không tính lại) và thêm một step vào LD_ReportSummary_UC_001_SQ_001 hoặc scenario riêng; hoặc bỏ câu "next call finishes the work" ở L56 và A-F11-107 và nói rõ phiên giữ ENDED.
```

### F04 — Báo cáo của phiên > 12 tháng mở lại từ lịch sử hiện 0 vi phạm thay vì "không có dữ liệu"

Dữ liệu: NEED-20, RSP-11, STA-08, CND-19, IFC-03, MAP-0630, MAP-0631, MAP-0703

```text
Severity: Medium
Type: Confirm
Description: [ST-A11] Danh sách hiện "không có dữ liệu" cho phiên > 12 tháng, nhưng mở báo cáo phiên đó hiện 0 vi phạm vì `ReportView` không có cờ.
  Chi tiết: LD_ReportHistory_UC_001_SC_EDGE_002 yêu cầu dữ liệu vi phạm của phiên cũ hiện "không có dữ liệu" thay vì 0; A-F11-114 loại phương án "Hiện 0 cho phiên cũ". `TrendBuilder` làm đúng cho danh sách (`HistoryEntry.total: Int?`, `violationDataAvailable`, theo `endedAtMs` và `nowMs`). Nhưng A-F11-133 (xóa số liệu của hàng quá 12 tháng về 0 và rỗng) giữ hàng ở READY; chạm mục đó chạy `OpenReport` → `observe` → `ReportViewBuilder.build(summary)` (LD_ReportHistory_UC_001_SQ_002); `build` không nhận `nowMs`, `ReportRow` và `ReportView` không có cờ "đã xóa" (2.4.1 L410, L425), nên báo cáo hiện tổng 0 và không có từ khóa. Mốc "hiện tại trừ 12 tháng" còn được tính độc lập ở `TrendBuilder` (tham số `nowMs`) và ở F01 (`cutoffMs` của `purgeViolationSnapshots`).
  Vị trí: 2.4 #3 (L374); 2.4.1 `ReportView` (L410), `ReportRow` (L425); T-SEQ LD_ReportHistory_UC_001_SQ_002 bước 2.2 (L1716); QA Log A-F11-114, A-F11-133.
  Bằng chứng: SRS LD_ReportHistory_UC_001_SC_EDGE_002 Acceptance Criteria 1 (L926); SRS BR-005 (0 vi phạm không phải khẳng định tuân thủ); QA Log A-F11-114 (phương án loại "Hiện 0 cho phiên cũ").
  Hậu quả runtime: người dùng thấy "không có dữ liệu" ở danh sách, chạm vào thì thấy "0 vi phạm" kèm các số khác còn thật (thời lượng, Execution Rate); đọc nhầm phiên cũ là phiên sạch.
Suggestion: Hỏi tác giả: SRS chỉ đòi "không có dữ liệu" cho mục danh sách (L926); báo cáo mở lại có cần cùng quy tắc không? Nếu có, truyền cờ `violationDataAvailable` (tính một lần, cùng mốc với `TrendBuilder`) vào `ReportViewBuilder.build` và `ReportView`; nếu không, ghi hành vi hiện 0 vào A-F11-114.
```

## B. Quan hệ

Đã kiểm 2.1 / 2.3 / 2.4 / 3.1 bằng script (DT-12 mục 4): 2.1 có 31 dòng theo từng interface, 2.3 có 21 dòng gộp lời gọi cùng cặp bằng "(and N more calls)"; hai bảng khớp theo cặp From → To (21 cặp, 0 lệch), theo chiều Flow và theo cột "Phụ thuộc" của 2.1; 29 cặp Provider / Consumer của 2.4 đều có dòng 2.3; DFS trên 2.1 và 2.3 không có vòng, không có cặp hai chiều; không cạnh nào đi ngược chiều module của A-SP-26. Số thứ tự R-nn khác số dòng 2.3 từ R-07 trở đi vì cách gộp; không làm bỏ sót phụ thuộc nên không báo (mẫu này có cả ở SAD F10). Hai SAD khác (F08, F09) ghi `ReportRepository` là bên thu cổng của `live-engine`; phía F11 nhất quán (A-F11-116 nói F11 không dùng `DirectorClock.state`, `GuardianEngine.mandatoryStatus`, và 2.3 / 2.4 không có dòng nào như vậy), nên lỗi nằm ở hai SAD đó và đã được báo trong review của chúng. Quan hệ rơi vào ô "Cấm" của ST-B4: `ReportViewModel → ReportRepository` (R-08, R-06, R-07) được A-SP-24 giải thích, "Đúng (ngoại lệ A-SP-24)". Dòng đã xét: REL-01 .. REL-35, PAIR-01 .. PAIR-07, INIT-01 .. INIT-09 (DT-12). Ba điểm còn lại ở dưới.

### F05 — `ReportRepository` (Data) gọi trực tiếp ba hàm của `ReportCalculator` (Domain)

Dữ liệu: BLK-05, BLK-06, REL-13, REL-14, REL-15, RSP-27, IFC-13, IFC-14, IFC-15, NEED-07, MAP-0025, MAP-0026

```text
Severity: Medium
Type: Request
Description: [ST-B4] 2.3 #10 (R-13..R-15) "Data to Domain": Repository gọi hàm thuần của use case Domain, trái ô "Data → Domain" (D2). Mẫu chung nhiều SAD.
  Chi tiết: `ReportCalculator` (CMP-CORE-RPT-CALC, layer Domain, hàm thuần, module `core`) chỉ có một bên gọi là `ReportRepository` (Data) trong `createFor` và `ensureReport`; không use case Domain nào điều phối việc tạo báo cáo. Layer "Domain" ở đây thực chất chỉ nói "thuần Kotlin, không Android". Mẫu "Data to Domain" đã gặp ở SAD DictionarySync (review trước, cũng Medium / Request) và ở nhiều SAD khác; SharedPorts_QA_Log chưa có quyết định chung. Đề nghị điều phối viên quyết một lần cho cả nhóm; F11 theo quyết định đó, không đề xuất sửa riêng.
  Vị trí: 2.1 R-13 .. R-15 (L159..L161); 2.3 #10 (L355); 2.4 #13 .. #15 (L384..L386); 2.2.1.5 (L265).
  Bằng chứng: Viewpoints ST-B4 hàng "Data → Domain" (D2); A-F11-106 (Calculator là hàm thuần ở `core`); SAD DictionarySync 2.3 #10 (cùng mẫu).
  Hậu quả runtime: không có lỗi chạy; chỉ là một dòng vi phạm ma trận phân tầng mà người hiện thực hoặc công cụ kiểm kiến trúc (nếu có) sẽ báo, và luật nghiệp vụ (đếm, xếp hạng, Execution Rate) lẫn trong Repository.
Suggestion: Điều phối viên chọn một cho cả mẫu: (a) ghi ngoại lệ chung "Data gọi hàm thuần của Domain cùng module" vào SharedPorts_QA_Log; hoặc (b) chuyển điều phối "đọc nhiều nguồn → tính → ghi" vào một use case Domain của `core`, `ReportRepository` chỉ đọc / ghi. SAD F11 sửa theo lựa chọn.
```

### F06 — `history(ownerId)` dùng một lần giá trị hiện tại của `AuthRepository.ownerId()`, không có dấu "đã nạp" và không theo dõi đổi chủ

Dữ liệu: RSP-21, STA-05, TRG-06, INIT-01, PAIR-02, REL-07, REL-23, IFC-07, IFC-23, NEED-16, MAP-0600, MAP-0601, MAP-0602

```text
Severity: Medium
Type: Request
Description: [ST-B6] `history(ownerId)` lấy "giá trị hiện tại" của `AuthRepository.ownerId()` một lần, không có dấu đã nạp xong và không theo đổi chủ; collector ở INIT không ai dùng.
  Chi tiết: T-SEQ INIT bước 1.1.2 (L491) đăng ký collector `AuthRepository.ownerId(): StateFlow<String>`; các step lịch sử ghi "current value of the flow collected at INIT" (L1663, L1863, L1955) rồi truyền chuỗi đó vào `ReportRepository.history(ownerId: String)` (2.4 #7). Không step nào dùng chính collector của INIT, và SAD F01 chỉ định nghĩa `ownerId` là "user id hoặc hằng `guest`" mà không có dấu "đã nạp xong" (so với F14 có `AppSettingsStore.awaitLoaded`). Nếu giá trị đọc là giá trị khởi tạo thì danh sách thuộc chủ sai (thường `guest`); và khi chủ đổi (đăng nhập, gộp khách `reassignOwnerless` của F01) thì Flow lịch sử vẫn gắn chủ cũ cho tới khi mở lại.
  Vị trí: T-SEQ LD_PostLiveReport_INIT_SQ_001 bước 1.1.2 (L491); T-SEQ LD_ReportHistory_UC_001_SQ_001 (L1663), LD_ReportHistory_UC_001_SQ_005 (L1863), LD_ReportHistory_UC_001_SQ_007 (L1955); 2.4 #7 (L378), #23 (L394); QA Log A-F11-129.
  Bằng chứng: SharedPorts_QA_Log A-SP-14 (`ownerId` = id người dùng hoặc `guest`); SAD F01 (`reassignOwnerless`, L1398); SAD F14 (`awaitLoaded`, shared_ports §4 mục 2); Viewpoints ST-B6 ("mỗi quan hệ xác định được thứ tự sẵn sàng hoặc cách xử lý khi chưa sẵn sàng").
  Hậu quả runtime: lịch sử có thể rỗng hoặc của chủ khách ngay sau khi vừa đăng nhập; không tự cập nhật khi đổi chủ.
Suggestion: Mẫu `.value` đọc trước khi nạp xong là mẫu chung (gợi ý e). Đề nghị điều phối viên chốt một lần: `AuthRepository` có dấu nạp xong hoặc phát giá trị chỉ sau khi nạp, và F11 dùng `ownerId` làm nguồn của `history` bằng `flatMapLatest` trên chính collector (hoặc để `ReportRepository.history()` tự lấy chủ từ `AuthRepository` thay vì nhận tham số).
```

### F07 — `createFor` đọc sự kiện vi phạm và kết quả mốc mà F08 / F09 ghi bất đồng bộ, không có bước chờ ghi xong

Dữ liệu: REL-16, REL-19, REL-20, INIT-03, STA-06, STA-07, IFC-16, IFC-19, IFC-20, MAP-0015, MAP-0021

```text
Severity: Medium
Type: Request
Description: [ST-B6] `createFor` đọc nguồn do F08 / F09 ghi theo "queue only" mà không step nào chờ ghi xong; hàng READY là bản chụp vĩnh viễn.
  Chi tiết: `createFor` chạy ngay khi phiên vào ENDED (R-05) và đọc `ViolationRepository.eventsFor` / `mandatoryEventsFor` và `MilestoneResultRepository.resultsFor`. Phía ghi là bất đồng bộ: `ViolationLogger.record` và `recordMandatory` "only queue the event and return at once", writer coroutine trên IO (SAD F08 L302, T-SEQ L665 "queue only"); `MilestoneResultRepository.record` "queue only: the record runs in its own coroutine" (SAD F09 L1157, A-F09-109). SAD F10 khai Input State "Violation events stored" (L3708) và đọc `eventsFor` ngay (L3712); không tìm thấy bước chờ hàng đợi ghi xong ở F08, F09, F10 hay F11. F11 chỉ ghi log khi `violationCount` của bàn giao lệch số đọc lại (A-F11-128, Q-beh-F11-11 còn Open), nhưng F10 tính `violationCount` từ chính `eventsFor` (L3712 "violationCount = events counted") nên hai số luôn bằng nhau và cảnh báo không phát. Phía kết quả mốc không có số đối chiếu hay Q nào.
  Vị trí: 2.1 R-16, R-19, R-20 (L162, L165, L166); T-SEQ LD_ReportSummary_UC_001_SQ_001 bước 1.1.4, 1.1.5, 1.1.7 (L556, L557, L559); SAD F08 (L302, L665); SAD F09 (L1157); SAD F10 T-SEQ kết thúc (L3708, L3712); QA Log A-F11-128, Q-beh-F11-11.
  Bằng chứng: SharedPorts_QA_Log A-SP-08 (`ViolationLogger` ghi bất đồng bộ); QA Log A-F09-109 (ghi không chặn vòng lặp); SRS LD_ReportSummary_UC_001_SC_MAIN_001 (số vi phạm theo sự kiện đã ghi); Viewpoints ST-B6.
  Hậu quả runtime: vi phạm cuối phiên hoặc mốc "Xong" vừa bấm còn trong hàng đợi lúc đọc nên báo cáo thiếu, hàng READY cố định không tính lại, và không có log nào cho biết.
Suggestion: Đề nghị điều phối viên chốt một lần ở cổng chung (SP-08 / SP-10): writer của F08 / F09 cung cấp thao tác "đã ghi xong" mà `LiveEngine` chờ trước `createFor`, hoặc `EndedHandover` mang số đếm do chính writer cung cấp để A-F11-128 có số để so. Ghi vào một A-SP-nn; F08, F09, F10, F11 theo.
```

## C. Interface

Đã xét IFC-01 .. IFC-30 (DT-13), IF-01 .. IF-29 (DT-02). 29 dòng 2.4: 0 `ANDROID`, 0 `EF-CONTRACT`, 29 `DESIGNED`; mọi `A-F11-nnn` (101..106, 133) và `A-SP-nn` (03, 07, 08, 11, 14, 16, 18, 35, 36) có trong QA Log tương ứng; dòng `A-SP-nn` không nêu tên method thì interface trùng shared_ports.md (cột nguồn của DT-02). 27 interface ở T-SEQ đều có ở 2.4; #28 và #29 không có step 3.1 nhưng gắn R-30, R-31 và A-F11-133; 18 kiểu dữ liệu trong chữ ký đều có ở 2.4.1 hoặc shared_ports.md §2. Consumer của #21, #22, #23 khác cột Consumers của shared_ports.md, là cột chỉ dẫn (shared_ports §4 mục 1), "Đúng". Kiểu `Int` chỉ dùng cho giây và số đếm nguyên, tỷ lệ là `Double` (gợi ý d: không có). Các dòng gộp vào finding ở nhóm khác: IFC-03 (F04), IFC-08, IFC-30 (F01, F03), IFC-13 .. IFC-15 (F05), IFC-18 (F03), IFC-23 (F06). Một finding riêng ở dưới.

### F08 — `history` và `observe` báo lỗi đọc bằng cách ném ngoại lệ qua biên `core` → `ui`; lỗi của `observe` còn không có đường xử lý

Dữ liệu: IFC-06, IFC-07, REL-06, REL-07, RSP-06, RSP-15, TRN-06, NEED-23, MAP-0626, MAP-0732

```text
Severity: Medium
Type: Request
Description: [ST-C4] `history` và `observe` báo lỗi bằng ném ngoại lệ qua biên `core` → `ui`, không qua `Result`; lỗi của `observe` còn không có step.
  Chi tiết: `createFor`, `ensureReport`, `updatePhase` trả `Result` đúng ST-C4, nhưng `history` và `observe` là `Flow` thuần: A-F11-118 ghi "Flow của lịch sử ném lỗi và `ReportViewModel` bắt bằng toán tử `catch`", và T-SEQ LD_ReportHistory_UC_001_SQ_007 bước 1.1.2.2 (L1958) "Pass the exception through the history flow without an emission". Lỗi của `observe` (2.4 #6, dùng ở LD_ReportHistory_UC_001_SQ_002) không có step, A-F11-118 và `ErrorTarget` chỉ có REPORT và HISTORY của `ensureReport` và `history`; không rõ `catch` có bọc collector của `observe` không.
  Vị trí: 2.4 #6, #7 (L377, L378); T-SEQ LD_ReportHistory_UC_001_SQ_007 (L1958); T-SEQ LD_ReportHistory_UC_001_SQ_002 bước 1.1.2 đến 2 (L1711..L1714); QA Log A-F11-118; shared_ports.md SP-16 (L164, L165).
  Bằng chứng: Viewpoints ST-C4 ("lỗi trả qua `Result` / sealed type, không ném qua biên module"); SRS LD_ReportHistory_UC_001_SC_EXCEPTION_001 (lỗi đọc → thông báo và nút thử lại); A-F11-118 (là giả định của tác giả, không phải quyết định đã đóng).
  Hậu quả runtime: nếu collector của `observe` không có `catch`, lỗi Room trong coroutine của `viewModelScope` làm app đóng khi mở báo cáo cũ; collector của `history` dựa vào quy ước `catch` mà chữ ký không buộc.
Suggestion: Đổi kiểu phát của hai Flow thành sealed type (ví dụ `Flow<ReportLoad>` có `Loaded` / `Failed(reason)`) hoặc ghi vào A-F11-118 rằng mọi collector của Flow `core` đều có `catch`, thêm `ErrorTarget` và một step lỗi cho `observe`. Chữ ký hai Flow nằm ở shared_ports SP-16 nên cần điều phối viên đồng ý.
```

## Không kiểm tra được

- **API Android thật (ST-C1) và permission (ST-A16):** 29 dòng 2.4 đều `DESIGNED`, SAD không khai báo API Android hay permission (DT-05, DT-06, DT-11), nên không có gì để so với tài liệu Android.
- **Hành vi Room và coroutine:** Flow của Room phát lại khi bảng đổi, tính nguyên tử của `upsert` + `updatePhase` ở cửa sổ crash, thứ tự `Mutex` theo phiên: chỉ kiểm được chữ của SAD, thuộc dynamic và hiện thực.
- **Module Gradle thật:** chiều module kiểm theo A-SP-26 và registry; `AppDatabase` (CMP-CORE-DB) không có ở SAD nào trong 14 SAD (BLK-19), nên cách cấp `ReportDao` bằng Hilt không kiểm được.
- **Dòng 2.3 / 2.4 không có step 3.1:** #28 `ReportRepository.purgeViolationSnapshots`, #29 `ReportDao.clearViolationFigures` (R-30, R-31): có interface và A-F11-133 nhưng việc xóa 12 tháng không có sequence nào; ghi cho dynamic.
- **Q còn Open:** Q-spec-F11-14, Q-spec-F11-16, Q-spec-F11-17, Q-beh-F11-08 .. Q-beh-F11-11 đều có giả định của tác giả; chỉ Q-beh-F11-11 được dùng làm bằng chứng cho F07, các Q khác không báo.
- **Khẳng định về SAD khác:** nội dung SAD F02, F08, F09, F10, F14 trích ở F01, F02, F06, F07 kiểm bằng grep chữ của SAD đó, không dùng bảng DT của chúng.
