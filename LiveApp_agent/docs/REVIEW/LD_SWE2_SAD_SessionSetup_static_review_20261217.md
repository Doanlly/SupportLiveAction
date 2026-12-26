# Static Design Review — LD_SWE2_SAD_SessionSetup.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_SessionSetup.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_SessionSetup_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/SessionSetup_QA_Log.md (57 assumption A-F02-101..157, 15 câu Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_SessionSetup/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 0 | 0 | 0 | 1 |
| Medium | 1 | 1 | 2 | 2 | 6 |
| Cosmetic | 0 | 0 | 0 | 1 | 1 |
| Tổng | 2 | 1 | 2 | 3 | 8 |

SAD SessionSetup (43 block, 83 quan hệ, 94 dòng interface, 42 scenario) nhất quán về cấu trúc: 2.1 và 2.3 khớp từng dòng (83/83), 81 cặp From/To của T-SEQ đều có dòng 2.3, 91 message T-SEQ đều có dòng 2.4, 43 Component ID khớp registry, mọi `A-F02-nnn` và `A-SP-nn` có thật, bốn dòng `ANDROID` (#75–#78) đúng với minSdk 28 và không cần quyền. Không có vòng phụ thuộc Hilt, không có "Data gọi hàm thuần của Domain", không có `ReportRepository` đứng sai module, không có đại lượng lẻ kiểu `Int`.

Điểm nặng nhất là F01 (Serious): `ScriptRepository` không có nguồn `owner_id` nên giới hạn Free 3 kịch bản theo chủ bản ghi và việc tách khách / tài khoản không đóng được ở bước lưu. Các điểm Medium: bên thực hiện `Navigate` và hai cạnh điều hướng còn thiếu (F02, F03 về S13, F04 về đề nghị "Tiếp tục phiên" ở S03), hai chỗ lệch giữa T-SEQ và 2.3 / 2.4 (F05, F06) và danh sách bên gọi cổng F02 lệch giữa các SAD (F07, cần quyết định một lần cho cả hệ thống).

## A.1 Xác định đủ block

### F02 — Effect `Navigate` không có bên thực hiện trong F02, và S05 / S07 không có cạnh đi ra

Dữ liệu: BLK-44, REL-85, TRN-01, TRN-02, TRN-03, TRN-04, NEED-19, RSP-13, PLT-05

```text
Severity: Medium
Type: Request
Description: [ST-A1] SAD khai effect Navigate (S04 → S05) nhưng không có AppNavHost trong 2.1 / 2.2 / 2.3 / 2.4, và ProductUiEffect, ScriptEditorUiEffect không có Navigate nên không có cạnh ra khỏi S05 và S07.
  Chi tiết: Tám sequence có step "UiEffect Navigate(route = products, sessionId)" nhưng không step nào nói AppNavHost thực hiện; 2.1 không có CMP-UI-NAV. SessionListUiEvent.CreateClicked / OpenClicked (L987) có effect Navigate (L988) nhưng không có step ở T-SEQ; INIT chỉ ghi "System navigate". ProductUiEffect (L995) chỉ có ShowSnackbar, ScriptEditorUiEffect (L998) chỉ có ShowSnackbar và LaunchFilePicker, nên SAD không dựng cạnh S05 → S07 hay S07 → S08 / S09.
  Vị trí: 2.4.1 L987–L998; 3.1 bước 2.1.3 của các sequence LD_SessionManagement_UC_001_SQ_001, LD_SessionManagement_UC_001_SQ_002, LD_SessionManagement_UC_001_SQ_003, LD_SessionManagement_UC_001_SQ_004, LD_SessionManagement_UC_001_SQ_005, LD_SessionManagement_UC_001_SQ_006, LD_SessionManagement_UC_001_SQ_007 và LD_SessionManagement_UC_002_SQ_003 (L1200, 1251, 1300, 1349, 1406, 1457, 1506, 1708); INIT L1083–L1116.
  Bằng chứng: registry mục 5 (route là nguồn duy nhất cho UiEffect.Navigate) và hàng CMP-UI-NAV (L111); SAD F06 R-36 (L180) và T-SEQ của SAD F04 dòng 1793 đều vẽ "Navigate ... is performed by AppNavHost"; SAD F06 ghi S08 được mở sau S07.
  Hậu quả runtime: không bên nào được ghi nhận là gọi `navigate`; người cài đặt không biết effect của S05 và S07 đi đâu, và F06 mong S07 mở S08 nhưng F02 không có effect nào để làm việc đó.
Suggestion: Thêm AppNavHost (CMP-UI-NAV) vào RELATED ở 2.1, 2.2.2, 2.3 theo mẫu R-36 của SAD F06, và một step "AppNavHost.navigate" ở các bước Navigate; thêm Navigate vào ProductUiEffect, ScriptEditorUiEffect nếu F02 phải đưa người dùng sang S07, S08; hoặc ghi rõ ở 2.2.1.5, 2.2.1.7 rằng việc rời S05, S07 thuộc S03 / S06 / S08. Thêm step cho CreateClicked / OpenClicked hoặc ghi chúng chỉ nằm ở INIT.
```

### F03 — Thông báo `free_limit_reached` chưa có đường tới S13

Dữ liệu: SCR-07, TRN-06, NEED-20, RSP-14

```text
Severity: Medium
Type: Question
Description: [ST-A1] Khi Free đủ 3 kịch bản F02 chỉ phát ShowSnackbar(free_limit_reached); SAD không có cạnh tới S13 (route plan) hay hành động nâng cấp, và SRS chỉ đòi thông báo cùng "giữ S07".
  Chi tiết: Bốn sequence ghi "UiEffect ShowSnackbar(messageKey = free_limit_reached)" (L2371, L2412, L2708, L3427) cho LD_TemplateLibrary_UC_001_SC_EXCEPTION_001, LD_TemplateLibrary_UC_001_SC_EXCEPTION_002, LD_TemplateLibrary_UC_004_SC_EXCEPTION_001, LD_TemplateLibrary_UC_005_SC_EXCEPTION_004. ScriptEditorUiEffect không có Navigate (L998). Tra SAD và SRS của F02 không có S13, `plan`, "nâng cấp". Registry giao S13 cho F13 (L136, L141); đến nay chưa có SAD nào có cạnh điều hướng vào S13.
  Vị trí: 2.4.1 bảng messageKey (L1006), ScriptEditorUiEffect (L998); 3.1 các step nêu trên.
  Bằng chứng: SRS LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 (Then: thông báo "Vượt giới hạn gói Free", giữ S07 như trước khi nhập); BR-003.
  Hậu quả runtime: nếu cần nút nâng cấp tại chỗ chặn thì người dùng Free không có đường tới S13 từ F02; nếu không cần thì S13 phải có cạnh vào từ nơi khác và SAD nên nói rõ.
Suggestion: Chốt một lần cho mọi SAD: (a) chỉ thông báo, mở S13 từ nơi khác (S12 hoặc banner của F13): ghi câu này ở 2.4.1 messageKey; hoặc (b) có hành động "Nâng cấp": thêm vào ShowSnackbar một trường hành động hoặc Navigate("plan"), thêm AppNavHost (xem F02) và step ở bốn sequence trên; chuỗi nút do chủ dự án duyệt.
```

### F04 — Đề nghị "Tiếp tục phiên" ở S03 được SAD F10 giao cho F02 nhưng F02 không có

Dữ liệu: BLK-02, REL-86, TRN-07, NEED-22, RSP-15, STA-12

```text
Severity: Medium
Type: Question
Description: [ST-A1] SAD F10 giao cho ViewModel của S03 (F02) việc hiện "Tiếp tục phiên" qua LiveEngine.recoverableSession / resume / declineResume và xin quyền micro; SAD F02 không có block, quan hệ, interface hay step nào cho việc này.
  Chi tiết: SAD F10 L75 viết "SessionSetup (F02) owns ... the recovery offer on S03"; L162 mô tả `SetupViewModel` là ViewModel của S03; R-19, R-30, R-31, R-32 (L215, L226–228) và R-198 (L394, xin quyền micro qua ActivityResultLauncher.launch); 2.4 hàng 21 (L1151) liệt kê `SetupViewModel` là consumer của `LiveEngine.recoverableSession`. QA Log của F10 giữ Q-des-F10-07 ở trạng thái Open với kết luận "Cần F02", assumption A-F10-143. Trong F02: SAD, SRS và QA Log không có `recoverableSession`, "Tiếp tục phiên", RECOVERABLE; SessionListUiEffect chỉ có Navigate, ShowSnackbar (L988); SessionListViewModel không phụ thuộc LiveEngine; LiveEngine chỉ là bên dùng của F02 (2.3 #73).
  Vị trí: 2.2.1.1, 2.2.1.2 (S03); các dòng 2.1 và 2.3 của SessionListViewModel; 2.4.1 SessionListUiEvent, SessionListUiEffect (L987–L988); INIT bước 1.
  Bằng chứng: SRS F10 FR-LIVE-015 ("đề nghị 'Tiếp tục phiên' khi mở lại"); SAD F10 các dòng nêu trên; QA Log F10 Q-des-F10-07 và A-F10-106; registry mục 4 (S03 thuộc F02).
  Hậu quả runtime: sau crash, S03 không có thành phần nào hỏi LiveEngine nên phiên RECOVERABLE không được đề nghị khôi phục; hai SAD cùng cho rằng bên kia dựng, hoặc mỗi bên dựng một bản.
Suggestion: Chốt ai dựng. Nếu F02 dựng: thêm quan hệ SessionListViewModel → LiveEngine (2.1, 2.3, 2.4 consumer của #21..#23 của F10), thêm vào SessionListUiState / SessionListUiEvent / SessionListUiEffect hộp "Tiếp tục phiên" và effect xin quyền micro, thêm step vào INIT bước 1. Nếu F10 dựng: bỏ ghi chú "F02 owns" và `SetupViewModel` ở SAD F10, F10 tự nhúng một Composable vào S03 như PreCheckPanel ở S07 (A-SP-38).
```

## A.2 Đúng chức năng nhiệm vụ

### F08 — Nhãn nút panic có hai bản: `SessionTypeDefaults.panicLabels` của F02 và nhãn do F09 sở hữu

Dữ liệu: RSP-16, BLK-09, IF-14, IFC-14

```text
Severity: Cosmetic
Type: Request
Description: [ST-A12] F02 giữ `panicLabels` (hằng số, hiện ở S04) trong khi nhãn nút panic do F09 sở hữu; SAD F02 không nói bản nào là chuẩn nên hai bản nhãn có thể lệch.
  Chi tiết: A-F02-132: "F02 chỉ giữ mã bộ panic và các nhãn hiển thị ở S04"; SessionTypeDefaults.panicSetCode, panicLabels (L953). Mã bộ `sales`, `share` đã được ghi ở ghi chú T-SEQ (L1622, L1657), nên chỉ còn nhãn là bản sao. QA Log của F09 (A-F09-114) ghi F09 sở hữu nhãn và nội dung nút, mã bộ khớp `panicSetCode` của F02; SAD F09 giữ nhãn trong PanicTemplateRepository (L489).
  Vị trí: 2.4.1 SessionTypeDefaults (L953); 2.2.1.9 (SessionTypeCatalog L434–L453); 3.1 LD_SessionManagement_UC_002_SQ_001, LD_SessionManagement_UC_002_SQ_002.
  Bằng chứng: SRS LD_SessionManagement_UC_002_SC_MAIN_001 (nhãn "Phòng vắng", "Khách chê đắt", "Giữ chân người mới" thuộc yêu cầu của S04); SAD F09; A-F02-132.
  Hậu quả runtime: nếu F09 đổi nhãn hay thứ tự nút thì S04 và S10 hiện khác nhau; ảnh hưởng nhỏ vì nhãn cố định theo SRS.
Suggestion: Ghi ở A-F02-132 và 2.4.1 rằng `panicLabels` là bản sao nhãn của SRS F02 cho S04 và phải khớp F09 (bài kiểm khớp ở SWE.4), hoặc bỏ `panicLabels` và để S04 đọc nhãn từ F09 qua một cổng.
```

## B. Quan hệ

### F01 — `ScriptRepository` không có nguồn `owner_id` để đóng dấu bản ghi kịch bản

Dữ liệu: BLK-18, REL-84, REL-05, REL-45, REL-48, REL-60, IF-47, IF-51, IF-86, IFC-47, IFC-86, NEED-17, RSP-06, STA-04, STA-09, CND-15, CND-16, CND-18

```text
Severity: Serious
Type: Defect
Description: [ST-B7] ScriptRepository không phụ thuộc AuthRepository và saveScript(sessionId, draft) không mang ownerId, nên owner_id của scripts và script_blocks không có nguồn; giới hạn Free theo chủ bản ghi không khép kín.
  Chi tiết: SessionRepository (L151) và ProductRepository (L152) có CMP-CORE-AUTH trong cột Phụ thuộc và nhận ownerId (2.3 #5, #45); ScriptRepository (L153) chỉ có ScriptDao, TimeSource, SyncEngine. AuthRepository chỉ có bốn dòng 2.3 (#5, #45, #48, #60: tới SessionRepository, ProductRepository, SessionDuplicator, ScriptEditor), không có dòng tới ScriptRepository. 2.4 #86 (L936) liệt kê consumer không có ScriptRepository. 2.4 #47 `saveScript(sessionId, draft)` và `ScriptDraft` (L968) không có ownerId, trong khi ScriptEntity (L975) và ScriptBlockEntity (L976) có `ownerId` và A-F02-138 nói mọi bảng có `owner_id`. Ở T-SEQ LD_TemplateLibrary_UC_001_SQ_001 (L2204–L2229), ScriptEditor đọc `AuthRepository.ownerId()` (2.1.2.1) chỉ để gọi canSaveScript; đoạn ghi 2.1.2.3.1.x không có lời gọi AuthRepository. Cùng khoảng trống ở `copyScript` (#51, L1821) và ở 9 sequence có `saveScript`.
  Vị trí: 2.1 L151–L153; 2.3 #5 (L767), #45 (L807), #48 (L810), #60 (L822), #62 (L824); 2.4 #47 (L897), #51 (L901), #86 (L936); 2.4.1 L968, L975–L976; 3.1 L2219 (và 8 sequence cùng bước).
  Bằng chứng: SAD L61, L96–L97 (Free: tối đa 3 kịch bản theo chủ bản ghi); 2.2.2 hàng 7 (AuthRepository cấp owner id cho "mọi bản ghi cục bộ", "All use cases that write a record"); SRS BR-003 và LD_TemplateLibrary_UC_001_SC_EXCEPTION_002 (khách và tài khoản đếm riêng); `ScriptDao.countSaved` lọc `owner_id = ownerId` (L2217).
  Hậu quả runtime: cột `owner_id` của kịch bản nhận giá trị mặc định hoặc giá trị ngoài thiết kế. Nếu mặc định, `countSaved(ownerId)` không thấy kịch bản vừa lưu và Free lưu được quá 3 kịch bản; nếu khác chủ, kịch bản lẫn giữa khách và tài khoản và không đồng bộ về đúng tài khoản.
Suggestion: Thêm AuthRepository vào Phụ thuộc của ScriptRepository (2.1, một dòng 2.3 "AuthRepository → ScriptRepository, Flow Subscription, A-SP-14"), thêm ScriptRepository vào consumer của #86, và thêm step `AuthRepository.ownerId()` vào ScriptRepository ở mọi T-SEQ có `saveScript` hoặc `copyScript`. Nếu ý định là lấy chủ từ hàng phiên thì ghi rõ và thêm phụ thuộc ScriptRepository → SessionDao.
```

### F05 — `addCategory` ẩn việc hạ READY về DRAFT và việc ghim lại `dict_version`, lệch với A-F02-119 và 2.3 / 2.4

Dữ liệu: IF-40, IF-32, IFC-40, REL-16, NEED-05, RSP-05, STA-02, CND-06

```text
Severity: Medium
Type: Defect
Description: [ST-B7] T-SEQ ghi addCategory tự hạ READY về DRAFT trong cùng lần ghi, nhưng A-F02-119, SAD 3.2 và 1.1 đặt việc hạ ở ProductEditor qua updatePhase trước khi ghi; 2.3 / 2.4 không có đường đó và không có đường ghim lại dict_version.
  Chi tiết: (1) T-SEQ LD_ProductEntry_UC_001_SQ_002 bước 2.1.2.1.3.1 (L2029): "a READY session returns to DRAFT in the same write (A-F02-119)"; A-F02-119 nói ProductEditor.save gọi updatePhase(DRAFT) trước addCategory; SAD L60 và 3.2 (L3432–L3437) nói pha chỉ đổi qua updatePhase và F02 đặt DRAFT trước khi ghi. 2.3 #16 (L778) chỉ cho ProductEditor đọc phiên; 2.4 #32 (L882) không có ProductEditor trong consumer; 2.4 #40 (L890) `addCategory(sessionId, category)` không nói tới pha. (2) A-F02-146: thêm ngành thì "ghim lại dict_version", nhưng #40 không có tham số dictVersion và không dòng 2.4 nào ghi lại cột này (chỉ #38, #39 có dictVersion); T-SEQ chỉ nạp luật và trả dictVersion N (L2038). (3) Thứ tự ghi trong T-SEQ: lưu sản phẩm (L2023) trước, ngành (L2029) sau, ngược với lý do của A-F02-119 ("DRAFT trước để một lần kill không để lại READY với đầu vào luật đã đổi").
  Vị trí: 3.1 LD_ProductEntry_UC_001_SQ_002 (L2010–L2045); 2.3 #16; 2.4 #32, #40; QA Log A-F02-119, A-F02-146.
  Bằng chứng: SAD L60, L3437; A-SP-03 (pha đổi chỉ qua updatePhase); SRS BR-008 (TPBVSK cần câu bắt buộc).
  Hậu quả runtime: người cài đặt hạ pha bên trong `addCategory` (đi vòng updatePhase, trái A-SP-03) hoặc không hạ; phiên READY giữ luật cũ, thiếu câu bắt buộc TPBVSK khi vào live; `dict_version` của phiên không đổi nên luật nạp lại không khớp bản ghim. Điểm thứ tự ghi và kill giữa hai lần ghi chuyển cho dynamic review.
Suggestion: Chọn một: ProductEditor gọi `updatePhase(DRAFT)` trước `ProductRepository.save` khi ngành mới (thêm dòng 2.3 ProductEditor → SessionRepository.updatePhase, thêm ProductEditor vào consumer #32, sửa ghi chú L2029), hoặc nói rõ addCategory thực hiện việc đó. Thêm tham số `dictVersion` cho `addCategory` (hoặc một đường ghi riêng), hoặc bỏ câu "ghim lại" khỏi A-F02-146.
```

### F06 — `.value` của StateFlow đọc một lần khi tính luật, SAD không nêu việc chờ giá trị đã nạp

Dữ liệu: IF-81, IF-82, IFC-81, IFC-82, REL-34, REL-35, REL-74, STA-08, CND-03

```text
Severity: Medium
Type: Request
Description: [ST-B6] SessionRulesLoader đọc PersonalKeywordStore.current().value và EntitlementRepository.current().value.plan một lần, không nêu cách chờ giá trị đã nạp; SAD F13 ghi giá trị là Free cho tới lần xác định đầu tiên.
  Chi tiết: 11 sequence có hai step đọc `.value` (ví dụ L1188–L1189, L2035–L2036); A-F02-106 và A-SP-23 quy định `RulesQuery.plan` lấy từ `current().value.plan`. SAD F13 2.4 hàng 1 (L487): "the value is Free until the first resolution at app start"; SAD F05 mô tả bộ tính luật "narrows them for the Free plan" (L255). 2.3 #34, #35 (L796–L797) ghi loại "Flow Subscription" dù chỉ đọc giá trị hiện tại một lần; cùng chỗ lệch giữa loại quan hệ và cơ chế ở 2.3 #74 (ReportRepository → SessionRepository ghi "Flow Subscription" cho get, updatePhase là lời gọi). `AuthRepository.ownerId()` cũng được đọc bằng `.value` lúc ghi.
  Vị trí: 2.3 #34, #35, #74; 2.4 #81, #82 (L931–L932); 3.1 các step 2.1.2.1.1.2..3 và tương ứng ở 11 sequence; QA Log A-F02-106.
  Bằng chứng: SAD F13 L487; SAD F05 L255; A-SP-23.
  Hậu quả runtime: chủ Pro tạo phiên ngay sau khi mở app có thể bị tính luật theo gói Free (đã thu hẹp) và `dictVersion` ghim vào phiên, hoặc từ khóa riêng chưa nạp nên luật hiệu lực thiếu từ do bạn thêm, cho tới khi phiên được sửa. Câu bắt buộc theo yêu cầu AC-SES-001 không bị ảnh hưởng.
Suggestion: Ghi ở A-F02-106 hoặc 2.4 #81, #82 hành vi khi giá trị chưa nạp (chờ giá trị đầu đã xác định, hoặc tính theo Free rồi tính lại khi phiên mở), thống nhất với chủ của hai StateFlow; đổi loại 2.3 #34, #35 thành "Repository Dependency" (đọc một lần), và ghi chú loại của #74.
```

## C. Interface

### F07 — Danh sách bên gọi / bên dùng cổng của F02 lệch giữa các SAD

Dữ liệu: IF-32, IF-79, IF-80, IF-81, IF-82, IF-92, IFC-32, IFC-79, IFC-80, IFC-81, IFC-82, IFC-92, REL-87, STA-01

```text
Severity: Medium
Type: Confirm
Description: [ST-C2] SAD F05, F10, F12, F13 coi `SetupViewModel` là bên gọi cổng của F02 (không có ở F02), consumer của updatePhase (2.4 #32) thiếu PreCheckService, và F12 mong F02 gọi sync(SESSION_SETUP) còn F02 không gọi.
  Chi tiết: (a) `SetupViewModel`: SAD F05 R-01..R-04 (L139–L142), SAD F13 R-26 (L166) và 2.4 hàng 1 (L487), SAD F12 R-01 (L148), R-22 (L169), R-33 (L180), SAD F10 R-19, R-30..R-32; shared_ports.md SP-06 ghi "SessionRepository callers (SetupViewModel)" (L60). F02 không có thành phần đó: bên gọi `EffectiveRulesResolver.resolve` và đọc `DictionaryStore.snapshot`, `PersonalKeywordStore.current`, `EntitlementRepository.current` là SessionRulesLoader (Domain, 2.3 #33..#36); `DictionaryStore.categories` do SessionEditor và ProductEditor gọi; Q-if-F02-01 (Closed) coi cột Consumers chỉ để tham khảo. SAD F05 còn xếp bên gọi ở Presentation, trong khi F02 đặt ở Domain. (b) `updatePhase` (2.4 #32, L882): consumer ghi SessionEditor, ScriptEditor, LiveEngine, ReportRepository; SAD F04 R-16 (L168) ghi PreCheckService đặt DRAFT → READY qua cùng hàm, SAD F10 R-129 (L325) ghi CheckpointWriter; chính F02 L60 và L3437 nói "READY is set by PreCheck". (c) `sync(SESSION_SETUP)`: SAD F12 R-01 (L148), 2.2.2 hàng 1 (L357), `DictSyncTrigger.SESSION_SETUP` (L474) và T-SEQ của SAD F12 dòng 1183–1203 để F02 gọi khi tạo phiên; F02 A-F02-145 quyết định không gọi sync khi tạo hay nhân bản phiên (offline-first). F10 còn kỳ vọng F02 hiện "Tiếp tục phiên" (xem F04).
  Vị trí: 2.4 #32 (L882), #79..#82 (L929–L932), #92 (L942); 2.3 #33..#36; QA Log A-F02-145, Q-if-F02-01.
  Bằng chứng: các dòng của SAD F05, F10, F12, F13, F04 nêu trên; shared_ports.md L60; A-SP-03 và A-SP-27 (A-SP-27 chỉ ràng buộc bên gọi từ PRECHECK trở đi, không nói tới DRAFT → READY).
  Hậu quả runtime: trigger SESSION_SETUP và throttle 15 phút của F12 không có bên kích hoạt; người cài đặt F05, F12, F13 viết một lớp `SetupViewModel` không có trong F02; danh sách consumer của #32 không dùng được để kiểm bên nào được ghi chuyển pha nào.
Suggestion: Cần quyết định một lần cho cả hệ thống: (1) đổi tên bên gọi trong SAD F05, F12, F13 và shared_ports.md thành SessionRulesLoader / SessionEditor / ProductEditor / SessionDuplicator (hoặc F02 đặt lại tên); (2) F12 bỏ trigger SESSION_SETUP khỏi danh sách bên gọi, hoặc F02 thêm một lời gọi không chờ `DictionarySyncManager.sync(SESSION_SETUP)` và sửa A-F02-145; (3) thêm PreCheckService và CheckpointWriter vào consumer của #32.
```

## Không kiểm tra được

- Phiên bản Room của dự án để biết `@Upsert` (Room 2.5.0 trở lên) dùng được hay phải dùng `@Insert(onConflict = REPLACE)` ở `SessionDao.upsert`: QA Log A-F02-117 ghi "chưa kiểm chứng".
- Tên lớp hợp đồng của bộ chọn tệp và MIME của `.md` ở từng nhà cung cấp tài liệu (kể cả thời gian chặn của `openInputStream` với Drive): A-F02-130, A-F02-129 ghi "chưa kiểm chứng"; không đổi thiết kế.
- Việc Android 10 trở lên chỉ cho ứng dụng có tiêu điểm đọc clipboard (A-F02-129, "chưa kiểm chứng trên thiết bị").
- Hilt scope của bốn ViewModel, use case Domain và ba repository: SAD không ghi scope nên ST-A15 chỉ kiểm tên, package, layer, Component ID.
- Q-spec-F02-20 (Free có chặn thời lượng 30 phút ở S04 hay không, trái A-F09-005 của F09) còn Open với assumption A-F02-125 của tác giả: không phải finding; chuyển cho bước Dependency toàn cục.
- Hai dòng #93, #94 (`PreCheckPanel.render`, `PanicEditorPane.render`) chưa có trong shared_ports.md (Q-if-F02-06 Open, A-F02-152): đối chiếu chữ ký với F04 và F09 sau khi hai bên chốt.
- Phần dòng chảy ở INIT (UiState đầu chưa chờ giá trị đầu của `observePhase` và `observe`, thứ tự ghi giữa hai lần ghi ở F05, hủy collector chỉ vẽ cho S07): thuộc dynamic review.
