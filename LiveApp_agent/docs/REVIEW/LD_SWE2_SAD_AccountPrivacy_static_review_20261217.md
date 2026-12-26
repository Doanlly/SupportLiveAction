# Static Design Review — LD_SWE2_SAD_AccountPrivacy.md

| Mục | Giá trị |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_AccountPrivacy.md (version 1.0.2, 17-Dec-2026; 6308 dòng; 59 block; 135 quan hệ; 154 dòng 2.4, trong đó 2 `ANDROID`) |
| SRS | ../../docs/SWE.1/LD_SWE1_AccountPrivacy_SRS.md (version 0.3) |
| QA Log | ../../docs/SWE.2/QA/AccountPrivacy_QA_Log.md (75 assumption A-F01-101..175; 22 câu hỏi Q-…, 10 còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Dữ liệu trung gian | ../../docs/REVIEW/LD_SWE2_SAD_AccountPrivacy/static/ (DT-00 … DT-13) |
| Ngày | 2026-12-21 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 4 | 2 | 0 | 0 | 6 |
| Medium | 2 | 0 | 1 | 4 | 7 |
| Cosmetic | 0 | 0 | 1 | 1 | 2 |
| Tổng | 6 | 2 | 2 | 5 | 15 |

Phần dynamic: chưa chạy (ngoài phạm vi lượt này).

SAD F01 đủ block (59 block khớp registry; 135 quan hệ 2.1 khớp 2.3 từng dòng; mọi cặp 2.4 có ở 2.3; mọi `A-nnn` ở Origin có trong QA Log), nhưng nhiều finding của các SAD khác hội tụ về đây. Năm điểm nặng nhất: (1) tuyến quay lại sau đăng nhập chỉ là chuỗi, không mang `sessionId`, và đường S09 không ghi tuyến (F01); (2) đường xóa dữ liệu khi xóa tài khoản bỏ sót hàng `users` (email), tệp riêng và `tech_log` của F10 (F02); (3) `UserTableDao` chạy SQL thô theo bốn cột chuẩn trên các bảng mà QA Log của F14, F09, F10 định nghĩa khác (F04), và ghi 11 bảng của repository khác (F09); (4) vòng Hilt qua `LiveActivityGate` = `LiveEngine` (F05, mẫu chung nhiều SAD); (5) giá trị đầu của `authState`, `ownerId`, `ConsentStore.state` không được nêu (F03).

Kết quả theo các gợi ý trong yêu cầu: (a) F04, F09 (bảng thuộc repository nào: DT-10); (b) F05; (c) không có mẫu "`core` là Consumer của cổng engine" ở F01: các Consumer của `ConsentStore.state` là `LiveEngine`, `TranscriptRepository`, `TelemetryQueue`, `PrivacyViewModel`, không có `ReportRepository`; (d) F01; (e) F03; (f) Q-spec-F01-27 đã là câu hỏi Open với giả định A-SP-40, SAD đúng A-SP-40 nên không có finding riêng; (g) F01 không có cạnh nào tới S13 (S12 có đúng 4 mục theo SRS LD_AccountAuth_UC_007 AC3, `AccountUiEvent` không có sự kiện mở `plan`): ghi cho điều phối viên, không phải lỗi F01; (h) F15 (và F02 về `tech_log` của F10).

Đã xét, không thành finding: Presentation thu Flow của Repository (A-SP-24); `AppNavHost → StartupService` (A-SP-34); `AuthRepository` gọi `delete-account` (A-SP-19); `TelemetryQueue` / `AuthRepository` (core) gọi Supabase (A-SP-14); `ConsentStore` loại Room vs DataStore trong registry (A-F01-118); `EntitlementRepository.clearCache` gọi từ module `ui` (A-SP-26); hai dòng `ANDROID` có tên class / method thật.

## A.1 Xác định đủ block

### F01 — Tuyến quay lại sau đăng nhập: đường S09 không ghi tuyến, và tuyến chỉ là chuỗi không có `sessionId`

Dữ liệu: SCR-06, SCR-08, SCR-09, TRN-09, TRN-12, TRG-028, NEED-083, NEED-084, RSP-04, STA-05, PAIR-09, BLK-09, BLK-10, BLK-16, BLK-38, REL-011, REL-012, REL-038, IFC-27, IFC-28, IFC-150, MAP-0348, MAP-0606, MAP-0725, MAP-0753

```text
Severity: Serious
Type: Defect
Description: [ST-A1] Đường S09 (khách dùng micro lần đầu) không gọi `rememberReturnRoute` nhưng sequence đọc `prelive`; tuyến quay lại chỉ là chuỗi, không có `sessionId`, nên S06 / S09 mở lại thiếu phiên.
  Chi tiết: (i) `SignInService.rememberReturnRoute` chỉ có hai bên ghi: `SignInGateViewModel` (S06, route `script_ai`; 2.3 #11, 2.4 #27, T-SEQ LD_AccountAuth_UC_004_SQ_004 bước 2.1.1, L2430) và `AccountViewModel` (S12, route `settings`; 2.3 #12, L3200). Đường khách bắt đầu dùng micro khi chưa có quyết định đồng ý (LD_ConsentPrivacy_UC_001_SQ_004): `PreLiveViewModel` chỉ dựng `Navigate(route = login?step=consent)` (L3546, L3568), 2.3 không có quan hệ `PreLiveViewModel → SignInService` (chỉ #38 tới `ConsentStore`) và 2.4 #27 không liệt kê `PreLiveViewModel`. Nhưng LD_ConsentPrivacy_UC_001_SQ_005 bước 2.1.3 (L3625) ghi `takeReturnRoute()` trả `prelive` ("the feature that was waiting"). Theo 2.4 #28 và A-F01-106, không có route ghi thì trả null và mở S03. (ii) Tuyến là `String` ở mọi nơi: `SelectSignIn(returnRoute: String)` (L1374), `rememberReturnRoute(route: String)` (#27), `SignInGateDialog.host(returnRoute: String, callback)` (#150); còn `Navigate(route: String, sessionId: String?)` của `LoginUiEffect` (L1376) không có nguồn nào cho `sessionId`. Registry quy định đối số điều hướng đi bằng `sessionId`; S06 (`script_ai`) và S09 (`prelive`) đều cần `sessionId` (SAD F03 INIT bước 1 và báo cáo static SAD F03 đã nêu cùng điểm).
  Vị trí: 2.3 #11, #12, #38 (L1059-1060, L1086); 2.4 #27, #28, #150 (L1215-1216, L1338); 2.4.1 SignInGateUiEvent, LoginUiEffect (L1374-1376); LD_AccountAuth_UC_004_SQ_004 (L2430); LD_AccountAuth_UC_007_SQ_003 (L3200); LD_ConsentPrivacy_UC_001_SQ_004 (L3546, L3568), LD_ConsentPrivacy_UC_001_SQ_005 (L3625).
  Bằng chứng: SRS bảng chuyển trạng thái dòng 14 (khách xác nhận đồng ý "tiếp tục tính năng đang chờ", L259); SRS LD_AccountAuth_UC_004_SC_ALTERNATE_003 (quay lại màn hình giữ trước khi mở S02); component_registry.md L141 ("Arguments travel as `sessionId`", `UiEffect.Navigate(route, sessionId?)`); A-F01-106; A-SP-33 (chữ ký `host(returnRoute: String, ...)`).
  Hậu quả runtime: khách xác nhận đồng ý xong ở bước S02 (đường S09): `takeReturnRoute()` trả null, người dùng ở S03 thay vì quay lại S09 để bắt đầu live, mất ngữ cảnh phiên. Ở đường cổng S06: `LoginViewModel` mở `script_ai` không kèm `sessionId`, S06 không dựng được hoặc mở phiên rỗng. Không báo lỗi ở bất kỳ bước nào.
Suggestion: Hỏi tác giả: (a) thêm bước `rememberReturnRoute` (hoặc cho `PreLiveViewModel` nhận `SignInService`) ở LD_ConsentPrivacy_UC_001_SQ_004 và thêm `PreLiveViewModel` vào Consumers của 2.4 #27; (b) đổi tuyến quay lại thành giá trị có `sessionId` (ví dụ `ReturnTarget(route, sessionId?)`) ở 2.4 #27, #28, #150, `SignInGateUiEvent.SelectSignIn` và `LoginUiEffect`, hoặc ghi rõ F01 chỉ pop back stack về màn hình trước S02. Cùng quyết định với SAD F03 và F10 (mẫu chung nhiều SAD).
```

### F02 — Đường xóa dữ liệu của chủ bỏ sót hàng `users` (email), tệp riêng của ứng dụng và `tech_log` của F10

Dữ liệu: NEED-057, RSP-13, RSP-14, STA-11, STA-12, BLK-20, BLK-25, BLK-28, BLK-30, BLK-31, REL-053, REL-054, IFC-86, IFC-89, IFC-108, IFC-M01, IFC-M02, MAP-0263, MAP-0264, MAP-0265, MAP-0266, MAP-0267, MAP-0268

```text
Severity: Serious
Type: Defect
Description: [ST-A2] Xóa tài khoản và "Đăng xuất + xóa dữ liệu" chỉ xóa bảng đồng bộ, bảng chỉ ở máy, transcript, telemetry, log của F01: bỏ sót hàng `users` (email), tệp riêng của ứng dụng và `tech_log` của F10.
  Chi tiết: LD_AccountAuth_UC_003_SQ_001 (L2161-2170): `LocalDataManager.deleteOwnerData(ownerId)` → `UserTableDao.deleteOwnedBy` (8 bảng đồng bộ + 4 bảng chỉ ở máy, L2162) + `AccountDao.deleteTranscripts`; rồi `TelemetryQueue.discardAll`, `TechLogStore.clear` (chỉ `tech_logs` của F01), `AccountPrefs.resetOnboarding`, `EntitlementRepository.clearCache`. Không có bước xóa hàng `users` (bảng của F01 có `email`, `displayName`; `AccountDao` ở 2.4 #89–#104 chỉ có `upsertUser`, `userOf`, không có hàm xóa; `users` không nằm trong hai danh sách bảng của `deleteOwnedBy`, 2.4.1 L1396-1398) và không có bước xóa "tệp riêng của ứng dụng". A-F01-116 liệt kê đúng các thứ trên và không nêu lý do bỏ `users` hay tệp riêng. Cùng `deleteOwnerData` được dùng cho "Đăng xuất + xóa dữ liệu trên máy" (LD_AccountAuth_UC_006_SC_ALTERNATE_001). Thêm: F10 giữ bảng log riêng `tech_log` (giữ 30 ngày, A-F10-128, `LifecycleDao`) trong khi A-SP-32 đã loại phương án "mỗi Function tự có kho log"; `TechLogStore.clear` và `RetentionReport.logLinesDeleted` của F01 không chạm tới bảng đó.
  Vị trí: 2.2.1.20 (L741), 2.2.1.30 (L953); 2.4 #86, #89–#104, #108 (L1274, L1277-1292, L1296); 2.4.1 (L1396-1398); LD_AccountAuth_UC_003_SQ_001 (L2124-2133, L2161-2170); LD_AccountAuth_UC_006_SQ_002 (L2836).
  Bằng chứng: SRS LD_AccountAuth_UC_003_SC_MAIN_001 Output Data (SRS L692: "consent records, default industries and app files on the device") và ô "Not yet confirmed (Q6)" (SRS L708: "toàn bộ dữ liệu cục bộ gồm cơ sở dữ liệu Room, tệp riêng của ứng dụng, phiên đăng nhập, trạng thái đồng ý, ngành mặc định, dấu hoàn tất onboarding, hàng đợi telemetry và log kỹ thuật"); FR-ACC-002; NFR-PRIV-001; A-F01-116; A-SP-32; A-F10-128 (QA Log của F10).
  Hậu quả runtime: sau "Xóa tài khoản", email của tài khoản vẫn nằm trong bảng `users` trên máy, vẫn được `AccountDao.userOf` đưa vào tệp xuất; người dùng được báo "đã xóa toàn bộ" nhưng dữ liệu cá nhân còn lại. Nếu app có tệp riêng thì chúng cũng còn. Với `tech_log` của F10, dòng log còn tới 30 ngày sau khi xóa.
Suggestion: Hỏi tác giả: (a) thêm hàm xóa hàng `users` của chủ (ví dụ `AccountDao.deleteUser(ownerId)` ở 2.4, gọi trong `LocalDataManager.deleteOwnerData`); (b) ghi vào A-F01-116 có xóa "tệp riêng của ứng dụng" hay không, và nếu có thì hàm nào; (c) để `TechLogStore` là kho log duy nhất (F10 ghi qua `TechLogStore.append`) hoặc thêm bảng `tech_log` của F10 vào chuỗi xóa và vào retention. Điểm (c) cần quyết cùng SAD F10.
```

### F07 — Tên sự kiện telemetry không bị ràng buộc vào 5 tên cho phép của SRS

Dữ liệu: NEED-359, RSP-11, STA-09, BLK-24, IFC-56, MAP-1190

```text
Severity: Medium
Type: Defect
Description: [ST-A2] SRS buộc tên sự kiện telemetry thuộc 5 tên cho phép, nhưng `TelemetryEvent.name` là `String` tự do và `TelemetryQueue.record` không kiểm tên.
  Chi tiết: SRS LD_UserDataSync_UC_003_SC_MAIN_001 Acceptance Criteria 4 (SRS L2542): tên thuộc `session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`. SAD: 2.4.1 `TelemetryEvent(name: String, dictVersion: Int, asrEngine: String)` (L1348) và `TelemetryEntity.name: String` (L1363); 2.4 #56 `record(event)` chỉ nêu "dropped unless consent (c) is on"; T-SEQ LD_UserDataSync_UC_003_SQ_001 (L4959) chỉ kiểm "đúng 5 trường, 0 user id, 0 email, 0 transcript"; năm tên không xuất hiện ở bất kỳ dòng nào của SAD. Bên gọi là `LiveEngine` (F10) và các function khác (A-SP-39 giao việc lọc từ khóa riêng cho bên gọi).
  Vị trí: 2.2.1.24 (L825); 2.4 #56 (L1244); 2.4.1 (L1348, L1363); LD_UserDataSync_UC_003_SQ_001 (L4935, L4959).
  Bằng chứng: SRS LD_UserDataSync_UC_003_SC_MAIN_001 AC4 (L2542); BR-004 (telemetry không mang dữ liệu người dùng); A-F01-121; A-SP-14 (`TelemetryEvent` do F01 sở hữu).
  Hậu quả runtime: bên gọi có thể đưa một chuỗi bất kỳ làm `name` (kể cả nội dung văn bản); `TelemetryQueue` lưu và tải lên không từ chối. Gửi sai tên làm lệch số liệu KPI; gửi chuỗi chứa nội dung vi phạm lời hứa không có văn bản trong telemetry.
Suggestion: Định nghĩa 5 tên thành enum `TelemetryEventName` (hoặc tập hằng) ở 2.4.1, đổi `TelemetryEvent.name` sang kiểu đó (hoặc để `TelemetryQueue.record` bỏ sự kiện ngoài danh sách) và ghi vào 2.2.1.24. `TelemetryEvent` là kiểu của cổng SP-14 do F01 sở hữu nên đổi ở F01 và báo F10.
```

## A.2 Đúng chức năng nhiệm vụ

### F03 — Giá trị đầu và tín hiệu "đã nạp" của `authState`, `ownerId`, `ConsentStore.state / decided`, `guestChosen`, `onboardingCompleted` không được nêu

Dữ liệu: STA-01, STA-02, STA-03, STA-04, RSP-01, RSP-03, RSP-08, INIT-01, INIT-02, INIT-03, INIT-04, BLK-15, BLK-22, BLK-23, BLK-29, REL-020, REL-022, REL-039, PAIR-01, IFC-41, IFC-42, IFC-50, IFC-51, IFC-82, IFC-84, IFC-M05, MAP-0003, MAP-0005, MAP-0007, MAP-0009, MAP-0010, MAP-0015

```text
Severity: Serious
Type: Confirm
Description: [ST-A13] `authState`, `ownerId`, `ConsentStore.state/decided`, `guestChosen`, `onboardingCompleted` là StateFlow nạp từ kho bền; SAD không nêu giá trị đầu hay tín hiệu đã nạp, `Authenticating` không scenario nào phát.
  Chi tiết: 2.4 #41, #42, #50, #51, #82, #84 đều không `suspend` và trả `StateFlow`. INIT 1.1.1–1.1.4 (L1528-1534) chỉ ghi "first value read"; `AccountPrefs.readSession()` là `suspend` (giải mã khóa Keystore, 2.4 #79) và được ghi lồng trong `authState()` (L1531), hàm không `suspend`; `ConsentStore` "tự tạo collector" từ `ownerId` rồi `observeConsent` (L1534-1538). `AuthState.Authenticating` có ở 2.4.1 (L1348) nhưng không có scenario hay giá trị đầu nào dùng nó; không có `awaitLoaded` hay tương đương. Bên đọc đồng thời: `LiveEngine`, `TranscriptRepository`, `TelemetryQueue` đọc `ConsentStore.state`; `SyncEngine` đọc `ownerId` ("a guest owner means no run", INIT 2.3, L1542); các SAD khác đọc `authState` / `ownerId` (SAD F03, F07 của báo cáo static F03).
  Vị trí: 2.4 #41, #42, #50, #51, #82, #84 (L1229-1230, L1238-1239, L1270, L1272); 2.4.1 (L1348); INIT 1.1.1–1.1.4.3 (L1528-1537), 2.3 (L1542); 3.2 (L6264-6277).
  Bằng chứng: viewpoint ST-A13 (state phải có owner, giá trị đầu, sống qua process death); A-F01-113, A-F01-114; báo cáo static SAD F03 (F07, `.value` trước khi nạp).
  Hậu quả runtime: ở cold start, trước khi `readSession` xong, `ownerId` có thể là `guest`: bản ghi mới bị đóng dấu chủ `guest` (rồi bị đưa vào hộp thoại gộp), `SyncEngine` bỏ qua đợt chạy; `ConsentState` mặc định "chưa đồng ý" chặn ASR / transcript (hoặc ngược lại nếu mặc định cho phép); `StartupService.startDestination()` có thể chọn `LOGIN` thay vì `SESSIONS` nếu đọc `authState` trước khi nạp xong. Không báo lỗi.
Suggestion: Hỏi tác giả: nêu giá trị đầu ở 2.4 #41, #42, #50, #51, #82, #84 (ví dụ `AuthState.Authenticating` cho tới khi `readSession` xong; `ConsentStore.state` chỉ phát sau khi nạp xong) và thêm một cách chờ cho các bên đọc (ví dụ `AuthRepository.awaitLoaded()` hoặc quy tắc "mọi bên ghi dấu chủ chờ `authState != Authenticating`"); ghi vào INIT 1.1.x. Cùng quyết định với SAD F03, F10 (mẫu chung nhiều SAD).
```

### F04 — `UserTableDao` chạy SQL theo bốn cột chuẩn và tên bảng cố định, nhưng `personal_keywords`, `panic_templates`, `milestone_results` và bảng phiên của F10 khác cột hoặc khác tên

Dữ liệu: STA-T01, STA-T06, STA-T08, STA-T12, BLK-31, BLK-26, BLK-25, REL-074, REL-075, IFC-105, IFC-106, IFC-107, IFC-108, IFC-109, IFC-110, IFC-111, IFC-112, IFC-113

```text
Severity: Serious
Type: Defect
Description: [ST-A10] `UserTableDao` giả định mọi bảng có `owner_id`, `updated_at`, `deleted_at`, `dirty` và tên `live_sessions`; QA Log của F14, F09, F10 định nghĩa `personal_keywords`, `panic_templates`, `milestone_results`, `live_runs` khác.
  Chi tiết: 2.2.1.31 (L981) và 2.4.1 (L1396): "every user table has `owner_id`, `updated_at`, `deleted_at` and `dirty`; the only exception is `milestone_results`"; A-F01-124 giả định "mọi function giữ bốn cột chuẩn và tên bảng" (Q-des-F01-07) và A-SP-40 chốt. Các QA Log khác: A-F14-134 `personal_keywords` (id, owner_id, phrase, severity, created_at, updated_at), không `dirty`, không `deleted_at`, xóa vật lý; A-F09-119 `panic_templates` dùng `updated_at_ms`, `deleted_at_ms`, `dirty`, `owner_id` rỗng là mẫu hệ thống; A-F09-109 / A-F09-127 `milestone_results` không có `owner_id`: 2.4.1 đã ghi ngoại lệ "đi qua phiên của chủ" nhưng mô tả của `reassignOwnerless` ("chỉ đổi cột chủ", L1398), `deleteOwnedBy` và `countDirty` (2.4 #107, #108: "every synced and local-only table", "dirty = true") vẫn theo cột chủ / `dirty`; A-F10-128: F10 giữ bảng `live_runs` ("hiện thực `live_sessions`") trong khi A-F02-138 cũng giữ `live_sessions` của F02 và A-SP-27 giao bảng `live_sessions` cho F10; danh sách hằng số của F01 chỉ có `live_sessions`. Phần "không có `dirty`" của `personal_keywords` chạm `countDirty`, `markSynced`, `applyRemote`, `rowsOf` (cột `deleted_at`).
  Vị trí: 2.2.1.31 (L973-991); 2.4 #105–#113 (L1293-1301); 2.4.1 (L1396-1400); T-SEQ LD_AccountAuth_UC_005_SQ_001 (gộp) và LD_AccountAuth_UC_005_SQ_006 (L2709); A-F01-124, A-F01-167; A-F14-134, A-F09-119, A-F09-127, A-F10-128, A-F02-138, A-SP-20, A-SP-27, A-SP-40 (ở QA Log của các function đó).
  Bằng chứng: các dòng QA Log vừa nêu (chưa đọc SAD của F14, F09, F10, F02); A-SP-40 "mọi function sở hữu bảng đồng bộ giữ bốn cột chuẩn ... và để tên bảng trong danh sách hằng số của F01".
  Hậu quả runtime: `reassignOwnerless`, `countDirty`, `markSynced` chạy SQL thô theo tên cột chuẩn trong một giao dịch "tất cả hoặc không": gặp `personal_keywords` (không có `dirty`) hoặc `panic_templates` (cột `updated_at_ms`) sinh lỗi SQLite "no such column", nên hộp thoại gộp luôn thất bại (LD_AccountAuth_UC_005_SC_EXCEPTION_001) và `SyncEngine` lỗi ở mỗi đợt; `live_runs` không nằm trong danh sách nên xóa tài khoản, xuất, sao lưu và đồng bộ bỏ sót bản ghi phiên F10, hoặc `live_sessions` không tồn tại dưới tên đó.
Suggestion: Hỏi điều phối viên: (a) mọi function khớp quy ước (F14 thêm `dirty` / `deleted_at`, F09 đổi `updated_at_ms` / `deleted_at_ms`, F10 và F02 thống nhất một tên bảng cho `live_sessions`); hoặc (b) F01 thay hằng số tên bảng bằng bảng ánh xạ từng bảng (tên bảng, cột chủ, cột cập nhật, cột xóa, có `dirty` hay không, kiểu xóa), thêm `live_runs` và ghi rõ nhánh `milestone_results`. Ghi quyết định một lần ở shared_ports (mẫu chung nhiều SAD).
```

### F08 — `SignInService` và `MergeService` giữ state trong RAM dùng chung nhiều ViewModel nhưng không khai Hilt scope

Dữ liệu: STA-05, STA-06, BLK-16, BLK-18, BLK-09, BLK-10, BLK-11, BLK-12, REL-011, REL-012, REL-010, REL-015, PAIR-06, IFC-27, IFC-28, IFC-32, IFC-33

```text
Severity: Medium
Type: Request
Description: [ST-A15] `SignInService` giữ tuyến quay lại và `MergeService` giữ lời nhắc gộp trong RAM, dùng chung giữa nhiều ViewModel, nhưng SAD gọi chúng là "use case (pure)" và không khai Hilt scope.
  Chi tiết: 2.2.1.16 (L661) và 2.2.1.18 (L701): Type "Kotlin use case (pure)"; `rememberReturnRoute` do `SignInGateViewModel` và `AccountViewModel` ghi, `takeReturnRoute` do `LoginViewModel` đọc (2.4 #27, #28); `MergeService.armPrompt` do `LoginViewModel` gọi và `prompt()` do `MergeDialogViewModel` (phạm vi activity, 2.2.1.11) thu (2.4 #32, #33). Không dòng nào của SAD nêu `@Singleton` hay scope cho hai lớp này (grep toàn SAD). Hilt mặc định không scope: mỗi ViewModel nhận một bản riêng.
  Vị trí: 2.2.1.16 (L661-680), 2.2.1.18 (L701-720), 2.2.1.11 (L562); 2.4 #27, #28, #32, #33 (L1215-1216, L1220-1221).
  Bằng chứng: viewpoint ST-A15 (scope của class giữ state); A-F01-106, A-F01-108.
  Hậu quả runtime: nếu mỗi ViewModel nhận bản riêng, tuyến ghi ở `SignInGateViewModel` không đọc được ở `LoginViewModel` (luôn về S03) và lời nhắc gộp do `LoginViewModel` phát không tới `MergeDialogViewModel` (hộp thoại gộp không hiện); không có lỗi lúc build hay chạy.
Suggestion: Ghi scope cho `SignInService` và `MergeService` ở 2.2.1.16 và 2.2.1.18 (ví dụ `@Singleton`, hoặc `ActivityRetainedScoped` cho `MergeService`), hoặc chuyển phần state sang một store `@Singleton` có tên.
```

### F09 — `UserTableDao` ghi 11 bảng thuộc repository của function khác mà không qua repository chủ

Dữ liệu: STA-T01, STA-T02, STA-T03, STA-T04, STA-T05, STA-T06, STA-T08, STA-T09, STA-T10, STA-T11, STA-T12, RSP-06, RSP-07, BLK-25, BLK-26, BLK-31, REL-052, REL-074, REL-075, REL-102, REL-133, IFC-106, IFC-110, IFC-111, IFC-113

```text
Severity: Medium
Type: Request
Description: [ST-A10] `UserTableDao` ghi 11 bảng của 9 repository thuộc F02, F06, F08, F09, F11, F14 (và F10 qua `live_runs`) không qua repository chủ, trái giả định "bảng chỉ qua DAO của kho" của SAD F06.
  Chi tiết: bảng sở hữu ở DT-10 (STA-T01…T12). Đường ghi: `applyRemote` (SyncEngine, tải về), `addRows` (khôi phục), `reassignOwnerless` (gộp), `markSynced`, `deleteOwnedBy`, `deleteReportsEndedBefore`; 2.2.1.31 ghi "It never uses the DAO of another function" và A-F01-124 bác phương án "mỗi function cung cấp cổng `reassignOwner` / `countDirty` riêng". Ngược lại: A-F06-111 (TimelineRepository tự đóng dấu `owner_id`, `updated_at`, `dirty` và gọi `SyncEngine.requestSync`), A-F06-114 ("bảng chỉ truy cập qua DAO của kho"), A-SP-27 (một chủ mỗi bảng; `SessionRepository.updatePhase` chỉ chấp nhận các chuyển SRS §5.2), A-F09-119 (khóa duy nhất `owner_id`, `set_code`, `button_code`), A-F09-109 (`milestone_results` duy nhất theo `session_id`, `milestone_id`). Ngoại lệ đúng chủ: dọn 12 tháng đi qua `ViolationRepository.purgeOlderThan` và `ReportRepository.purgeViolationSnapshots` (REL-102, REL-133).
  Vị trí: 2.2.1.31 (L981); 2.3 #74, #75 (L1122-1123), #102, #133; 2.4 #105–#116 (L1293-1304); 2.4.1 (L1396-1398); A-F01-124, A-F01-167, A-SP-40; A-F06-111, A-F06-114, A-F09-119, A-F09-109, A-SP-27 (QA Log của các function đó).
  Bằng chứng: các dòng QA Log vừa nêu; DT-10 (bảng `Bảng người dùng mà UserTableDao ghi`).
  Hậu quả runtime: các bất biến của repository chủ bị bỏ qua khi F01 ghi: `applyRemote` đưa hàng tải về có thể vi phạm khóa duy nhất của `panic_templates` hoặc `milestone_results` và làm hỏng cả giao dịch; `addRows` / `applyRemote` có thể ghi `live_sessions.phase` ngoài các chuyển hợp lệ; bộ nhớ đệm hay Flow riêng của repository chủ (nếu có) không biết thay đổi. Hậu quả chỉ lộ ở dữ liệu đã tải về hoặc đã khôi phục.
Suggestion: Hỏi điều phối viên: chấp nhận "UserTableDao là đường ghi chung" và ghi vào A-SP-27 / A-SP-40 rằng chủ bảng không được giả định "chỉ repository của mình ghi" (kèm bảng chủ ở shared_ports), hoặc để F01 gọi cổng ghi của từng chủ (`applyRemote`, `reassignOwner`, `markSynced` của repository). Quyết định thuộc điều phối viên vì ảnh hưởng 6 SAD.
```

### F10 — `RetentionWorker` được giao việc tự lên lịch ở `Application.onCreate`

Dữ liệu: BLK-32, BLK-55, BLK-60, RSP-12, PAIR-08, INIT-06, PLT-02, DEP-02, REL-082, IFC-128, IFC-M04, MAP-0036, MAP-0037

```text
Severity: Medium
Type: Request
Description: [ST-A15] SAD giao cho `RetentionWorker` (một `CoroutineWorker`) việc gọi `WorkManager.enqueueUniquePeriodicWork` ở `Application.onCreate`; Worker do WorkManager tạo, không có chỗ để nó tự lên lịch.
  Chi tiết: 2.2.1.32 (L993-1010) liệt kê "Schedules the unique periodic work at app start"; INIT bước 4 (L1547) "Application.onCreate schedules the retention work" với From = `RetentionWorker`, bước 4.1 (L1548) `RetentionWorker → WorkManager.enqueueUniquePeriodicWork`; 2.4 #128 (L1316) Consumer = `RetentionWorker`; Type "WorkManager worker" (A-F01-127). Một `CoroutineWorker` chỉ được tạo khi WorkManager đến hạn chạy; trước khi lên lịch lần đầu không có thực thể nào của nó. Không có block lên lịch (Application, `androidx.startup.Initializer` hay lớp riêng) ở 2.1 / 2.2 (DT-08 BLK-60).
  Vị trí: 2.2.1.32 (L993-1010); INIT 3 (L1508), 4–4.1 (L1547-1548); 2.4 #128 (L1316); A-F01-127 (L86).
  Bằng chứng: tài liệu WorkManager (`enqueueUniquePeriodicWork` gọi từ `Application` hoặc `Initializer`; Worker nhận `WorkerParameters` từ factory; chưa kiểm online); A-F01-127.
  Hậu quả runtime: người hiện thực tự chọn nơi gọi `enqueueUniquePeriodicWork` ngoài thiết kế (hoặc làm `doWork` tự đặt lịch lại); việc dọn dữ liệu quá hạn có thể không bao giờ được lên lịch nếu không ai chịu trách nhiệm ở `Application`.
Suggestion: Thêm block lên lịch (ví dụ `RetentionScheduler` trong `core.localdata`, gọi từ `Application.onCreate` hoặc `Initializer`), đổi Consumer của 2.4 #128 và INIT 4.1 sang block đó; `RetentionWorker` chỉ giữ `doWork`. Cập nhật 2.2.1.32.
```

## B. Quan hệ

### F05 — Vòng Hilt: `LiveEngine` ↔ `ConsentStore` ↔ `AuthRepository` ↔ `LiveActivityGate` (do `LiveEngine` cài)

Dữ liệu: BLK-22, BLK-23, BLK-24, BLK-26, BLK-27, BLK-39, BLK-44, BLK-51, REL-024, REL-025, REL-032, REL-034, REL-035, REL-036, REL-042, REL-048, REL-059, REL-083, REL-084, REL-085, REL-121, PAIR-02, INIT-05, STA-13

```text
Severity: Serious
Type: Defect
Description: [ST-B6] `AuthRepository`, `SyncEngine`, `TelemetryQueue` phụ thuộc `LiveActivityGate` do `LiveEngine` cài, còn `LiveEngine` phụ thuộc `ConsentStore`, `TelemetryQueue`, `TranscriptRepository`, `SessionRepository`: đồ thị Hilt có vòng, SAD không nêu cách phá.
  Chi tiết: vòng ngắn nhất: `LiveEngine` → `ConsentStore` (2.3 #34, đọc `ConsentState`) → `AuthRepository` (#24, thu `ownerId`) → `LiveActivityGate` (#85, thu `isLive`; INIT 1.1.3.3, L1533) và `LiveActivityGate` được `LiveEngine` cài (2.2.2 L1022, L1029; A-SP-02). Các vòng khác trong cùng thành phần liên thông: `LiveEngine` → `TelemetryQueue` (#42) → cổng (#84); `LiveEngine` → `TranscriptRepository` (#59) → `ConsentStore` (#35) → `AuthRepository` (#24) → cổng; `LiveEngine` → `SessionRepository` (#121) → `SyncEngine` (#48) → cổng (#83); cạnh phụ #25, #32, #36. Script duyệt 135 cạnh 2.3 (coi cổng = `LiveEngine`) tìm một thành phần liên thông mạnh gồm 7 block: `LiveEngine`, `ConsentStore`, `AuthRepository`, `TelemetryQueue`, `TranscriptRepository`, `SyncEngine`, `SessionRepository`. A-SP-02 giải vòng module Gradle (cổng đặt ở `core`) nhưng không giải vòng đối tượng. Mẫu chung nhiều SAD (SAD F13 đã nêu cạnh `EntitlementRepository` ↔ `LiveEngine`).
  Vị trí: 2.3 #24, #25, #32, #34, #35, #36, #42, #48, #59, #83, #84, #85, #121 (L1072-1073, L1080, L1082-1084, L1090, L1096, L1107, L1131-1133, L1169); INIT 1.1.3.3, 2.1–3.3 (L1533, L1539-1546); 2.2.2 LiveEngine, LiveActivityGate (L1022, L1029).
  Bằng chứng: viewpoint ST-B6 ("Có vòng → Defect"); SharedPorts_QA_Log A-SP-02; báo cáo static SAD F13 (F02, cùng cổng).
  Hậu quả runtime: Hilt / Dagger báo "cyclic dependency" khi build; nếu phá bằng `Lazy` / `Provider` tại chỗ ngẫu nhiên, thứ tự sẵn sàng của `isLive` ở INIT không xác định (`AuthRepository` có thể làm mới token hoặc `SyncEngine` đồng bộ ngay khi phiên đang LIVE).
Suggestion: Ghi một cách phá vòng chung cho mọi bên thu `isLive`: đặt `LiveActivityGate` thành holder nhỏ ở `core` (singleton) mà `LiveEngine` ghi vào và các bên khác chỉ tiêm holder (khi đó `LiveEngine` không còn là đầu cài trong 2.1, 2.3 #83–#85 đổi From / To), hoặc các bên thu nhận `Provider<LiveActivityGate>` và chỉ gọi sau khi đồ thị dựng xong. Đề nghị điều phối viên quyết định một lần cho mọi SAD.
```

### F11 — Presentation gọi thẳng Data không phải Repository: `MyDataViewModel → LocalDataManager`, `AccountViewModel → ExternalLauncher`

Dữ liệu: BLK-12, BLK-14, BLK-25, BLK-50, BLK-47, RSP-15, RSP-17, REL-019, REL-055, REL-095, REL-097, DEP-08, IFC-133

```text
Severity: Medium
Type: Request
Description: [ST-B4] `MyDataViewModel` gọi `LocalDataManager` (4 hàm) và `AccountViewModel` gọi `ExternalLauncher.openUrl` cùng quy tắc "offline → `web_not_opened`": Presentation → Data không phải Repository hay Flow, ngoài phạm vi A-SP-24.
  Chi tiết: 2.3 #55 (L1103) `Repository Dependency` "Presentation to Data": `MyDataViewModel` dùng `backupTo`, `storageReport`, `cleanReports`, `previewClean` của `LocalDataManager`, trong khi khôi phục và xuất đi qua `MyDataService` (Domain, #19). 2.3 #97 (L1145) `AccountViewModel → ExternalLauncher` (lời gọi `openUrl`) và #95 `NetworkMonitor` (Flow): quy tắc "offline thì không mở trang, báo `web_not_opened`" nằm trong ViewModel (A-F01-134; LD_AccountAuth_UC_008_SQ_001 L3258). A-SP-24 (đóng) cho phép Presentation phụ thuộc interface Repository và thu Flow; `LocalDataManager` là bộ điều phối (backup, restore, wipe) và `ExternalLauncher` là adapter, không phải Repository. Không báo ở đây: #8 `AppNavHost → StartupService` (A-SP-34), #131–#132 `DictionaryStore` (Repository), Flow subscription (A-SP-24).
  Vị trí: 2.3 #55, #95, #97 (L1103, L1143, L1145); 2.2.1.14 (L622), 2.2.1.12 (L582); LD_AccountAuth_UC_008_SQ_001 (L3258); A-F01-134.
  Bằng chứng: viewpoint ST-B4 (Presentation → Data: cấm, đi qua ViewModel / UseCase); A-SP-24 (QA Log chung).
  Hậu quả runtime: hai đường vào `LocalDataManager` (qua `MyDataService`, và trực tiếp) có thể kiểm LIVE / đồng bộ khác nhau; logic "offline → thông báo" nằm ở ViewModel, khó kiểm thử và lặp lại nếu nơi khác mở URL.
Suggestion: Đưa bốn hàm vào `MyDataService` (hoặc một use case dọn báo cáo) và đưa kiểm mạng + mở URL vào một use case Domain (ví dụ `DeleteAccountService.openDeletionPage()`), hoặc ghi một ngoại lệ mới vào shared_ports cho `LocalDataManager` và `ExternalLauncher`. Quyết định thuộc tác giả.
```

### F12 — Hai dòng 2.3 sai loại hoặc sai đầu mút: #58 (`WorkManager → RetentionWorker`) và #130 (`Credential Manager → Supabase`)

Dữ liệu: BLK-32, BLK-54, BLK-55, REL-058, REL-081, REL-076, REL-130, PAIR-08, IFC-127

```text
Severity: Medium
Type: Defect
Description: [ST-B3] 2.3 #58 (Platform → Data) ghi `Repository Dependency` thay vì `Callback Dependency`; 2.3 #130 nối Credential Manager với Supabase dù chỉ `AuthRepository` gọi cả hai và không step nào dùng cặp này.
  Chi tiết: #58 (L1106) "Run one retention pass ... (implements CoroutineWorker.doWork)" từ `WorkManager` (Platform) tới `RetentionWorker` (Data): ma trận ST-B4 cho Platform → app chỉ `Callback Dependency` / Flow. #130 (L1178; R-130 L349) `Credential Manager (Google sign-in)` → `Supabase`, `External Dependency`, interface `CredentialManager.getCredential`: nhưng `getCredential` do `AuthRepository` gọi (#81), bước đổi token là `SupabaseAuthApi.signInWithGoogleIdToken` do `AuthRepository` gọi (#76); Credential Manager không gọi Supabase. Script đối chiếu: #130 là 1 trong 10 dòng 2.3 không có cặp (From, To) ở bất kỳ T-SEQ nào; 9 dòng còn lại là Composable lồng (#123–#126, #135), đầu ngoài (#128, #129) và #50 (xem F14), #114.
  Vị trí: 2.3 #58 (L1106), #130 (L1178); 2.1 R-130 (L349); 2.4 #127 (L1315).
  Bằng chứng: viewpoint ST-B3, ST-B4 ("Platform / External → app: chỉ Callback Dependency / Flow"); T-SEQ LD_AccountAuth_UC_001_SQ_003 (L1734-1737).
  Hậu quả runtime: nhẹ: người hiện thực đọc 2.3 có thể dựng một phụ thuộc Credential Manager → Supabase không tồn tại, hoặc gắn `RetentionWorker` như một Repository tiêm vào nơi khác.
Suggestion: Sửa #58 thành `Callback Dependency`; xóa #130 và R-130 (quan hệ đã có ở #76 và #81), hoặc đổi đầu mút thành `AuthRepository`.
```

### F14 — `AccountViewModel` thu `SyncEngine.state` (2.3 #50, 2.4 #59) nhưng không step nào dùng và `AccountUiState` không có trường đồng bộ

Dữ liệu: BLK-12, BLK-26, REL-050, IFC-59, STA-07

```text
Severity: Cosmetic
Type: Question
Description: [ST-B2] Quan hệ 2.3 #50 và 2.4 #59 cho `AccountViewModel` thu `SyncEngine.state`, nhưng không step 3.1 nào thu, `AccountUiState` không có trường trạng thái đồng bộ và SRS không đòi chỉ báo đồng bộ ở S12.
  Chi tiết: R-50 (L269), 2.3 #50 (L1098), 2.4 #59 (L1247) "Observe the sync state"; grep toàn SAD không có `SyncEngine.state` ở bất kỳ T-SEQ hay ma trận nào; `AccountUiState(signedIn, identityText, plan, signOutEnabled, signOutDialog, deleteDialogVisible, busy)` (2.4.1) không có trường đồng bộ; SRS LD_UserDataSync_UC_001_SC_EDGE_001 nêu rõ "no sync indicator" cho khách và không có chỉ báo nào cho tài khoản. A-F01-151 chỉ ánh xạ trạng thái, không giải thích bên thu.
  Vị trí: 2.1 R-50 (L269); 2.3 #50 (L1098); 2.4 #59 (L1247); 2.4.1 AccountUiState (L1376); A-F01-151.
  Bằng chứng: viewpoint ST-B2 (mỗi dòng 2.3 gắn với ≥ 1 step 3.1 hoặc phụ thuộc kỳ vọng); SRS LD_UserDataSync_UC_001_SC_EDGE_001.
  Hậu quả runtime: nhẹ: ViewModel giữ một collector không dùng, hoặc người hiện thực thêm chỉ báo đồng bộ ngoài SRS.
Suggestion: Hỏi tác giả: `SyncEngine.state` dùng để làm gì ở `AccountViewModel`? Nếu không có nhu cầu thì bỏ #50 / R-50 và giữ #59 cho bên khác (hoặc xóa); nếu có thì thêm trường vào `AccountUiState` và một step.
```

## C. Interface

### F06 — `CredentialManager.getCredential(context, request)` cần Activity context nhưng không có nguồn Activity trong thiết kế

Dữ liệu: BLK-22, BLK-54, BLK-61, DEP-01, PLT-01, PRM-05, REL-081, IFC-25, IFC-46, IFC-127, IFC-M03, MAP-0113, MAP-0114, MAP-0196

```text
Severity: Serious
Type: Confirm
Description: [ST-C1] `getCredential(context, request)` cần Activity context để hiện bộ chọn tài khoản, nhưng `signInWithGoogle()` ở `LoginViewModel`, `SignInService`, `AuthRepository` không có tham số Context hay Activity và `AuthRepository` là singleton Data.
  Chi tiết: dòng ANDROID 2.4 #127 (L1315) `suspend CredentialManager.getCredential(context: Context, request: GetCredentialRequest): GetCredentialResponse` và T-SEQ LD_AccountAuth_UC_001_SQ_003 bước 2.1.2.2.2 (L1734) "getCredential(context, request)"; chuỗi gọi `LoginViewModel.onEvent(SelectGoogle)` → `SignInService.signInWithGoogle()` (#25) → `AuthRepository.signInWithGoogle()` (#46) không có tham số Context hay Activity; `AuthRepository` là Singleton Data (không giữ Activity được); ViewModel không giữ Context. A-F01-112 chỉ ghi "`getCredential(context, request)`", Q-if-F01-02 (Open) nói chưa kiểm chứng. Chữ ký của hàm là thật (androidx.credentials, `suspend`, tham số `context: Context`, `request: GetCredentialRequest`); mức "chắc" cho việc bộ chọn cần Activity (theo tài liệu Credential Manager), chưa kiểm online.
  Vị trí: 2.4 #25, #46, #127 (L1213, L1234, L1315); 2.2.1.22 (L781); T-SEQ LD_AccountAuth_UC_001_SQ_003 (L1722-1737); A-F01-112, Q-if-F01-02.
  Bằng chứng: tài liệu Android Credential Manager (`getCredential` dùng `context` để hiện UI; cần Activity context; không kiểm được trực tuyến); A-F01-112; Q-if-F01-02.
  Hậu quả runtime: nếu người hiện thực truyền `applicationContext` (lựa chọn duy nhất khả dụng với chữ ký hiện tại) thì bộ chọn tài khoản không hiện hoặc `getCredential` lỗi, đăng nhập Google không chạy (LD_AccountAuth_UC_001_SC_MAIN_003); nếu giữ Activity trong singleton thì rò rỉ Activity.
Suggestion: Ghi nơi lấy Activity: ví dụ `LoginScreen` gọi Credential Manager bằng Activity và truyền `idToken` cho `AuthRepository.signInWithGoogleIdToken`, hoặc `signInWithGoogle(activity)` truyền từ UI qua `LoginViewModel`; sửa 2.4 #25, #46, #127 và T-SEQ. Nhờ SWE.3 kiểm chữ ký và hành vi với tài liệu hiện hành (Q-if-F01-02).
```

### F13 — Hợp đồng `delete-account` không nêu cách phục hồi khi máy chủ đã xóa mà máy khách không nhận được phản hồi

Dữ liệu: RSP-14, BLK-20, BLK-22, BLK-59, DEP-10, REL-080, IFC-49, IFC-126, MAP-0258, MAP-0259, MAP-0306, MAP-0307

```text
Severity: Medium
Type: Question
Description: [ST-C4] Hợp đồng `delete-account` trả 401 `invalid_jwt` khi người dùng đã bị xóa; nếu phản hồi 200 bị mất, lần thử lại nhận 401 → `Unauthorized`, máy không xóa gì và người dùng kẹt.
  Chi tiết: 2.4.1 (L1388-1392): "Response 200 ... the Auth user and every row ... are deleted before the answer"; "Error 401 `invalid_jwt` — JWT missing, expired or already deleted user"; 5xx hoặc timeout → `AuthError.ServerError`, "nothing is reported as deleted". A-F01-116: xóa cục bộ chỉ sau khi máy chủ báo xong; LD_AccountAuth_UC_003_SQ_003 (L2262-2264): "error 500 or 503 or a timeout: a failed Result ... nothing is deleted on the device". Nếu máy chủ đã xóa người dùng nhưng phản hồi bị mất (timeout phía máy khách), lần thử lại gửi JWT của người dùng đã xóa nhận 401; client ánh xạ sang `AuthError.Unauthorized` (không có nhánh xử lý thành "đã xóa") và `DeleteAccountService` không xóa gì trên máy. Cũng không có bước nào cho khoảng giữa "máy chủ xóa xong, session xóa" (`AuthRepository` publish `AuthState.Guest`, L2159-2160) và `LocalDataManager.deleteOwnerData` (L2161): nếu process bị hủy ở khoảng này, các bản ghi của chủ cũ còn trên máy và không đường nào xóa (`deleteOwnerData` chỉ được gọi từ luồng này và từ đăng xuất xóa dữ liệu). Phần này thuộc luồng thời gian, ghi chuyển cho dynamic.
  Vị trí: 2.4.1 hợp đồng `delete-account` (L1388-1392); LD_AccountAuth_UC_003_SQ_001 (L2158-2161), LD_AccountAuth_UC_003_SQ_003 (L2262-2264); A-F01-116, A-F01-117, Q-spec-F01-24.
  Bằng chứng: A-F01-117 (lỗi 400 / 401 / 429 / 500-503); Q-spec-F01-24 (Open: xóa phần còn lại do ai bảo đảm); viewpoint ST-C4 (hợp đồng EF đủ mã lỗi và cách client xử lý).
  Hậu quả runtime: người dùng đã mất tài khoản ở máy chủ nhưng thấy "xóa thất bại"; mọi lần thử lại đều 401 và dữ liệu cục bộ của tài khoản nằm lại; mỗi lần mở app, phiên đã bị xóa khỏi `AccountPrefs` hay chưa tùy bước nào xảy ra trước.
Suggestion: Hỏi tác giả: client coi `401 invalid_jwt` khi đã có thử xóa trước đó là "đã xóa" và chạy tiếp bước xóa cục bộ, hay `delete-account` trả 200 idempotent với người dùng đã xóa; nếu cần, ghi một dấu "đang xóa" bền (ví dụ trong `AccountPrefs`) trước khi gọi máy chủ để xóa cục bộ được phục hồi sau khi app mở lại. Ghi vào 2.4.1 và LD_AccountAuth_UC_003_SQ_003.
```

### F15 — 2.4 #76 `TechLogStore.append` thiếu Consumer `PreCheckService` mà A-SP-32 và shared_ports đã quyết

Dữ liệu: BLK-28, RSP-18, STA-11, IFC-76

```text
Severity: Cosmetic
Type: Request
Description: [ST-C3] 2.4 #76 chỉ liệt kê `SyncEngine` là Consumer của `TechLogStore.append`; A-SP-32 giao F01 thêm F04 vào Consumers và shared_ports SP-20 ghi `SyncEngine, PreCheckService`.
  Chi tiết: 2.4 #76 (L1264) `DESIGNED A-SP-32`, Consumer: `SyncEngine`. A-SP-32 (SharedPorts_QA_Log): "F01 (đổi Origin, thêm F04 vào Consumers)"; shared_ports.md SP-20 (L200): Consumers `SyncEngine, PreCheckService`; SAD F04 (PreCheck) dùng `TechLogStore.append` ở 6 dòng. AccountPrivacy_QA_Log không có dòng nào về việc thêm Consumer này (A-F01-173 chỉ nêu A-SP-26, A-SP-34, A-SP-39).
  Vị trí: 2.4 #76 (L1264); SharedPorts_QA_Log A-SP-32; shared_ports.md SP-20.
  Bằng chứng: A-SP-32; shared_ports.md L200; SAD F04 (LD_SWE2_SAD_PreCheck.md, dùng `TechLogStore.append`).
  Hậu quả runtime: không có; người hiện thực SWE.3 thấy `TechLogStore.append` chỉ có một bên gọi và có thể không kỳ vọng ghi log từ F04.
Suggestion: Thêm `PreCheckService` vào cột Consumer của 2.4 #76 (và ghi một dòng vào QA Log F01 theo A-SP-32).
```

## Không kiểm tra được

- Hành vi thật của Supabase Auth (OTP, đổi ID token Google, `revokeSession`, `refreshSession`), của REST với RLS và của Edge Function `delete-account` (`verify_jwt`, 401 cho người dùng đã xóa): không có tài liệu trực tuyến; SAD cũng ghi chưa kiểm chứng (A-F01-111, Q-if-F01-02 Open). F13 và F06 để `Question` / `Confirm`.
- API Android thật của hai dòng `ANDROID`: chữ ký `CredentialManager.getCredential` và `WorkManager.enqueueUniquePeriodicWork` khớp kiến thức của reviewer, chưa tra tài liệu hiện hành; chưa kiểm phụ thuộc thư viện (`credentials-play-services-auth`, `googleid`) vì SAD không nêu.
- Cột và tên bảng của F14 (`personal_keywords`), F09 (`panic_templates`, `milestone_results`), F10 (`live_runs`, `tech_log`), F02 (`live_sessions`): chỉ lấy từ QA Log của các function đó (A-F14-134, A-F09-119, A-F09-109, A-F10-128, A-F02-138), không đọc SAD của chúng. F04, F09 dựa trên các dòng đó.
- Hilt scope của các class F01 và module Gradle chi tiết: SAD không ghi (F08 nêu riêng `SignInService`, `MergeService`); `ConsentStore` ở registry là "Store (DataStore)", SAD là "Room", có giải thích A-F01-118.
- DT-04 / DT-07 do 3 subagent trích dữ kiện (508 nhu cầu, 129 trigger, 292 điều kiện); các dòng "không thấy" (86 nhu cầu, 25 trigger, 83 điều kiện) được phân loại theo mẫu (điều kiện âm, UI, điều kiện đầu vào của ma trận, phần của function khác) và đối chiếu mô tả scenario, chưa đối chiếu từng bước T-SEQ. Hai nhu cầu "thiếu thật" (NEED-057 trong F02, NEED-359 trong F07).
- Chưa đọc từng sequence của 89 scenario: chỉ đọc kỹ INIT, LD_AccountAuth_UC_001/003/004 (một phần), LD_ConsentPrivacy_UC_001_SQ_004, LD_ConsentPrivacy_UC_001_SQ_005, LD_ConsentPrivacy_UC_001_SQ_006, các sequence có interface trong finding và các đoạn của 2.1–2.4, 3.2–3.4.

### Chuyển cho dynamic

- Đường xóa tài khoản: process bị hủy giữa `AuthRepository.deleteAccount` (đã publish `AuthState.Guest`, `clearSession`) và `LocalDataManager.deleteOwnerData`; mất phản hồi 200 của `delete-account` (xem F13).
- Tuyến quay lại ở RAM khi process bị hệ điều hành dừng khi S02 đang mở (TRG-028): kết quả `takeReturnRoute() = null` → S03.
- Cold start: thứ tự `readSession` → `authState` / `ownerId` → `ConsentStore` → `StartupService.startDestination` (F03).
- Đổi chủ khi đăng nhập / đăng xuất: collector `ConsentStore` (theo `ownerId`) chuyển sang chủ mới, thứ tự `armPrompt` → `requestSync(SIGN_IN)` (PAIR-03).
- Đua giữa `SyncEngine` đang chạy và `MergeService.merge` / `reassignOwnerless` (một giao dịch) trên cùng bảng.
- Cổng `isLive` khi phiên đổi sang LIVE giữa chừng đợt đồng bộ, tải lên telemetry và `RetentionWorker`.

*Ghi chú cho điều phối viên (không phải finding của F01): S13 (route `plan`) không có cạnh điều hướng vào ở F01 (S12 có đúng 4 mục theo SRS LD_AccountAuth_UC_007 AC3; `AccountUiEvent` không có sự kiện mở `plan`); Q-spec-F01-27 (A-SP-40 so với SRS LD_UserDataSync_UC_001_SC_ALTERNATE_005 và LD_LocalData_UC_004_SC_ALTERNATE_001) còn Open và SAD theo A-SP-40.*
