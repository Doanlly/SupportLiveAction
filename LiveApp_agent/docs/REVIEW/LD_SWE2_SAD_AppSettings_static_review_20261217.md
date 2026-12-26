# Static Design Review — LD_SWE2_SAD_AppSettings.md

| Item | Value |
|---|---|
| SAD | ../SWE.2/LD_SWE2_SAD_AppSettings.md (version 1.0.1, 16-Dec-2026; Function = AppSettings, F14) |
| SRS | ../SWE.1/LD_SWE1_AppSettings_SRS.md (version 0.2) |
| QA Log | ../SWE.2/QA/AppSettings_QA_Log.md (55 assumptions A-F14-nnn, 14 Q-… còn Open) + ../SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47, đọc như một phần của QA Log) |
| Viewpoints | ../../AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_AppSettings/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 4 | 1 | 0 | 0 | 5 |
| Medium | 1 | 1 | 1 | 5 | 8 |
| Cosmetic | 0 | 0 | 0 | 1 | 1 |
| Tổng | 5 | 2 | 1 | 6 | 14 |

- Năm finding Serious. F01: bảng `personal_keywords` của F14 không có cột `dirty` / `deleted_at` nhưng SAD F01 xếp nó vào bảng đồng bộ và cho `countDirty`, `reassignOwnerless` chạy trên nó. F02: UI gọi thẳng Domain (`LiveDisplayStandards`) và Data (`awaitLoaded`). F03: vòng phụ thuộc Hilt qua `LiveActivityGate` (mẫu chung nhiều SAD). F04: `PersonalKeywordStore.current()` chia sẻ kiểu `WhileSubscribed` nên `.value` đọc ngoài collector là danh sách rỗng hoặc cũ, và không có hợp đồng "đã nạp" cho consumer. F05 (Confirm): `awaitLoaded` không có đường lỗi và cơ chế giữ khung hình đầu không được nêu.
- Tám finding Medium: không có cạnh S12 → S13 (F06, Question); F14 giao thêm việc cho `AppNavHost` ngoài A-SP-34 (F07); kiểm-rồi-ghi từ khóa riêng không nguyên tử và thiếu hàm đếm ở DAO (F08); các cổng của F14 (`LiveDisplayStandards`, `PureBlackTheme`, `PersonalKeywordStore.current`, `display`) lệch với Consumer ở SAD khác (F09); `AudioCuePlayer` thiếu tải mẫu / callback / giải phóng `SoundPool` (F10); tính khả thi Android: tạo lại activity, `SystemTheme` tự thiết kế, ngôn ngữ riêng từng app trên API 28–32 (F11, Confirm); hợp đồng ghi `AppSettingsStore.update` thiếu kiểm miền giá trị, Consumer `LocalDataManager` và hằng số mặc định (F12); `flashSchedule` dùng `Int` và chia nguyên nên 4 lần nháy rơi vào một cửa sổ 1 giây (F13).
- Kết quả cho các gợi ý của điều phối viên: (a) không có (thành phần `core` của F14 chỉ thu Flow của `core`); (b) có, F03; (c) không có; (d) có, F13; (e) có, F04 và F05; (f) có, F09; (g) không áp dụng (F14 không có kho nhật ký kỹ thuật); (h) có, F06.
- Mẫu chung nhiều SAD: F03 (vòng Hilt qua `LiveActivityGate`, cùng gốc với finding của BillingEntitlement) và F09 (Consumer của cổng chung không khớp giữa các SAD); đề nghị điều phối viên quyết một lần.

## A.1 Xác định đủ block

### F06 — S12 không có mục hay cạnh nào dẫn tới S13 (`plan`, "Nâng cấp Pro")

Dữ liệu: SCR-05, TRN-07

```text
Severity: Medium
Type: Question
Description: [ST-A1] S12 không có mục "Nâng cấp Pro" và không có cạnh ra route `plan` (S13); chưa rõ người dùng vào S13 từ Cài đặt bằng đường nào.
  Chi tiết: bảng mục S12 của SRS (L254–265, 8 mục) không có mục nâng cấp; SRS L243 ghi S13 thuộc BillingEntitlement (ngoài phạm vi F14). Ở SAD, `SettingsUiEffect.Navigate` chỉ được dùng cho `onboarding?replay=true` (2.4.1 L889; scenario `LD_AboutSupport_UC_001_SC_ALTERNATE_004`); 2.3 #8 (L705) chỉ nói "route of section 5 of the registry"; mục "Tài khoản" do F01 sở hữu chỉ có nhãn gói và các mục tài khoản (SAD F01 L160 và L442: email, gói, bốn mục hoặc chế độ khách, không có "Nâng cấp"). SAD F13 (LD_SWE2_SAD_BillingEntitlement.md) L112 mô tả S13 "Nâng cấp Pro" như màn riêng; route `plan` có trong bảng route ở registry mục 5 nhưng không SAD nào ghi cạnh S12 → S13. Đã tìm ở: 2.3 (cả hai chiều của mọi dòng có SettingsScreen, SettingsViewModel, AppNavHost), 2.4, 3.1, A-SP-34, QA Log F14 và SAD F01 / F13.
  Vị trí: 2.3 #8 (L705); 2.4.1 SettingsUiEffect (L889); SRS bảng mục S12 (L254–265).
  Bằng chứng: SRS §5.1 liệt kê S13 như một màn hình; SRS bảng mục S12; A-SP-34.
  Hậu quả runtime: nếu chủ dự án muốn người dùng Free nâng cấp từ Cài đặt thì không có điểm vào; nếu không muốn thì SRS / registry không ghi, người hiện thực có thể tự thêm nút ở S12 (ngoài thứ tự 8 mục đã chốt).
Suggestion: Hỏi chủ dự án / điều phối viên: S13 có điểm vào từ S12 không? Nếu có: thêm mục "Nâng cấp Pro" (hoặc nút ở mục "Tài khoản" của F01 phát `Navigate("plan", null)`) vào SRS bảng mục S12, vào `SettingsSectionPlanner` và thêm scenario; nếu không: ghi vào 2.3 / QA Log rằng S13 chỉ vào từ thông báo hạn mức (F13) để người hiện thực không thêm lối vào ngoài thiết kế.
```

## A.2 Đúng chức năng nhiệm vụ

### F01 — Bảng `personal_keywords` của F14 không có `dirty` / `deleted_at` nhưng SAD F01 coi là bảng đồng bộ

Dữ liệu: STA-06, RSP-19, IFC-42

```text
Severity: Serious
Type: Defect
Description: [ST-A13] F14 thiết kế `personal_keywords` không có `dirty`, `deleted_at`, trong khi SAD F01 coi bảng này là bảng đồng bộ đủ bốn cột chuẩn.
  Chi tiết: 2.4.1 PersonalKeywordEntity (L866) chỉ có id, ownerId, phrase, severity, createdAtMs, updatedAtMs, "no `dirty` and no `deleted_at`: the table is never synchronised" (A-F14-134). SAD F01 (LD_SWE2_SAD_AccountPrivacy.md) L1396 ghi mọi bảng người dùng có `owner_id`, `updated_at`, `deleted_at`, `dirty` (A-SP-20); L1397 đưa `personal_keywords` vào "Synced tables (the loop of a SyncEngine pass)" (A-F01-167) và để `dirtyRows` loại hàng của bảng này bằng lọc riêng (A-F01-153); L1400 `countOwnerless` và `countDirty` đếm các bảng đồng bộ; sequence của F01 (L4631, L4654–4655) còn giả định "1 row is dirty" cho `personal_keywords`. `UserTableDao` làm việc qua danh sách tên bảng hằng số, nên các truy vấn theo `dirty` / `deleted_at` chạy trên bảng không có hai cột đó. A-SP-20 và A-SP-40 (quyết định của điều phối) buộc mọi function sở hữu bảng đồng bộ giữ bốn cột chuẩn và để tên bảng trong danh sách hằng số của F01, còn Q-des-F01-07 đã đóng theo đó; QA Log F14 không nhắc A-SP-20 hay A-SP-40 (tìm: 0 kết quả). Hệ quả thêm: `reassignOwnerless` của F01 đổi chủ hàng của khách khi gộp (A-F01-153 ghi rõ hàng `personal_keywords` "vừa được chuyển sang tài khoản"), trái SRS `LD_PersonalKeywords_UC_001_SC_ALTERNATE_003` (tiêu chí 2: hai từ khóa của khách giữ nguyên, ẩn, hiện lại ở chế độ khách) và A-F14-134. Việc "chuyển hay ẩn" hàng của khách nằm trong Q-des-F14-01 (còn Open, tác giả đã chọn giả định "không chuyển") nên không nêu thành lỗi riêng; finding này chỉ về bốn cột chuẩn và danh sách bảng.
  Vị trí: 2.4.1 PersonalKeywordEntity (L866); 2.2.1.14 (L557–575); SAD F01 L1396–1400, L4631, L4654–4655.
  Bằng chứng: A-F14-134 (QA Log F14); A-SP-20, A-SP-40 (SharedPorts_QA_Log); A-F01-153, A-F01-167 (QA Log F01); SRS `LD_PersonalKeywords_UC_001_SC_ALTERNATE_003` tiêu chí 2, Q32 / A-F14-034 (việc chuyển hàng của khách do AccountPrivacy quyết định).
  Hậu quả runtime: truy vấn theo cột không tồn tại (`no such column: dirty`) làm hỏng lượt đồng bộ, hộp thoại gộp dữ liệu và cảnh báo khi đăng xuất; nếu người hiện thực tự thêm cột để vượt lỗi thì cũng phải tự quyết việc chuyển hàng của khách, vì hai SAD đang ghi hai cách khác nhau.
Suggestion: Theo A-SP-20 / A-SP-40 đã chốt, F14 thêm `deleted_at` và `dirty` vào PersonalKeywordEntity (cột có nhưng không dùng; xóa vật lý vẫn giữ) và ghi A-F14 mới nêu tên bảng nằm trong danh sách hằng số của F01. Nếu điều phối viên muốn giữ bảng không có cột đồng bộ thì phải đổi A-SP-40 và A-F01-167 (đặt `personal_keywords` vào một danh sách riêng ngoài `countDirty`, `countOwnerless`, `reassignOwnerless`, nhưng trong `rowsOf` và `deleteOwnedBy`). Đề nghị điều phối viên quyết một lần cho F01 và F14, kèm câu trả lời Q-des-F14-01 (chuyển hay ẩn hàng của khách).
```

### F07 — F14 giao thêm việc cho `AppNavHost` ngoài danh sách nhiệm vụ A-SP-34

Dữ liệu: RSP-25, INIT-12, REL-04, REL-07, REL-08, REL-30, PAIR-06, IFC-05, IFC-07, IFC-08, IFC-09, IFC-36

```text
Severity: Medium
Type: Request
Description: [ST-A10] F14 dựa vào `AppNavHost` để bọc `AppTheme`, chờ `awaitLoaded`, chạy `LiveWindowController` và thực hiện `Navigate`, nhưng A-SP-34 không giao các việc này.
  Chi tiết: A-SP-34 liệt kê năm nhiệm vụ của AppNavHost: `StartupService.startDestination()`, `MergeDialogHost`, route có tham số, chặn route `settings` khi `isLive`, `configChanges` cho `uiMode`; A-F14-154 chỉ lặp lại (a) chặn route, (b) `onboarding?replay=true`, (c) `configChanges`. F14 còn cần: bọc 12 màn bằng `AppThemeHost.AppTheme` (2.3 #4 L701, 2.4 #5 L779), gọi `AppSettingsStore.awaitLoaded` trước khung hình đầu (2.3 #30 L727, INIT #1.1 L1041, A-F14-112), `LiveWindowController.start()` ở lúc khởi động và `stop()` khi activity bị hủy (2.3 #7 L704; 2.4 #7, #8 L781–782; INIT #1.3, #4.1), và thực hiện `Navigate` của S12 (2.3 #8 L705; 2.4 #9 L783). Thứ tự giữa `StartupService.startDestination()` (A-SP-34 mục 1) và `awaitLoaded` cũng không được nêu. Registry mục 5 chỉ nói AppNavHost là Consumer của `theme()` và `locale()`.
  Vị trí: 2.3 #4, #7, #8, #30 (L701, L704, L705, L727); 2.4 #5, #7, #8 (L779, L781, L782); INIT #1.1, #1.3, #4.1 (L1041, L1067…); 2.1 AppNavHost (L157).
  Bằng chứng: A-SP-34 (SharedPorts_QA_Log); A-F14-112, A-F14-154 (QA Log F14); registry mục 5.
  Hậu quả runtime: người hiện thực module `app` làm theo A-SP-34 sẽ không gọi `awaitLoaded` hoặc `LiveWindowController.start()`; khi đó khung hình đầu dùng chủ đề mặc định rồi đổi (nháy), và độ sáng / hướng Live không bao giờ được áp.
Suggestion: Đề nghị điều phối viên thêm vào A-SP-34 (và registry mục 5) các nhiệm vụ: (6) bọc `AppTheme`, (7) chờ `awaitLoaded` rồi mới dựng màn (nêu thứ tự với `startDestination`), (8) start / stop `LiveWindowController`, (9) thực hiện `Navigate`. Ở F14, ghi một dòng trong 2.2.2 mục AppNavHost nêu đúng bốn việc này.
```

### F08 — PersonalKeywordEditor kiểm tra rồi ghi không nguyên tử, và DAO thiếu hàm đếm

Dữ liệu: RSP-18, REL-34, IFC-18, IFC-19, IFC-77

```text
Severity: Medium
Type: Request
Description: [ST-A11] Luật trùng và trần 100 từ khóa kiểm bằng cách đọc `current()` rồi `add`, không có ràng buộc ở bảng, nên hai lệnh sát nhau có thể cùng qua.
  Chi tiết: sequence `LD_PersonalKeywords_UC_001_SQ_001` (L3790): bước 3.1.1.1 đọc `PersonalKeywordStore.current()` (L3804) để kiểm trùng và trần, bước 3.1.1.2 kiểm, bước 3.1.1.2.1 `PersonalKeywordStore.add`. Bảng ở 2.4.1 (L866) không có ràng buộc duy nhất (owner, phrase không phân biệt hoa thường) và không có kiểm trần ở DAO. 2.2.1.15 (L591) ghi trách nhiệm "Counts the rows of one owner" nhưng 2.4 #41–#44 (L815–818) chỉ có `observe`, `insert`, `update`, `delete`. `Duplicate` và `CapReached` đã có trong `KeywordError` (L867) nên người hiện thực có chỗ báo lỗi.
  Vị trí: 3.1 `LD_PersonalKeywords_UC_001_SQ_001` (L3790, L3804–3806); 2.2.1.15 (L591); 2.4 #41–#44; 2.4.1 (L866).
  Bằng chứng: SRS `LD_PersonalKeywords_UC_001_SC_EXCEPTION_001` (trần 100, độ dài 1–50, trùng); Q-beh-F14-13.
  Hậu quả runtime: chạm "Lưu" hai lần liên tiếp trước khi lần đầu ghi xong có thể tạo hai hàng trùng hoặc vượt 100; không có hàm đếm nên người hiện thực đếm từ `current()` (có thể cũ, xem F04).
Suggestion: Chọn một: (a) `PersonalKeywordStore.add` tự kiểm trùng và trần trong một giao dịch Room (thêm `PersonalKeywordDao.count(ownerId)` và chỉ mục duy nhất trên (owner_id, phrase không phân biệt hoa thường)); `PersonalKeywordEditor` chỉ kiểm độ dài và rỗng; hoặc (b) giữ kiểm ở Editor nhưng chạy tuần tự bằng `Mutex` và thêm `count` vào 2.4. Sửa 2.2.1.15 hoặc 2.4 cho khớp nhau.
```

## B. Quan hệ

### F02 — UI gọi thẳng Domain và Data: AppThemeHost / AlertOverlay → LiveDisplayStandards, AppNavHost → AppSettingsStore.awaitLoaded

Dữ liệu: REL-11, REL-12, REL-30, IFC-12, IFC-13, IFC-36

```text
Severity: Serious
Type: Defect
Description: [ST-B4] Ba quan hệ đi từ UI thẳng xuống Domain hoặc Data mà không qua ViewModel, nằm ở ô "Cấm" của D2 và không có quyết định nào cho phép.
  Chi tiết: 2.3 #11 (L708) AppThemeHost (UI) → LiveDisplayStandards (Domain), Notes "UI to Domain"; 2.3 #12 (L709) AlertOverlay (UI) → LiveDisplayStandards, Notes "UI to Domain"; 2.3 #30 (L727) AppNavHost (UI) → AppSettingsStore (Data), Notes "UI to Data", interface `AppSettingsStore.awaitLoaded` (2.4 #36, L810). Ma trận ST-B4: "UI → Domain / Data / Backend / External: Cấm, đi qua ViewModel / UseCase / port" (D2). A-SP-24 chỉ cho Presentation phụ thuộc interface Repository; A-F14-103 / A-F14-106 / A-F14-112 không nêu ngoại lệ cho UI. Các quan hệ Presentation → Data của F14 (2.3 #18, #20–#22, #29, #37, #40, #42, #51) được xét là đúng theo ngoại lệ A-SP-24 / A-SP-15 / A-SP-18 và không nằm trong finding này; mẫu "Data gọi hàm thuần của Domain" không có trong F14 (2.3 #27, #32, #33 là thu Flow).
  Vị trí: 2.3 #11, #12, #30 (L708, L709, L727); 2.4 #12 (L786), #13 (L787), #36 (L810); 2.2.1.2 AppThemeHost (L317).
  Bằng chứng: D2; ST-B4 (UI → Domain, UI → Data); A-SP-24.
  Hậu quả runtime: người hiện thực viết Composable gọi `LiveDisplayStandards` và `AppSettingsStore` trực tiếp; mất điểm kiểm thử qua ViewModel và khó thay đổi nguồn token / cổng nạp.
Suggestion: Hoặc (a) cho `AppearanceViewModel` phát `LiveTokens` trong AppearanceState (AppThemeHost chỉ đọc state), để `GuardianPresenter` (F08) tính `flashSchedule` rồi đưa vào AlertUiState, và để `awaitLoaded` được gọi từ `AppearanceViewModel` (phát cờ `ready`) hoặc từ lớp khởi động của module `app`; hoặc (b) nếu điều phối viên muốn miễn cho các đối tượng thuần hằng như token thiết kế, ghi một quyết định A-SP mới nêu rõ ngoại lệ "UI đọc object Domain thuần không trạng thái" và sửa cột Notes. Chọn (b) thì #30 vẫn cần (a).
```

### F03 — Vòng phụ thuộc Hilt: AppSettingsStore, PersonalKeywordStore nhận LiveActivityGate do LiveEngine cài, còn LiveEngine phụ thuộc các bên đọc hai store này

Dữ liệu: REL-26, REL-27, REL-43, REL-44, INIT-07, IFC-50

```text
Severity: Serious
Type: Defect
Description: [ST-B6] Đồ thị Hilt có vòng: hai store nhận `LiveActivityGate` (do `LiveEngine` cài), còn `LiveEngine` phụ thuộc các bên đọc hai store đó; SAD không nêu cách phá vòng.
  Chi tiết: mẫu chung nhiều SAD (cùng gốc với vòng EntitlementRepository ở SAD BillingEntitlement). Cạnh 1 (store → LiveEngine): 2.1 AppSettingsStore (L151) và PersonalKeywordStore (L152) liệt kê CMP-CORE-ACT; 2.3 #43 (L740), #44 (L741) (LiveActivityGate → hai store, thu `isLive`); 2.4 #50 (L824) Provider LiveActivityGate là LiveEngine (A-SP-02, shared_ports L28: Consumer có AppSettingsStore). Cạnh 2 (LiveEngine → store): SAD F10 (LD_SWE2_SAD_LiveSessionLifecycle.md) 2.1 L142: LiveEngine phụ thuộc CMP-LIVE-GUARD, CMP-LIVE-CLOCK, CMP-LIVE-PRE; SAD F08 (LD_SWE2_SAD_LiveGuardian.md) 2.1 L119: GuardianEngine phụ thuộc CMP-LIVE-ALERT và CMP-CORE-PKW, L121: AlertDispatcher phụ thuộc CMP-CORE-SET; SAD F09 (LD_SWE2_SAD_LiveDirectorClock.md) 2.1 L126: DirectorClock phụ thuộc CMP-CORE-SET; SAD F05 (LD_SWE2_SAD_TextMatcher.md) R-20 L158 và SAD F14 2.1 L164: PreCheckService đọc PersonalKeywordStore.current. Vòng: LiveEngine → GuardianEngine → AlertDispatcher → AppSettingsStore → LiveActivityGate (= LiveEngine); LiveEngine → DirectorClock → AppSettingsStore → LiveActivityGate; LiveEngine → GuardianEngine → PersonalKeywordStore → LiveActivityGate; LiveEngine → PreCheckService → PersonalKeywordStore → LiveActivityGate. 2.1 của riêng F14 không có vòng (script, 46 nút); vòng chỉ xuất hiện khi nối với 2.1 của F08, F09, F10. Đã tìm ở SAD F14 các từ `Lazy`, `Provider`, cyclic, holder: không có cách phá vòng nào.
  Vị trí: 2.1 L151, L152, L173; 2.3 #26, #27, #43, #44 (L723, L724, L740, L741); 2.4 #50 (L824); INIT matrix (L978–1031).
  Bằng chứng: ST-B6 ("Đồ thị phụ thuộc (Hilt graph) không vòng"); A-SP-02; shared_ports L28.
  Hậu quả runtime: Dagger / Hilt báo lỗi biên dịch `[Dagger/DependencyCycle]` khi `LiveActivityGate` được @Binds tới `LiveEngine`; người hiện thực sẽ phá vòng bằng `Lazy` / `Provider` tuỳ ý, mỗi nơi một kiểu.
Suggestion: Đề nghị điều phối viên quyết một lần cho mọi Consumer của `LiveActivityGate` ở `core` (SyncEngine, TelemetryQueue, DictionarySyncManager, EntitlementRepository, AuthRepository, AppSettingsStore và nay là PersonalKeywordStore): hoặc đặt `LiveActivityGate` thành một holder singleton nhỏ ở `core` mà LiveEngine ghi vào và các store chỉ tiêm holder (khi đó bỏ CMP-LIVE-ENGINE khỏi chuỗi phụ thuộc), hoặc mọi Consumer nhận `Provider<LiveActivityGate>` / `Lazy` và chỉ gọi sau khi đồ thị dựng xong. Ở F14 ghi cách chọn vào 2.2.1.13 / 2.2.1.14 và INIT.
```

### F04 — Hợp đồng giá trị đầu của `current()` / `display()` / `feedback()`: `.value` đọc ngoài collector là rỗng hoặc cũ, không có cổng "đã nạp" cho consumer

Dữ liệu: RSP-20, REL-26, REL-27, REL-33, REL-49, INIT-05, INIT-06, PAIR-03, STA-02, STA-06, IFC-32, IFC-37, IFC-79

```text
Severity: Serious
Type: Defect
Description: [ST-B6] `PersonalKeywordStore.current()` chia sẻ kiểu `WhileSubscribed` và không có cổng "đã nạp", nên consumer đọc `.value` ngoài S12 nhận danh sách rỗng hoặc cũ.
  Chi tiết: INIT matrix (L1023) và INIT #3.1.2.1 (L1079): "stop observing the rows when the last subscriber is gone (WhileSubscribed)". SAD không nêu giá trị đầu của `current()` (tìm emptyList, initial value, stateIn: không có dòng nào nêu giá trị đầu; hai dòng "empty list" ở L3743, L3792 chỉ là dữ liệu vào của kịch bản) và không có thao tác chờ nạp; `awaitLoaded` (2.4 #36) chỉ có ở `AppSettingsStore` và chỉ AppNavHost gọi. Consumer ngoài F14 đọc giá trị mà không có collector: SAD F08 R-23 (LD_SWE2_SAD_LiveGuardian.md L172, GuardianEngine, "Đọc từ khóa riêng khi arm"), SAD F05 R-03, R-17, R-20 (LD_SWE2_SAD_TextMatcher.md L141, L155, L158: SetupViewModel, GuardianEngine, PreCheckService "khi mở S07"), SAD F04 R-23 (LD_SWE2_SAD_PreCheck.md L175, RuleIndexHolder), SAD F02 R-34 (LD_SWE2_SAD_SessionSetup.md L217, SessionRulesLoader). Sau khi khởi động process, nếu chưa có collector nào (S12 chưa mở), `current().value` là danh sách rỗng ban đầu dù Room có hàng; `first()` cũng trả giá trị đầu của StateFlow ngay lập tức. Khi đổi chủ (đăng nhập / đăng xuất, 2.3 #49 L746) và S12 đã đóng, `.value` còn là danh sách của chủ trước. Cùng mẫu với `AppSettingsStore.display()` / `feedback()`: 2.4 #31–#34 (L805–808) và SP-15 không ghi rằng giá trị chỉ đúng sau khi AppNavHost chờ xong `awaitLoaded`; AlertDispatcher (SAD F08 L121) và DirectorClock (SAD F09, 2.4 #32 Consumer) đọc `feedback()` từ RAM không có cổng chờ; 3.2 (L4099) nói các StateFlow "hold the defaults" trước khi nạp.
  Vị trí: INIT (L1023, L1079); 2.4 #31–#34, #37 (L805–808, L811); 3.2 Loading (L4099); 2.2.1.14 (L557).
  Bằng chứng: SRS `LD_PersonalKeywords_UC_001_SC_MAIN_001` và IF-PERSONAL-KEYWORDS (L208: danh sách của chủ hiện tại cấp cho TextMatcher); A-F14-121 ("đường nóng chỉ đọc `.value`"); Kotlin `stateIn(WhileSubscribed)` chỉ cập nhật khi có collector.
  Hậu quả runtime: tiền kiểm S09 và cảnh báo Live không áp từ khóa riêng sau khi mở lại app (chỉ đúng nếu người dùng đã vào S12 trong cùng process); vi phạm yêu cầu của người dùng "từ khóa do bạn thêm" mà không có lỗi nào hiện ra.
Suggestion: Chọn một cho `PersonalKeywordStore`: (a) chia sẻ `SharingStarted.Eagerly` trong scope ứng dụng (một collector Room suốt vòng đời process) và thêm `suspend awaitLoaded()` hoặc trạng thái `Loaded(list)` để consumer chờ giá trị đầu; hoặc (b) bỏ `WhileSubscribed` và ghi trong 2.4 #37 rằng consumer ngoài S12 phải gọi `suspend first()` của một `snapshot()` đọc thẳng Room theo chủ hiện tại. Với `display()` / `feedback()` ghi vào 2.4 #31–#34 và SP-15: "giá trị đúng sau khi `awaitLoaded` của AppNavHost hoàn tất; không có màn nào dựng trước đó" và nêu `awaitLoaded` cũng là cổng cho mọi consumer. Thông báo cho F04, F02, F05, F08, F09.
```

### F05 — `awaitLoaded` không có đường lỗi và cơ chế giữ khung hình đầu không được nêu

Dữ liệu: RSP-04, RSP-27, REL-30, REL-60, INIT-01, PAIR-08, IFC-36, STA-12, MAP-0001, MAP-0002

```text
Severity: Serious
Type: Confirm
Description: [ST-B6] Khung hình đầu chờ `awaitLoaded`, nhưng SAD không nêu hành vi khi `DataStore.data` lỗi hoặc hỏng, cũng không nêu cách giữ khung hình đầu.
  Chi tiết: INIT #1.1 (L1041): "first frame waits for the stored settings; main-safe"; 3.2 Loading (L4099): thoát chế độ Loading chỉ khi "The first emission of `DataStore.data`"; 2.4 #36 (L810) `suspend awaitLoaded(): Unit` không có kết quả lỗi; A-F14-112 loại bỏ chặn luồng Main và vẽ bằng mặc định rồi đổi. Đã tìm trong SAD và QA Log F14 các từ corrupt, IOException, emptyPreferences, timeout, splash, keepOnScreen, catch: không có. `DataStore<Preferences>.data` ném `IOException` khi đọc lỗi và `CorruptionException` khi tệp hỏng nếu không có `corruptionHandler`; nếu `data` ném trước lần phát đầu tiên thì `awaitLoaded` không bao giờ trả về. Một Composable (AppNavHost) cũng không thể trì hoãn khung hình đầu bằng hàm suspend; cần cơ chế như `SplashScreen.setKeepOnScreenCondition` hoặc `runBlocking` (trái A-F14-112), SAD không nói.
  Vị trí: INIT #1.1, #1.1.2, #1.1.3 (L1041–1045); 3.2 Loading (L4099); 2.4 #36 (L810).
  Bằng chứng: Q-beh-F14-12 (Open) chỉ hỏi về ghi `DataStore` thất bại, không nói đọc; A-F14-112, A-F14-121, A-F14-123 (QA Log F14); API androidx.datastore (`data` ném IOException; `corruptionHandler`).
  Hậu quả runtime: cài đặt hỏng hoặc lỗi I/O khiến app dừng ở màn chờ (ANR / màn trắng) và không vào được app.
Suggestion: Hỏi tác giả: khi đọc `DataStore.data` lỗi hoặc hỏng thì làm gì? Đề nghị ghi vào 2.4 #36 và 3.2: `DataStore` dựng với `corruptionHandler = ReplaceFileCorruptionHandler { emptyPreferences() }`, luồng `data` có `.catch { if (it is IOException) emit(emptyPreferences()) else throw it }`, `awaitLoaded` luôn hoàn tất (kèm thời hạn chờ tối đa) và nạp mặc định khi lỗi; đồng thời nêu cơ chế giữ khung hình đầu (ví dụ `installSplashScreen().setKeepOnScreenCondition { !loaded }` ở MainActivity, thuộc module `app`). Nếu tác giả chọn "vẽ mặc định rồi đổi", sửa A-F14-112 và 3.2.
```

### F09 — Các cổng của F14 và Consumer ở SAD khác không khớp: `LiveDisplayStandards`, `PureBlackTheme` không có bên dùng; Consumer của `PersonalKeywordStore.current` và `display` lệch

Dữ liệu: REL-05, REL-06, REL-12, REL-13, NEED-08, NEED-09, IFC-06, IFC-12, IFC-13, IFC-14, IFC-31, IFC-37

```text
Severity: Medium
Type: Request
Description: [ST-B7] F14 khai Consumer ở F07, F08, F10 cho `LiveDisplayStandards` và `PureBlackTheme` nhưng các SAD đó không có cổng này; Consumer của `current` và `display` cũng lệch.
  Chi tiết: (1) `LiveDisplayStandards.tokens / flashSchedule / maxLineChars` và `AppThemeHost.PureBlackTheme` (2.3 #5, #6, #12, #13; 2.4 #6, #12–#14) chỉ xuất hiện ở SAD F14: grep tên các cổng này trong 13 SAD còn lại cho 0 kết quả. SAD F08 tự giới hạn nhấp nháy ("Limits the border flashing to 3 times per second", LiveGuardian L207) và ghi màu tự có (L523, A-F08-131); SAD F07 không có cách giới hạn 32 ký tự mỗi dòng (SRS `LD_DisplaySettings_UC_001_SC_ALTERNATE_001`, tiêu chí 3); SAD F10 không gọi `PureBlackTheme`. (2) 2.4 #37 (L811) liệt kê Consumer của `PersonalKeywordStore.current` là SettingsViewModel, PersonalKeywordEditor, PreCheckService; shared_ports L153 ghi SetupViewModel, PreCheckService, LiveEngine; SAD F05 (TextMatcher L141, L155, L319: SetupViewModel, GuardianEngine, PreCheckService), SAD F08 (LiveGuardian L172, L475: GuardianEngine), SAD F04 (PreCheck L175, L442: RuleIndexHolder) và SAD F02 (SessionSetup L217, L931: SessionRulesLoader) khai thêm các bên đọc không có trong 2.4 #37. (3) 2.4 #31 (L805) `display` thiếu LiveViewModel (shared_ports L148) và LocalDataManager của F01.
  Vị trí: 2.3 #5, #6, #12, #13 (L702, L703, L709, L710); 2.4 #6, #12–#14, #31, #37 (L780, L786–788, L805, L811); shared_ports.md L148, L153, L300.
  Bằng chứng: A-F14-156 (chữ ký 2.4 #6, #12–#14 "là chuẩn cho F07, F08, F10 và chủ S14"); A-SP-37; Q-des-F14-04 (QA Log F14); SRS `LD_DisplaySettings_UC_003_SC_ALTERNATE_001`, `LD_DisplaySettings_UC_003_SC_EDGE_001`, `LD_DisplaySettings_UC_001_SC_ALTERNATE_001`.
  Hậu quả runtime: nếu mỗi function giữ hằng riêng thì giới hạn 3 lần/giây, bảng token và 32 ký tự mỗi dòng nằm rải ở nhiều nơi, F14 không còn là nơi duy nhất chỉnh; người hiện thực F07 / F08 / F10 không biết phải gọi.
Suggestion: Đề nghị điều phối viên đồng bộ một lần: ghi `LiveDisplayStandards` và `PureBlackTheme` vào Consumer của F07 (`maxLineChars`), F08 (`flashSchedule`), F10 và chủ S14 (`PureBlackTheme`) hoặc cho phép F14 ghi rằng F08, F10 giữ hằng riêng (bỏ các dòng này khỏi 2.3 / 2.4); sửa 2.4 #31 và #37 cho khớp shared_ports.md L148, L153 và các SAD đã khai (thêm GuardianEngine / LiveEngine, SetupViewModel, SessionRulesLoader, LiveViewModel).
```

### F10 — AudioCuePlayer thiếu tải mẫu (`SoundPool.load`), callback hoàn tất và giải phóng

Dữ liệu: PAIR-11, INIT-08, REL-63, DEP-04, STA-14, RSP-22, RSP-26, IFC-47, IFC-63, IFC-76

```text
Severity: Medium
Type: Request
Description: [ST-B1] `AudioCuePlayer` được mô tả là tải mẫu Ting và có callback `loaded`, nhưng không có quan hệ, interface hay bước INIT nào cho `SoundPool.load`, callback và `release`.
  Chi tiết: 2.2.1.17 (L635) "Loads the cue sample once and keeps it"; 3.3 (L4115) có luồng "SoundPool callback" với cờ `@Volatile loaded` và "a call made before the sample is loaded is skipped without a crash" (A-F14-146). Nhưng 2.3 #63 (L760) chỉ có `AudioCuePlayer → SoundPool` kiểu "Play the loaded Ting sample once"; 2.4 #63 (L837) chỉ có `SoundPool.play`. Đã tìm trong toàn SAD các từ `OnLoadComplete`, `SoundPool.load`, `release`, preload, prepare: không có; INIT (L978–1086) không có bước khởi tạo AudioCuePlayer. Không biết ai gọi `load` và lúc nào; nếu tải lười ở lần `playTing` đầu thì lần phát đầu bị bỏ qua.
  Vị trí: 2.2.1.17 (L621–640); 2.3 #63 (L760); 2.4 #63 (L837); 3.3 (L4115); INIT matrix (L978–1031).
  Bằng chứng: A-F14-146 (giả định của tác giả trong Q-if-F14-05, còn Open: lời gọi trước khi nạp xong bị bỏ qua, không lỗi; nên chỉ nêu thành Request); SRS `LD_AlertFeedback_UC_001_SC_ALTERNATE_001` (nghe thử Ting khi bật); API Android `SoundPool.load(...)`, `SoundPool.setOnLoadCompleteListener(...)` (có từ API 1 / API 8), `SoundPool.release()`.
  Hậu quả runtime: tiếng Ting đầu tiên của mốc hoặc của nghe thử bị bỏ qua mà không báo; không có `release` nên `SoundPool` giữ bộ nhớ tới khi process kết thúc.
Suggestion: Thêm một bước khởi tạo vào INIT (AudioCuePlayer dựng `SoundPool` với usage thông báo, `load` mẫu raw, đặt `OnLoadCompleteListener` đổi cờ `loaded`); thêm dòng 2.3 `AudioCuePlayer → SoundPool` (Platform API Dependency) và dòng 2.4 cho `load`, `setOnLoadCompleteListener`, `release` (hoặc ghi "nội bộ của adapter, không cần dòng riêng" vào 2.4 nếu tác giả coi là chi tiết hiện thực); ghi `release` khi app dừng.
```

## C. Interface

### F11 — Tính khả thi Android: tạo lại activity, lớp `SystemTheme` tự thiết kế, ngôn ngữ riêng từng app trên API 28–32

Dữ liệu: RSP-07, RSP-15, REL-22, REL-66, REL-67, REL-70, REL-71, REL-72, PAIR-07, PAIR-09, PAIR-10, PAIR-12, INIT-03, PLT-13, IFC-29, IFC-68, IFC-71, IFC-72, IFC-73, IFC-74, IFC-75

```text
Severity: Medium
Type: Confirm
Description: [ST-C1] Bốn điểm Android chưa chắc: khóa hướng và đổi ngôn ngữ tạo lại activity, đổi màu hình nền, `SystemTheme` tự thiết kế, ngôn ngữ riêng từng app trên API 28–32.
  Chi tiết: (a) A-SP-34 mục 5 và 2.4.2 IF-THEME-OS (L951) chỉ khai `configChanges` cho `uiMode`, còn A-F14-127 và Q-if-F14-03 ghi "uiMode (và hướng)". Khi vào LIVE, `Activity.setRequestedOrientation(SCREEN_ORIENTATION_SENSOR_LANDSCAPE / SENSOR_PORTRAIT)` (2.4 #68 L842; `LD_DisplaySettings_UC_002_SQ_001` L1353, `LD_DisplaySettings_UC_002_SQ_004` L1522, `LD_DisplaySettings_UC_002_SQ_007` L1689, `LD_DisplaySettings_UC_002_SQ_008` L1725) đổi cấu hình; nếu hướng hiện tại khác, activity bị tạo lại (không khai `orientation|screenSize|screenLayout|smallestScreenSize`) và chuỗi `stop()` / `restore()` / `start()` / `apply()` chạy lại giữa lúc vào Live. (b) `LD_AppTheme_UC_002_SQ_004` (L2720, L2726) khẳng định đổi màu hình nền không tạo lại activity; trên Android 12+ việc đổi màu động có thể tạo lại activity, `configChanges` của `uiMode` không bao phủ (không chắc). (c) INIT #1.2.1.5 (L1053) gọi `setApplicationLocales` ở lần chạy đầu khi khác ngôn ngữ hiện tại (tạo lại activity ngay sau khung hình đầu); AppCompat 1.6+ trên API 28–32 yêu cầu activity dùng AppCompatActivity hoặc delegate và dịch vụ lưu ngôn ngữ; activity Compose thường là `ComponentActivity`, SAD không nêu (không chắc). (d) `SystemTheme` (2.4 #71–#74 L845–848, package `android.content.res`) không phải lớp Android; Origin `DESIGNED A-F14-115` / A-F14-140 là trung thực, Q-if-F14-02 còn Open; API thật có thể dùng: `Configuration.uiMode`, `WallpaperManager.getWallpaperColors` (API 27) và `addOnColorsChangedListener`, màu hệ thống `android.R.color.system_accent1_*` (API 31); cơ chế phát luồng (`onConfigurationChanged`, `ComponentCallbacks`) và việc hủy đăng ký chưa nêu (PAIR-09, PAIR-10). Ghi nhận thêm: chữ ký `AppCompatDelegate.setApplicationLocales(LocaleListCompat)` là API AndroidX có thật nên có thể nhãn `ANDROID`; 11 dòng `ANDROID` còn lại (#59–#68, #70) đúng chữ ký và API level, #69 xem F14.
  Vị trí: 2.4 #68 (L842), #71–#75 (L845–849); 2.4.2 IF-THEME-OS (L951); INIT #1.2.1.5 (L1053); `LD_AppTheme_UC_002_SQ_004` (L2720); QA Log A-F14-127, A-F14-115, A-F14-116, A-F14-140.
  Bằng chứng: A-SP-34 mục 5; A-F14-127; API Android (`Activity.setRequestedOrientation`, android:configChanges, `WallpaperManager.getWallpaperColors`, `AppCompatDelegate.setApplicationLocales`, AndroidX AppCompat 1.6).
  Hậu quả runtime: giữa lúc vào / ra Live màn S10 nhấp nháy do activity dựng lại; ngôn ngữ không đổi trên máy Android 9–12 (đa số máy minSdk 28) nếu activity không phải AppCompatActivity; các hàng `SystemTheme` không hiện thực được vì lớp không tồn tại.
Suggestion: Hỏi tác giả: (1) manifest có khai `orientation|screenSize|screenLayout|smallestScreenSize` cùng `uiMode` không? Nếu có sửa A-SP-34 và 2.4.2; nếu không, mô tả trong 3.1 việc activity tạo lại khi khóa hướng và nơi giữ state (ViewModel / controller Activity-scoped). (2) Activity chính có phải AppCompatActivity không (cần cho ngôn ngữ riêng từng app trên API 28–32)? Nếu không, chọn phương án khác (tạo lại với `Configuration` thủ công) và sửa A-F14-116. (3) Chọn API thật cho `SystemTheme` và đóng Q-if-F14-02: đề nghị `Configuration.uiMode` cho `nightMode` và `WallpaperManager` / màu hệ thống cho phần màu động; đổi Origin các dòng đó thành `ANDROID` hoặc `DESIGNED` kèm ánh xạ cụ thể. (4) Khẳng định hay bỏ câu "không tạo lại activity" ở L2726.
```

### F12 — Hợp đồng ghi `AppSettingsStore.update`: không kiểm miền giá trị, `LocalDataManager` (F01) không có trong Consumer, hằng số mặc định chưa công bố

Dữ liệu: NEED-24, RSP-05, STA-01, IFC-31, IFC-32, IFC-33, IFC-34, IFC-35, IFC-78

```text
Severity: Medium
Type: Request
Description: [ST-C2] `AppSettingsStore.update` nhận mọi giá trị; F01 gọi nó khi khôi phục sao lưu nhưng F14 không ghi `LocalDataManager` là Consumer và không công bố hằng số mặc định.
  Chi tiết: 2.4.1 SettingsChange (L862: `TextSize(sp: Int)`, `LiveBrightness(fraction: Float)`, `TeleprompterColor(argb: Int)`, `LineSpacing(value: Float)` …) và SettingsError (L863: LiveLocked, StorageFailed, NoHandler, NoNetwork) không có `InvalidValue`; miền hợp lệ (24–64 sp bước 4, độ sáng, màu, giãn dòng) chỉ có ở bảng khóa (L892–907, cột "Allowed values") và ở `canDecrease / canIncrease` của ViewModel (A-F14-148). SAD F01 (AccountPrivacy L1331, L5396, L5434, L5472, L5510) gọi `AppSettingsStore.update(change)` với giá trị đọc từ tệp sao lưu, "applied only for a setting whose current value is still the default"; Q-des-F01-09 (Open ở QA Log F01) yêu cầu F14 công bố hằng số mặc định và ghi `LocalDataManager` là Consumer của `display`, `feedback`, `theme`, `locale`, `update`. Tìm "LocalDataManager" trong SAD và QA Log F14: 0 kết quả; 2.4 #31–#35 (L805–809) không có Consumer này. A-F14-123 nói giá trị mặc định không bao giờ được ghi (khóa vắng = mặc định), nên "còn bằng mặc định" không phân biệt được người dùng chưa chọn với người dùng chọn đúng giá trị mặc định.
  Vị trí: 2.4 #31–#35 (L805–809); 2.4.1 (L862–863, L892–907); SAD F01 L1331, L5434, L5510.
  Bằng chứng: Q-des-F01-09 (QA Log F01); A-F01-158; A-F14-123, A-F14-148; SRS bảng khóa "Allowed values".
  Hậu quả runtime: tệp sao lưu sửa tay hoặc của phiên bản khác có thể ghi `TextSize(200)` hoặc `LiveBrightness(5.0f)`; teleprompter vẽ cỡ chữ ngoài 24–64 sp và `Window.screenBrightness` ngoài 0..1; F01 không có hằng để so "còn mặc định".
Suggestion: Thêm vào 2.4.1 `SettingsError.InvalidValue` và quy định `update` từ chối (hoặc ép về miền) giá trị ngoài bảng khóa; công bố `DefaultSettings` (hằng số của từng khóa) ở 2.4.1; thêm `LocalDataManager` vào cột Consumer của #31–#35 và ghi A-F14 mới; báo cho điều phối viên trả lời Q-des-F01-09 (phần 1).
```

### F13 — `flashSchedule` dùng `Int` và chia nguyên nên chu kỳ 333 ms cho 4 lần nháy trong một cửa sổ 1 giây; tên tham số lệch giữa QA Log và 2.4

Dữ liệu: NEED-08, NEED-09, RSP-10, RSP-11, IFC-13, IFC-14

```text
Severity: Medium
Type: Defect
Description: [ST-C4] `periodMs = 1000 / flashesPerSecond` (chia nguyên) cho 333 ms, nên bốn lần nháy rơi vào một cửa sổ 1 giây, trái giới hạn 3 lần mỗi giây.
  Chi tiết: 2.4.1 FlashSchedule (L876): `flashesPerSecond: Int`, `periodMs: Long (1000 / flashesPerSecond)`, `count: Int (flashesPerSecond x seconds of the duration)`; các sequence `LD_DisplaySettings_UC_003_SQ_002` (L1819) và `LD_DisplaySettings_UC_003_SQ_003` (L1857) trả `FlashSchedule(flashesPerSecond = 3, periodMs = 333, count = 9)`; bước 1.2 (L1823) khẳng định "never more than 3 flashes in any 1-second window" và bước 1.2 của `LD_DisplaySettings_UC_003_SQ_003` (L1861) khẳng định "exactly 3 in every 1-second window". Với `periodMs = 333` các thời điểm bật tại 0, 333, 666, 999 ms đều nằm trong cửa sổ [0, 1000) ms nên có 4 lần nháy; chu kỳ đúng là 333,33 ms (hoặc 334 ms). Ngoài ra `requestedPerSecond: Int` không biểu diễn tần số không nguyên; `count` không xác định khi `durationMs` không chia hết cho 1000. Lệch nội bộ: A-F14-106 (QA Log) ghi `maxLineChars(fontSizeSp, orientation)` nhưng 2.4 #14 (L788) là `maxLineChars(fontSizeSp: Int, landscape: Boolean)`.
  Vị trí: 2.4 #13 (L787), #14 (L788); 2.4.1 FlashSchedule (L876); `LD_DisplaySettings_UC_003_SQ_002` (L1811, L1819, L1823); `LD_DisplaySettings_UC_003_SQ_003` (L1849, L1857, L1861).
  Bằng chứng: SRS `LD_DisplaySettings_UC_003_SC_ALTERNATE_001`, `LD_DisplaySettings_UC_003_SC_EDGE_001` và NFR-A11Y-001 (≤ 3 lần/giây); A-F14-129 (chu kỳ 333 ms); A-F14-106.
  Hậu quả runtime: viền đỏ cảnh báo có thể nháy 4 lần trong 1 giây, vi phạm NFR-A11Y-001; kiểm thử theo cửa sổ trượt 1 giây không bao giờ đạt.
Suggestion: Đổi kiểu cho khớp: `periodMs` làm tròn LÊN (334 ms) hoặc tính bằng `Double`; mô tả `count` là `floor(durationMs / periodMs)`; ghi rõ định nghĩa "một lần nháy" và cửa sổ (nửa mở). Cập nhật `LD_DisplaySettings_UC_003_SQ_002` / `LD_DisplaySettings_UC_003_SQ_003` (giá trị 334 ms, `count = 8` cho 3 giây hoặc chu kỳ theo định nghĩa đã chọn) và sửa A-F14-106 cho khớp 2.4 #14 (`landscape: Boolean`).
```

### F14 — `PackageManager.getPackageInfo(String, int)` đã deprecated từ API 33

Dữ liệu: IFC-69, DEP-09

```text
Severity: Cosmetic
Type: Request
Description: [ST-C1] AppInfoProvider dùng `PackageManager.getPackageInfo(String, int)`, bản đã deprecated từ API 33 khi đã có bản nhận `PackageInfoFlags`.
  Chi tiết: 2.4 #69 (L843) lấy tên phiên bản app cho "Về ứng dụng"; theo API Android, `getPackageInfo(String, int)` deprecated ở API 33 và thay bằng `getPackageInfo(String, PackageManager.PackageInfoFlags)`; hàm cũ vẫn chạy trên mọi API 28–36.
  Vị trí: 2.4 #69 (L843); 2.3 #68 (L765).
  Bằng chứng: API Android (`PackageManager.getPackageInfo`, deprecated API 33).
  Hậu quả runtime: chỉ cảnh báo biên dịch khi targetSdk ≥ 33; hành vi không đổi.
Suggestion: Ghi chú ở 2.4 #69 rằng AppInfoProvider chọn bản mới (`PackageInfoFlags.of(0)`) từ API 33 và bản cũ dưới API 33.
```

## Các dòng đã xét, không có finding riêng

- A.1: 46 block (18 MAIN, 28 RELATED) khớp registry về ID / Layer / Type / Name (script); ba tên Platform khác registry (CustomTabsIntent, Context, SystemTheme) đã được registry_additions giải thích. `AccountSectionSlot` còn là ID placeholder (Q-des-F14-06 Open, quyết định của điều phối viên). Không có hành động platform thừa hoặc thiếu ở DT-06 (trừ F10, F11). RELATED Related Use Cases đều là UC có thật.
- A.2: không có trách nhiệm mồ côi ngoài F10 và F05; layer của 18 block MAIN đúng ST-A9 (các use case đặt ở module `ui` theo A-SP-24 / A-F14-120); quyền: chỉ `VIBRATE` (normal) ở HapticPlayer, không quyền nhạy cảm (DT-11). 30 cặp màu của bảng màu 2.4.1 và các tỷ lệ tương phản của bảng token Pure Black (21,00; 12,58; 8,26; 8,27; 7,57; 4,35; 4,83) đã tính lại bằng script, đều khớp và không cặp chữ nào dưới 4,5:1.
- B: 2.1 và 2.3 cùng 72 cặp (From, To), 0 lệch (script); 2.1 có 100 dòng R-nn vì ghi từng interface, 2.3 có 72 dòng theo cặp component nên số R-nn không trùng số dòng 2.3, nội dung quan hệ giống nhau (không báo finding). Các ô "Cấm" của ST-B4 có giải thích: Presentation → Data (A-SP-24, A-SP-15, A-SP-18), Domain → Data của DirectorClock với HapticPlayer / AudioCuePlayer (A-SP-15, tiền lệ SAD F09). Mẫu (a) của điều phối viên (thành phần `core` thu cổng engine của module khác) không có: các thành phần `core` của F14 chỉ thu Flow của `core` (LiveActivityGate, AuthRepository, TimeSource).
- C: 75 dòng 2.4 (42 `DESIGNED A-F14-nnn`, 21 `DESIGNED A-SP-nn`, 12 `ANDROID`); mọi `A-nnn` có dòng riêng trong QA Log; chữ ký các dòng A-SP trùng shared_ports.md. Các dòng gộp vào finding A / B: IFC-05, IFC-07, IFC-08 (F07); IFC-12, IFC-36 (F02); IFC-31, IFC-32, IFC-37, IFC-50 (F03, F04, F09); IFC-18, IFC-19 (F08).

## Không kiểm tra được

- Hoạt động của `AppCompatDelegate.setApplicationLocales` trên API 28–32 với activity Compose (`ComponentActivity`) — kiến thức đã biết, không chắc, không tra mạng (F11).
- Việc đổi màu hình nền Android 12+ có tạo lại activity khi manifest chỉ khai `uiMode` — không chắc (F11).
- Ánh xạ các hàng `SystemTheme` sang API Android thật (`WallpaperManager.getWallpaperColors`, màu hệ thống `system_accent1_*`): chữ ký tương ứng chưa được chọn trong SAD nên không có gì để so; mới liệt kê ứng viên.
- Chưa đọc từng dòng 1284 dòng MAP (đã trích bằng công cụ, dùng để đếm và gắn Consumer / Provider) và phần thân các sequence 3.1.2 … 3.1.12 ngoài INIT, các sequence về nháy, khóa hướng, độ sáng, từ khóa; nội dung sequence thuộc review dynamic.
- Ước lượng tài nguyên 3.4 (A-F14-144, chưa đo) và thời gian vẽ lại một giây: không kiểm được bằng review tĩnh.
- Hành vi runtime của `UserTableDao` của F01 với bảng không có cột `dirty` chỉ suy từ SAD F01, không có mã nguồn.
