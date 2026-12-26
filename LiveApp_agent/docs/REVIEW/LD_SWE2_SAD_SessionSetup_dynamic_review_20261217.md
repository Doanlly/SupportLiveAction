# Dynamic Design Review — LD_SWE2_SAD_SessionSetup.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_SessionSetup.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_SessionSetup_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/SessionSetup_QA_Log.md (57 assumption A-F02-101..157, 15 câu Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_SessionSetup/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_SessionSetup_static_review_20261217.md (8 finding) và bảng ../../docs/REVIEW/LD_SWE2_SAD_SessionSetup/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 1 | 0 | 1 |
| Medium | 3 | 0 | 0 | 5 | 8 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 3 | 0 | 1 | 5 | 9 |

Phạm vi: 43 ma trận 3.1 (INIT + 42 scenario SRS) và 43 T-SEQ, 862 dòng MAP (DD-02), 338 dòng state (DD-03), 43 sequence (DD-04). Cả 42 scenario đều có ma trận đã điền và T-SEQ cùng ID; thứ tự layer của participant đúng ở cả 43 sequence (0 lệch, kiểm bằng script); 81 cặp From / To của T-SEQ đều có dòng 2.3 (static đã kiểm). 90 dòng `ARW-` do công cụ sinh đều là báo nhầm của công cụ (xem "Không kiểm tra được").

Điểm nặng nhất là F01 (Serious / Question): INIT mở S03 nhưng không step nào gọi `LiveEngine.recoverableSession`, nên phiên LIVE bị kill không bao giờ được đánh dấu RECOVERABLE trong phạm vi F02. Các điểm Medium: Input State của 9 scenario TemplateLibrary ghi "0 kịch bản" trái Given (F02); `ProductEditor` ghi sản phẩm rồi mới hạ READY về DRAFT, ngược A-F02-119 và hai sequence cùng luồng con (F09); lỗi ghi không có step trả về ViewModel (F06) và nhân bản bị kill giữa chừng để lại phiên dở dang (F07); INIT chỉ huỷ collector của S07 (F03); `update` / `addCategory` ghi cả dòng không đọc dòng (F05); UiState đầu phát trước emission đầu (F04); 42 sequence `ref [LD_SessionSetup_INIT_SQ_001]` không giới hạn step (F08, mẫu chung nhiều SAD).

## Đã báo ở static review

- F01 (static) — `ScriptRepository` không có nguồn `owner_id` để đóng dấu bản ghi kịch bản — ảnh hưởng 78 step / 26 sequence (STP-0003, STP-0005, STP-0059, STP-0061, STP-0077, STP-0079, STP-0095, STP-0097, STP-0113, STP-0115, STP-0156, STP-0158, STP-0174, STP-0176, STP-0218, STP-0220, STP-0246, STP-0248, STP-0252, STP-0254, STP-0257, STP-0259, STP-0290, STP-0292, STP-0296, STP-0298, STP-0301, STP-0305, STP-0326, STP-0328, STP-0343, STP-0345, STP-0371, STP-0373, STP-0396, STP-0400 … STP-0401, STP-0403, STP-0434, STP-0438 … STP-0439, STP-0441, STP-0453, STP-0457, STP-0464, STP-0468, STP-0527, STP-0531 … STP-0532, STP-0534, STP-0549, STP-0553, STP-0567, STP-0571 … STP-0572, STP-0574, STP-0603, STP-0607 … STP-0608, STP-0610, STP-0639, STP-0643 … STP-0644, STP-0646, STP-0675, STP-0679 … STP-0680, STP-0682, STP-0726, STP-0730 … STP-0731, STP-0733, STP-0762, STP-0766 … STP-0767, STP-0769, STP-0855, STP-0859; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-07, SEQ-08, SEQ-13, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-22, SEQ-24, SEQ-25, SEQ-26, SEQ-30, SEQ-31, SEQ-32, SEQ-33, SEQ-34, SEQ-35, SEQ-38, SEQ-39, SEQ-43)
- F05 (static) — `addCategory` ẩn việc hạ READY về DRAFT và việc ghim lại `dict_version`, lệch A-F02-119 — ảnh hưởng 2 step / 1 sequence (STP-0348 … STP-0349; SEQ-18)
- F06 (static) — `.value` của StateFlow đọc một lần khi tính luật — ảnh hưởng 33 step / 11 sequence (STP-0052, STP-0056 … STP-0057, STP-0070, STP-0074 … STP-0075, STP-0088, STP-0092 … STP-0093, STP-0106, STP-0110 … STP-0111, STP-0127, STP-0131 … STP-0132, STP-0149, STP-0153 … STP-0154, STP-0167, STP-0171 … STP-0172, STP-0211, STP-0215 … STP-0216, STP-0239, STP-0243 … STP-0244, STP-0283, STP-0287 … STP-0288, STP-0353, STP-0357 … STP-0358; SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-13, SEQ-15, SEQ-16, SEQ-18)
- F07 (static) — danh sách bên gọi / bên dùng cổng của F02 lệch giữa các SAD — ảnh hưởng 63 step / 13 sequence (STP-0012, STP-0015, STP-0020, STP-0025, STP-0052, STP-0054 … STP-0057, STP-0070, STP-0072 … STP-0075, STP-0088, STP-0090 … STP-0093, STP-0106, STP-0108 … STP-0111, STP-0127, STP-0129 … STP-0134, STP-0149, STP-0151 … STP-0154, STP-0167, STP-0169 … STP-0172, STP-0211, STP-0213 … STP-0216, STP-0239, STP-0241 … STP-0244, STP-0283, STP-0285 … STP-0288, STP-0353, STP-0355 … STP-0358, STP-0478 … STP-0479; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-13, SEQ-15, SEQ-16, SEQ-18, SEQ-27)
- F08 (static) — nhãn nút panic có hai bản (`SessionTypeDefaults.panicLabels` và nhãn của F09) — ảnh hưởng 6 step / 3 sequence (STP-0195 … STP-0196, STP-0202 … STP-0203, STP-0227 … STP-0228; SEQ-11, SEQ-12, SEQ-14)
- F02, F03, F04 (static) — không gắn với step cụ thể của ma trận (Navigate không có bên thực hiện; `free_limit_reached` không có cạnh tới S13; đề nghị "Tiếp tục phiên" ở S03); xem mục "Kiểm các điểm static chuyển sang".

## Kiểm các điểm static chuyển sang

| # | Điểm static giao | Kết quả kiểm bằng step / sequence | Finding |
|---|---|---|---|
| 1 | Dòng chảy ở INIT | Đăng ký collector đúng thứ tự (ViewModel → repository → DAO; ProductEditor / ScriptEditor đọc `SessionRepository.get` trước khi publish) ở bốn màn; thiếu huỷ ngoài S07, bước 5 là việc của F04, UiState đầu phát sớm | F03, F04 |
| 2 | `owner_id` của `ScriptRepository`, nguồn `ownerId` khi lưu kịch bản | Xác nhận: `ScriptRepository.saveScript(sessionId, draft)` (L2219, L2318, L2644, L2767, L2841, L2913) và `ScriptRepository.copyScript(...)` (L1821) không nhận `ownerId` và không gọi `AuthRepository.ownerId` ở bước ghi; trong khi `SessionRepository.create` (L1807) và `ProductRepository.save` (L2024) có. `ownerId` do `ScriptEditor` / `SessionDuplicator` đọc chỉ để đếm (L2363, L1818) và không được truyền xuống | Đã báo static F01; không finding mới |
| 3 | Giới hạn Free 3 kịch bản đếm theo chủ | Cơ chế đúng: `EntitlementRepository.canSaveScript(ownerId)` → `ScriptRepository.countSaved(ownerId)` → `ScriptDao.countSaved(ownerId)` ("owner_id = ownerId and deleted_at is null", L2366); khách đếm riêng (L2383). Đếm và ghi là hai lệnh riêng nhưng nằm sau cờ `busy` (single-flight), chấp nhận được. Sai ở Input State của scenario | F02 |
| 4 | `addCategory` tự hạ READY về DRAFT "trong cùng lần ghi" so với A-F02-119; ghim `dict_version` (A-F02-146) | Lệch xác nhận: `LD_ProductEntry_UC_001_SQ_002` ghi sản phẩm (L2023) trước, `addCategory` (L2029) không nhận `dictVersion` và không có step `updatePhase`; `SessionRulesLoader.load` trả "dictVersion N" (L2038) nhưng không step nào ghi lại. Hai sequence khác làm đúng (`updatePhase` trước khi ghi) | F09, F05; static F05 |
| 5 | `free_limit_reached` chỉ là snackbar ở 4 sequence, không cạnh tới S13 | Xác nhận: `LD_TemplateLibrary_UC_001_SQ_004` (L2371), `LD_TemplateLibrary_UC_001_SQ_005` (L2412), `LD_TemplateLibrary_UC_004_SQ_002` (L2708), `LD_TemplateLibrary_UC_005_SQ_012` (L3427) kết thúc ở S07 sau `ShowSnackbar`; đồ thị DD-09 không có cạnh S07 → S13 (SGR-07) | Đã báo static F03; không finding mới |
| 6 | Bên gọi cổng F02 là `SetupViewModel` ở SAD khác, F02 không có | Xác nhận ở INIT: participant P9..P12 là `SessionListViewModel`, `SessionFormViewModel`, `ProductViewModel`, `ScriptEditorViewModel` (L1079); không có `SetupViewModel`. Hệ quả step: lời gọi `LiveEngine.recoverableSession` mà SAD F10 giao cho `SetupViewModel` không có chủ ở F02 | Đã báo static F07; hệ quả ở F01 |
| 7 | "Tiếp tục phiên" và xin quyền micro ở S03 (Q-des-F10-07 Open) không có step | Xác nhận: INIT bước 1 (L1083–L1091) và hai sequence mở S03 (`LD_SessionManagement_UC_003_SQ_001`, `LD_SessionManagement_UC_003_SQ_002`) không có lời gọi `LiveEngine.recoverableSession`, `resume`, `declineResume`, không có `ActivityResultLauncher` cho quyền micro. Thêm tác động trạng thái phiên (RECOVERABLE) | F01; static F04 |
| 8 | Effect `Navigate` không có bên thực hiện | Xác nhận: `UiEffect Navigate(route = products, sessionId)` (L1406) kết thúc ở "S05 displayed" không có step nhận; INIT dùng actor `System` "navigate to route …" (L1083, L1092, L1104, L1116). Đồ thị DD-09: S05 (SGR-04) và S07 (SGR-05) không có cạnh ra | Đã báo static F02; không finding mới |
| 9 | `.value` của `PersonalKeywordStore` / `EntitlementRepository` đọc một lần | Xác nhận ở 11 sequence (static đã liệt kê). Bổ sung theo step: `dictVersion` lấy từ `DictionaryStore.snapshot()` (L1187, L1390), không phụ thuộc `.value`, nên phần hậu quả "dictVersion ghim vào phiên" của static F06 không xảy ra; chỉ `RulesQuery.plan` và từ khóa riêng bị ảnh hưởng | Đã báo static F06; không finding mới |

## E. Scenario coverage

### F02 — Input State của 9 scenario TemplateLibrary ghi "0 kịch bản" / "Session DRAFT", trái Given của SRS và Note của chính T-SEQ

Dữ liệu: SCN-009, SCN-010, SCN-016, SCN-023, SCN-024, SCN-025, SCN-026, SCN-027, SCN-028, SCN-029, SCN-031, SCN-043, STC-083, STC-085, STC-087, STC-089, STC-195, STC-197, STC-202, STC-204, STC-205, STC-210, STC-211, STC-212, STC-217, STC-218, STC-219, STC-224, STC-225, STC-226, STC-228, STC-233, STC-235, STC-240, STC-241, STC-255, STC-256, STC-257, STC-336, STC-337, STC-338, SEQ-09, SEQ-10, SEQ-16, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27, SEQ-28, SEQ-29, SEQ-31, SEQ-43

```text
Severity: Medium
Type: Defect
Description: [SD-E2] Input State của 9 scenario TemplateLibrary ghi "script rows of the owner = 0" hoặc "Session DRAFT", trái Given của SRS và Note của T-SEQ; một số Output State thiếu số kịch bản đã lưu.
  Chi tiết: Mẫu "Scripts of the session = 0 | script rows of the owner = 0 | Plan = Free or Pro" được chép vào các scenario mà Given cần ít nhất một kịch bản.
    (1) `LD_TemplateLibrary_UC_001_SC_EXCEPTION_001`: Given "The Free user holds 3 saved scripts" (SRS L999+), nhưng Input State (L2342) và `Input States:` của T-SEQ (L2355) ghi 0 kịch bản và "Plan = Free or Pro"; Note #2.1 "3 saved scripts" (L2360), #2.1.2.2 "Free: 3 of 3 used" (L2364) và #2.1.2.2.1 "owner holds 3 saved scripts" (L2365) mới có số 3. Cùng lỗi ở `LD_TemplateLibrary_UC_001_SC_EXCEPTION_002` (khách giữ 3 kịch bản, L2383), `LD_TemplateLibrary_UC_004_SC_EXCEPTION_001` (L2676) và `LD_TemplateLibrary_UC_005_SC_EXCEPTION_004` (L3376).
    (2) `LD_TemplateLibrary_UC_001_SC_EDGE_001`: Given "holds 2 saved scripts" (SRS L968+, mô tả L2287), Input State "script rows of the owner = 0" (L2291), Output State "saved scripts of the owner = 3" (L2297): 0 + 1 không bằng 3.
    (3) `LD_TemplateLibrary_UC_002_SC_MAIN_001`: Given "session is in READY state", "holds 3 saved scripts", Output "saved scripts = 2" (SRS L1064+, mô tả L2431), nhưng Input State "Session DRAFT", "Scripts of the session = 0", "script rows of the owner = 0" (L2435, L2451); Note #2.1.1.1 lại ghi "phase = READY" (L2458) và `alt [phase is READY]` (L2460).
    (4) `LD_TemplateLibrary_UC_001_SC_ALTERNATE_001` (sửa khối của kịch bản có sẵn, "script count stays 1"), `LD_TemplateLibrary_UC_003_SC_MAIN_001` và `LD_TemplateLibrary_UC_003_SC_EXCEPTION_001` (kéo thả khối của kịch bản 5 khối, L2509, L2565): Input State ghi 0 kịch bản.
    (5) `LD_SessionManagement_UC_001_SC_EXCEPTION_001` và `LD_SessionManagement_UC_001_SC_EXCEPTION_002`: Input State "S04 open, form valid" (L1520, L1556) trong khi form có `categories = {}` / `custom duration = 241`; "valid" trái Given của scenario.
    (6) Output State của `LD_SessionManagement_UC_003_SC_EXCEPTION_001` (L1873) để ScriptRepository và ScriptDao là "—": không ghi "saved scripts of the owner = 3, 0 script rows của bản sao" dù Then là "không chép kịch bản" (mô tả L1858).
  Vị trí: các ma trận 3.1 và `Input States:` của T-SEQ ở các dòng nêu trong Chi tiết (TemplateLibrary L2243–L3376, SessionManagement L1520, L1556, L1862, L1873).
  Bằng chứng: SRS `LD_TemplateLibrary_UC_001_SC_EDGE_001`, `LD_TemplateLibrary_UC_001_SC_EXCEPTION_001`, `LD_TemplateLibrary_UC_001_SC_EXCEPTION_002`, `LD_TemplateLibrary_UC_002_SC_MAIN_001` (Given và Input Data State: "Saved scripts of the user = 2 / 3", "Session state = READY"); SD-E2 mục 1 (Given phải có ở Input State và không mâu thuẫn).
  Hậu quả runtime: ca kiểm thử sinh từ Input State sẽ chạy với 0 kịch bản nên `EntitlementRepository.canSaveScript` cho phép và lệnh lưu thành công, không bao giờ chạy nhánh từ chối của năm scenario Free; ca biên 2 → 3 không kiểm được; ca xoá kịch bản chạy với phiên DRAFT nên không kiểm `updatePhase(DRAFT)` (A-F02-118).
Suggestion: Sửa Input State theo Given của SRS: ScriptDao "script rows of the owner = 2" cho `LD_TemplateLibrary_UC_001_SC_EDGE_001`; "= 3" và "Plan = Free" (khách: "owner = guest, 3 scripts, 5 scripts of other owners") cho `LD_TemplateLibrary_UC_001_SC_EXCEPTION_001`, `LD_TemplateLibrary_UC_001_SC_EXCEPTION_002`, `LD_TemplateLibrary_UC_004_SC_EXCEPTION_001`, `LD_TemplateLibrary_UC_005_SC_EXCEPTION_004`; "Session READY", "Scripts of the session = 1 (5 blocks)", "saved scripts = 3" cho `LD_TemplateLibrary_UC_002_SC_MAIN_001`; "Scripts of the session = 1" cho `LD_TemplateLibrary_UC_001_SC_ALTERNATE_001`, `LD_TemplateLibrary_UC_003_SC_MAIN_001`, `LD_TemplateLibrary_UC_003_SC_EXCEPTION_001`; đồng bộ cả dòng `Input States:` của T-SEQ. Thêm Output State "saved scripts of the owner = 3, 0 rows written" cho các scenario từ chối và "0 script rows của bản sao" cho `LD_SessionManagement_UC_003_SC_EXCEPTION_001`. Đổi "form valid" thành "form filled; categories = {}" và "form filled; duration = 241".
```

### F03 — INIT chỉ huỷ collector của S07; không có bước huỷ cho S03, S04, S05, `PreCheckService`, và `ProductDao.items` được đọc hai lần

Dữ liệu: SCN-001, SEQ-01, STP-0032, STP-0033, STP-0043, STP-0044, STP-0045, STP-0046, STP-0047, LFC-01, LFC-02, LFC-03, LFC-04, LFC-05

```text
Severity: Medium
Type: Request
Description: [SD-E3] INIT đăng ký collector cho bốn màn nhưng bước 6 chỉ huỷ collector của S07; S03, S04, S05, PreCheckService và SessionDao.observePhase không có bước huỷ, và ProductDao.items bị đọc hai lần ở bước 4.
  Chi tiết: (1) Bước 1..4 đăng ký `observeSessions`, `observePhase`, `ProductRepository.observe`, `observeScript` và các `effects` (L1084–L1131); bước 5.1 đăng ký `ScriptRepository.savedEvents` (L1135). Bước 6 "leave S07 (back)" (L1136–L1140) chỉ huỷ `ScriptEditorViewModel` (observeScript, observePhase) và `ScriptRepository` → `ScriptDao.observe` (6.1.1.1); 6.1.2 dừng ở `SessionRepository.observePhase` mà không huỷ `SessionDao.observePhase` (so với 6.1.1.1 có xuống `ScriptDao`). Không có bước cho Back khỏi S04 / S05 và không có bước huỷ collector của `PreCheckService` ở 5.1. (2) Bước 5 (L1134–L1135) vẽ lại việc F04 tự làm: `System → PreCheckService` "start the pre-check panel" và đăng ký `ScriptRepository.savedEvents()`, khác T-SEQ của SAD F04 dòng 558 (INIT của F04: `PreCheckService` tạo bằng constructor, "starts no collector (A-F04-120)"), dòng 569 (`PreCheckViewModel` gọi `PreCheckService.open`) và dòng 575 (`close` huỷ collector), nên F02 và F04 mô tả hai trigger khác nhau cho cùng collector. (3) `ProductDao.items(sessionId)` đọc hai lần trong cùng bước 4: 4.1.1.1.2 (qua `SessionRepository.config`, L1121) và 4.1.1.2.1 (qua `ProductRepository.products`, L1123); A-F02-148 chưa giải thích vì sao `config` cần ảnh chụp sản phẩm.
  Vị trí: 3.1.1.2 INIT, bước 4 (L1116–L1131), bước 5 (L1134–L1135), bước 6 (L1136–L1140); `LD_SessionSetup_INIT_SQ_001`.
  Bằng chứng: SD-E3 ("mọi collector có bước đăng ký và bước huỷ"); T-SEQ của SAD F04 dòng 558, 569, 575; QA Log A-F04-120, A-F02-148.
  Hậu quả runtime: nếu hiện thực đúng T-SEQ, `SessionDao.observePhase` và collector của `PreCheckService` tiếp tục sống sau khi rời S07 (Room giữ observer tới khi scope bị huỷ); không có đặc tả để kiểm collector của S04 / S05 bị huỷ khi Back; `PreCheckService` có thể bị mở hai lần (bước 5 của F02 và `open` của F04).
Suggestion: Thêm bước 6 tương ứng cho Back khỏi S04 và S05 (huỷ `uiState`, `effects`, `observePhase`, `observe`) và cho `PreCheckService` (huỷ `savedEvents`); thêm nhánh `SessionDao.observePhase` vào 6.1.2; bỏ bước 5 hoặc đổi thành tham chiếu T-SEQ của SAD F04 (một trigger duy nhất); bỏ một trong hai lần đọc `ProductDao.items` hoặc ghi lý do trong A-F02-148.
```

## F. Step realization

### F04 — UiState đầu tiên của S03, S04, S05, S07 được phát trước emission đầu của `observePhase` / `observeAll`; `editable` và `ownerId` không có step

Dữ liệu: SCN-001, SEQ-01, STP-0002, STP-0010, STP-0019, STP-0029, STM-11, STM-13, LFC-01, LFC-02, LFC-03, LFC-04

```text
Severity: Medium
Type: Request
Description: [SD-F3] INIT phát UiState đầu của bốn màn ngay sau khi đăng ký, trước khi `observePhase` / `observeAll` phát giá trị đầu; giá trị ban đầu của `editable` và việc nhận `ownerId` không có step.
  Chi tiết: 2.1.3 (L1102), 3.1.4 (L1114) và 4.1.4 (L1130) "publish the first ... UiState" là step nội bộ đặt sau lệnh đăng ký `observePhase` (L1100, L1113, L1129) nhưng không có step nhận emission đầu; UiState (2.4 / L989–L996) có `editable` mà không nêu giá trị khi chưa có pha, trong khi A-F02-121 định nghĩa `editable = phase in {DRAFT, READY}`. Ở S03, 1.1.2.2 đọc `AuthRepository.ownerId()` và 1.1.2.3 gọi `SessionDao.observeAll(ownerId)` (L1088–L1089) nhưng không step nào nhận `ownerId` hay nói nó đổi (đăng nhập, khách → tài khoản) thì phải đăng ký lại.
  Vị trí: INIT 1.1.2.2 (L1088), 1.1.2.3 (L1089), 2.1.3 (L1102), 3.1.4 (L1114), 4.1.4 (L1130); `LD_SessionSetup_INIT_SQ_001`.
  Bằng chứng: SD-F3 ("component không dùng thông tin chưa nhận; Flow chỉ phát sinh sau khi đăng ký"); QA Log A-F02-121; 2.4 UiState (L989–L996).
  Hậu quả runtime: nếu UiState đầu có `editable = true` mặc định, nút ghi sáng trong khoảng giữa hai emission với phiên đã ở pha khoá; nếu `false`, form DRAFT nhấp nháy khoá; `observeAll(ownerId)` không đổi theo chủ mới nếu hiện thực bằng một `collect` cố định.
Suggestion: Ghi giá trị ban đầu của `editable` ở A-F02-121 (khuyến nghị `false` đến khi nhận pha đầu) và thêm step nhận emission đầu của `observePhase` trước khi phát UiState có form; ghi ở 1.1.2.2 rằng `observeAll` được ghép bằng `flatMapLatest` theo `ownerId` (hoặc nêu `ownerId` cố định trong vòng đời màn).
```

### F05 — `SessionRepository.update` và `addCategory` ghi cả dòng bằng `SessionDao.upsert` nhưng không có step đọc dòng hiện có

Dữ liệu: STP-0139, STP-0349, SEQ-06, SEQ-18, CNC-03

```text
Severity: Medium
Type: Request
Description: [SD-F3] `SessionRepository.update` và `addCategory` ghi cả dòng `live_sessions` bằng `SessionDao.upsert(entity)` mà không có step đọc dòng hiện có; `addCategory` chỉ nhận (sessionId, category).
  Chi tiết: 2.4 #55 mô tả `SessionDao.upsert` là "Insert or update one session row". `LD_SessionManagement_UC_001_SQ_005` (L1399–L1401): `update(sessionId, draft, dictVersion)` ghi entity với "platform = shopee, status = DRAFT, dict_version = N" mà không gọi `SessionDao.byId`; `LD_ProductEntry_UC_001_SQ_002` (L2029–L2031): `addCategory(sessionId, category)` ghi "categories = {mỹ phẩm, tpbvsk}" chỉ với hai tham số này, nên các cột còn lại (title, platform, type, planned minutes, owner_id, created_at, started_at, privacy_mode, ...) không có nguồn trong step. Các lệnh khác của cùng repository dùng cập nhật theo cột (`SessionDao.setPhase`, L1397), nên SAD đã có tiền lệ cập nhật một phần.
  Vị trí: `LD_SessionManagement_UC_001_SQ_005` #2.1.2.1.5.2 (L1401); `LD_ProductEntry_UC_001_SQ_002` #2.1.2.1.3.1.2 (L2031); 2.4 #55.
  Bằng chứng: SD-F3 (component không dùng thông tin chưa nhận); 2.4 #55; QA Log A-F02-119, A-F02-146.
  Hậu quả runtime: nếu hiện thực đúng step, entity dựng từ draft ghi đè các cột không có trong draft bằng mặc định (null / 0); nếu hiện thực thêm bước đọc không có trong SAD thì cửa sổ đọc rồi ghi cho phép mất cập nhật khi `PreCheckService.updatePhase(READY)` của F04 chạy xen giữa (CNC-03).
Suggestion: Chọn một: (a) thêm trước `SessionDao.upsert` một step `SessionRepository → SessionDao.byId(sessionId)` và ghi "copy(…) trên dòng hiện có"; hoặc (b) thêm hai câu lệnh `SessionDao.updateRules(sessionId, platform, type, categories, dictVersion, nowMs)` và `SessionDao.updateCategories(sessionId, categories, status, dictVersion, nowMs)` vào 2.4 và dùng chúng thay `upsert`. Ghi rõ cách chọn trong A-F02-146.
```

### F06 — Lỗi ghi không có step trả về ViewModel: `StorageFailed` / `storage_failed` không bao giờ được phát, nhánh `else` của nhân bản và `updatePhase` trước `deleteScript` kết thúc im lặng

Dữ liệu: STP-0267, STP-0268, STP-0270, STP-0271, STP-0307, STP-0308, STP-0310, STP-0311, STP-0478, STP-0483, SEQ-15, SEQ-16, SEQ-27, CNC-01, CNC-07, LFC-06, TRX-10

```text
Severity: Medium
Type: Defect
Description: [SD-F6] Không step nào phát hoặc ánh xạ `Result.failure(StorageFailed)`; nhánh `else [a step failed]` của nhân bản và việc `updatePhase` lỗi trước `deleteScript` kết thúc mà ViewModel không biết, `busy` không hạ.
  Chi tiết: (1) Các kiểu lỗi `StorageFailed` (L978–L981) và messageKey `storage_failed` (L1017, nơi duy nhất) không xuất hiện trong T-SEQ nào; Q-beh-F02-17 / A-F02-136 ghi "ViewModel hiện `storage_failed`", 3.2 (L3442) và A-F02-149 ghi "a failure shows a notice ... and keeps the form open". (2) `LD_SessionManagement_UC_003_SQ_001` (L1832–L1837) và `LD_SessionManagement_UC_003_SQ_002` (L1914–L1919): `else [a step failed]` gọi `SessionRepository.discard` (soft delete + `requestSync`) rồi `end`; không có step `SessionDuplicator → SessionListViewModel` trả `Result.failure`, không hạ `busy`, không phát effect. (3) `LD_TemplateLibrary_UC_002_SQ_001` L2461–L2466: `SessionRepository.updatePhase` trả `Result<Unit>` nhưng không có `alt` cho thất bại trước `ScriptRepository.deleteScript`; Note ghi "written before the delete so a failure never leaves READY without a script" và A-F02-118 ghi "nếu ghi pha lỗi thì không xóa gì". (4) Theo 3.2 (L3442) `busy` hạ khi Room phát emission mới (L2045, L2472); lệnh ghi lỗi sau khi rollback không đổi bảng nên Room không phát emission, `busy` còn true và mọi UiEvent ghi sau đó bị bỏ (single-flight, L1797).
    Q-beh-F02-17 và Q-beh-F02-15 còn Open, nhưng chỗ thiếu không nằm trong phần câu hỏi cho chủ dự án: giả định A-F02-136 / A-F02-118 của chính tác giả đã nói ViewModel hiện `storage_failed` / không xoá gì khi lỗi, chỉ là sequence chưa có step thực hiện.
  Vị trí: 2.4 L978–L981, L1017; `LD_SessionManagement_UC_003_SQ_001` #2.1.1.4.6 .. #2.1.1.4.8 (L1832–L1837); `LD_SessionManagement_UC_003_SQ_002` #2.1.1.4.6 .. #2.1.1.4.8 (L1914–L1919); `LD_TemplateLibrary_UC_002_SQ_001` #2.1.1.2.1 (L2461), #2.1.1.3 (L2466); 3.2 L3442.
  Bằng chứng: SD-F3 ("lệnh bất đồng bộ có step nhận kết quả, thành công và thất bại") và SD-F6; QA Log A-F02-136, A-F02-118, A-F02-149, Q-beh-F02-17.
  Hậu quả runtime: khi ổ đĩa đầy hoặc Room lỗi, nút Nhân bản / Xoá kịch bản không phản hồi và không có thông báo (người dùng không biết bản sao đã bị huỷ); `busy` kẹt cho tới khi ViewModel bị huỷ; nếu `updatePhase` lỗi mà vẫn xoá kịch bản thì phiên READY mất kịch bản, trái SRS `LD_TemplateLibrary_UC_002_SC_MAIN_001` (READY → DRAFT khi xoá).
Suggestion: Thêm sau `end` của khối nhân bản (L1837, L1919) một step `SessionDuplicator → SessionListViewModel` "return Result.failure(StorageFailed)", rồi `SessionListViewModel` hạ `busy` và phát `ShowSnackbar(messageKey = storage_failed)`; thêm `alt [updatePhase failed]` với `return Result.failure(StorageFailed)` trước `ScriptRepository.deleteScript` ở L2466; ghi vào 3.2 rằng `busy` hạ ở cả đường lỗi (không chỉ bằng Room emission). Một sequence mẫu cho lỗi ghi là đủ nếu SRS không có scenario riêng.
```

### F07 — Nhân bản phiên dùng nhiều transaction riêng; tiến trình bị kill giữa chừng để lại phiên DRAFT dở dang hiện ở S03 và có thể bị đồng bộ

Dữ liệu: STP-0235, STP-0236, STP-0240, STP-0245, STP-0251, STP-0257, STP-0260, STP-0266, STP-0279, STP-0280, STP-0284, STP-0289, STP-0295, STP-0301, STP-0306, SEQ-15, SEQ-16, TRX-10, CNC-06

```text
Severity: Medium
Type: Request
Description: [SD-F6] Nhân bản ghi dòng phiên mới trước rồi chép sản phẩm, kịch bản, mốc bằng các transaction riêng; kill giữa chừng để lại phiên DRAFT thiếu dữ liệu, hiện ở S03 và có thể đã được đồng bộ.
  Chi tiết: `LD_SessionManagement_UC_003_SQ_001`: `SessionRepository.create` ghi dòng phiên mới và gọi `requestSync` (L1806–L1810) trước; sau đó `ProductRepository.copyAll` (L1812–L1817), `ScriptRepository.copyScript` (L1821–L1827) và `TimelineRepository.copyItems` (L1831) mỗi lệnh một transaction và một `requestSync`. Chỉ lỗi được trả về mới kích hoạt `discard` (L1832–L1837); nếu tiến trình bị kill (hoặc `Dispatchers` bị huỷ do đóng màn) sau `create`, không còn ai chạy `discard`. Room đã phát emission nên phiên mới (cùng tên, 0 sản phẩm) hiện ở S03 và `SyncEngine.requestSync` có thể đã đẩy nó lên máy chủ. A-F02-136 bác một transaction chung vì `TimelineRepository` thuộc F06 ở module khác; Q-beh-F02-17 chỉ nói lỗi trả về, không nói kill.
  Vị trí: `LD_SessionManagement_UC_003_SQ_001` #2.1.1.3 .. #2.1.1.4.8 (L1806–L1837); `LD_SessionManagement_UC_003_SQ_002` (L1896–L1919); QA Log A-F02-136, Q-beh-F02-17.
  Bằng chứng: SD-F6 ("process death ... không nửa chừng"); SRS `LD_SessionManagement_UC_003_SC_MAIN_001` (bản sao có sản phẩm, kịch bản, mốc).
  Hậu quả runtime: sau một lần kill đúng lúc, S03 có phiên DRAFT thiếu sản phẩm / mốc; người dùng có thể chạy tiền kiểm và bắt đầu live với bản sao thiếu; bản dở dang có thể đã nằm trên máy chủ.
Suggestion: Ghi quyết định cho trường hợp kill ở A-F02-136 và chọn một cơ chế: (a) hoãn `requestSync` của `create`, `copyAll`, `copyScript`, `copyItems` để chỉ gọi một lần sau bước cuối thành công; (b) thêm một cột / cờ "đang nhân bản" trên dòng phiên mới, ẩn khỏi `observeAll` cho tới khi bước cuối thành công, và thêm một step dọn (soft delete) các dòng còn cờ ở INIT bước 1. Không đề xuất một transaction chung vì A-F02-136 đã bác.
```

## G. Sequence (T-SEQ)

### F08 — 42 sequence `ref [LD_SessionSetup_INIT_SQ_001]` không giới hạn step, nên không biết sequence dùng phần nào của INIT (mẫu chung nhiều SAD)

Dữ liệu: SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32, SEQ-33, SEQ-34, SEQ-35, SEQ-36, SEQ-37, SEQ-38, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43

```text
Severity: Medium
Type: Request
Description: [SD-G3] Cả 42 sequence mở đầu bằng `ref [LD_SessionSetup_INIT_SQ_001]` không ghi "Step n", trong khi INIT gồm bốn màn và bước huỷ; Output của INIT không nêu các màn và collector mà Input States của chúng giả định.
  Chi tiết: Mẫu chung nhiều SAD (đã gặp ở SAD F06 và SAD F08); sửa cơ học được bằng cách ghi `Step n` / `Steps n to m` vào Note của hàng `ref`. Hàng `ref` ở #1 của mọi sequence có Note kiểu "S04 open, collectors registered" (ví dụ L1180, L1794, L2015, L2358, L2454). INIT gồm 6 bước (L1083–L1140): Step 1 mở S03, Step 2 mở S04, Step 3 mở S05, Step 4 mở S07, Step 5 khởi động `PreCheckService`, Step 6 huỷ collector của S07 (xem F03); Output State của INIT (L1072) chỉ ghi ba ViewModel "Ready" và `ScriptEditorViewModel` "Ready; Cleared", không có màn hình hay `PreCheckService` collecting, trong khi `Input States:` của sequence ghi "S07 open", "PreCheckService = collecting". Việc ghép cả bước 6 (huỷ) vào chuỗi trạng thái của mọi sequence khiến công cụ coi collector đã bị huỷ trước khi sequence chạy.
    Sequence liên quan (đủ 42): `LD_SessionManagement_UC_003_SQ_001`, `LD_SessionManagement_UC_003_SQ_002` (S03, Step 1); `LD_SessionManagement_UC_001_SQ_001`, `LD_SessionManagement_UC_001_SQ_002`, `LD_SessionManagement_UC_001_SQ_003`, `LD_SessionManagement_UC_001_SQ_004`, `LD_SessionManagement_UC_001_SQ_005`, `LD_SessionManagement_UC_001_SQ_006`, `LD_SessionManagement_UC_001_SQ_007`, `LD_SessionManagement_UC_001_SQ_008`, `LD_SessionManagement_UC_001_SQ_009`, `LD_SessionManagement_UC_002_SQ_001`, `LD_SessionManagement_UC_002_SQ_002`, `LD_SessionManagement_UC_002_SQ_003`, `LD_SessionManagement_UC_002_SQ_004` (S04, Step 2); `LD_ProductEntry_UC_001_SQ_001`, `LD_ProductEntry_UC_001_SQ_002`, `LD_ProductEntry_UC_001_SQ_003`, `LD_ProductEntry_UC_001_SQ_004`, `LD_ProductEntry_UC_001_SQ_005` (S05, Step 3); `LD_TemplateLibrary_UC_001_SQ_001`, `LD_TemplateLibrary_UC_001_SQ_002`, `LD_TemplateLibrary_UC_001_SQ_003`, `LD_TemplateLibrary_UC_001_SQ_004`, `LD_TemplateLibrary_UC_001_SQ_005`, `LD_TemplateLibrary_UC_002_SQ_001`, `LD_TemplateLibrary_UC_003_SQ_001`, `LD_TemplateLibrary_UC_003_SQ_002`, `LD_TemplateLibrary_UC_004_SQ_001`, `LD_TemplateLibrary_UC_004_SQ_002`, `LD_TemplateLibrary_UC_005_SQ_001`, `LD_TemplateLibrary_UC_005_SQ_002`, `LD_TemplateLibrary_UC_005_SQ_003`, `LD_TemplateLibrary_UC_005_SQ_004`, `LD_TemplateLibrary_UC_005_SQ_005`, `LD_TemplateLibrary_UC_005_SQ_006`, `LD_TemplateLibrary_UC_005_SQ_007`, `LD_TemplateLibrary_UC_005_SQ_008`, `LD_TemplateLibrary_UC_005_SQ_009`, `LD_TemplateLibrary_UC_005_SQ_010`, `LD_TemplateLibrary_UC_005_SQ_011`, `LD_TemplateLibrary_UC_005_SQ_012` (S07, Steps 4 to 5).
  Vị trí: hàng `ref` (#1) của 42 sequence; Output State của INIT (L1072).
  Bằng chứng: SD-G3 ("`ref [SEQ_ID]`: so `Input States:` hiện tại với `Output:` của đích"); brief mục 8.1.
  Hậu quả runtime: người đọc và công cụ không biết sequence phụ thuộc phần nào của INIT; mọi sequence S07 ngầm giả định `PreCheckService` đang thu `savedEvents` nhưng Output của INIT không nói.
Suggestion: Đây là mẫu chung nhiều SAD, đề nghị điều phối viên xử lý hàng loạt: ghi `Step 1` (S03), `Step 2` (S04), `Step 3` (S05), `Steps 4 to 5` (S07) vào Note của hàng `ref`; thêm vào Output State của INIT các màn đã mở và `PreCheckService = collecting` (hoặc tách INIT thành bốn đoạn theo màn).
```

## H. Tương tác giữa các scenario

### F01 — Không step nào ở S03 gọi `LiveEngine.recoverableSession`, nên phiên LIVE bị kill không được đánh dấu RECOVERABLE

Dữ liệu: SCN-001, SEQ-01, STM-03, STM-04, TRX-11, LFC-01, LFC-12, SGR-08

```text
Severity: Serious
Type: Question
Description: [SD-H1] INIT mở S03 không có step gọi `LiveEngine.recoverableSession`, việc SAD F10 giao cho màn này; phiên bị kill lúc LIVE / PAUSED / FALLBACK không có đường nào về RECOVERABLE hay READY trong F02.
  Chi tiết: INIT bước 1 (L1083–L1091) chỉ đăng ký `uiState`, `observeSessions`, `effects` của `SessionListViewModel`; hai sequence mở S03 (`LD_SessionManagement_UC_003_SQ_001`, `LD_SessionManagement_UC_003_SQ_002`) cũng không có. SAD F10 (2.4 hàng 21, dòng 1151 của SAD F10: "Restore pending audio settings, mark crashed sessions and return the offer 'Tiếp tục phiên'"; A-F10-143; T-SEQ của SAD F10 dòng 3000, 3193, 3358) quy định khi mở app `SetupViewModel` gọi `LiveEngine.recoverableSession`: khôi phục âm lượng gốc trước, rồi `updatePhase(RECOVERABLE)` (có checkpoint) hoặc `updatePhase(READY)`. F02 không có `SetupViewModel` (xem static F07); registry gán S03, S04, S05 cho CMP-UI-SETUPVM nhưng các sequence của F02 dùng `SessionListViewModel`. QA Log của F02 không nhắc Q-des-F10-07 (Open: "Yêu cầu F02: `SetupViewModel` ... hiện 'Tiếp tục phiên' và xin quyền micro"). Static F04 đã báo thiếu phần đề nghị; finding này báo hệ quả trạng thái ở SD-H1: giá trị RECOVERABLE (và việc đưa LIVE / PAUSED_* / FALLBACK sau crash về READY) được giả định bởi state machine phiên nhưng không scenario hay INIT nào của F02 tạo ra.
  Vị trí: `LD_SessionSetup_INIT_SQ_001` #1 .. #1.2 (L1083–L1091); SAD F10 (LD_SWE2_SAD_LiveSessionLifecycle.md) dòng 75, 1151, 3000, 3193, 3358; QA Log của F10 (LiveSessionLifecycle_QA_Log.md): A-F10-106 (dòng 71), A-F10-143 (dòng 108), Q-des-F10-07 (Open, dòng 46).
  Bằng chứng: SD-H1 (mọi giá trị được giả định phải có scenario hoặc Initialization tạo ra; chuyển LIVE / PAUSED_* / FALLBACK / RECOVERABLE khớp state machine phiên); QA Log F10 A-F10-143; A-F02-121 (pha ngoài DRAFT / READY khoá sửa).
  Hậu quả runtime: sau khi tiến trình bị kill lúc LIVE, phiên vẫn ở LIVE / PAUSED_* / FALLBACK trong `live_sessions`; S03 liệt kê nó, A-F02-121 khoá sửa ở S04 / S05 / S07, âm lượng gốc chưa được khôi phục (A-F10-143 yêu cầu khôi phục trước) và phiên không bao giờ về READY hay RECOVERABLE trong phạm vi F02.
Suggestion: Câu hỏi cho tác giả: bên nào gọi `LiveEngine.recoverableSession` khi mở S03? (1) Nếu F02 sở hữu (theo SAD F10 và Q-des-F10-07): thêm vào INIT bước 1 một message `SessionListViewModel → LiveEngine.recoverableSession()` gọi một lần mỗi lần khởi động app, trước khi phát danh sách, kèm sequence cho "Tiếp tục" / "Bỏ" (`resume`, `declineResume`) và xin quyền micro; cập nhật 2.1, 2.3, 2.4 và thống nhất tên bên gọi với static F07. (2) Nếu F10 tự nhúng một Composable vào S03 (như `PreCheckPanel`, A-SP-38): ghi một hàng `SessionListScreen → <Composable của F10>.render(...)` ở INIT bước 1 và bỏ `SetupViewModel` khỏi SAD F10. Cả hai cách: lời gọi phải chạy đúng một lần mỗi lần khởi động và trước mọi thao tác trên danh sách.
```

### F09 — `LD_ProductEntry_UC_001_SQ_002` ghi sản phẩm trước rồi mới hạ READY về DRAFT ngầm trong `addCategory`, ngược A-F02-119 và hai sequence cùng luồng con

Dữ liệu: STP-0133, STP-0134, STP-0342, STP-0343, STP-0344, STP-0348, STP-0349, STP-0350, STP-0354, STP-0478, STP-0479, SEQ-06, SEQ-18, SEQ-27, TRX-04, CNC-03

```text
Severity: Medium
Type: Defect
Description: [SD-H5] Sequence lưu sản phẩm ngành mới ghi sản phẩm trước và hạ pha ngầm trong `addCategory`, khác hai sequence cùng luồng con hạ pha trước khi ghi; không step nào nhận kết quả của `addCategory` hay `load`.
  Chi tiết: Luồng con "hạ READY về DRAFT trước khi ghi" có ở `LD_SessionManagement_UC_001_SQ_005` (L1395: `SessionRepository.updatePhase`, Note "written before the update so a failure never leaves READY with new rules") và `LD_TemplateLibrary_UC_002_SQ_001` (L2461: "written before the delete"). A-F02-119 ghi "`ProductEditor.save` làm như vậy trước `addCategory` khi ngành mới" và "DRAFT trước để một lần kill không để lại READY với đầu vào luật đã đổi". `LD_ProductEntry_UC_001_SQ_002` làm ngược: `ProductRepository.save` ghi sản phẩm (L2023–L2027), rồi `SessionRepository.addCategory` (L2029) với Note "a READY session returns to DRAFT in the same write (A-F02-119)" nhưng sequence không có step `updatePhase`, `SessionRepository.addCategory(sessionId, category)` không nhận `dictVersion` (A-F02-146 yêu cầu ghim lại) và `SessionRulesLoader.load` (L2033, "dictVersion N" ở L2038) không được ghi lại; kết quả `Result<Unit>` của `addCategory` và `Result<RulesSummary>` của `load` không có step nhận hay `alt` thất bại. Input State của sequence là "Session DRAFT" (L2012) nên đường READY → DRAFT của `addCategory` không sequence nào chạy; SRS `LD_ProductEntry_UC_001_SC_ALTERNATE_001` cũng chỉ có Given DRAFT. Q-beh-F02-14 còn Open (câu hỏi có hạ pha hay không), nhưng chỗ lệch này không nằm trong câu hỏi: sequence làm khác chính A-F02-119 của tác giả. Static F05 đã báo phần mâu thuẫn với A-F02-119 / 2.3 / 2.4 và ghim `dict_version`; finding này thêm cửa sổ lỗi giữa hai lần ghi và đối chiếu với hai sequence kia.
  Vị trí: `LD_ProductEntry_UC_001_SQ_002` #2.1.2.1.2 (L2023), #2.1.2.1.3.1 (L2029), #2.1.2.1.3.2 (L2033); `LD_SessionManagement_UC_001_SQ_005` #2.1.2.1.4 (L1395); `LD_TemplateLibrary_UC_002_SQ_001` #2.1.1.2.1 (L2461); 3.2 bảng Ready (L3437).
  Bằng chứng: SD-H5 (scenario thiếu một bước so với các scenario còn lại nhiều khả năng là bug); QA Log A-F02-119, A-F02-146; SRS BR-008 (câu bắt buộc TPBVSK) qua `LD_ProductEntry_UC_001_SC_ALTERNATE_001` Then "include at least one mandatory phrase of the category tpbvsk".
  Hậu quả runtime: nếu tiến trình bị kill hoặc `addCategory` lỗi sau khi ghi sản phẩm, phiên READY còn nguyên với sản phẩm TPBVSK nhưng danh sách ngành cũ; tiền kiểm không bị buộc chạy lại và luật hiệu lực thiếu câu bắt buộc của TPBVSK tại cổng "Bắt đầu" (BR-008).
Suggestion: Đưa `SessionRepository.updatePhase(DRAFT)` (hoặc `addCategory` kèm hạ pha) lên trước `ProductRepository.save` giống hai sequence kia; cho `addCategory` nhận `dictVersion` như `SessionRepository.update` và ghi nó cùng lần ghi; thêm `alt [addCategory failed]` / `[load failed]` trả `Result.failure` và không để sản phẩm mới mà phiên chưa hạ pha; thêm một sequence hoặc ghi chú cho đầu vào "Session READY" của `LD_ProductEntry_UC_001_SC_ALTERNATE_001` (hoặc đề nghị SWE.1 thêm Given READY).
```

## Không kiểm tra được

- Việc đóng `InputStream` của `ContentResolver.openInputStream` trong `FileGateway.readText` (LFC-08) — thân hàm thuộc cổng SP-18 của SAD khác, F02 chỉ gọi interface.
- Hành vi `@Upsert` / `@Insert(onConflict = REPLACE)` của Room với entity thiếu cột (F05) — SAD không ghi tên annotation; không tra mạng. Việc Room không phát emission sau transaction lỗi (F06) dựa trên hiểu biết về `InvalidationTracker`, mức "chắc" nhưng chưa xác minh bằng tài liệu.
- SD-G2 (`Args → Return` khớp 2.4): pack không có cột này; static đã kiểm 91 / 91 message có dòng 2.4, dynamic không kiểm lại chữ ký từng message.
- 90 dòng `ARW-` do công cụ sinh đều là báo nhầm: 81 dòng do `Output: Output: <màn hình>` (công cụ đọc nhãn `Output:` hai lần nên Output State của ma trận và `Output:` của T-SEQ không ghép được; đã đối chiếu L1200, L1920, L1982, L2221) và 9 dòng do `ScriptDao.blocks` là tham số của `ScriptDao.insertScript(script, blocks)`; mới đối chiếu mẫu SEQ-02, SEQ-15, SEQ-16, SEQ-18, SEQ-27, không đối chiếu từng dòng.
- Ô bị cắt "…" trong pack (cột Việc, Interface của DD-02): chỉ đối chiếu với SAD cho các step nằm trong finding; các ô còn lại dựa vào kết quả phân tích pack bằng subagent (đã đối chiếu mẫu, chưa đối chiếu hết).
- Kết quả của Q-des-F10-07 (Open, chủ dự án quyết): F01 chỉ nêu câu hỏi, không biết hướng nào được chọn.
- SD-H7 mới đối chiếu SAD F10 (`recoverableSession`), SAD F04 (`PreCheckService.open`, `close`, "session stays READY") và SAD F13 (`countSaved`); chưa đối chiếu SAD F05, F06, F12 ngoài các dòng static đã trích.
- SD-F7 / NFR-PERF-001: F02 không có đường live; "1 s budget" trong Note là tham số kiểm thử (A-F02-140), SRS không có NFR 1 s, nên không kiểm thêm.
