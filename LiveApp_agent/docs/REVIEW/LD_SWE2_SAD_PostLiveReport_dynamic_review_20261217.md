# Dynamic Design Review — LD_SWE2_SAD_PostLiveReport.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_PostLiveReport.md (version 1.0.2, 17-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_PostLiveReport_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/PostLiveReport_QA_Log.md (37 assumptions A-F11-101..137, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_PostLiveReport/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_PostLiveReport_static_review_20261217.md (bảng DT-01, 02, 03, 07, 08, 09, 10, 12, 13 trong ../../docs/REVIEW/LD_SWE2_SAD_PostLiveReport/static/) |
| Date | 2026-12-17 (chạy lại 2026-12-21 sau khi lượt đầu bị ngắt) |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 0 | 0 | 0 |
| Medium | 1 | 1 | 1 | 3 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 1 | 1 | 1 | 3 | 6 |

Phần hiện thực scenario của PostLiveReport (F11) chặt: 26 T-SEQ (INIT và 25 scenario của SRS) đều có ma trận đã điền và T-SEQ cùng ID, không có placeholder; Given, When, Then của 25 scenario khớp Input State, bước 1 và Output State của ma trận (một chỗ lệch: F01); 741 step đều có owner, layer và chiều gọi đúng (ngoại lệ Data → Domain đã báo ở static F05); 44 mũi tên `ARW-` do công cụ báo đều là sai báo (xem "Không kiểm tra được"). Các giá trị ví dụ của SRS (60:00, 0,6, 6 vi phạm, 90:00, 12 tháng) giữ nguyên trong ma trận và T-SEQ.

Điểm đáng chú ý nhất: hai mũi tên `ref` không giới hạn step làm lần thử lại (retry) bị đọc thành chuỗi chính do `LiveEngine` gọi `createFor`, trong khi đường thật là `ensureReport` (F04); việc dọn 12 tháng (#28, #29, R-30, R-31) chỉ có chữ ở 2.3 / 2.4 và đứt ở `ReportRepository` trong T-SEQ của SAD F01 (F02); và ba chỗ vòng đời / lỗi chưa có step: cửa sổ READY + ENDED còn đến từ huỷ coroutine và `updatePhase` lỗi (F05), collector lịch sử bị 3.2 / 3.3 nói đóng nhưng LD_ReportHistory_UC_001_SQ_003 cần mở (F06), `DictionaryStore.entry` ném lỗi khi dựng báo cáo (F03). F01 là chỗ SAD ghi 11 sự kiện trong khi dữ liệu mẫu chỉ có 8.

Các điểm static chuyển sang dynamic đều đã kiểm bằng step / sequence của 3.1:

- 2.4 #28, #29 và R-30, R-31: không message nào ở 3.1 của F11 (Grep dòng 457–1966: 0 kết quả cho cả hai tên); #28 chỉ có ở T-SEQ của SAD F01 L4798 → F02.
- Phiên kẹt ENDED: `ensureReport` trả hàng READY ngay ở LD_ReportSummary_UC_001_SQ_001 mũi tên 2.1.1 (L570), không step nào gọi `updatePhase` cho hàng READY → xác nhận static F03 (STM-06, TRX-06); thêm hai đường vào cửa sổ này ở F05.
- Đường thử lại LD_ReportSummary_UC_001_SQ_010 (mục PENDING từ lịch sử là LD_ReportHistory_UC_001_SQ_003): mũi tên 1.1.2.x của LD_ReportHistory_UC_001_SQ_003 và `ref` của LD_ReportSummary_UC_001_SQ_010 không có bước ghi `execution_rate`; bên ghi duy nhất là `CheckpointStore.saveExecutionRate` ở T-SEQ của SAD F10 L3719, sau `createFor` → xác nhận static F01, và `ref` không giới hạn step làm sai thêm ở F04.
- `createFor` đọc sự kiện của F08 và kết quả mốc của F09 (queue only): không step nào chờ ghi xong; Grep flush / drain / awaitIdle ở SAD F08, F09, F10 và shared_ports: 0 kết quả (CNC-04) → static F07, không finding mới.
- `history(ownerId)` đọc một lần: 5 sequence dùng "current value of the flow collected at INIT" (L1663, L1817, L1863, L1910, L1955; LFC-02) → static F06; route `report` không `sessionId`: `ScreenShown(null)` không có trong step nào (TRX-07, SGR-10) → static F02.
- Cửa sổ crash giữa `upsert` và `updatePhase`: TRX-08 (sau PENDING) có đường làm nốt; TRX-09 (sau READY) không có → static F03, F05.

## Đã báo ở static review

Số step / sequence tính từ DD-02 (cột "Finding static liên quan"); danh sách STP đầy đủ ở đó.

- F01 (static) — `live_sessions.execution_rate` không được ghi khi báo cáo hoàn tất qua `ensureReport` — ảnh hưởng 40 step / 19 sequence (SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-22)
- F02 (static) — Route `report` không có `sessionId` không có step ở 3.1 — không ảnh hưởng step nào (nhánh `ScreenShown(null)` không có message; DD-06 TRX-07, DD-09 SGR-10)
- F03 (static) — Hàng READY còn pha ENDED không có đường làm nốt — ảnh hưởng 76 step / 19 sequence (cùng tập sequence với F01 static)
- F04 (static) — Báo cáo của phiên > 12 tháng mở lại hiện 0 vi phạm — ảnh hưởng 39 step / 20 sequence (SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-21, SEQ-22, SEQ-24)
- F05 (static) — `ReportRepository` (Data) gọi ba hàm của `ReportCalculator` (Domain) — ảnh hưởng 40 step / 18 sequence (SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-22)
- F06 (static) — `history(ownerId)` dùng một lần giá trị hiện tại của `AuthRepository.ownerId()` — ảnh hưởng 34 step / 7 sequence (SEQ-01, SEQ-20, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F07 (static) — `createFor` đọc dữ liệu F08 / F09 ghi bất đồng bộ, không có bước chờ ghi xong — ảnh hưởng 44 step / 19 sequence (cùng tập sequence với F01 static)
- F08 (static) — `history` và `observe` báo lỗi đọc bằng cách ném ngoại lệ qua biên `core` → `ui` — ảnh hưởng 26 step / 7 sequence (SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)

## E. Scenario coverage

SD-E1, SD-E2 đã xét đủ 26 dòng của DD-01 (SCN-001 .. SCN-026): mỗi scenario SRS có ma trận và T-SEQ cùng ID; Given khớp Input State; When khớp bước 1 (thành phần và interface); Then khớp Output State cuối. Điều kiện chung của SRS (phiên ENDED, gói Pro hoặc Free) không bị báo thiếu theo DD5 (gói Free là quyết định A-F11-116). SCN-001 (INIT, SD-E3): INIT đăng ký collector `AuthRepository.ownerId` rồi công bố `ReportUiState` LOADING (mũi tên 1.1.3, L492) mà chưa dùng giá trị nào chưa nhận; collector `ownerId` không step nào dùng đã báo ở static F06. Một finding ở SD-E2.

### F01 — LD_ReportSummary_UC_001_SQ_008 ghi "11 events" nhưng liệt kê 3 × 2 + 2 × 1 = 8 sự kiện, và SRS cũng chỉ có 8

Dữ liệu: SCN-009, SEQ-09, STC-095, STP-0255, STP-0263, MAP-0255, MAP-0263

```text
Severity: Medium
Type: Defect
Description: [SD-E2] Input State và hai step đầu của LD_ReportSummary_UC_001_SQ_008 (SCN-009) ghi 11 sự kiện vi phạm, trong khi phần liệt kê trong chính ma trận và T-SEQ cộng lại chỉ được 8.
  Chi tiết: Ma trận của LD_ReportSummary_UC_001_SQ_008 có Input State "11 events of 5 terms" (L959), bước 1 "Hand over the ended session: 11 violation events" (L960, STP-0255) và bước 2 "Return 11 events: 3 terms with 2 events … and 2 terms with 1 event" (L963, STP-0263). 3 từ × 2 sự kiện + 2 từ × 1 sự kiện = 8. T-SEQ mũi tên 1.1.4 (L993) liệt kê 6 mốc của ba từ có 2 sự kiện (tốt nhất 100 s và 700 s, cam kết 100% 500 s và 900 s, trị dứt điểm 300 s và 1.100 s) và mũi tên 1.1.6 (L995) ghi "3 terms have 2 events and 2 terms have 1 event", tức 8. SRS LD_ReportSummary_UC_001_SC_EDGE_002 mục Input Data / Data (L440) cũng có 8 sự kiện (6 của ba từ trên, chuyển khoản 1 sự kiện lúc 1.500 s, một từ mức 1 lúc 50 s). Chỉ ba chỗ của ma trận ghi 11.
  Vị trí: 3.1.2.3.2.1 ma trận LD_ReportSummary_UC_001_SQ_008 (L959, L960, L963); T-SEQ LD_ReportSummary_UC_001_SQ_008 dòng Input States (ViolationRepository = 11 events of 5 terms) và mũi tên 1.1.4, 1.1.6 (L995).
  Bằng chứng: SRS LD_ReportSummary_UC_001_SC_EDGE_002 Input Data (L440) và Acceptance Criteria 4 (hai từ một sự kiện không liệt kê); QA Log A-F11-128 (số của báo cáo là số bản ghi `eventsFor`; `EndedHandover.violationCount` có thể lệch và chỉ ghi log; Q-beh-F11-11 còn Open, dùng làm ngữ cảnh, không báo).
  Hậu quả runtime: người viết test từ ma trận dựng 11 bản ghi (thêm 3 bản ghi không biết thuộc từ nào), người viết từ SRS dựng 8; nếu 3 bản ghi thừa rơi vào từ mức 2 hoặc 3 thì thứ tự top 3 của AC1..AC3 đổi. Nếu tác giả chủ ý bàn giao ghi 11 còn `eventsFor` trả 8 (A-F11-128 cho phép lệch) thì Input State và bước 2 vẫn sai vì nói `ViolationRepository` trả 11.
Suggestion: Sửa ba chỗ của ma trận LD_ReportSummary_UC_001_SQ_008 (Input State, bước 1, bước 2) và dòng Input States của T-SEQ từ 11 thành 8 sự kiện (hoặc nêu rõ 3 sự kiện còn lại thuộc từ nào nếu tác giả chủ ý 11, hoặc nói rõ bàn giao ghi 11 còn `eventsFor` trả 8).
```

## F. Step realization

SD-F1 đến SD-F7 đã xét trên DD-02 (741 dòng STP, chia 4 pack: 7, 343, 248, 143 dòng): owner của step khớp BLK- / RSP- của static; layer đúng ST-A9 (Presentation gọi UseCase / repository đúng ngoại lệ A-SP-24, Data không quyết định nghiệp vụ trừ ngoại lệ đã báo ở static F05); chuỗi nhân quả nhận / phát khớp (`ReportDao.observeAll` → `ReportRepository.history` → `ReportViewModel` → `TrendBuilder.build`; `ReportDao.find` → `ReportRepository.ensureReport` → `ReportViewBuilder.build`); `updatePhase` luôn sau `upsert(READY)`; mọi Output State của step khớp Input State của step sau. 461 dòng DD-02 kết luận "Đúng"; các dòng còn lại gắn finding static (F01, F03, F04, F05, F06, F07, F08) hoặc finding dynamic dưới đây. Hai finding ở SD-F3 và SD-F6.

### F02 — Việc dọn 12 tháng (`purgeViolationSnapshots` → `clearViolationFigures`, R-30, R-31, #28, #29) không có message nào ở 3.1 của F11

Dữ liệu: IFC-28, IFC-29, REL-30, REL-31, TRG-05, TRX-16, CNC-05, STM-17

```text
Severity: Medium
Type: Request
Description: [SD-F3] Hai interface của lần dọn 12 tháng (#28, #29) và hai quan hệ R-30, R-31 chỉ có chữ ở 2.3 / 2.4 / QA Log; không step nào của F11 gọi `ReportDao.clearViolationFigures`, và T-SEQ của SAD F01 dừng ở `ReportRepository`.
  Chi tiết: 2.3 R-30 `LocalDataManager → ReportRepository.purgeViolationSnapshots` (L176) và R-31 `ReportRepository → ReportDao.clearViolationFigures` (L177); 2.4 #28 (L399) và #29 (L400) mô tả "đặt số đếm mức nghiêm trọng, tổng và top từ về 0 và rỗng, giữ cột khác, trả số hàng đổi" (A-F11-133). Grep dòng 457–1966 của SAD F11 (toàn bộ 3.1) cho `purgeViolationSnapshots` và `clearViolationFigures`: 0 kết quả; không scenario nào của SRS có việc xóa này (TRG-05 chỉ có LD_ReportHistory_UC_001_SC_EDGE_002, là phần hiển thị theo tuổi). Bên gọi nằm ở SAD F01: T-SEQ của SAD F01 L4798 (message 2.1.2.4, ma trận L4773; cùng mẫu ở L4849 và L4901) gọi `ReportRepository.purgeViolationSnapshots` rồi dừng, không có message tới `ReportDao.clearViolationFigures`; Grep SAD F01 cho `clearViolationFigures`: 0 kết quả. Điều kiện "phiên không có `endedAtMs` thì giữ" (A-SP-45) chỉ ghi ở 2.4 #154 của SAD F01 (L1342), không có ở #29 của F11 (L400). Vậy R-31 và #29 không có bên nào chứng minh được là có gọi, và không có step để kiểm `cutoffMs` (cùng mốc 12 tháng với `TrendBuilder` và với xóa sự kiện của F01), số hàng trả về, hay việc collector `history` nhận emission mới sau khi hàng đổi (CNC-05).
  Vị trí: SAD F11 2.3 R-30, R-31 (L176–L177); 2.4 #28, #29 (L399–L400); 3.3 hàng IO (L1989); QA Log A-F11-133; T-SEQ của SAD F01 L4798.
  Bằng chứng: SRS LD_ReportHistory_UC_001_SC_EDGE_002 Acceptance Criteria 1 (L926: phiên > 12 tháng hiện "không có dữ liệu"); SRS L146 (xóa dữ liệu hết hạn giữ 12 tháng thuộc AccountPrivacy); QA Log A-F11-133, A-SP-40; static F04 (cùng nguồn gốc: hàng đã xóa vẫn hiện 0 khi mở lại).
  Hậu quả runtime: nếu bên cài đặt không có sequence để theo, R-31 dễ bị bỏ sót hoặc gọi sai mốc: hàng quá 12 tháng giữ nguyên số vi phạm cũ (trái A-F11-133 và hạn giữ 12 tháng), hoặc xóa thừa hàng trong cửa sổ 12 tháng; test không có điểm bám.
Suggestion: Thêm một T-SEQ ngắn cho lần dọn (INIT-style hoặc ghi chú ở LD_ReportHistory_UC_001_SC_EDGE_002): `LocalDataManager` → `ReportRepository.purgeViolationSnapshots(cutoffMs)` → `ReportDao.clearViolationFigures(cutoffMs)` → emission mới của `observeAll`; và đề nghị SAD F01 thêm message 2.1.2.5 cho R-31. Nếu chủ ý để việc này ở SAD F01 thì ghi vào 3.1 của F11 một dòng "R-30, R-31 được mô tả ở SAD F01" thay cho việc để hai dòng 2.4 không step.
```

### F03 — `DictionaryStore.entry` (suspend, Room) ném lỗi khi dựng báo cáo không có nhánh xử lý

Dữ liệu: IFC-22, IFC-03, TRG-04, CND-07, CND-08, TRX-14, STP-0045, STP-0046, STP-0047, STP-0081, STP-0148, STP-0247, STP-0317, STP-0632, STP-0661 và 35 dòng STP- khác có "F03 (dynamic" ở cột "Kết luận F1 … F7" của DD-02, SEQ-02, SEQ-09, SEQ-21

```text
Severity: Medium
Type: Request
Description: [SD-F6] `ReportViewBuilder.build` gọi `DictionaryStore.entry` (suspend, đọc Room) ở 44 step, nhưng chỉ có nhánh "entry là null"; ngoại lệ khi đọc từ điển không có step và không thuộc phạm vi 3.2 "Report error".
  Chi tiết: 2.4 #22 (L393) `suspend DictionaryStore.entry(entryId): RuleEntry?`; T-SEQ ghi "suspend; the store runs on its own IO dispatcher" (ví dụ LD_ReportSummary_UC_001_SQ_008 mũi tên 2.1.3.1, L1007). Nhánh null có đủ: LD_ReportSummary_UC_001_SQ_009 (kịch bản LD_ReportSummary_UC_001_SC_EXCEPTION_001) hiện chuỗi khớp, không gợi ý thay thế, "a missing entry is a normal case, not an error". Nhưng 3.2 "Report error" (L1976) và A-F11-118 chỉ phủ lỗi đọc trong `createFor` hoặc `ensureReport` ("a read of the events, the session or the row throws"); `ReportFailureKind` chỉ có UNREADABLE, NOT_ENDED, HANDOVER_MISSING (L428), và `ReportViewBuilder.build` trả `ReportView` (không `Result`). `build` chạy trong `viewModelScope` sau `ensureReport` (mũi tên 2.1.3), nên ngoại lệ từ `entry` (ví dụ Room không đọc được) thoát khỏi `ReportViewModel` mà không có nhánh ERROR.
  Vị trí: 2.4 #22 (L393); 2.4.1 `ReportFailure` (L428); 3.2 "Report error" (L1976); T-SEQ LD_ReportSummary_UC_001_SQ_001, LD_ReportSummary_UC_001_SQ_008, LD_ReportHistory_UC_001_SQ_002 các mũi tên gọi `DictionaryStore.entry`.
  Bằng chứng: SRS LD_ReportSummary_UC_001_SC_EXCEPTION_002 (Given "the local database cannot be read" → Then một thông báo lỗi và nút thử lại, không hiện phần nào của báo cáo); SRS LD_ReportSummary_UC_001_SC_EXCEPTION_001 (chỉ trường hợp term không có trong từ điển); SAD 2.4 #22 (L393, package `app.livedirector.dict`, DESIGNED A-SP-07).
  Hậu quả runtime: nếu bảng từ điển không đọc được trong lúc S11 dựng báo cáo, coroutine `viewModelScope` ném ngoại lệ không bắt: S11 kẹt ở LOADING hoặc ứng dụng thoát, trong khi báo cáo đã ở READY và pha đã REPORTED; người dùng mở lại vẫn gặp đúng lỗi.
Suggestion: Chọn một và ghi vào 3.2 / A-F11-nnn mới: (a) `ReportViewBuilder.build` bắt ngoại lệ của `entry` và coi như entry null (hiện chuỗi khớp, không gợi ý, ghi log); hoặc (b) `ReportViewModel` bọc `build` trong `runCatching`, đưa ra ERROR có `errorTarget` = REPORT và nút thử lại. Thêm một step vào LD_ReportSummary_UC_001_SQ_009 hoặc một mũi tên `alt` ở LD_ReportSummary_UC_001_SQ_001 cho nhánh này; nếu thấy cần scenario SRS cho trường hợp "từ điển không đọc được", chuyển Question sang SWE.1.
```

## G. Sequence (T-SEQ)

SD-G1 (participant) và SD-G4 (fragment) đã xét ở DD-04 (SEQ-01 .. SEQ-26, 70 dòng gồm 26 `SEQ-` và 44 `ARW-`): participant của 26 T-SEQ khớp cột của ma trận và 2.2, thứ tự trái sang phải đúng, mọi `alt / else / end` cân bằng, mọi `ref` trỏ tới sequence có thật. Lỗi cú pháp T-SEQ thuộc `verify_sequence`, không báo lại. SD-G2 (mũi tên ↔ step): 26 / 26 sequence khớp ma trận ở số message và interface; 44 `ARW-` do công cụ báo là sai báo (một Note chứa hai `Output:`, xem "Không kiểm tra được"), đã đối chiếu tay trên SAD. Một finding ở SD-G3.

### F04 — Hai `ref` không giới hạn step làm lần thử lại bị đọc thành chuỗi chính do `LiveEngine` gọi `createFor`

Dữ liệu: SCN-011, SCN-026, SEQ-11, SEQ-26, STM-12, STM-13, TRX-21, SGR-03, SGR-08, STP-0348, STP-0349, STP-0350, STP-0739, STP-0740, STP-0741, MAP-0348, MAP-0350, MAP-0739, MAP-0741

```text
Severity: Medium
Type: Request
Description: [SD-G3] `ref` ở mũi tên 4 của LD_ReportSummary_UC_001_SQ_010 và mũi tên 3 của LD_ReportHistory_UC_001_SQ_007 trỏ tới sequence chính không giới hạn step, nên kéo theo cả bước kích hoạt và bước dựng ViewModel của sequence đích; lần thử lại thật là `ReportViewModel → ensureReport` trên hàng PENDING.
  Chi tiết: (1) LD_ReportSummary_UC_001_SQ_010 mũi tên 4 (L1131): `ref [LD_ReportSummary_UC_001_SQ_001]`, Note "once the records can be read, the figures, REPORTED and the display follow as in the main sequence". Đích LD_ReportSummary_UC_001_SQ_001 mở bằng Input States "ReportRepository = No report row; ReportScreen = S10 shown; ReportViewModel = Not created", mũi tên 1 "session reaches ENDED", mũi tên 1.1 `LiveEngine → ReportRepository.createFor` rồi mũi tên 2 điều hướng tới S11. Còn lần thử lại ở bước 4 của ma trận (L1100, STP-0348..STP-0350) là `ReportViewModel.onEvent(Retry)` → `ReportRepository.ensureReport` "Rebuild the report from the PENDING row" trên ViewModel đã có và hàng PENDING đã có; chuỗi dựng lại từ hàng PENDING chỉ được vẽ ở LD_ReportHistory_UC_001_SQ_003 (L1764–L1772). Ma trận bước 4 chỉ một dòng, không step nào nhận kết quả của `ensureReport` hay đổi `ReportUiState` sang REPORT. (2) LD_ReportHistory_UC_001_SQ_007 mũi tên 3 (L1964): `ref [LD_ReportHistory_UC_001_SQ_001]`; đích bắt đầu từ Input State "S11 shows the report of the last session" (L1639) rồi `OpenHistory`, trong khi sau Retry (mũi tên 2 .. 2.1.1, L1961–L1963, STP-0739..STP-0741) ViewModel đang ở ERROR / HISTORY và chỉ cần đọc lại `history`. Cùng mẫu với `ref` tới INIT không giới hạn step; ở đây đích là sequence chính. Hệ quả riêng của (1): bên ghi `execution_rate` nằm ở F10 sau `createFor` (T-SEQ của SAD F10 L3719) nên đường thử lại qua `ensureReport` không có bên ghi, đã báo ở static F01; `ref` không giới hạn step làm lỗi này khó thấy khi đọc sequence.
  Vị trí: 3.1.2 T-SEQ LD_ReportSummary_UC_001_SQ_010 mũi tên 4 (L1131), ma trận bước 4 (L1100); 3.1.4 T-SEQ LD_ReportHistory_UC_001_SQ_007 mũi tên 3 (L1964); LD_ReportSummary_UC_001_SQ_001 (L546).
  Bằng chứng: SRS LD_ReportSummary_UC_001_SC_EXCEPTION_002 Acceptance Criteria 4 ("A tap on the retry button shall repeat the creation of the report"), Output Data ("no `execution_rate` written" cho lần lỗi); SRS LD_ReportHistory_UC_001_SC_EXCEPTION_001; QA Log A-F11-118 (thử lại làm nốt từ hàng PENDING); brief §8 (mẫu `ref` không giới hạn step).
  Hậu quả runtime: bên cài đặt hoặc bên sinh test đọc `ref` theo chữ sẽ chạy `LiveEngine.createFor` trong ca thử lại (ghi PENDING lần hai, `updatePhase` lần hai), hoặc thấy bước "session reaches ENDED" ở giữa một phiên đã ERROR; nhánh `ensureReport` của lần thử lại (nơi `execution_rate` không được ghi, static F01) không có test bám theo.
Suggestion: Đổi `ref` thành `ref [LD_ReportSummary_UC_001_SQ_001] Step 2.1.2 .. 2.1.5` (chỉ phần dựng và hiển thị báo cáo) hoặc viết rõ chuỗi sau Retry thành mũi tên riêng: `ensureReport` (đọc hàng PENDING, đọc nguồn, `upsert(READY)`, `updatePhase(REPORTED)`) → `ReportViewBuilder.build` → `uiState` REPORT; tương tự ở LD_ReportHistory_UC_001_SQ_007 giới hạn `ref` vào mũi tên đọc lịch sử và dựng `HistoryView`. Việc thêm `saveExecutionRate` cho đường này theo static F01.
```

## H. Tương tác giữa các scenario

Đã xét các nhóm sau trên DD-05 .. DD-09 và DD-02 (không lập từng cặp scenario):

- SD-H1 (DD-05, STM-01 .. STM-18): mọi giá trị state được giả định đều có scenario đặt hoặc do F10 / F08 / F09 đặt (STM-01, STM-08, STM-15, STM-16, STM-18: nguồn ở T-SEQ của SAD F10 L3708, L3715, L3719, SAD F08, SAD F09); không có hàng READY + ENDED được scenario nào đặt (STM-06, static F03 và F05) và không có hàng khi ENDED (STM-07: Q-beh-F11-08 Open với giả định của tác giả, không báo).
- SD-H2 (DD-06, TRX-01 .. TRX-23): TRX-08 có đường làm nốt; TRX-06, TRX-07, TRX-09 đã báo ở static (F03, F02); TRX-10 (huỷ coroutine) ở F05; TRX-14 ở F03; TRX-16 ở F02; TRX-17 (đổi chủ bản ghi khi S11 mở) đã báo ở static F06; TRX-23 ở F06.
- SD-H3 (DD-07, CNC-01 .. CNC-06): một `Mutex` theo phiên bảo vệ `createFor` và `ensureReport` (3.3 L1989; CNC-01 đạt); CNC-04 đã báo ở static F07; CNC-05 chưa có step để kiểm (F02); CNC-03 ở F05; CNC-02 ở F06; CNC-06 (`updatePhase` và F10) đạt vì F10 chờ `createFor` trả về rồi mới `saveExecutionRate` và xóa checkpoint (T-SEQ của SAD F10 L3717–L3720), cùng một coroutine.
- SD-H4 (DD-08, LFC-01 .. LFC-08): LFC-01, LFC-02, LFC-05, LFC-07 đủ cặp tạo / hủy; LFC-03, LFC-04, LFC-06 ở F05, F06; F11 không dùng FGS, `AudioRecord`, audio focus, wake lock, notification, `MediaSession`, timer (LFC-08).
- SD-H5 (cột "Nhất quán với scenario khác" của DD-02): luồng con "đọc 4 nguồn → tính → ghi READY → `updatePhase`" giống nhau ở 18 scenario dùng `createFor`; lệch duy nhất của chuỗi con "tra từ điển" là số lần `DictionaryStore.entry` theo số từ liệt kê, đúng theo từng scenario.
- SD-H6 (DD-09, SGR-01 .. SGR-10): đồ thị S10 → S11 (REPORT, HISTORY, ERROR) khớp TRN-01 .. TRN-07 của DT-01; SGR-10 (route không `sessionId`) đã báo ở static F02; không nút nào không tới được.
- SD-H7 (cross-function, tự grep): T-SEQ của SAD F10 L3719 cho thứ tự `createFor` → `saveExecutionRate` → xóa checkpoint (bước 1.7, xóa kể cả khi bàn giao lỗi: hàng PENDING của F11 vẫn giữ `blockProgress`, nên không mất dữ liệu); SAD F01 chỉ gọi tới `purgeViolationSnapshots` (xem finding F02 ở trên). Không finding mới. Ghi cho điều phối viên: SAD F02 L257 (R-74) liệt kê `SessionRepository.observePhase` mà `ReportRepository` dùng, trong khi F11 chỉ dùng `get` và `updatePhase` (2.3 R-17, R-18; 2.4 #17, #18); lệch nằm ở phía SAD F02.

Hai finding ở SD-H3 và SD-H4.

### F05 — Cửa sổ "hàng READY + pha ENDED" còn đến từ huỷ coroutine và từ `updatePhase` lỗi, ngoài cửa sổ crash đã báo ở static F03

Dữ liệu: STM-06, TRX-06, TRX-09, TRX-10, CNC-03, LFC-06, IFC-08, IFC-18, STP-0035, STP-0036, STP-0071, STP-0072, STP-0656, STP-0657 và 30 dòng STP- khác có "F05 (dynamic" ở cột "Kết luận F1 … F7" của DD-02, SEQ-02, SEQ-22

```text
Severity: Medium
Type: Confirm
Description: [SD-H3] Hai lần ghi `upsert(READY)` và `updatePhase(REPORTED)` tách rời, chạy trong coroutine `viewModelScope` có thể bị huỷ giữa chừng, và `updatePhase` trả `Result<Unit>` nhưng không có nhánh lỗi; hai đường này không cần process chết để tạo ra hàng READY + ENDED.
  Chi tiết: (a) Huỷ coroutine: `ReportViewModel` gọi `ensureReport` trong `viewModelScope`; 3.3 hàng Main (L1987) nói "a new UiEvent cancels the collector of the previous request" và INIT mũi tên 3 (L494) "Cancel the collectors … ViewModel = Cleared" khi rời S11 (`viewModelScope` bị huỷ cùng ViewModel). Ở LD_ReportSummary_UC_001_SQ_001 mũi tên 1.1.13 `upsert` (L566) và 1.1.14 `updatePhase` (L567), và ở LD_ReportHistory_UC_001_SQ_003 mũi tên 1.1.2.7 và 1.1.2.8 (L1771–L1772) là hai lời gọi `suspend` liên tiếp ở hai bảng (`session_reports`, `live_sessions`) với "Room transactions per call" (L1989); Grep SAD F11 và QA Log cho `NonCancellable` hoặc scope do repository giữ: 0 kết quả. Người dùng bấm Back hoặc chạm mục khác giữa hai lời gọi thì hàng đã READY còn pha ENDED (CNC-03, TRX-10). Với `createFor` do `LiveEngine` gọi thì scope thuộc F10, SAD F11 không nói. (b) `updatePhase` lỗi: 2.4 #18 (L389) trả `Result<Unit>` nhưng cả 18 sequence đều chỉ vẽ nhánh `success`; `ReportFailureKind` (L428) không có loại cho lỗi này, 3.2 "Report error" nói "the phase stays ENDED and the PENDING row is kept" chỉ cho lỗi đọc. Nếu ghi pha lỗi sau khi hàng đã READY thì `ensureReport` trả thành công hay lỗi không được nói, và hàng READY không đưa người dùng vào đường thử lại nào (PENDING mới có thử lại). Static F03 đã báo hậu quả (phiên kẹt ENDED, `ensureReport` trả READY ngay); phần mới ở đây là nguyên nhân (a), (b) và vì vậy sửa riêng "chống crash" ở static F03 chưa đủ.
  Vị trí: T-SEQ LD_ReportSummary_UC_001_SQ_001 mũi tên 1.1.13, 1.1.14 (L566–L567) và mọi sequence cùng mẫu (36 step ở DD-02); T-SEQ LD_ReportHistory_UC_001_SQ_003 mũi tên 1.1.2.7, 1.1.2.8 (L1771–L1772); 2.4 #18 (L389); 2.4.1 `ReportFailure` (L428); 3.3 (L1987, L1989); INIT mũi tên 3 (L494).
  Bằng chứng: SRS 2.3 SM_REPORT_MODES dòng 1 (ENDED → REPORTED khi S11 mở); SRS LD_ReportHistory_UC_001_SC_ALTERNATE_001 Acceptance Criteria 2 (L867: pha của F là REPORTED sau khi báo cáo hiển thị); SharedPorts_QA_Log A-SP-03; QA Log A-F11-104, A-F11-107, A-F11-118.
  Hậu quả runtime: phiên có báo cáo READY nhưng pha ENDED mà không có process chết (đủ một lần Back đúng lúc, hoặc một lỗi ghi pha); S11 mở lại vẫn trả READY ngay nên không sửa được (static F03).
Suggestion: Hỏi tác giả: hai lần ghi cuối có chạy trong `withContext(NonCancellable)` (hoặc scope do `ReportRepository` giữ) không, và `updatePhase` lỗi thì `ensureReport` trả gì (đề nghị: trả READY thành công, ghi log, để lần mở sau làm nốt)? Gộp với cách sửa static F03 ("`ensureReport` gặp READY + ENDED thì gọi `updatePhase(REPORTED)`") để một cơ chế phủ cả crash, huỷ và lỗi; thêm một `alt` cho lỗi ở LD_ReportSummary_UC_001_SQ_001 mũi tên 1.1.14.
```

### F06 — Collector lịch sử bị 3.2 / 3.3 nói đóng khi mở báo cáo, nhưng LD_ReportHistory_UC_001_SQ_003 cần nó còn mở để cập nhật mục vừa tạo

Dữ liệu: LFC-03, LFC-04, TRX-18, TRX-19, TRX-20, TRX-23, CNC-02, SEQ-21, SEQ-22, STP-0621, STP-0622, STP-0626, STP-0627, STP-0666, STP-0667, STP-0668, STP-0669, MAP-0666, MAP-0669, IFC-06, IFC-07, IFC-24, IFC-27

```text
Severity: Medium
Type: Question
Description: [SD-H4] LD_ReportHistory_UC_001_SQ_003 cần collector `ReportRepository.history` còn mở sau khi người dùng chạm mục PENDING, nhưng 3.2 và 3.3 nói collector đó đóng khi mở báo cáo hoặc khi có UiEvent mới; đường cập nhật danh sách theo emission còn thiếu hai step so với đường dựng danh sách.
  Chi tiết: 3.2 mode History (L1977): thoát "The user opens a report or leaves S11"; chỉ "one collector of `ReportRepository.history`"; 3.3 hàng Main (L1987): "a new UiEvent cancels the collector of the previous request" (`OpenReport` là UiEvent mới). LD_ReportHistory_UC_001_SQ_003 (SCN-022) mũi tên 2 (L1778) "the READY row of F reaches the open history collector" và 2.1 `ReportRepository.history(ownerId)` phát lại; ma trận bước 4 (L1749, STP-0666..STP-0669) "Update the list" cập nhật mục F thành total 6; SRS AC3 (L867) yêu cầu mục F trong danh sách hiện total 6. Trong khi đó A-F11-129 chỉ nói "một collector lịch sử tại một thời điểm" và "mọi collector hủy khi rời S11", không nói có huỷ khi `OpenReport`. Cách `ReportViewModel` đang ở chế độ REPORT (mở từ `OpenReport`) lại nhận emission của collector lịch sử, và gộp hai nguồn (kết quả `ensureReport`, emission của `history`) vào một `ReportUiState` (StateFlow, ViewModel là bên ghi duy nhất, L1987) không được mô tả (CNC-02). Ba điểm cùng gốc: (1) mũi tên 2.1.1 (L1780) dựng lại danh sách bằng `TrendBuilder.build(reports, nowMs)` mà không có `TimeSource.nowMs` và `AppDispatchers.default` như LD_ReportHistory_UC_001_SQ_001 mũi tên 2.1, 2.2 (L1668–L1669, IFC-24, IFC-27): tuổi 12 tháng của mục có thể dùng mốc khác; (2) `observe` của LD_ReportHistory_UC_001_SQ_002 "first value only" (LFC-04) không có step huỷ collector (STP-0621, STP-0622, STP-0626, STP-0627); (3) `ScreenShown` phát lại sau khi Activity tạo lại ở chế độ HISTORY (TRX-23) không có quy tắc idempotent, và 3.3 nói UiEvent mới huỷ collector trước.
  Vị trí: 3.2 (L1977); 3.3 (L1987); T-SEQ LD_ReportHistory_UC_001_SQ_003 mũi tên 2, 2.1, 2.1.1 (L1778–L1780), ma trận bước 4 (L1749); T-SEQ LD_ReportHistory_UC_001_SQ_001 mũi tên 2.1, 2.2 (L1668–L1669); LD_ReportHistory_UC_001_SQ_002 mũi tên 1.1.2; QA Log A-F11-129.
  Bằng chứng: SRS LD_ReportHistory_UC_001_SC_ALTERNATE_001 Acceptance Criteria 3 (L867); SAD 3.2 mode History (L1977); QA Log A-F11-129; static F06 (cách đọc `ownerId`), static F08 (lỗi ném qua Flow).
  Hậu quả runtime: hai người cài đặt có thể làm khác nhau: giữ collector qua `OpenReport` (mục F cập nhật nhưng `ReportUiState` bị ghi bởi hai nguồn, S11 có thể nhấp nháy giữa REPORT và HISTORY), hoặc huỷ theo 3.3 (mục F ở danh sách vẫn PENDING, vi phạm AC3 khi quay lại danh sách); hoặc collector `observe` còn sống và đè `ReportUiState` sau khi người dùng đã sang báo cáo khác.
Suggestion: Hỏi tác giả: collector `history` có còn mở sau `OpenReport` không? Nếu có, sửa 3.2 L1977 và 3.3 L1987 (UiEvent mới chỉ huỷ collector `observe` hoặc request `ensureReport`), ghi một A-F11-nnn "ViewModel giữ danh sách trong một trường riêng, danh sách cập nhật không đổi mode đang hiển thị", và thêm hai step `TimeSource.nowMs`, `AppDispatchers.default` vào mũi tên 2.1.1 của LD_ReportHistory_UC_001_SQ_003. Nếu không, đổi LD_ReportHistory_UC_001_SQ_003 mũi tên 2 thành "đọc lại `history` khi quay về danh sách". Thêm step huỷ collector `observe` vào LD_ReportHistory_UC_001_SQ_002 và một dòng về `ScreenShown` phát lại.
```

## Không kiểm tra được

- Mục 3.2, 3.3, 3.4 (nhóm I): chỉ dùng làm bằng chứng ý định thiết kế cho các finding trên; không rà từng dòng.
- Hành vi thật của Android, Room và coroutine: tính nguyên tử của hai lần ghi, thứ tự `Mutex`, `Flow` của Room phát lại khi bảng đổi, huỷ `viewModelScope`; chỉ kiểm được chữ của SAD (F05, F06 là Confirm, Question vì lý do này).
- SAD F08, F09, F10, F01: chỉ đọc đoạn liên quan (T-SEQ của SAD F10 L3696–L3730, T-SEQ của SAD F01 L4773–L4800) và Grep; không đọc từng step; không dùng bảng DT của chúng.
- Q-… còn Open (Q-spec-F11-14, Q-spec-F11-16, Q-spec-F11-17, Q-beh-F11-08 .. Q-beh-F11-11) đều có giả định của tác giả; không báo (Q-beh-F11-11 chỉ dùng làm ngữ cảnh cho F01).
- Ngân sách NFR-211, NFR-212 (2.000 ms và 1.000 ms): có điểm bắt đầu / kết thúc trong T-SEQ (ví dụ mũi tên 2.1.5 của LD_ReportSummary_UC_001_SQ_008, mũi tên 1.1.4 của LD_ReportHistory_UC_001_SQ_007); giá trị đo thuộc kiểm thử, không đo được ở mức thiết kế.
- Hạn chế của công cụ: 44 dòng `ARW-` là sai báo (một Note chứa hai `Output:` làm công cụ ghép "Output: Output: ReportViewModel"; ví dụ LD_ReportSummary_UC_001_SQ_001 mũi tên 2.1.5), đã kết luận "Khớp (sai báo của công cụ)" ở DD-04 sau khi đối chiếu SAD; công cụ không có kiểm tra `ref` không giới hạn step (F04 là kiểm tay).
