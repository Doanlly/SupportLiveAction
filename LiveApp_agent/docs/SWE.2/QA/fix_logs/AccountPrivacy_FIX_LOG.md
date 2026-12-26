# FIX LOG — AccountPrivacy (F01)

**Function:** AccountPrivacy (F01), mã LD
**SAD:** `LD_SWE2_SAD_AccountPrivacy.md`, phiên bản 1.0.3 (hiệu lực 21-Dec-2026, ghi trong Record of change: "2026-12-21 PROP-02 and review fixes")
**Ngày ghi log:** 2026-12-23 (cập nhật cùng ngày theo điều phối đính chính về gộp dữ liệu khách)
**Nguồn sửa:** PROP-02 (shared_ports v1.2, A-SP-48..A-SP-64), báo cáo review static (15 phát hiện) và dynamic (10 phát hiện) ngày 2026-12-17, ghi chú điều phối ngày 2026-12-21 và 2026-12-23 (F02, F14, F08)
**Quyết định mới:** `A-F01-200..A-F01-225` (QA Log). Câu hỏi mới: `Q-spec-F01-28` (Closed ngay: SRS UC_005 là luật, không cần SRS-CR-03).

Đánh số theo báo cáo: `S01..S15` là F01..F15 của báo cáo static, `D01..D10` là F01..F10 của báo cáo dynamic (theo thứ tự đánh số trong từng báo cáo, không theo thứ tự xuất hiện).

## 1. Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
|---|---|---|---|---|---|
| S01 Tuyến quay lại chỉ là chuỗi, đường S09 không ghi tuyến | Serious | Defect | Đã sửa | §2.1 (CMP-CORE-RTS), §2.2.1.33 `ReturnTargetStore`, §2.3 R-10..12, R-136, R-137, R-149, R-150, §2.4 #25, #27, #28, #150, #155..#157, §2.4.1 `NavTarget`, `GateCallback`; scenario UC_001 SQ_002/003, UC_004 SQ_001..004, UC_007 SQ_003, ConsentPrivacy UC_001 SQ_002..005; A-F01-201 | `PreLiveViewModel` (F10) gọi `remember(NavTarget("prelive", sessionId))`; cần F10 xác nhận bên gọi (mục "Cần điều phối") |
| S02 Xóa dữ liệu bỏ sót `users`, tệp riêng, `tech_log` | Serious | Defect | Đã sửa | §2.1, §2.2.1.35 `PrivateFileStore`, §2.3 R-148, §2.4 #171, #174; scenario UC_006 SQ_002, UC_003 SQ_001, INIT; A-F01-205, A-F01-225 | Thư mục log của `GuardianTechLog` đi theo `PrivateFileStore.deleteAll` (điều phối F08) |
| S03 Giá trị đầu và tín hiệu "đã nạp" | Serious | Confirm | Đã sửa | §2.4.1 (`AuthState.Authenticating`, `ConsentState` mặc định từ chối), §2.2.2 `AppStartGate`, `AppStartInitializer`, §2.4 #159..#162, §3.2, §3.3; scenario INIT; A-F01-211 | Chờ tối đa 2 giây rồi mở cổng với giá trị an toàn |
| S04 `UserTableDao` cố định bốn cột và tên bảng | Serious | Defect | Đã sửa | §2.4.1 (`TableSpec` và bảng danh sách bảng), §2.4 #105..#111; A-F01-204, A-F01-225 | Tên cột thật do SWE.3 xác nhận (bảng phiên của F02 khác F10); `copy_pending` của F02 và cột của `personal_keywords` (F14) đã ghi |
| S05 Vòng Hilt `LiveEngine` ↔ `LiveActivityGate` | Serious | Defect | Đã sửa | §2.1 (CMP-CORE-LSH), §2.2.2 hàng 13, §2.4 #158, toàn bộ participant `LiveStateHolder` trong 3.1, §1 luật thiết kế; A-F01-200 | Chữ `LiveActivityGate.isLive` giữ nguyên ở 2.4 (Origin `DESIGNED A-SP-48`); không component nào tiêm `LiveEngine` |
| S06 `CredentialManager.getCredential` cần Activity | Serious | Confirm | Đã sửa | §2.3 #81, §2.4 #41, #42, #46, §2.4.1 (`LoginUiEvent`, `LoginUiEffect`, `GoogleFailureCode`); scenario UC_001 SQ_003, SQ_007; A-F01-203 | Màn hình gọi Credential Manager, `signInWithGoogle(idToken: String)` không có `Context` (A-SP-61) |
| S07 Tên sự kiện telemetry không bị ràng buộc | Medium | Defect | Đã sửa | §2.4.1 `TelemetryEventName` (5 giá trị), `TelemetryEntity`; scenario UserDataSync UC_003 SQ_001 (ghi chú); A-F01-213 | |
| S08 `SignInService` và `MergeService` giữ RAM không khai scope | Medium | Request | Đã sửa | §2.1 (cột Type), §2.2.1; A-F01-202 | `SignInService` không giữ trạng thái, `MergeService` và `ReturnTargetStore` là `@Singleton` |
| S09 `UserTableDao` ghi bảng của function khác không qua repository chủ | Medium | Request | Đã quyết | §2.4.1 (đoạn "Tables of F01" và `TableSpec`), §1; A-F01-204, A-F01-225 | Chấp nhận theo A-SP-57: chỉ `UserTableDao` có mã bốn thao tác hệ thống, ghi nghiệp vụ vẫn của repository chủ |
| S10 `RetentionWorker` tự lên lịch | Medium | Request | Đã sửa | §2.1, §2.2.1.34 `RetentionScheduler`, §2.3 R-58, R-82, R-140, §2.4 #175; scenario INIT; additions; A-F01-212 | `RetentionWorker` chỉ còn `doWork()` |
| S11 Presentation gọi thẳng Data | Medium | Request | Đã quyết | §2.2.1.12 (`AccountViewModel`), §2.2.1.14 (`MyDataViewModel`); A-F01-214 | Chấp nhận hai ngoại lệ có tên; đề xuất điều phối ghi vào luật lớp (A-SP-24) |
| S12 Hai dòng 2.3 sai loại hoặc đầu mút (#58, #130) | Medium | Defect | Đã sửa | §2.3 #58 (Callback Dependency), #130 (AppStartInitializer → SignOutService); §2.1 R-58, R-130; A-F01-216 | |
| S13 `delete-account` không nêu cách phục hồi | Medium | Question | Đã sửa | §2.4 #168..#170, §2.4.1 (Error 401, Client rules); scenario UC_003 SQ_001, SQ_003; A-F01-208 | Trả lời theo PROP-02 (xóa ngay + `pg_cron` hằng ngày) |
| S14 `AccountViewModel` thu `SyncEngine.state` nhưng không dùng | Cosmetic | Question | Đã quyết | §2.1, §2.2.2 hàng 30 `SettingsViewModel`, §2.3 R-50, §2.4 #59; A-F01-215 | Bên thu là `SettingsViewModel` (F14); F01 không thêm chỉ báo đồng bộ |
| S15 #76 `TechLogStore.append` thiếu consumer `PreCheckService` | Cosmetic | Request | Đã sửa | §2.4 #76, §2.2.2 `PreCheckService`, §2.3 R-152; A-F01-217 | |
| D01 `reassignOwnerless` chuyển cả `consent_records` của khách | Serious | Defect | Đã sửa | §2.4 #63, #105, #106, §2.3 R-52, R-74, TableSpec; scenario UC_005 SQ_001, SQ_006 (và đếm ở SQ_002, SQ_004); A-F01-209, A-F01-225 | Theo SRS UC_005 (điều phối đính chính 2026-12-23): "Thêm" đổi chủ mọi thứ trừ `consent_records` (ở lại không chủ, ẩn) và `personal_keywords` đổi chủ; "Không thêm" không xóa và không đổi gì (SQ_003 giữ như SRS). Không còn hàng 2.4 để xóa dữ liệu khách |
| D02 Hai đường đăng nhập bỏ tuyến quay lại; tuyến không bị xóa khi bỏ S02 | Serious | Defect | Đã sửa | Đã báo ở static S01: cùng chỗ sửa (UC_001 SQ_002 `take()`, SQ_003, UC_004 SQ_001 `clear()`), §2.4.1 `LeaveScreen`; A-F01-201 | Việc xóa khi rời S02 chưa đăng nhập chỉ có ở 2.4.1 và R-136, SRS không có scenario riêng nên không thêm sequence |
| D03 `markSynced` theo id; lượt đang chạy không bị hủy khi đăng xuất/xóa | Serious | Confirm | Đã sửa | §2.4 #110 (`upTo`), #164 (`cancelAndJoin`), §3.2, §3.3; scenario UserDataSync UC_001 SQ_002/003/005/006, UC_006 SQ_001/002/006, UC_003 SQ_001; A-F01-206 | Có thêm "kỷ nguyên chủ" (ownerEpoch) ở §3.3 |
| D04 Thiếu nhánh 401 / 4xx, lặp theo lô 200 và bước thử lại | Medium | Defect | Đã sửa | scenario UserDataSync UC_001 SQ_002 (vòng lô), SQ_008 (nhánh 401, 4xx), §3.2 (FAILED); A-F01-218 | Thử lại theo CONNECTIVITY, APP_START, LOCAL_WRITE, MANUAL; không polling |
| D05 LIVE bắt đầu giữa lượt đồng bộ, tải telemetry, dọn | Medium | Request | Đã sửa | scenario UserDataSync UC_001 SQ_004 (bước 5), UC_002 SQ_001..003, UC_003 SQ_003, SQ_005 (ghi chú), §3.2, §3.3; A-F01-219 | Dừng ở ranh giới lô hoặc bước |
| D06 Cờ `localOnly` và giới hạn thời gian `syncNow` | Medium | Request | Đã sửa | §2.4 #68 (`exportTo(uri, ownerId, localOnly)`), #60; scenario LocalData UC_003 SQ_001..004; A-F01-220 | `syncNow` chờ tối đa 10 giây |
| D07 Đăng xuất kèm xóa: xóa phiên trước, không dấu bền, không nhánh lỗi | Medium | Request | Đã sửa | §2.4 #163, #165..#167, §2.4.1, §3.2, khóa mới `signout_failed`; scenario UC_006 SQ_002, SQ_006, INIT; A-F01-207 | `signout_failed` là chuỗi chưa có trong SRS; INIT viết thẳng các bước hoàn tất xóa (một `ref` tới UC_006 SQ_002 gây vòng tham chiếu) |
| D08 `ref` INIT không giới hạn step; 5 sequence không có `ref` | Medium | Request | Đã quyết | §3.1 (không đổi); A-F01-222 | 85 sequence có `ref` đã có "Steps 1 to 5 only" do công cụ ghi; 5 sequence còn lại giữ nguyên (INIT, UC_008 SQ_002, Onboarding UC_001 SQ_001/004/005) và lý do ghi ở A-F01-222 |
| D09 `countDirty` tính `personal_keywords` | Medium | Defect | Đã sửa | §2.4 #107, #109, §2.4.1; scenario UserDataSync UC_001 SQ_006; A-F01-210, A-F01-225 | `personal_keywords` có `sync = false`, không `dirty`, không `deleted_at` |
| D10 Dọn tay không xóa `session_reports` | Medium | Confirm | Đã sửa | scenario LocalData UC_004 SQ_002, SQ_003 (thêm `ReportRepository.purgeViolationSnapshots`); A-F01-221 | Theo PROP-02 §4 cho `Q-des-F01-11` |

Tổng: 25 phát hiện. Đã sửa 21, đã quyết 4 (S09, S11, S14, D08), chưa sửa 0.

## 2. Việc ngoài danh sách phát hiện (PROP-02 và ghi chú điều phối)

| Nội dung | Sửa ở đâu | Quyết định |
|---|---|---|
| A-SP-48 (LiveStateHolder), A-SP-51 (AppStartGate, AppStartInitializer), A-SP-57 (TableSpec), A-SP-59 (đồng ý khi gộp), A-SP-60 (ReturnTargetStore, NavTarget, GateCallback), A-SP-61 (Google qua màn hình) | §1, §2.1..§2.4, §3 | A-F01-200..212 |
| Hàng #150 `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)` (lỗi E5 của check_sad trước khi sửa) | §2.4 #150, scenario UC_004 SQ_002 | A-F01-201 |
| F02: `live_sessions.copy_pending`, lượt đẩy bỏ con của phiên `copy_pending = 1` | §2.4.1 `TableSpec`, §2.4 #109, §3.2 | A-F01-225 |
| F14: `personal_keywords` (`sync = false`, có `owner_id` và `updated_at`, không `dirty`, không `deleted_at`), "Thêm" đổi chủ, "Không thêm" để ở lại không chủ và ẩn (không xóa); khôi phục cài đặt qua `AppSettingsStore.update`, `SettingsError.InvalidValue`, `DefaultSettings` | §2.4.1 (TableSpec), scenario LocalData UC_002 SQ_001, SQ_002 | A-F01-225, trả lời `Q-des-F01-09` |
| F08: lệnh xóa gồm thư mục log `GuardianTechLog`; `violation_events` và `mandatory_events` `sync = false`; ghi chú "thao tác hệ thống do `UserTableDao`" cho bảng F02, F06, F09, F10, F14 | §2.2.1.35, §2.4.1 | A-F01-225 |
| Sao lưu bỏ sự kiện `source = PERSONAL` và `personal_keywords` | §2.4.1 | A-F01-223 (chữ PROP-02 ghi `personal_keywords` có trong sao lưu, SAD giữ SRS LocalData UC_001) |
| Telemetry: lô 50 sự kiện hoặc 24 giờ, giữ 90 ngày, Edge Function INSERT vào `telemetry_events` | §2.4 #125, scenario UC_003 SQ_003, SQ_005 | A-F01-224 |

## 3. Câu hỏi đã trả lời

| Câu hỏi | Quyết định | Trạng thái |
|---|---|---|
| Q-spec-F01-24 (cơ chế xóa dữ liệu còn lại ≤30 ngày) | PROP-02 §4: xóa ngay khi nhận yêu cầu và quét `pg_cron` hằng ngày (A-F01-208) | Closed |
| Q-spec-F01-25 (lô telemetry và thời hạn lưu) | PROP-02 §4: 50 sự kiện hoặc 24 giờ, máy chủ giữ 90 ngày (A-F01-224) | Closed |
| Q-spec-F01-27 (mâu thuẫn SRS với A-SP-40) | Giữ A-SP-40, ghi "SRS-CR-02", chuyển SWE.1 | Closed |
| Q-if-F01-01 (nơi nhận telemetry ẩn danh) | Mặc định đã chọn (A-F01-224): dự án Supabase của chủ dự án qua Edge Function chỉ INSERT; dữ liệu ra khỏi máy nên chờ chủ dự án xác nhận | **Open** |
| Q-if-F01-02 (đối chiếu SDK Auth, Credential Manager với tài liệu) | Giữ giao diện do `core` khai báo; đối chiếu tài liệu làm ở SWE.3 (A-F01-203) | Closed |
| Q-if-F01-03 (bộ chọn tệp, WorkManager) | Giữ hợp đồng `ActivityResult` và công việc chu kỳ duy nhất; đối chiếu ở SWE.3 (A-F01-212) | Closed |
| Q-if-F01-05 (bên gọi `DictionaryStore.cacheSizeBytes`) | Bên gọi là `MyDataViewModel`, ngoại lệ Presentation→Data (A-F01-214) | Closed |
| Q-des-F01-01 (vị trí ba mục của F01 trong S12) | Giữ ba Composable của F01; `SettingsViewModel` của F14 thu `SyncEngine.state` (A-F01-215) | Closed |
| Q-des-F01-09 (hằng số mặc định F14, consumer của `requestSync`) | `DefaultSettings` của F14, bỏ cài đặt gặp `SettingsError.InvalidValue`, `LocalDataManager` vào consumer SP-14 (A-F01-225) | Closed |
| Q-des-F01-11 (dọn tay có xóa `session_reports`) | Có, PROP-02 §4 (A-F01-221) | Closed |
| Q-beh-F01-25 (khóa theo `isLive` hay theo pha LIVE) | Giữ khóa theo `isLive` (A-F01-219) | Closed |
| Q-beh-F01-26 (sao lưu có chứa sự kiện từ khóa riêng) | PROP-02 §4: bỏ sự kiện `source = PERSONAL` (A-F01-223) | Closed |
| Q-spec-F01-28 (mới: xử lý `consent_records` và `personal_keywords` của khách khi gộp so với SRS UC_005) | Điều phối đính chính 2026-12-23: SRS UC_005 là luật; không cần SRS-CR-03; SAD khớp (A-F01-209, A-F01-225) | Closed |

## 4. Chưa sửa và lý do

Không có phát hiện nào ở trạng thái "Chưa sửa". Các điểm còn mở hoặc cần bên khác:

- `Q-if-F01-01` (telemetry ra khỏi máy) giữ Open đến khi chủ dự án xác nhận.
- SRS-CR-02 (A-SP-40, `Q-spec-F01-27`) cần SWE.1 sửa SRS UserDataSync UC_001 ALTERNATE_005 và UC_002 MAIN_001.
- Lỗi của `deleteOwnerData` trong luồng xóa tài khoản (UC_003) không có nhánh `alt` riêng trong sequence: dấu `delete_attempt` được giữ và `resumePendingWipe` làm tiếp ở lần khởi động sau (A-F01-208); chưa vẽ thành nhánh.
- Tên cột thật của bảng các function khác (nhất là bảng phiên của F02 và F10) do SWE.3 xác nhận.

## 5. Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Chủ của `timeline_items` trong bảng TableSpec là F06, không phải F09 | 2.4.1 | — |
| Thêm bảng máy chủ `ai_usage` vào RLS và phạm vi xóa tài khoản; SRS đếm 13 bảng | 2.4.1; Q-spec-F01-29 (Open) | A-SP-65, A-F01-226 |
| Dòng còn viết `host(returnRoute, callback)` | 2.2.1 (SignInGateDialog) | A-SP-60 |
| Ghi rõ hai ngoại lệ Presentation → Data đã được chấp nhận | 2.2.1 (AccountViewModel, MyDataViewModel) | A-F01-214 |
| Sau đăng nhập, `popBackStack` về đích đã có trong back stack | 2.1, 2.2.2 (AppNavHost), ghi chú hai sequence đăng nhập | A-SP-69 |
