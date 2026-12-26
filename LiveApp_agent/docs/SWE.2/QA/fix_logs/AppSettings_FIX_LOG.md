# FIX LOG — AppSettings (F14)

| Mục | Giá trị |
|---|---|
| Function | AppSettings (F14) |
| SAD | `docs/SWE.2/LD_SWE2_SAD_AppSettings.md`, phiên bản 1.0.3 (từ 1.0.2) |
| Ngày | 2026-12-21 |
| Gốc | PROP-02 (A-SP-48, A-SP-50, A-SP-51, A-SP-53, A-SP-57) và hai báo cáo review (static 14, dynamic 6) |
| Quyết định mới | A-F14-201 đến A-F14-227 (QA Log `AppSettings_QA_Log.md`) |
| Ghi chú nhãn | Báo cáo static dùng nhãn F01..F14, ở đây ghi S01..S14; báo cáo dynamic dùng F01..F06, ở đây ghi D01..D06 |

## Bảng finding

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
|---|---|---|---|---|---|
| S01 `personal_keywords` không có `dirty`/`deleted_at` nhưng SAD F01 coi là bảng đồng bộ | Serious | Defect | Đã sửa | §1.1 (quy tắc thiết kế), §2.4.1 PersonalKeywordEntity (TableSpec `sync=false`), §2.2.1 PersonalKeywordStore; A-F14-224, A-F14-225 | Phía F14 xong: bảng chỉ ở máy, F14 không bao giờ chuyển hàng của khách. Phía F01 (UserTableDao, `countDirty`, `reassignOwnerless`) ghi ở "Cần điều phối" |
| S02 UI gọi thẳng Domain và Data (AppThemeHost, AlertOverlay, AppNavHost) | Serious | Defect | Đã sửa | §2.1 (R-13, R-14, R-46, R-101..R-103), §2.3 #11, #12, #30; §2.4 #12, #13, #36; UC_003 (SQ_001, SQ_002, SQ_003), AppTheme_UC_001_SQ_004; A-F14-205, A-F14-202 | `AppearanceViewModel` đưa token vào `AppearanceState.liveTokens`; `GuardianPresenter` (F08) gọi `flashSchedule`; `AppStartInitializer` gọi `awaitLoaded`. Phía F08 ghi ở "Cần điều phối" |
| S03 Vòng phụ thuộc Hilt qua `LiveEngine` | Serious | Defect | Đã sửa | §1.1, §2.1 cột Dependencies, §2.2.2 LiveActivityGate; A-F14-201 (A-SP-48) | F14 chỉ nhận `LiveActivityGate` do `LiveStateHolder` hiện thực; không component nào của F14 nhận `LiveEngine` |
| S04 Giá trị đầu của `current()`/`display()`/`feedback()` rỗng hoặc cũ, không có cổng "đã nạp" | Serious | Defect | Đã sửa | §2.1 R-102, R-103, §2.4 #76 đến #78, INIT, §3.2 Loading; PersonalKeywords_UC_001_SQ_001..004; A-F14-202, A-F14-204 (A-SP-51) | `AppStartGate`, `PersonalKeywordStore.awaitLoaded`; ghi `ownerId` gọi `AppStartGate.await()` trước; bên đọc ở F04, F02, F05, F08, F09 ghi ở "Cần điều phối" |
| S05 `awaitLoaded` không có đường lỗi, cơ chế giữ khung hình đầu không nêu | Serious | Confirm | Đã sửa | INIT bước 1 và 2, §2.2.1 AppSettingsStore, §3.2 Loading; A-F14-202, A-F14-203 | Hạn chờ 2 giây, mặc định `DefaultSettings`, mục `TechLogStore`; DataStore có `ReplaceFileCorruptionHandler` và `.catch`; splash giữ bằng `setKeepOnScreenCondition` |
| S06 S12 không có cạnh dẫn tới S13 (`plan`) | Medium | Question | Đã quyết | §2.2.2 AppNavHost, §2.4 #9, §2.4.1 (SettingsUiState.planRow, OpenPlan, `plan_row_label`), UC_005_SQ_001 và SQ_002; A-F14-206 (A-SP-53), Q-spec-F14-27 | Hàng "Gói của tôi" dưới mục "Tài khoản", không phải mục thứ 9. SRS chưa có hàng này: mở Q-spec-F14-27, cần SRS-CR |
| S07 F14 giao thêm việc cho `AppNavHost` ngoài A-SP-34 | Medium | Request | Đã quyết | §2.2.2 AppNavHost (năm nhiệm vụ); A-F14-207 | SAD F14 ghi đủ; đề nghị bổ sung A-SP-34 ở "Cần điều phối" |
| S08 Kiểm rồi ghi từ khóa không nguyên tử, DAO thiếu hàm đếm | Medium | Request | Đã sửa | §2.4 #42, §2.4.1 (PersonalKeywordEntity, InsertOutcome), PersonalKeywords_UC_001_SQ_001, SQ_004; A-F14-208 | Chỉ mục duy nhất (`owner_id`, `phrase_key`); `insert(entity, cap): InsertOutcome` trong một giao dịch Room |
| S09 Consumer của cổng chung lệch giữa các SAD | Medium | Request | Đã quyết | §2.4 cột Consumer, §2.4.1 dòng "Live display contract", §2.4.2; A-F14-209 | Chữ ký không đổi; bên gọi thật ghi bằng chữ. F07, F08, F10 chưa trích các lời gọi: "Cần điều phối" |
| S10 AudioCuePlayer thiếu `SoundPool.load`, callback và giải phóng | Medium | Request | Đã sửa | §2.1 R-104..R-106, §2.4 #79 đến #83, INIT bước 1 và 6, §3.3; A-F14-210 | `AudioCuePlayer.prepare/release` và ba hàng ANDROID của `SoundPool` |
| S11 Khả thi Android: tạo lại activity, `SystemTheme`, ngôn ngữ riêng từng app API 28–32 | Medium | Confirm | Đã sửa | §2.4 #71 đến #74, §2.4.2 IF-THEME-OS, §2.2.2 SystemTheme; A-F14-211, A-F14-212, A-F14-213 | `MainActivity` là `AppCompatActivity`; `configChanges` mở rộng; ánh xạ `SystemTheme`. Khai manifest ghi ở "Cần điều phối" |
| S12 Hợp đồng `AppSettingsStore.update`: không kiểm miền, thiếu `LocalDataManager`, mặc định chưa công bố | Medium | Request | Đã sửa | §2.4.1 (SettingsError.InvalidValue, DefaultSettings), §2.4 #31 đến #35; A-F14-214 | F01 cần dùng `DefaultSettings` và xử lý `InvalidValue`: "Cần điều phối" |
| S13 `flashSchedule` chia nguyên, chu kỳ 333 ms cho 4 lần nháy; tên tham số lệch | Medium | Defect | Đã sửa | §2.4.1 FlashSchedule, UC_003 SQ_002 và SQ_003; QA A-F14-106; A-F14-215, A-F14-216 | `periodMicros = 333334` (làm tròn lên), 9 lần nháy trong 3 giây; `maxLineChars(fontSizeSp, landscape: Boolean)` |
| S14 `getPackageInfo(String, int)` lỗi thời từ API 33 | Cosmetic | Request | Đã sửa | AboutSupport_UC_001_SQ_001 (ghi chú `PackageInfoFlags`); A-F14-217 | Một dòng |
| D01 INIT không đăng ký nguồn màu hình nền và không đọc màu hình nền cho `AppearanceState` đầu | Serious | Defect | Đã sửa | INIT bước 2 (đọc `dynamicColorAvailable`, `wallpaperPalette`, đăng ký `wallpaperChanges`/`colorChanges`, hủy ở bước 5), AppTheme_UC_002_SQ_004 (thêm `ref` Steps 1 to 2 only); A-F14-218 | Đổi hình nền ngoài LIVE thì áp ngay, trong LIVE thì giữ (SRS không phân biệt; ghi là giả định) |
| D02 Hạn mức 100 áp cả khi sửa | Medium | Confirm | Đã sửa | PersonalKeywords_UC_001_SQ_002 (ma trận và T-SEQ); A-F14-219 | Sửa không kiểm hạn mức |
| D03 `appInfo()` không `suspend` nhưng T-SEQ ghi `Dispatchers.IO` | Medium | Request | Đã sửa | §2.4 #21, AboutSupport_UC_001_SQ_001 (đổi luồng ở `AppInfoProvider`), UC_002_SQ_001, SQ_002, §3.3; A-F14-220 | `suspend`, an toàn gọi trên Main, có bộ nhớ đệm |
| D04 Sequence ghi cài đặt, ghi từ khóa, mở URL chỉ vẽ đường thành công | Medium | Request | Đã sửa | §2.4.1 (khóa thông báo), DisplaySettings_UC_001_SQ_001, PersonalKeywords_UC_001_SQ_001, AboutSupport_UC_001_SQ_002, §3.1 đầu mục; A-F14-221 | Vẽ nhánh lỗi một lần cho từng loại; các sequence cùng loại dùng chung nhánh (nêu ở đầu §3.1) |
| D05 T-SEQ bỏ `Output:` của 147 trạng thái | Medium | Request | Đã sửa | §3.1 đầu mục (quy ước), DisplaySettings_UC_002_SQ_007 và SQ_008, AlertFeedback_UC_001_SQ_003; A-F14-222 | Chọn quy ước "chỉ ghi `Output:` cho trạng thái đổi hoặc quan sát được"; thêm `Output:` cho ba sequence được nêu tên |
| D06 `ref` tới INIT không giới hạn step, ghi sai 2 chỗ, thiếu 3 chỗ | Medium | Request | Đã sửa | 45 hàng `ref` (Note ghi `Step 1 only`, `Steps 1 to 2 only` hoặc `Steps 1 to 3 only`), AppTheme_UC_001_SQ_005 và AppLanguage_UC_001_SQ_003 (`Step 1 only`), thêm `ref` cho AppTheme_UC_001_SQ_003, SQ_006, UC_002_SQ_004; INIT chia 6 bước; A-F14-223 | Bước rời S12 và hủy activity không bao giờ nằm trong `ref` |

Đếm: Đã sửa 17 (S01, S02, S03, S04, S05, S08, S10 đến S14, D01 đến D06), Đã quyết 3 (S06, S07, S09), Chưa sửa 0.

## Câu hỏi đã trả lời

Đóng (Status `Closed`, Change note "2026-12-21: quyết định theo PD-09, A-F14-2nn"):

- Q-spec-F14-23 (A-F14-205), Q-spec-F14-24, Q-spec-F14-25, Q-spec-F14-26 (A-F14-227).
- Q-if-F14-01 (A-F14-211), Q-if-F14-02 (A-F14-212), Q-if-F14-05 (A-F14-210).
- Q-des-F14-01 (A-F14-225), Q-des-F14-06 (A-F14-226).
- Q-beh-F14-10 (A-F14-218), Q-beh-F14-11 và Q-beh-F14-12 (A-F14-221), Q-beh-F14-13 (A-F14-208, A-F14-219).

Giữ Open, mặc định đã chọn, chờ chủ dự án xác nhận:

- Q-if-F14-04: giá trị `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL` do chủ dự án cung cấp trước khi phát hành (A-F14-221; chưa có giá trị thì mở liên kết hiện `no_browser_app`).

Mở mới:

- Q-spec-F14-27: SRS chưa có hàng "Gói của tôi" ở bảng S12 (SRS-CR, A-F14-206).

Chuỗi hiển thị chưa có trong SRS (chữ tiếng Việt ngắn, đã ghi khóa và A-F14-221): `settings_save_failed`, `settings_locked_live`, `kw_storage_failed`, `no_browser_app`, `plan_row_label` (nhãn lấy từ A-SP-53).

## Chưa sửa và lý do

Không có finding nào chưa sửa. Các phần nằm ngoài tệp của F14 (không sửa được ở đây) ghi ở danh sách dưới.

## Cần điều phối

1. A-SP-34 và registry mục 5: thêm các nhiệm vụ của `AppNavHost` (khởi động qua `AppStartGate` và splash, bọc `AppTheme`, `LiveWindowController.start/stop`, thực hiện `Navigate`, từ chối tuyến `settings` khi Live) và `configChanges` mở rộng ở manifest (`uiMode`, `orientation`, `screenSize`, `screenLayout`, `smallestScreenSize`); `MainActivity` là `AppCompatActivity`.
2. Registry mục 5: thêm cạnh vào S13 từ S12 (hàng "Gói của tôi", `Navigate("plan", null)`).
3. SRS-CR (SWE.1 F14): thêm hàng "Gói của tôi" vào bảng S12 và một scenario mở S13 từ S12 (Q-spec-F14-27).
4. shared_ports cột Consumers của SP-15: `theme`/`locale` đọc bởi `AppearanceViewModel` (không phải `AppNavHost`); `LiveStateHolder` là bên hiện thực `LiveActivityGate`.
5. F08: `GuardianPresenter` gọi `LiveDisplayStandards.flashSchedule` và đưa lịch nháy vào `AlertUiState`; `AlertOverlay` chỉ vẽ.
6. F07, F08, F10: trích `LiveDisplayStandards.maxLineChars`, `flashSchedule`, `AppThemeHost.PureBlackTheme` đúng chữ ký ở 2.4 của F14.
7. F01: (a) `TableSpec` của `personal_keywords`: `sync=false`, có `owner_id`, `updated_at`, không `dirty`, không `deleted_at`; `countDirty` bỏ qua; (b) `reassignOwnerless` không được chuyển từ khóa của khách trừ khi F01 quyết định (A-SP-57 ghi "đổi chủ khi gộp", SRS ALTERNATE_003 giữ hàng của khách ẩn); (c) dùng `DefaultSettings`, khôi phục cài đặt qua `AppSettingsStore.update` và xử lý `SettingsError.InvalidValue`; (d) trả lời Q-des-F01-09.
8. F04, F02, F05, F08, F09: bên đọc `PersonalKeywordStore.current()` và các kho phải chờ `AppStartGate` (hoặc `PersonalKeywordStore.awaitLoaded`) trước khi đọc giá trị đầu.
9. Q-if-F14-04: chủ dự án cung cấp ba giá trị cấu hình build trước khi phát hành.
10. Q-des-F14-06: nếu điều phối muốn thay `CMP-UI-STG-ACCSLOT` bằng các Composable của F01 thì đổi ID (SAD F14 sẽ đổi theo).

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Bên đọc từ khóa riêng của F04 là `RuleIndexHolder`, không phải `PreCheckService` | 2.1, 2.2.2, 2.3, 2.4 No. 37, 2.4.1, 2.4.2, matrix và T-SEQ SQ_003 | A-F14-228 |
