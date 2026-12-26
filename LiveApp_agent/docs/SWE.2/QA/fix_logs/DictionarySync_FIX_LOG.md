# FIX LOG — DictionarySync (F12)

| Mục | Giá trị |
|---|---|
| Function | DictionarySync (F12) |
| SAD | `docs/SWE.2/LD_SWE2_SAD_DictionarySync.md`, phiên bản 1.0.3 (từ 1.0.2) |
| Ngày | 2026-12-21 |
| Gốc | PROP-02 (A-SP-48, A-SP-49, A-SP-51, A-SP-06) và hai báo cáo review (static 8, dynamic 7) |
| Quyết định mới | A-F12-201 đến A-F12-218 (QA Log `DictionarySync_QA_Log.md`) |
| Ghi chú nhãn | Báo cáo static dùng nhãn F01..F08, ở đây ghi S01..S08; báo cáo dynamic dùng F01..F07, ở đây ghi D01..D07 |
| Lời nhắn của điều phối giữa chừng | "F02 không gọi `DictionarySyncManager.sync`, nên trigger `SESSION_SETUP` không có bên gọi; bỏ khỏi `DictSyncTrigger` và scenario nếu SRS không bắt buộc; bên gọi thật của luật hiệu lực trong F02 là `SessionRulesLoader`, không phải `SetupViewModel`." Đã kiểm: SRS không nhắc `SESSION_SETUP` và không có giới hạn 15 phút, nên đã bỏ (A-F12-203). UC_002_SQ_004 viết lại: người dùng → `SessionRulesLoader` → `DictionaryStore.snapshot()`, không gọi `sync` |

## Bảng finding

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu | Ghi chú |
|---|---|---|---|---|---|
| S01 `enqueueUniqueWork(..., REPLACE, ...)` gọi từ trong `DictSyncWorker` hủy chính work đang chạy | Serious | Confirm | Đã sửa | §2.2.1.5 DictionarySyncManager, §3.3; LD_DictSync_UC_001_SQ_002 (bước gia hạn chuyển xuống cuối), SQ_007..SQ_009; A-F12-201 | APP_START và POST_LIVE gia hạn ở đầu (chạy trên phạm vi manager); TIMER_24H gia hạn ở việc cuối của kiểm tra, nên REPLACE chỉ thay worker đang kết thúc |
| S02 `MandatoryPhraseRow` không có `platform` | Serious | Defect | Đã sửa | §2.4.1 (MandatoryPhraseRow, văn bản checksum, bảng `dict_mandatory_phrases`), LD_DictAdmin_UC_001_SQ_002 (nháp câu bắt buộc của admin có `platform`); A-F12-202 | `platform` sau `category`, nằm trong văn bản tính checksum, `snapshot()` chép sang `MandatoryRule.platform`. Test vector và bản nền `dictionary_baseline.json` phải tính lại khi viết mã |
| S03 Danh sách bên gọi / bên dùng lệch với SAD thật của function khác | Medium | Defect | Đã sửa | §2.1 (bỏ `SetupViewModel`, `ProductViewModel`, `LiveViewModel`, `ReportRepository`; thêm `SessionRulesLoader`, `RuleIndexHolder`, `SessionEditor`, `ProductEditor`, `TechLogStore`, `LiveActivityGate`), §2.3 (36 quan hệ), §2.4 cột Consumer, §2.4.1 `DictSyncTrigger`; LD_DictSync_UC_001_SQ_005, LD_DictSync_UC_002_SQ_004; A-F12-203, A-F12-215 | Bên gọi `sync`: `DictSyncWorker` và `System`. `SESSION_SETUP` bỏ; `MANUAL` và `THROTTLED` giữ chỗ không có bên gọi. `entry` chỉ còn `PreCheckService` (A-SP-49) |
| S04 Kho log riêng `DictSyncLog` / `dict_sync_log` trùng cổng `TechLogStore` | Medium | Defect | Đã sửa | §2.1, §2.2.1 (bỏ mục DictSyncLog), §2.4 (thêm `TechLogStore.append`, Origin DESIGNED A-SP-32), §2.4.1 (bỏ `DictSyncLogEvent`); INIT (bỏ bước dọn log), LD_DictSync_UC_001_SQ_007..009; A-F12-204 | Ghi `TechLogStore.append("dictsync", "<EVENT> v<ver>")`; lỗi ghi log bị manager bỏ qua, việc đệm thuộc F01 ("Cần điều phối") |
| S05 "Phiên đã tạo giữ bản cũ" chỉ bảo đảm ở bản ghi phiên, không ở luật phiên chạy | Medium | Question | Đã quyết | §1.2, §3.2; LD_DictSync_UC_002_SQ_004; A-F12-205, Q-spec-F12-18 | Phiên chỉ giữ số phiên bản; luật của phiên đang chạy được bảo vệ bởi cổng `isLive` và việc engine đọc snapshot một lần lúc arm. Không thêm `snapshot(version)` (cổng chung đóng băng). Chữ của SRS cần xác nhận: SRS-CR ở Q-spec-F12-18 |
| S06 Thứ tự sẵn sàng khi khởi động: `start()` không suspend, bên đọc không chờ `initialize()` | Medium | Confirm | Đã sửa | §2.2.1.1 DictionaryStore, §2.2.1.5, §2.4 #14 (`awaitLoaded`, Origin DESIGNED A-F12-207, theo A-SP-51), INIT, LD_DictSync_UC_001_SQ_001; A-F12-207 | `activeVersion = 0` nghĩa là chưa nạp; `snapshot()` và `entry()` chờ; `categories()` rỗng trước khi nạp; `start()` không chặn, khởi động trên phạm vi app |
| S07 `DictionarySyncManager` (Data) gọi `DictionaryVerifier` (Domain): ô "Cấm" của ST-B4 | Medium | Request | Đã quyết | §2.1 (cột Layer), §2.3 R-10, registry additions (CMP-DICT-DCS-VERIFY); A-F12-208 | Verifier xuống tầng Data; R-10 là "Service Dependency, Data to Data". Verifier là Kotlin thuần nên không đổi mã |
| S08 `DictPublishRequest` không có danh sách mục chọn nên nhánh (d) và (e) không xảy ra được | Medium | Defect | Đã sửa | §2.4.1 (DictPublishRequest, DictEntryRef), §2.2.1 DictServerDb (`selectedEntries(refs)`), LD_DictAdmin_UC_003_SQ_001, SQ_002, SQ_003, SQ_005; A-F12-209 | `reviewedEntries()` thay bằng `selectedEntries(refs)`; nhánh (d) và (e) vẽ lại và có thể xảy ra |
| D01 Dữ liệu gỡ mục (lý do, trích dẫn) và `supersedes` không có đường vào bước phát hành | Serious | Defect | Đã sửa | §2.4.1 (`DictRemoval`, `DictPublishRequest.removals`, `DictRelease.removals`, đoạn vòng đời mục và `supersedes`), LD_DictAdmin_UC_003_SQ_001..SQ_005; A-F12-210 | Mục được chọn có `supersedes` tự thêm mục cũ vào `removals` với `reason = replaced by <id>` |
| D02 Mục nhật ký giữ ở RAM khi DB không ghi được chỉ có đường flush ở `start()` | Medium | Defect | Đã sửa | Cùng chỗ với S04; A-F12-204 (thay A-F12-133) | Bộ đệm RAM của F12 không còn; lỗi ghi log do `TechLogStore` (F01) xử lý |
| D03 Chuỗi 24 giờ chỉ gia hạn khi một check bắt đầu; nhánh bị chặn kết thúc mà không còn work chờ | Medium | Request | Đã sửa | §2.2.1.5, §3.3; LD_DictSync_UC_001_SQ_002, SQ_003, SQ_006; LD_DictSync_UC_002_SQ_001, SQ_003; A-F12-201, A-F12-217 | TIMER_24H dừng ở cổng (LIVE, offline, chưa đến hạn) vẫn gia hạn 24 giờ từ lúc đó và giữ `pending`; TIMER_24H bỏ qua kiểm tra đến hạn khi có `pending`; POST_LIVE chỉ xóa `pending` sau khi qua cổng live và cổng mạng; `Skipped(IN_PROGRESS)` không gia hạn |
| D04 Mười hai `ref` không nêu bước | Medium | Request | Đã sửa | Các hàng `ref` của LD_DictSync_UC_001_SQ_003..SQ_009 và LD_DictSync_UC_002_SQ_002, SQ_003 (giới hạn step do công cụ đã ghi, không ghi lại); Input State của LD_DictSync_UC_001_SQ_007..009 (Idle, mốc kiểm tra T0); A-F12-211 | Phần việc ghi `ref` đã có; ở đây chỉ chỉnh Input State, thứ tự step và các hàng ma trận đi kèm |
| D05 Phiên RECOVERABLE không được coi là "live"; SAD không nêu bản từ điển của phiên tiếp tục | Medium | Question | Đã quyết | §3.2 Modes; A-F12-206, Q-spec-F12-19 | RECOVERABLE không phải live; lần chạy tiếp tục dùng bản đang hiệu lực lúc `resume`; F10 lưu bản đó cùng lần chạy ("Cần điều phối"). Chữ SRS cần xác nhận: SRS-CR ở Q-spec-F12-19 |
| D06 Ba dòng của SM_DICTADMIN_ENTRY (sửa mục reviewed/rejected về draft; xóa mục rejected) không có thiết kế | Medium | Request | Đã sửa | §2.4.1 (vòng đời mục), §2.2.1 DictServerDb, LD_DictAdmin_UC_001_SQ_002, LD_DictAdmin_UC_003 (SQ_001..SQ_005); A-F12-212 (sửa A-F12-131) | Trigger phía máy chủ đưa mục về DRAFT và xóa `dict_review_records` khi nội dung đổi; `deleteDraft` nhận DRAFT và REJECTED |
| D07 Thứ tự công bố `activeVersion` và snapshot trong `applyDelta` không cố định | Medium | Request | Đã sửa | §2.2.1.1, §2.4.1 (`DictionarySnapshot.version`); INIT và LD_DictSync_UC_001_SQ_002 (thứ tự bước); A-F12-213 | Thay snapshot trước, rồi công bố `activeVersion` |

Đếm: Đã sửa 12 (S01, S02, S03, S04, S06, S08, D01, D02, D03, D04, D06, D07), Đã quyết 3 (S05, S07, D05), Chưa sửa 0. Tổng 15.

## Điểm PROP-02 đã áp dụng (không thuộc finding)

- A-SP-48 (A-F12-214): `DictionarySyncManager` và các component từ điển nhận `LiveActivityGate` (nhà cung cấp `LiveStateHolder`, CMP-CORE-ACT); không component nào của F12 nhận `LiveEngine`. Dòng `LiveActivityGate.isLive` ở 2.4 có Origin A-SP-02.
- A-SP-49 (A-F12-215): `ReportRepository` không còn đọc `DictionaryStore.entry`; lời thay thế đã nằm trong `ViolationEvent.replacement`; `PreCheckService` là bên đọc `entry` duy nhất.
- A-SP-51 (A-F12-207): `awaitLoaded()` để chỉ mục luật biết kho đã sẵn sàng.
- A-SP-06 (A-F12-216): hàng registry CMP-DICT (và CMP-CORE-PKW) còn ghi "implements RawRulesSource / PersonalKeywordSource"; loại trong SAD là "Repository (Room)"; việc sửa registry ghi ở "Cần điều phối".

## Câu hỏi đã trả lời

Đóng (Status `Closed`, Change note "2026-12-21: quyết định theo PD-09, A-F12-2nn"):

- Q-spec-F12-15 (giữ A-F12-115), Q-spec-F12-17 (giữ A-F12-127).
- Q-if-F12-02 (A-F12-136, A-F12-203), Q-if-F12-03 (A-F12-203).
- Q-beh-F12-11 (A-F12-201, A-F12-217), Q-beh-F12-12 (A-F12-205, A-F12-213).

Giữ Open, mặc định đã chọn, chờ chủ dự án xác nhận:

- Q-spec-F12-16: cấu hình Supabase cho `dict-delta` đọc ẩn danh và giới hạn 10 yêu cầu mỗi phút mỗi IP (chi phí và cách chống lạm dụng; A-F12-119, A-F12-137; chưa kiểm chứng với tài liệu Supabase).

Mở mới (SRS-CR, Open):

- Q-spec-F12-18: chữ của AC3 và Business Rule trong UC_002_SC_ALTERNATE_003 (phiên giữ số phiên bản; A-F12-205).
- Q-spec-F12-19: phần Then của các hàng 10 và 11 (bản từ điển của phiên RECOVERABLE được tiếp tục; A-F12-206).

Chuỗi hiển thị: F12 không có giao diện, không thêm chuỗi mới.

## Scenario và hàng đã đổi

- Viết lại hoặc đổi nhiều: INIT; LD_DictSync_UC_001_SQ_001, SQ_002, SQ_003, SQ_004, SQ_005, SQ_006, SQ_007, SQ_008, SQ_009; LD_DictSync_UC_002_SQ_001, SQ_002, SQ_003, SQ_004; LD_DictAdmin_UC_001_SQ_002; LD_DictAdmin_UC_003_SQ_001, SQ_002, SQ_003, SQ_005.
- Ma trận và T-SEQ của các scenario trên được ghi lại bằng `write_matrix.py` và `write_sequence.py`; 2.1 (R-01..R-36), 2.2.2, 2.3, 2.4 (46 hàng, đánh số lại), 2.4.1, 2.4.2, 3.2, 3.3, 3.4 và mục lục được làm mới.
- Tệp thêm registry `registry_additions/DictionarySync.md`: bỏ CMP-SYNC-DCS-LOG và CMP-UI-SES-PRODUCTSVM; CMP-DICT-DCS-VERIFY chuyển sang Data; thêm hàng "không phải component mới" cho CMP-UI-SES-RULES, CMP-UI-SES-SESEDIT, CMP-UI-SES-PRDEDIT, CMP-LIVE-PRE-IDX, CMP-CORE-ACC-TECHLOG.

## Kết quả kiểm

- `check_sad`: 0 error, 0 warning.
- `verify_sequence --all --strict`: 30 sequence, 0 pending, 0 error, 0 warning.
- `get_sequence_index --pending-only`: rỗng.
- grep trong SAD: không còn `.puml`, `C:\Users`, `DictSyncLog`, `dict_sync_log`, `SetupViewModel`, `ReportRepository`, `reviewedEntries`, `RawRulesSource`, `PersonalKeywordSource`; `SESSION_SETUP` chỉ còn ở hai ghi chú nói rõ đã bỏ; `LiveEngine` chỉ còn ở vai bên ghi (F10) hoặc bên đọc `activeVersion`, không được tiêm vào component của F12.
- Không có thư mục `__pycache__` dưới `AI-skill-agent`.

## Chưa sửa và lý do

Không có finding nào chưa sửa. Phần nằm ngoài tệp của F12 ghi ở danh sách dưới. Chưa biên dịch hay chạy gì; các con số thời gian (2 giây, 3 giây) và ước lượng tài nguyên là ngân sách thiết kế, không phải số đo.

## Cần điều phối

1. F10: lưu `live_runs.dictVersion` ở `resume` (đọc `DictionaryStore.activeVersion()` lúc tiếp tục, A-F12-206); `LiveEngine` ghi trạng thái live qua `LiveStateWriter`, không là nhà cung cấp `LiveActivityGate`.
2. F01: `TechLogStore.append` nên đệm khi ghi lỗi (A-F12-204); F12 bỏ qua lỗi ghi log. Bên đọc `categories()` (`OnboardingViewModel`) phải gọi `awaitLoaded()` trước.
3. F02: `SessionEditor`, `ProductEditor` đọc `categories()` sau `awaitLoaded()`; F02 không gọi `sync` và bên đọc luật là `SessionRulesLoader`.
4. F11: nếu `ReportViewBuilder` còn gọi `DictionaryStore.entry` thì đổi sang `ViolationEvent.replacement` (A-SP-49).
5. `shared_ports.md`: SP-07 cột Consumers: `entry` → `PreCheckService`; `snapshot` → `SessionRulesLoader`, `RuleIndexHolder`, `GuardianEngine`, `DirectorClock` (F06 `TemplateFramePlanner` và `RepeatMilestoneService` cũng đọc `snapshot`, chưa nằm trong SAD này); `activeVersion` → `PreLiveViewModel`, `LiveEngine`, `RuleIndexHolder`; `sync` bên gọi `DictSyncWorker` và `System` (bỏ `AppStart`, `SettingsViewModel`, `SetupViewModel`); SP-26 Consumers: `SessionEditor`, `ProductEditor` thay cho `SetupViewModel`, `ProductViewModel`. Dòng `awaitLoaded` (A-F12-207) cần đưa vào SP-07 nếu coi là cổng chung (A-SP-51).
6. `component_registry.md`: hàng CMP-DICT và CMP-CORE-PKW còn ghi "implements RawRulesSource / PersonalKeywordSource" (A-SP-06); hàng CMP-LIVE-ENGINE còn ghi "implements LiveActivityGate" (đã chuyển sang `LiveStateHolder`, A-SP-48).
7. SRS-CR (SWE.1 F12): chữ của UC_002_SC_ALTERNATE_003 về phiên giữ bản cũ (Q-spec-F12-18) và phần Then của hàng 10 và 11 của UC_001 về phiên RECOVERABLE (Q-spec-F12-19).
8. Chủ dự án: Q-spec-F12-16 (cấu hình Supabase, giới hạn 10 yêu cầu mỗi phút mỗi IP).

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Bên gọi `DictionaryStore.snapshot` thêm `TemplateFramePlanner`, `RepeatMilestoneService` (F06) | 1, 2.4 No. 1 | — |
| Bên đọc chỉ mục luật là `RuleIndexHolder` (không phải `PreCheckService`) | SAD đã đúng | — |
| `DictServerDb.latestVersion` và `effectiveContent` thêm bên gọi `generate-script` | 2.4 No. 32, 41 | A-SP-31 |
| Câu công khai hợp tác có tài trợ: `session_types` = review trong từ điển nền (việc dữ liệu) | 2.4.1 | A-F12-219 (A-F05-211) |
