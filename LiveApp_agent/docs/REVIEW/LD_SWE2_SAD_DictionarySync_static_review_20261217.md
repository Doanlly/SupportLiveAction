# Static Design Review — LD_SWE2_SAD_DictionarySync.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_DictionarySync.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_DictionarySync_SRS.md (version 0.2; SAD 1.4 ghi 0.1, chỉ lệch chữ) |
| QA Log | ../../docs/SWE.2/QA/DictionarySync_QA_Log.md (40 assumptions A-F12-101..140, 7 Q-… còn Open: Q-spec-F12-15, Q-spec-F12-16, Q-spec-F12-17, Q-if-F12-02, Q-if-F12-03, Q-beh-F12-11, Q-beh-F12-12) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_DictionarySync/static/ |
| Date | 2026-12-17 |
| Phạm vi | Chỉ static (Step 0..5). Dynamic do lượt review khác làm. |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 1 | 0 | 0 | 2 |
| Medium | 3 | 1 | 1 | 1 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 4 | 2 | 1 | 1 | 8 |

Phần cấu trúc của DictionarySync chắc: 27 block khớp registry (DT-08), 35 quan hệ 2.1 khớp 2.3 và 2.2.2 (DT-12), 48 dòng 2.4 đều có Origin và `A-nnn` có thật trong QA Log hoặc SharedPorts_QA_Log, các dòng SP-07, SP-02, SP-18, SP-26 trùng shared_ports.md từng ký tự (DT-02, DT-13), 5 dòng `ANDROID` đã đối chiếu API thật và đều chắc, quyền Android chỉ cần `INTERNET` và SAD đã khai (DT-11). Các ô "Cấm" của ST-B4 gặp ở Presentation và Flow của `LiveActivityGate` đều có quyết định đóng (A-SP-24, A-SP-02, cổng SP-07).

Hai điểm nặng nhất: (1) `DictionarySyncManager` gọi `WorkManager.enqueueUniqueWork(..., REPLACE, ...)` ở đầu mỗi lần kiểm tra, kể cả khi lần kiểm tra đó do chính `DictSyncWorker` chạy; `REPLACE` hủy work cùng tên đang chạy nên kiểm tra theo chu kỳ 24 giờ có thể bị cắt trước khi gọi `dict-delta` (F01, độ chắc của API cao, phần phụ thuộc cách hiện thực nên để Confirm); (2) kiểu dữ liệu của câu bắt buộc không có `platform`, trong khi SRS của F12 và SAD của F05 đều cần, nên một câu bắt buộc riêng một nền tảng không thể đi từ Studio xuống app đúng nền tảng (F02). Phần còn lại là sai lệch bên gọi so với các SAD khác (F03), kho log trùng với cổng log chung (F04), hai điểm thiết kế cần chủ dự án quyết (F05, F08), thứ tự sẵn sàng của kho lúc khởi động (F06) và một ô "Cấm" ST-B4 theo nghĩa đen (F07).

Cross-check với SAD của F01, F02, F04, F05, F08, F09, F10, F11 và QA Log của F02 chỉ dùng cho SD-H7 và danh sách bên gọi (F03), không dùng để đánh giá chính các SAD đó.

## A.1 Xác định đủ block

Các dòng đã xét: BLK-01 .. BLK-36, DEP-01 .. DEP-11 (DT-05), PLT-01 .. PLT-07 (DT-06), TRG-01 .. TRG-12, CND-01 .. CND-13 (DT-07). 27 block của 2.1 đều xuất hiện ở 2.2 (hoặc 2.2.2) và 2.3; ở 3.1 có 22 block, năm bên dùng ngoài function (LiveViewModel, OnboardingViewModel, ProductViewModel, MyDataViewModel, PreCheckService) chỉ có ở 2.x vì SRS của F12 không có scenario cho chúng (SAD ghi "appears in no sequence of this SAD"). Không thiếu block Platform (WorkManager, DataStore, AssetManager đủ) và không có block `PLT-` thừa. Function không có màn hình (A-F12-132): đúng với SRS (không có chỉ báo đồng bộ trên UI). `TRG-12` (`DictSyncTrigger.MANUAL`) không có bên gọi, đã nằm trong Q-if-F12-02 (Open, Low) nên không là finding.

Một finding ở nhóm này (F03): danh sách bên gọi / bên dùng của `DictionaryStore` và `DictionarySyncManager` lệch với SAD thật của F02, F04, F08, F09, F10, F11, thiếu các bên giữ bản chụp trong LIVE (BLK-29 .. BLK-36 là các block mà SAD của function khác cho thấy là bên đọc thật; BLK-28 TechLogStore thuộc finding F04).

### F03 — Danh sách bên gọi / bên dùng của DictionaryStore và sync lệch với SAD thật của các function khác

Dữ liệu: BLK-01, BLK-02, BLK-04, BLK-08, BLK-16, BLK-29, BLK-30, BLK-31, BLK-32, BLK-33, BLK-34, BLK-35, BLK-36, REL-01, REL-22, REL-23, REL-24, REL-25, REL-33, REL-34, IF-01, IF-02, IF-03, IF-04, IF-47, IFC-01, IFC-02, IFC-03, IFC-04, IFC-47, IFC-50, IFC-55, NEED-03, NEED-13, NEED-16, NEED-18, TRG-05, MAP-0108, MAP-0114, MAP-0225, MAP-0230

```text
Severity: Medium
Type: Defect
Description: [ST-A7] [ST-B6] Cột Consumer của 2.4 và các dòng 2.1 / 2.2.2 / 2.3 chép bên gọi từ cột Consumers của shared_ports (vốn chỉ tham khảo, quy tắc 0) và không khớp bên gọi thật trong SAD của các function khác; một trong số đó tạo vòng Gradle.
  Chi tiết:
  (1) `ReportRepository` (CMP-CORE-RPT, module `core`) gọi `DictionaryStore.entry`: 2.1 R-25 (L172), 2.2.2 #5 (L361), 2.3 #25 (L405), 2.4 #3 (L423) và T-SEQ LD_DictSync_UC_001_SQ_004 bước 3 (L807). SAD F11 dùng `ReportViewBuilder` (CMP-UI-RPT-VIEW, module `ui`) cho đúng lời gọi này (F11 R-22, 2.4 #22) và `ReportRepository` của F11 không gọi dict-store. A-SP-26 cho `dict-store` → `core` và cấm `core` gọi lên module khác; chính F12 dùng quy tắc này ở A-F12-138 để đổi bên gọi `cacheSizeBytes` từ `LocalDataManager` sang `MyDataViewModel`. Giữ R-25 là vòng Gradle `core` ↔ `dict-store`.
  (2) `SetupViewModel` (R-01, R-22, R-33; 2.2.2 #1; 2.4 #1, #2, #4; sequence LD_DictSync_UC_002_SQ_004 bước 1): SAD F02 không có ViewModel nào gọi từ điển; `SessionRulesLoader` đọc `snapshot` (F02 R-33, 2.4 #80), `SessionEditor` đọc `categories` (R-12, 2.4 #92, A-F02-153), `ProductEditor` đọc `categories` (R-83), và A-F02-145 ghi "Không gọi đồng bộ từ điển (`DictionarySyncManager.sync`) khi tạo hoặc nhân bản phiên". `SetupViewModel` trong SAD F10 chỉ là ViewModel của S03 cho "Tiếp tục phiên". Hệ quả: `sync(SESSION_SETUP)` không có bên gọi; nhánh `Skipped(THROTTLED)` 15 phút (A-F12-134) và LD_DictSync_UC_002_SQ_004 không có tác nhân. SRS LD_DictSync_UC_002_SC_ALTERNATE_003 chỉ đòi ghi số phiên bản chứ không đòi gọi đồng bộ khi tạo phiên.
  (3) Các dòng còn lại của cột Consumer: `activeVersion` liệt kê SetupViewModel, LiveViewModel, PreCheckService nhưng SAD F10 (2.4 #111) dùng PreLiveViewModel và LiveEngine, SAD F04 (2.4 #28) dùng RuleIndexHolder; `snapshot` liệt kê SetupViewModel, PreCheckService nhưng bên đọc thật là SessionRulesLoader (F02), RuleIndexHolder (F04 #27), GuardianEngine (F08 #34), DirectorClock (F09 #37); `categories` liệt kê ProductViewModel nhưng SAD F02 gọi từ ProductEditor; cột Consumer của #4 không có `System` (lời gọi `sync(APP_START)` ở LD_DictSync_UC_001_SQ_001 bước 2).
  (4) 2.2.2 và 2.3 không có GuardianEngine, DirectorClock, RuleIndexHolder, SessionRulesLoader, SessionEditor, ProductEditor, ReportViewBuilder, PreLiveViewModel; hai bên đầu tiên giữ bản chụp trong LIVE, đúng là lý do tồn tại của cổng `isLive` (2.2.2 #4 chỉ nhắc PreCheckService).
  Vị trí: 2.1 R-01, R-22..R-25, R-32..R-35 (L148, L169-172, L179-182); 2.2.2 #1, #2, #5, #18 (L357-374); 2.3 #1, #22-#25, #33-#34 (L381, L402-405, L413-414); 2.4 #1-#4, #47 (L421-424, L467); LD_DictSync_UC_002_SQ_004 (L1193-1210); LD_DictSync_UC_001_SQ_004 (L775-810).
  Bằng chứng: SAD F11 R-22 và 2.4 #22; SAD F02 R-12, R-33, R-83, 2.4 #80, #92, A-F02-145, A-F02-153 và Q-if-F02-01 (Closed, "cột Consumers chỉ mang tính tham khảo"); SAD F10 2.4 #111; SAD F04 2.4 #27-#29; SAD F08 2.4 #34; SAD F09 2.4 #37; A-SP-26; A-F12-138. Q-if-F12-03 (Open, Low) chỉ nói cột Consumers của SP-07 `sync` ghi `AppStart`, không nhắc các sai lệch trên.
  Hậu quả runtime: người hiện thực theo F12 sẽ nối `ReportRepository` vào `DictionaryStore` (Gradle báo vòng hoặc phải đảo phụ thuộc), tìm một `SetupViewModel` gọi `sync(SESSION_SETUP)` mà không tồn tại, và không đưa GuardianEngine / DirectorClock vào kế hoạch kiểm thử bản chụp trong LIVE. Trigger `SESSION_SETUP` không bao giờ chạy.
Suggestion: Sửa cột Consumer và 2.1 / 2.2.2 / 2.3 theo bên gọi thật nêu trên (ghi nguồn SAD của F02, F04, F08, F09, F10, F11, như F02 đã làm ở Q-if-F02-01); bỏ hoặc đổi R-25 sang ReportViewBuilder và đưa nó vào RELATED; với `sync(SESSION_SETUP)` hỏi điều phối / F02: hoặc F02 gọi (và sửa A-F02-145) hoặc bỏ trigger này cùng nhánh 15 phút. Thêm GuardianEngine, DirectorClock, RuleIndexHolder vào RELATED hoặc ghi một dòng ở 2.2.2 rằng bên đọc `snapshot` trong LIVE là các engine này.
```

## A.2 Đúng chức năng nhiệm vụ

Các dòng đã xét: RSP-01 .. RSP-21 (DT-09), STA-01 .. STA-14 (DT-10). Phần còn lại của trách nhiệm đều ở đúng layer và đúng owner: `DictionaryStore` giữ từ điển cục bộ và snapshot, `DictionarySyncManager` quyết định cổng (live, mạng, đến hạn, 15 phút, single-flight), `DictDeltaClient` chỉ gọi HTTPS và map lỗi, `DictSyncStateStore` giữ mốc giờ và cờ chờ bền, `DictSyncWorker` chỉ gọi `sync(TIMER_24H)`, `DictionaryVerifier` thuần Kotlin, phía server tách review và publish thành hai hàm RPC (A-F12-120), RLS cho admin (A-F12-118). Khe vài ms giữa lần đọc `isLive` cuối và giao dịch Room đã là Q-beh-F12-12 (Open) và việc không thử lại đã là Q-beh-F12-11 (Open), nên không báo lại.

### F04 — Kho log kỹ thuật riêng (`DictSyncLog`, `dict_sync_log`) trùng với cổng log chung `TechLogStore`

Dữ liệu: BLK-14, BLK-28, REL-13, REL-20, REL-21, IF-19, IF-20, IF-26, IF-27, IFC-19, IFC-20, IFC-26, IFC-27, IFC-53, NEED-14, RSP-11, STA-13, MAP-0002, MAP-0004, MAP-0145, MAP-0146, MAP-0179, MAP-0180

```text
Severity: Medium
Type: Defect
Description: [ST-A12] [ST-A10] F12 tự dựng một kho log kỹ thuật (component `DictSyncLog`, bảng Room `dict_sync_log`, bước dọn 30 ngày ở INIT) trong khi A-SP-32 đã chọn `TechLogStore.append(source, message)` của F01 làm cổng log chung và loại phương án "Mỗi Function tự có kho log".
  Chi tiết: 2.1 CMP-SYNC-DCS-LOG, R-13, R-20, R-21; 2.4 #19 `DictDao.insertLog`, #20 `deleteLogsBefore`, #26 `DictSyncLog.record`, #27 `purgeExpired`; LD_DictionarySync_INIT_SQ_001 bước 1.1; A-F12-106 (liệt kê phương án khác là `Log.e` và telemetry) và A-F12-133 (giữ tối đa 20 mục trong bộ nhớ khi bảng không ghi được). `TechLogStore` không xuất hiện ở bất kỳ mục nào của 2.1 .. 2.4 hay QA Log F12. Nội dung mỗi dòng của F12 chỉ là sự kiện (`CHECKSUM_MISMATCH`, `APPLY_FAILED`) và `dictVersion`, biểu diễn được bằng `source` và `message`. Module `sync` được phụ thuộc `core` (A-SP-26) nên có quyền gọi.
  Vị trí: 2.1 L129 (CMP-SYNC-DCS-LOG), L125 (CMP-DICT-DCS-DAO), L160, L167-168 (R-13, R-20, R-21); 2.4 #19, #20, #26, #27 (L439-440, L446-447); INIT bước 1.1 (L567-570); A-F12-106, A-F12-133 (QA Log F12).
  Bằng chứng: A-SP-32 và shared_ports SP-20 (`suspend TechLogStore.append(source: String, message: String): Unit`, `CMP-CORE-ACC-TECHLOG`); SAD F04 R-19 và 2.2.2 #8 dùng cổng này; SAD F01 giữ bảng `tech_logs` 30 ngày (SRS 7.2); SRS LD_DictSync_UC_001_SC_EXCEPTION_001 và LD_DictSync_UC_001_SC_EXCEPTION_003 chỉ đòi "một mục nhật ký kỹ thuật giữ 30 ngày".
  Hậu quả runtime: hai bảng log 30 ngày với hai đường dọn khác nhau; các chức năng xuất / xóa dữ liệu cục bộ của F01 chỉ biết `tech_logs`, không biết `dict_sync_log`; thêm một component, bốn interface và một bảng Room phải bảo trì và kiểm thử chỉ để ghi hai loại sự kiện.
Suggestion: Thay `DictSyncLog` bằng gọi `TechLogStore.append("dictsync", "<EVENT> v<dictVersion>")` (thêm TechLogStore vào RELATED, bỏ CMP-SYNC-DCS-LOG, #19, #20, #26, #27, bảng `dict_sync_log` và bước dọn ở INIT; chuyển A-F12-133 sang F01 nếu cần). Nếu có lý do giữ kho riêng thì ghi một quyết định ngoại lệ với A-SP-32 vào QA Log.
```

### F05 — "Phiên đã tạo giữ bản cũ" chỉ được bảo đảm ở bản ghi phiên, không ở luật mà phiên chạy

Dữ liệu: NEED-13, RSP-13, RSP-14, STA-09, STA-10, PAIR-08, TRN-07, IF-01, IFC-01, IFC-52, MAP-0225, MAP-0226, MAP-0230, MAP-0231

```text
Severity: Medium
Type: Question
Description: [ST-A13] SRS đòi phiên đã tạo giữ `dict_version` cũ và không phiên nào đổi `dict_version` sau khi tạo; SAD chỉ bảo đảm con số trên bản ghi phiên của F02, còn luật mà phiên chạy lấy từ `snapshot()` của bản đang hiệu lực.
  Chi tiết: SRS LD_DictSync_UC_002_SC_ALTERNATE_003: Acceptance Criteria 2 và 3 ("the session created earlier shall keep live_sessions.dict_version = 12", "no session shall change its live_sessions.dict_version after it was created"), Business Rule ("phiên vừa kết thúc giữ dict_version của nó") và Technical Feasibility "UNKNOWN" (thời điểm gắn `dict_version` thuộc F02 và F10). SAD: `DictionaryStore.snapshot()` (2.4 #1) không có tham số phiên bản nên luôn trả bản đang hiệu lực; F02 ghim `dictVersion` ở mọi lần lưu (SAD F02 2.4 #38, #39: "written on the session at every save"); F10 ghi `dict_version` của lần chạy bằng `CheckpointStore.markStarted` từ `activeVersion()` lúc bắt đầu (A-F12-140, A-SP-27, bảng `live_runs`). Sequence LD_DictSync_UC_002_SQ_004 chỉ cho thấy F02 ghim số 14 cho phiên mới và ghi chú phiên trước "giữ 12". Với một phiên READY tạo ở v12 rồi từ điển lên v14: PreCheck nạp chỉ mục khi mở S07 (A-SP-12) và GuardianEngine đọc snapshot khi arm đều lấy v14, `live_runs.dictVersion` = 14, còn bản ghi F02 vẫn 12 cho đến lần sửa kế (khi đó F02 ghim 14). Ngoài ra 2.2.2 #4 và LD_DictSync_UC_002_SQ_001 ghi rằng chỉ mục của PreCheckService bảo vệ phiên đang chạy, trong khi GuardianEngine và DirectorClock tự đọc snapshot; bảo vệ thực tế chỉ là cổng `isLive` (không áp dụng khi đang live), đủ cho "không đổi giữa phiên" nhưng không phải "phiên giữ bản cũ".
  Vị trí: 2.4 #1 (L421); 2.2.2 #4 (L360); §1.2 (L64); LD_DictSync_UC_002_SQ_004 (L1193-1210); QA Log F12 A-F12-135, A-F12-140, Q-if-F12-01 (Closed).
  Bằng chứng: SRS LD_DictSync_UC_002_SC_ALTERNATE_003 (L671-L704); SRS Q16 (A-F12-016, Q-beh-F12-08, mức SWE.1, chưa xác nhận); SAD F02 2.4 #38-#39; SAD F10 `LiveRun` / `LiveRunEntity` (L1348, L1354); A-SP-27; A-SP-12.
  Hậu quả runtime: nếu chủ dự án muốn phiên chạy đúng luật đã ghim thì phiên cũ vẫn dùng luật mới (câu bị gỡ ở v14 vẫn được cảnh báo hay câu mới của v14 chặn đoạn người dùng đã soạn ở v12) và con số 12 trên bản ghi sai với luật đã dùng; nếu chỉ cần bản ghi thì AC 3 đúng ở cột của F02 nhưng cột `live_runs.dictVersion` của F10 đổi sang 14 mà SRS chỉ có một cột `live_sessions.dict_version`.
Suggestion: Nhờ chủ dự án / điều phối chọn một nghĩa và ghi vào QA Log (Q-beh-F12-nn): (a) "chỉ bản ghi": sửa Business Rule và AC của SRS thành "phiên chạy bằng bản đang hiệu lực lúc arm; số ghi trên phiên là bản lúc tạo"; hoặc (b) "luật theo bản ghim": thêm `DictionaryStore.snapshot(version: Int)` (khả thi vì hàng đã gỡ vẫn giữ `version_added` và `version_removed`, và A-F12-116 đã tính hiệu lực theo bản V) để F02, F04, F08, F09 dùng số đã ghim. Giữ nguyên nếu (a) được chấp nhận.
```

## B. Quan hệ

Các dòng đã xét: REL-01 .. REL-35, PAIR-01 .. PAIR-08, INIT-01 .. INIT-06 (DT-12). 2.1 R-01..R-35 khớp 2.3 #1..#35 về From / To (script, 0 lệch). Ba nhóm quan hệ rơi vào ô "Cấm" của ST-B4 nhưng đã có quyết định đóng: Presentation đọc port repository (REL-32 .. REL-35, A-SP-24, module `ui` theo A-F12-138), Presentation gọi `sync` (REL-01, cổng chung SP-07) và `LiveActivityGate` do Domain phát cho Data thu (REL-05, A-SP-02). Quan hệ Data → Domain `REL-10` xem F07. REL-06 ghi loại "Service Dependency" cho một StateFlow, chỉ là nhãn, không phải finding.

### F01 — `enqueueUniqueWork(..., REPLACE, ...)` gọi từ trong `DictSyncWorker` hủy chính work đang chạy

Dữ liệu: BLK-11, BLK-15, BLK-20, REL-02, REL-04, PAIR-04, STA-07, STA-08, NEED-05, RSP-05, RSP-12, IF-29, IF-30, IFC-29, IFC-30, MAP-0046, MAP-0047, MAP-0055, MAP-0059

```text
Severity: Serious
Type: Confirm
Description: [ST-B5] [ST-C1] Manager đặt lại chuỗi 24 giờ bằng `enqueueUniqueWork(name, REPLACE, ...)` ở bước ngay sau `markCheckStarted` của mọi lần kiểm tra, kể cả lần kiểm tra TIMER_24H do `DictSyncWorker.doWork` gọi; `ExistingWorkPolicy.REPLACE` hủy work cùng tên chưa hoàn tất, gồm cả work đang chạy, nên work đang gọi có thể bị hủy trước khi gọi `dict-delta`.
  Chi tiết: A-F12-108 ("mỗi lần bắt đầu kiểm tra manager gọi `WorkManager.enqueueUniqueWork(name, REPLACE, ...)`; lúc khởi động dùng KEEP"); 2.4 #30 ("REPLACE renews the 24-hour chain"); 3.3 hàng "WorkManager worker" ("unique work, REPLACE" và "The same single-flight job"). Trong LD_DictSync_UC_001_SQ_002 (LD_DictSync_UC_001_SC_ALTERNATE_001): `doWork` gọi `sync(TIMER_24H)` (bước 1.1), `markCheckStarted` (1.1.9), rồi `enqueueUniqueWork(REPLACE)` (1.1.10) trước khi `fetchDelta`, verify và apply (1.1.11). `DictSyncWorker` là `CoroutineWorker` gọi thẳng `sync` (2.2.1.8); SAD không nói job single-flight của manager chạy trong scope nào. Nếu job nằm trong coroutine của `doWork`, REPLACE hủy work đang chạy, coroutine nhận `CancellationException` ở điểm treo kế tiếp (HTTP trên IO) và lần kiểm tra dừng ở đó; work mới 24 giờ vẫn được xếp nên chuỗi tiếp tục nhưng lần kiểm tra theo giờ nào cũng bị cắt. Nếu job nằm trong scope riêng của manager thì không hỏng nhưng khi đó `doWork` trả `Result.success()` sớm trong khi check còn chạy, và SAD cũng chưa nói như vậy.
  Vị trí: 2.3 #4 (L384); 2.4 #30 (L450); INIT bước 1.5 (L584, KEEP đúng); LD_DictSync_UC_001_SQ_001 bước 2.7 (L638); LD_DictSync_UC_001_SQ_002 bước 1.1.9-1.1.10 (L698-699); 3.3 (L1858); 2.2.1.8 (L334-349); A-F12-108.
  Bằng chứng: Android WorkManager `ExistingWorkPolicy.REPLACE`: huỷ và xóa work chưa hoàn tất cùng tên rồi chèn work mới; work đang RUNNING cũng là chưa hoàn tất (chắc); `CoroutineWorker` hủy coroutine của `doWork` khi work bị dừng (chắc). Điều không chắc là cách hiện thực scope của job single-flight (SAD không nêu); mức chắc tổng thể khoảng 85-90 phần trăm.
  Hậu quả runtime: kiểm tra theo chu kỳ 24 giờ (LD_DictSync_UC_001_SC_ALTERNATE_001) có thể không bao giờ áp dụng delta; từ điển chỉ cập nhật ở khởi động nguội (APP_START) và sau phiên (POST_LIVE, chạy từ collector của manager nên không bị ảnh hưởng). Trên máy để app chạy nhiều ngày, bản từ điển đứng yên đến lần khởi động sau.
Suggestion: Không gọi REPLACE từ đường chạy của worker: ở TIMER_24H đặt lịch lần kế tiếp sau khi `sync` trả kết quả (cuối `doWork`) hoặc dùng tên work riêng cho mỗi mắt xích, và chỉ dùng REPLACE ở APP_START / POST_LIVE; đồng thời ghi rõ trong 3.3 job single-flight chạy trong scope nào (scope của manager hay coroutine của worker). Nếu tác giả đã chủ ý scope riêng thì chỉ cần ghi câu đó, không đổi thiết kế.
```

### F06 — Thứ tự sẵn sàng của kho khi khởi động: `start()` không suspend, `sync(APP_START)` và các bên đọc không chờ `initialize()`

Dữ liệu: INIT-01, INIT-02, INIT-03, INIT-04, PAIR-07, CND-13, RSP-01, RSP-02, STA-04, IF-11, IF-28, IF-47, IFC-11, IFC-28, IFC-47, IFC-51, MAP-0001, MAP-0006, MAP-0007, MAP-0020, MAP-0114

```text
Severity: Medium
Type: Confirm
Description: [ST-B6] [ST-B5] SAD không nói `DictionarySyncManager.start()` (không suspend) chạy `initialize()` ở đâu và ai chờ nó xong; `sync(APP_START)` và các bên đọc `snapshot`, `categories`, `activeVersion` được viết như thể kho đã sẵn sàng.
  Chi tiết: 2.4 #28 `start(): Unit` (non-suspend) "called once from the application class; main-safe" (L567); INIT bước 1.1-1.5 gọi `purgeExpired`, `initialize` (đọc `dict_meta`, mở asset, parse bản nền, ghi Room một giao dịch lần đầu), đăng ký hai collector, enqueue KEEP, nhưng không có điểm "đã sẵn sàng". LD_DictSync_UC_001_SQ_001 bước 1 chỉ `ref [LD_DictionarySync_INIT_SQ_001]` rồi bước 2 `System` gọi `sync(APP_START)`, đọc `activeVersion` làm `sinceVersion` (bước 2.4). `categories()` (#47) không suspend, "không I/O", và 2.4.1 nói "never empty because the baseline holds rows" (L519). `activeVersion()` là StateFlow không nêu giá trị đầu. `snapshot()` (#1) là suspend nhưng không nêu chờ hay đọc Room khi bộ nhớ chưa có.
  Hai cách hiện thực đều có vấn đề: (a) `start()` chặn Main tới khi parse bản nền và ghi Room lần đầu (hàng trăm tới 5.000 dòng, A-F12-125 chưa đo) gây chậm khởi động hoặc ANR; (b) chạy nền thì bên đọc đầu tiên (OnboardingViewModel ở bước 3, SessionEditor, RuleIndexHolder) có thể chạy trước `initialize()` xong và nhận danh sách ngành rỗng hoặc phiên bản mặc định, còn `sync(APP_START)` có thể gửi `sinceVersion` sai (ví dụ 0) trong lúc bản nền đang được ghi, hai đường ghi (seed và `applyDelta`) chạy chồng.
  Vị trí: 2.4 #1, #2, #28, #47 (L421-422, L448, L467); LD_DictionarySync_INIT_SQ_001 (L565-585); LD_DictSync_UC_001_SQ_001 bước 1-2.4 (L629-636); 2.4.1 (L519); LD_DictSync_UC_001_SQ_005 bước 5 (L825).
  Bằng chứng: SRS LD_DictSync_UC_001_SC_ALTERNATE_004 ("bản nền ... available to session creation" ở lần chạy đầu không mạng); QA Log F12 A-F12-107, A-F12-121, A-F12-125; SAD F01 R-131 (OnboardingViewModel đọc `categories` ở S01); ST-B6 (mỗi quan hệ có thứ tự sẵn sàng hoặc cách xử lý khi chưa sẵn sàng).
  Hậu quả runtime: xác suất thấp (người dùng mới thường mất vài giây mới tới bước chọn ngành) nhưng xảy ra đúng ở lần chạy đầu, lúc không mạng và bản nền là nguồn duy nhất; kết quả là ô chọn ngành rỗng hoặc phiên đầu tiên được ghim phiên bản mặc định.
Suggestion: Ghi ở INIT: `start()` mở coroutine trên scope ứng dụng với `AppDispatchers.io` và `initialize()` hoàn tất trước khi đăng ký collector và trước `sync(APP_START)` (hoặc `sync` tự chờ); cho `DictionaryStore` một tín hiệu sẵn sàng (`ready: StateFlow<Boolean>` hoặc `suspend awaitReady()`), `snapshot()` và `entry()` chờ tín hiệu, `categories()` đổi sang suspend hoặc trả danh sách của bản nền khi chưa sẵn sàng, nêu giá trị đầu của `activeVersion()`. Nếu tác giả đã định một trong các cách trên thì chỉ cần ghi lại vào SAD.
```

### F07 — `DictionarySyncManager` (Data) gọi hàm `DictionaryVerifier.verify` (Domain): ô "Cấm" của ST-B4

Dữ liệu: BLK-06, BLK-11, REL-10, RSP-07, IF-21, IFC-21, MAP-0035, MAP-0036

```text
Severity: Medium
Type: Request
Description: [ST-B4] 2.3 #10 ghi quan hệ "UseCase Dependency, Data to Domain": manager ở tầng Data gọi trực tiếp một hàm của component tầng Domain, ô "Data → Domain: chỉ cài port của Domain hoặc phát Flow mà Domain thu; không gọi method Domain" (D2).
  Chi tiết: `DictionaryVerifier` (CMP-DICT-DCS-VERIFY, layer Domain, hàm thuần) chỉ có một bên gọi là `DictionarySyncManager` (Data) và nằm cùng module `dict-store` với `DictionaryStore`; layer Domain ở đây chỉ để biểu thị "thuần Kotlin, không Android", không có Domain nào dùng nó. Mẫu "Data to Domain" cũng xuất hiện ở nhiều SAD khác (F10 11 dòng, F13 8 dòng, F02 5 dòng), chưa có quyết định chung trong SharedPorts_QA_Log cho mẫu này.
  Vị trí: 2.1 R-10 (L157); 2.3 #10 (L390); 2.4 #21 (L441); 2.2.1.3 (L230-248).
  Bằng chứng: ST-B4 hàng "Data → Domain"; registry_additions/DictionarySync.md (layer Domain của CMP-DICT-DCS-VERIFY); A-F12-103.
  Hậu quả runtime: không có lỗi chạy; chỉ là một dòng literal vi phạm ma trận phân tầng mà người hiện thực hoặc công cụ kiểm kiến trúc (nếu có) sẽ báo.
Suggestion: Chọn một trong hai: đổi Layer của `DictionaryVerifier` thành Data (helper thuần trong `dict-store`, vẫn không Android) và đổi nhãn R-10 thành Service Dependency; hoặc để nguyên và đề nghị điều phối ghi một ngoại lệ chung cho "hàm thuần Domain được Data gọi" vào SharedPorts_QA_Log, vì mẫu này có ở nhiều SAD.
```

## C. Interface

Các dòng đã xét: IFC-01 .. IFC-55 (DT-13), IF-01 .. IF-48 (DT-02). 48 dòng 2.4: 5 `ANDROID` (#29 .. #33), 3 `EF-CONTRACT` (#5, #45, #46), 40 `DESIGNED`; mọi `A-F12-nnn` và `A-SP-nn` có trong QA Log tương ứng và nội dung dòng QA nhắc đúng interface; các dòng #1 .. #4, #6 .. #10, #47, #48 trùng shared_ports.md; `DataStore.data` là thuộc tính nhưng SAD ghi `data()` và đã giải thích ở A-F12-109. Năm dòng `ANDROID` đều đúng API thật (xem DT-02). Hợp đồng `dict-delta` ghi lỗi 400, 429, 5xx trong khi client và SRS có 401 (LD_DictSync_UC_001_SC_EXCEPTION_002): 401 do tầng gateway / `apikey`, ghi chú ở DT-13, không finding riêng. Hai finding dưới đây ở dữ liệu hợp đồng.

### F02 — Kiểu dữ liệu câu bắt buộc không có `platform` dù SRS và SAD F05 cần

Dữ liệu: BLK-09, BLK-24, BLK-25, BLK-26, RSP-15, RSP-17, NEED-20, IF-13, IF-16, IF-18, IF-21, IF-35, IF-39, IF-40, IFC-13, IFC-16, IFC-18, IFC-21, IFC-35, IFC-39, IFC-40, IFC-54, MAP-0258, MAP-0262, MAP-0263

```text
Severity: Serious
Type: Defect
Description: [ST-C2] [ST-A10] `MandatoryPhraseRow`, `MandatoryPhraseEntity`, `DictEntryRecord.row` (kiểu mandatory) và `DictDeltaPayload.mandatoryPhrases` không có trường `platform`, trong khi hàng `mandatory_phrases` của SRS F12 có cột `platform` và `MandatoryRule.platform` của F05 được điền từ snapshot để lọc câu bắt buộc theo nền tảng.
  Chi tiết: 2.4.1: `MandatoryPhraseRow | phraseId, phrase, category, trigger, intervalMin, sessionTypes, legalBasis, versionAdded, versionRemoved` (L482); `DictDeltaPayload`, `VerifiedDelta` (L480, L484) và `DictEntryRecord.row` (L490) dùng kiểu này. SRS F12: hàng mới của `mandatory_phrases` gồm `id, category, platform, phrase, legal_basis, trigger, interval_min` (SRS L772, L779). SAD F05: `MandatoryRule` có `platform: String` do F05 thêm (L331), resolver "filter mandatory phrases by platform and category" (L1910, L1934, SRS F05 L1396). Đoạn L519 của F12 mô tả `snapshot()` chép `platform` sang `RuleEntry` của câu cấm và đặt `MandatoryRule.sponsoredOnly`, nhưng không nói nguồn của `MandatoryRule.platform`. Bước 1.1.4 của LD_DictAdmin_UC_002_SQ_002 (L1440) kiểm trùng "cùng category và platform" cho câu bắt buộc, mà kiểu của `DictEntryRecord.row` không có trường để so. Văn bản chuẩn tắc của checksum (A-F12-116) dựa trên các trường của kiểu hàng nên checksum cũng không bao phủ `platform`.
  Vị trí: 2.4.1 (L480-L484, L490, L519); 2.4 #13, #16, #18, #21, #35, #39, #40; LD_DictAdmin_UC_002_SQ_002 bước 1.1.4 (L1440); A-F12-116, A-F12-129, A-F12-139.
  Bằng chứng: SRS F12 L772, L779 và `LD_DictAdmin_UC_001_SC_ALTERNATE_001` (câu bắt buộc lưu từ Studio); SAD F05 2.4.1 `MandatoryRule` (L331) và step lọc L1910, L1934; SRS F05 Source reference L1396 (BR-001: lọc theo platform và category); QA Log F12 không có mục nào nói câu bắt buộc không có `platform`.
  Hậu quả runtime: cột `platform` do Admin nhập không đi được xuống app; `snapshot()` không điền được `MandatoryRule.platform` (hoặc phải đặt mọi dòng là `all`), nên câu bắt buộc riêng một nền tảng áp cho mọi nền tảng. GuardianEngine, DirectorClock và PreCheck có thể nhắc hoặc chặn câu không thuộc nền tảng của phiên (cảnh báo sai trên tính năng pháp lý), và kiểm trùng phía server có thể hợp nhất nhầm hai câu cùng nội dung khác nền tảng.
Suggestion: Thêm `platform: String` vào `MandatoryPhraseRow` và `MandatoryPhraseEntity`, vào văn bản chuẩn tắc của checksum ở cả Kotlin và Postgres (A-F12-116) và ghi ở 2.4.1 rằng `snapshot()` chép `platform` sang `MandatoryRule.platform` cùng chỗ với `sponsoredOnly`. Nếu chủ ý chỉ cho phép câu bắt buộc dùng chung mọi nền tảng thì ghi quyết định đó vào QA Log và sửa SRS F12 và SAD F05 cho khớp.
```

### F08 — `DictPublishRequest` không có danh sách mục chọn nên nhánh (d) và (e) của LD_DictAdmin_UC_003_SC_EXCEPTION_001 không xảy ra được

Dữ liệu: NEED-21, TRG-08, RSP-18, STA-11, IF-42, IF-44, IF-46, IFC-42, IFC-44, IFC-46, IFC-49, MAP-0296, MAP-0298, MAP-0337, MAP-0339, MAP-0340

```text
Severity: Medium
Type: Defect
Description: [ST-C2] [ST-C4] Hàm phát hành đọc mọi mục REVIEWED thay vì tập mục Admin chọn, nhưng sequence từ chối vẫn có nhánh cho mục ở trạng thái draft và rejected, là các trạng thái mà `reviewedEntries()` không bao giờ trả.
  Chi tiết: SRS điều kiện 25 (L241): "the release is the set of entries the Admin selects to publish together"; LD_DictAdmin_UC_003_SC_EXCEPTION_001 có năm biến thể a..e, trong đó (d) mục draft và (e) mục rejected, và Acceptance Criteria 1: mỗi biến thể tạo 0 dòng `dict_versions` (L1240). SAD: `DictPublishRequest` chỉ có `removals` và `publishedBy` (2.4.1 L494); `DictServerDb.reviewedEntries()` "Read every entry in status reviewed (the release)" (2.4 #42, A-F12-113 "đọc mọi mục REVIEWED"); `DictRelease.entries` dựng từ đó (L495). LD_DictAdmin_UC_003_SQ_005 bước 1.1.2 đọc `reviewedEntries()` rồi bước 1.1.4.2 viết nhánh "else [(d, e) status draft or status rejected]: refuse ... only reviewed entries can be published" (L1830, L1834). Hai nhánh này không có đường vào trong thiết kế; mặt khác Admin không có cách giữ một mục REVIEWED lại cho lần phát hành sau.
  Vị trí: 2.4 #42, #44, #46 (L462, L464, L466); 2.4.1 DictPublishRequest, DictRelease (L494-495); LD_DictAdmin_UC_003_SQ_005 bước 1.1.2, 1.1.4.2 (L1830, L1834); A-F12-113 (QA Log F12).
  Bằng chứng: SRS L241, L1240; SM_DICTADMIN_ENTRY dòng 5 ("Admin phát hành bản mới ... mọi mục của bản phát hành đạt điều kiện nguồn và đã reviewed"); QA Log F12 A-F12-113, A-F12-130.
  Hậu quả runtime: bấm phát hành là công bố mọi mục đang REVIEWED, kể cả mục Admin còn muốn giữ; kiểm thử biến thể (d), (e) của SRS không thể thực hiện bằng interface hiện có; AC 1 chỉ đúng một cách rỗng.
Suggestion: Thêm `entries: List<DictEntryRef>` vào `DictPublishRequest` và để hàm đọc đúng các mục đó (cho phép nhánh d, e); hoặc nếu chủ ý "phát hành mọi mục reviewed" thì ghi thành câu hỏi Open với chủ dự án (SRS điều kiện 25 nói ngược lại), bỏ nhánh (d, e) khỏi LD_DictAdmin_UC_003_SQ_005 và chuyển hai biến thể đó về kiểm tra ở DictReviewFunction (mục chỉ vào trạng thái REVIEWED sau checklist).
```

## Không kiểm tra được

- Hành vi Supabase mà SAD tự ghi "chưa kiểm chứng" (A-F12-137): đọc ẩn danh qua `apikey` khi tắt xác minh JWT của hàm, giới hạn 10 yêu cầu mỗi phút mỗi IP đếm trong bộ nhớ của Edge Function (hàm không giữ trạng thái chắc chắn giữa các lần gọi; đã là Q-spec-F12-16, Open), `pg_advisory_xact_lock`, và việc SHA-256 chuẩn tắc ở Kotlin và Postgres cho cùng kết quả (A-F12-116, phụ thuộc bộ vector kiểm thử chưa chạy).
- Cách nối `DictSyncWorker` với Hilt (`@HiltWorker`, `WorkerFactory`) và scope của hai collector và của job single-flight trong `DictionarySyncManager`: SAD không ghi nên ST-A15 chỉ kiểm được tên, package, layer và Component ID.
- Giá trị đầu của `NetworkMonitor.isOnline` lúc khởi động nguội (thuộc F01 và core), cần cho thứ tự sẵn sàng ở F06.
- Hiệu năng và RAM của snapshot (A-F12-125: 2 MB, 11 MB, 12 phần trăm CPU đỉnh), SRS không có NFR-PERF cho function; chưa đo.
- Chín trong 16 sequence phía admin (LD_DictAdmin_UC_001_SQ_001, LD_DictAdmin_UC_001_SQ_004, LD_DictAdmin_UC_002_SQ_001 .. LD_DictAdmin_UC_002_SQ_004, LD_DictAdmin_UC_003_SQ_001, LD_DictAdmin_UC_003_SQ_004, LD_DictAdmin_UC_003_SQ_005) đọc theo từng message; các sequence admin còn lại chỉ đối chiếu ở mức interface và bảng (DT-03, DT-13) vì chạy hoàn toàn phía server.
- Độ chắc của F01 về hành vi `REPLACE` với work đang chạy: chắc về tài liệu API, chưa chạy thử trên thiết bị.
