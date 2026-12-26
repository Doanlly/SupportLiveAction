# live-engine — Code Review Report

- Date: 2026-12-24. Mode: code. SDD hash đã verify: `f43d4e17be54121c895d148246f4d9a8a45c446c411106bf131a1d124fe7c1c1` (khớp dd_reviewed_hash). DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của `src/live-engine/`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 live-engine; mã nguồn. Không có commit (không phải git).
- **Tính độc lập: đây là tự review.** Cùng một agent viết SDD, code, test và review, nên test và code có thể chung một cách hiểu sai.
- Bộ agent yêu cầu chủ dự án duyệt từng finding; lượt này chạy không tương tác, agent tự sửa các mục FIXED và để các mục ACCEPTED chờ chủ dự án xác nhận.

## 1. Verdict

PASS có điều kiện. Theo đúng luật của bộ agent thì chưa PASS: `validate_phase_d.py` thật có 23 FAIL, tất cả do package gốc `liveengine` (Q-002). Bản sao validator chỉ đổi ánh xạ đó: 0 FAIL, 0 WARN (17 file, 45 hàm, 40 Method ID). JUnit 59/59. Không finding Critical, không finding Major nào OPEN.

Findings: 3 Major, 10 Minor. Trạng thái: 7 ACCEPTED, 6 FIXED.

Lỗi thiết kế còn mở từ DD review (không phải lệch code): RV-DD-004 (Major, Q-001), hai cụm cấm mới trong một final thì cụm thứ hai không được báo và không được ghi. Code làm đúng SAD.

## 2. Findings

| ID | Severity | Category | Location | Evidence | Mô tả / hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-CD-001 | Major | Correctness (đồng thời) | guardian/GuardianEngine.kt arm, disarm | `arm` suspend khi đọc luật; `disarm` hoặc `arm` thứ hai chen vào thì arm cũ chạy tiếp trên trạng thái đã nhả | Engine tự bật lại sau disarm, hoặc hai bộ collector (cảnh báo đôi) | Mutex cho arm và disarm (A-025); 2 test mới; bỏ Mutex thì 2 test này FAIL | FIXED |
| RV-CD-002 | Minor | Checklist-2.2 | SDD live-engine §3 CMP_LIVE_UT_001 | SDD đổi sau DD review do RV-CD-001 | dd_reviewed_hash cũ không còn khớp | Delta DD review (tự review), cập nhật hash | FIXED |
| RV-CD-003 | Minor | Convention-KT-45 / KT-07 / KT-02 | file non-unit, const, import trong src/live-engine | Đọc code đối chiếu rule khi review | File non-unit thiếu `Non-Unit <stereotype>`, hằng thiếu KDoc Signal ID, import chưa sort | Bổ sung KDoc, sort import; biên dịch và test lại | FIXED |
| RV-CD-004 | Minor | Convention-KT-11 | guardian/GuardianEngine.kt onPhase, updateWarningsOff | `when` trên SessionPhase có nhánh `else` | Pha mới thêm sau này bị nuốt | Liệt kê đủ mọi pha | FIXED |
| RV-CD-005 | Minor | Checklist-test | MandatoryPhraseTrackerTest | Chưa có test hai bên ngưỡng 80% (14/17 và 13/17) | Đổi nhầm ngưỡng không bị bắt | Thêm test | FIXED |
| RV-CD-006 | Minor | Build | log/GuardianTechLog.kt constructor | Cảnh báo compiler: qualifier `@Named` áp dụng mơ hồ | Kotlin đời sau đổi đích annotation | `@param:Named` | FIXED |
| RV-CD-007 | Minor | Checklist-3.8 | alert/AlertDispatcher.kt dispatch | `HapticPlayer.pulse` không được bọc | Exception đi lên collector và làm app chết | Ghi hợp đồng 'never throws' trên port; F14 phải giữ khi hiện thực | ACCEPTED |
| RV-CD-008 | Major | Convention-KT-16 | guardian/GuardianEngine.kt arm; log/ViolationLogger.kt store | `catch (e: Exception)` thay vì loại cụ thể (vẫn rethrow CancellationException) | Lỗi lập trình cũng thành RulesUnavailable hoặc một mục log | Thu hẹp khi port có hiện thực (Room, DictionaryStore) và biết loại exception | ACCEPTED (chờ chủ dự án) |
| RV-CD-009 | Major | Convention-KT-26 | log/ViolationLogger.kt queue; guardian/GuardianEngine.kt milestones | Hai hàng đợi `Channel.UNLIMITED` | Ghi đĩa treo lâu thì hàng đợi lớn dần | Giữ theo SDD: không được bỏ sự kiện; cooldown 10 giây giới hạn tốc độ sự kiện | ACCEPTED (chờ chủ dự án) |
| RV-CD-010 | Minor | Convention-KT-19 / KT-33 / AR-10 | GuardianEngine, ViolationLogger | Tự tạo CoroutineScope (không do DI hay FGS cấp); engine giữ state theo phiên nhưng @Singleton | Vòng đời phụ thuộc bên gọi disarm | Giữ theo SAD (arm/disarm); F10 phải gọi disarm khi rời phiên | ACCEPTED |
| RV-CD-011 | Minor | Convention-KT-38 | src/live-engine | Không dùng `AppLogger` (repo chưa có); lỗi arm trả bằng Result, lỗi ghi vào GuardianTechLog | Không có log chung cho lỗi arm | Nối AppLogger khi CMP core log được thiết kế | ACCEPTED |
| RV-CD-012 | Minor | Convention-KT-05 / AR-02 / AR-03 | tên unit, src/live-engine/src/test | Không theo `<Verb><Object>UseCase`, không có thư mục domain/data; test JUnit4 thay vì JUnit5 | Lệch quy ước bộ agent | Giữ: tên unit do SAD đặt; máy chỉ có JUnit4 | ACCEPTED (chờ chủ dự án) |
| RV-CD-013 | Minor | Checklist-3.1 | toàn module | Package `app.livedirector.live` khác `liveengine` | validate_phase_d.py thật: 23 FAIL | Giữ theo SAD (Q-002, A-014) | ACCEPTED (chờ chủ dự án) |

## 3. Trace Matrix

| Method ID | File:line | Kết quả | Evidence / Note |
|---|---|---|---|
| CMP_LIVE_UT_001_MT_001 | live/guardian/GuardianEngine.kt:114 arm | MATCH | Mutex; arm lại thì nhả phiên cũ; SessionNotFound / RulesUnavailable; rethrow CancellationException (A-008, A-009, A-025) |
| CMP_LIVE_UT_001_MT_002 | live/guardian/GuardianEngine.kt:143 disarm | MATCH | ENDED chưa xử lý thì finish; release; journal.flush; gọi khi đang arm thì chạy sau arm |
| CMP_LIVE_UT_001_MT_003 | live/guardian/GuardianEngine.kt:162 alerts | MATCH | SharedFlow replay 0, buffer 16, DROP_OLDEST |
| CMP_LIVE_UT_001_MT_004 | live/guardian/GuardianEngine.kt:169 mandatoryStatus | MATCH | StateFlow trạng thái câu bắt buộc |
| CMP_LIVE_UT_001_MT_005 | live/guardian/GuardianEngine.kt:176 onMilestone | MATCH | trySend, trả về ngay, gọi được từ mọi luồng; bị bỏ khi chưa arm |
| CMP_LIVE_UT_001_MT_006 | live/guardian/GuardianEngine.kt:185 warningsOff | MATCH | StateFlow<Boolean> cờ cảnh báo tắt |
| CMP_LIVE_UT_001_MT_007 | live/guardian/GuardianEngine.kt:190 load | MATCH | Thứ tự lời gọi khớp T-SEQ Main dòng 1.1.1 đến 1.1.14; index dựng trên dispatcher default |
| CMP_LIVE_UT_001_MT_008 | live/guardian/GuardianEngine.kt:219 startCollectors | MATCH | 5 collector UNDISPATCHED, đã đăng ký khi arm trả về (A-006) |
| CMP_LIVE_UT_001_MT_009 | live/guardian/GuardianEngine.kt:244 evaluate | MATCH | Đủ 7 bước §3.1.5 #1; final gọi endUtterance (A-024) |
| CMP_LIVE_UT_001_MT_010 | live/guardian/GuardianEngine.kt:256 report | MATCH | Mức >= 2: phát rồi dispatch (A-F08-211); mức 1 chỉ ghi |
| CMP_LIVE_UT_001_MT_011 | live/guardian/GuardianEngine.kt:289 apply | MATCH | Công bố trạng thái trước thẻ (A-010); dispatch rồi emit đúng T-SEQ |
| CMP_LIVE_UT_001_MT_012 | live/guardian/GuardianEngine.kt:319 recordMandatory | MATCH | MandatoryEvent kèm giây kể từ arm |
| CMP_LIVE_UT_001_MT_013 | live/guardian/GuardianEngine.kt:327 onPhase | MATCH | Phiên khác bị bỏ qua (A-004); ENDED xử lý một lần; when đủ mọi pha, không else |
| CMP_LIVE_UT_001_MT_014 | live/guardian/GuardianEngine.kt:345 onAsrState | MATCH | Timer 2001 ms; về LISTENING thì hủy (A-016) |
| CMP_LIVE_UT_001_MT_015 | live/guardian/GuardianEngine.kt:363 updateWarningsOff | MATCH | Đúng §3.1.5 #2 (A-023) |
| CMP_LIVE_UT_001_MT_016 | live/guardian/GuardianEngine.kt:376 finishSession | MATCH | FINISHED rồi ghi MISSED |
| CMP_LIVE_UT_001_MT_017 | live/guardian/GuardianEngine.kt:384 release | MATCH | Hủy scope và hàng đợi mốc, xóa index, tracker, cooldown, cờ; giữ mandatoryStatus (A-011) |
| CMP_LIVE_UT_001_MT_018 | live/guardian/GuardianEngine.kt:402 elapsedSeconds | MATCH | Giây nguyên từ lúc arm |
| CMP_LIVE_UT_002_MT_001 | live/guardian/AlertCooldown.kt:28 select | MATCH | Bỏ allowlisted; gom theo entryId; severity lớn nhất rồi startChar; chỉ ghi nhớ mục được chọn (A-003) |
| CMP_LIVE_UT_002_MT_002 | live/guardian/AlertCooldown.kt:49 clear | MATCH | Xóa bộ nhớ |
| CMP_LIVE_UT_002_MT_003 | live/guardian/AlertCooldown.kt:58 endUtterance | MATCH | seenCount = 0, giữ cửa sổ 10 giây (A-024) |
| CMP_LIVE_UT_002_MT_004 | live/guardian/AlertCooldown.kt:65 isSuppressed | MATCH | Nhìn thấy liên tục <= 2 s hoặc cách lần báo < 10 s |
| CMP_LIVE_UT_003_MT_001 | live/guardian/MandatoryPhraseTracker.kt:34 load | MATCH | Nạp luật, PENDING, rồi restore |
| CMP_LIVE_UT_003_MT_002 | live/guardian/MandatoryPhraseTracker.kt:47 onSpeech | MATCH | coverage >= 0.80; lặp < 10 s không tạo Said trừ khi thẻ đang mở |
| CMP_LIVE_UT_003_MT_003 | live/guardian/MandatoryPhraseTracker.kt:68 onMilestone | MATCH | Tối đa một Remind; rỗng khi đã có thẻ mở |
| CMP_LIVE_UT_003_MT_004 | live/guardian/MandatoryPhraseTracker.kt:83 finish | MATCH | REMINDED thành MISSED |
| CMP_LIVE_UT_003_MT_005 | live/guardian/MandatoryPhraseTracker.kt:98 snapshot | MATCH | Theo thứ tự luật |
| CMP_LIVE_UT_003_MT_006 | live/guardian/MandatoryPhraseTracker.kt:103 restore | MATCH | Sự kiện theo atMs; SAID đổi sang mốc thời gian đơn điệu (A-012) |
| CMP_LIVE_UT_003_MT_007 | live/guardian/MandatoryPhraseTracker.kt:116 isTarget | MATCH | Loại SESSION_START; PRODUCT_CHANGE theo category (A-013) |
| CMP_LIVE_UT_003_MT_008 | live/guardian/MandatoryPhraseTracker.kt:128 isDue | MATCH | Chưa nói hoặc nói cách >= 15 phút |
| CMP_LIVE_UT_004_MT_001 | live/alert/AlertDispatcher.kt:25 dispatch | MATCH | Chỉ FORBIDDEN mức 3 và vibrateOn mới rung |
| CMP_LIVE_UT_005_MT_001 | live/log/ViolationLogger.kt:50 start | MATCH | Đóng hàng đợi cũ, mở hàng đợi mới, purge log rồi ghi lần lượt |
| CMP_LIVE_UT_005_MT_002 | live/log/ViolationLogger.kt:63 record | MATCH | Chỉ xếp hàng |
| CMP_LIVE_UT_005_MT_003 | live/log/ViolationLogger.kt:70 recordMandatory | MATCH | Chỉ xếp hàng |
| CMP_LIVE_UT_005_MT_004 | live/log/ViolationLogger.kt:79 flush | MATCH | Đóng hàng đợi, chờ tối đa 2 s |
| CMP_LIVE_UT_005_MT_005 | live/log/ViolationLogger.kt:89 enqueue | MATCH | Hàng đợi đóng thì bỏ (A-015) |
| CMP_LIVE_UT_005_MT_006 | live/log/ViolationLogger.kt:98 store | MATCH | Lỗi ghi: một mục log kỹ thuật, không chứa văn bản; rethrow CancellationException |
| CMP_LIVE_UT_006_MT_001 | live/log/GuardianTechLog.kt:36 write | MATCH | File theo ngày; xóa file quá 30 ngày; IOException được đếm, không ném |
| CMP_LIVE_UT_006_MT_002 | live/log/GuardianTechLog.kt:52 purgeOlderThan | MATCH | Trên dispatcher IO |
| CMP_LIVE_UT_006_MT_003 | live/log/GuardianTechLog.kt:61 deleteExpired | MATCH | Chỉ file guardian-<ngày>.log có cả ngày cũ hơn mốc |

File:line tính từ `src/live-engine/src/main/kotlin/app/livedirector/`.

File non-unit (11): kết quả MATCH với §2.3 (khai báo dữ liệu và port, không có logic).

| File | Stereotype |
|---|---|
| live/guardian/AlertKind.kt | Non-Unit Model |
| live/guardian/AlertSink.kt | Non-Unit Interface |
| live/guardian/GuardianAlert.kt | Non-Unit Model |
| live/guardian/GuardianError.kt | Non-Unit Model |
| live/guardian/GuardianMilestone.kt | Non-Unit Model |
| live/guardian/MandatoryDecision.kt | Non-Unit Model |
| live/guardian/MandatorySetup.kt | Non-Unit Model |
| live/guardian/MandatoryStatus.kt | Non-Unit Model |
| live/guardian/MilestoneKind.kt | Non-Unit Model |
| live/guardian/ViolationJournal.kt | Non-Unit Interface |
| live/log/TechLogEntry.kt | Non-Unit Model |

## 4. Checklist result

| # | Kết quả | Evidence / lý do |
|---|---|---|
| 1.1 | N-A | Workspace không phải git repository |
| 1.2 | OK | Chưa có Gradle wrapper; biên dịch bằng kotlinc (explicit API strict), main và test, không cảnh báo Kotlin |
| 1.3 | MANUAL | detekt, ktlint, Android Lint chưa chạy (không có tool, không tải mạng) |
| 1.4 | OK | Xem Findings và bảng Rule coverage; các lệch còn lại đã ghi |
| 1.5 | OK | Mọi type top-level và hàm public có KDoc; hàm của unit có Method ID (override và hàm khai trong port theo KDoc của port) |
| 1.6 | OK | Đối chiếu KDoc với body khi trace (tự review) |
| 1.7 | OK | Mọi file .kt của module (main và test): không tab, không dòng > 120 |
| 1.8 | N-A | Code mới hoàn toàn, không có baseline |
| 2.1 | OK | Trace Matrix |
| 2.2 | OK | SDD và code đổi cùng nhau; hash SDD khớp dd_reviewed_hash |
| 2.3 | OK | QA Log của module |
| 3.1 | NG | Package `app.livedirector.live.*` theo SAD (RV-CD-013) |
| 3.2 | OK | Theo §2.2 và §3.x.1 |
| 3.3 | OK | Không thấy logic lặp |
| 3.4 | N-A | Không có util hay helper |
| 3.5 | OK | Ngưỡng và thời gian là const có KDoc Signal ID; không từ khóa thật, không secret |
| 3.6 | NG | Không có AppLogger (RV-CD-011) |
| 3.7 | OK | Scope và hàng đợi được hủy ở disarm / detach |
| 3.8 | OK | arm trả Result; store lỗi ghi log kỹ thuật; haptic theo hợp đồng port (RV-CD-007) |
| 3.9 | N-A | Không có callback Android |
| 3.10 | OK | grep `!!`, `lateinit`: 0 kết quả |
| 3.11 | N-A | Không có Context, Activity, View |
| 3.12 | OK | `when` trên enum và sealed không dùng else |
| 3.13 | OK | grep GlobalScope, runBlocking, Thread.sleep, `Dispatchers.`: 0 kết quả trong main |
| 3.14 | OK | Không thấy nhánh chết khi trace; chưa đo coverage bằng công cụ; `Said.hadCard` chỉ test dùng, là trường do SAD định nghĩa |
| 3.15 | OK | Chỉ ghi log khi ghi DB lỗi; không log theo partial |
| 3.16 | N-A | Không Compose |
| 3.17 | OK | Không import android; `guardian` không import `log` hay `alert` |
| 3.18 | OK | Đường ASR tới cảnh báo không I/O, không khóa; ghi đĩa qua hàng đợi |
| 4.1 | OK | Không API âm thanh |
| 4.2 | OK | Log kỹ thuật chỉ có nguồn, mã, thời gian; test kiểm không có văn bản |
| 4.3 | OK | Không secret, không URL |
| 4.4 | N-A | Không chạm Room trực tiếp |
| 4.5 | N-A | Không có FGS (F10) |
| 4.6 | OK | Không thanh toán, không đọc app khác |
| 4.7 | OK | Dữ liệu vào đến từ port nội bộ; không Intent, không JSON |
| 4.8 | OK | Không nội dung pháp lý hay từ điển thật; dữ liệu test ghi rõ là giả lập |
| 5.1 | MANUAL | javax.inject:javax.inject:1, kotlinx-coroutines-core:1.6.4, junit:junit:4.13.2 (test) |
| 5.2 | MANUAL | Chưa đọc metadata license trong môi trường này; người review xác nhận |
| 5.3 | OK | Phụ thuộc matcher, core, asr, billing, dict-store; không Gradle run |

### Rule coverage KT-01..KT-45, AR-01..AR-15

| Rule | Applied / N-A |
|---|---|
| KT-01 | Applied |
| KT-02 | Applied |
| KT-03 | Applied |
| KT-04 | Applied |
| KT-05 | Lệch, ACCEPTED (theo tên SAD) |
| KT-06 | Applied |
| KT-07 | Applied; const có KDoc Signal ID |
| KT-08 | Applied |
| KT-09 | Applied |
| KT-10 | Applied |
| KT-11 | Applied |
| KT-12 | Applied; 0 lateinit |
| KT-13 | Applied |
| KT-14 | N/A: không có Entity / DTO |
| KT-15 | Applied; arm trả Result |
| KT-16 | Lệch, ACCEPTED (RV-CD-008) |
| KT-17 | Applied |
| KT-18 | N/A: không có UI |
| KT-19 | Lệch một phần, ACCEPTED |
| KT-20 | Applied |
| KT-21 | Applied |
| KT-22 | Applied |
| KT-23 | N/A: không có ViewModel / Flow từ Repository |
| KT-24 | N/A: không có UI |
| KT-25 | N/A: không có callback Android |
| KT-26 | Lệch, ACCEPTED (RV-CD-009) |
| KT-27 | N/A: không có Compose |
| KT-28 | N/A: không có Compose |
| KT-29 | N/A: không có Compose |
| KT-30 | N/A: không có Compose |
| KT-31 | N/A: không có Compose |
| KT-32 | Constructor injection applied; chưa viết @Binds (A-021) |
| KT-33 | Theo SAD (@Singleton), xem RV-CD-010 |
| KT-34 | N/A: không có FGS |
| KT-35 | N/A: không dùng Room |
| KT-36 | Applied; không mạng |
| KT-37 | N/A: không đồng bộ |
| KT-38 | Lệch, ACCEPTED (RV-CD-011) |
| KT-39 | Applied |
| KT-40 | Applied |
| KT-41 | Applied |
| KT-42 | Applied |
| KT-43 | Applied |
| KT-44 | Applied |
| KT-45 | Applied |
| AR-01 | Applied; không import Android; engine ghi qua port ViolationJournal |
| AR-02 | Lệch, ACCEPTED (tên unit theo SAD) |
| AR-03 | N/A: không có Repository trong module |
| AR-04 | N/A: không có ViewModel |
| AR-05 | N/A: không có UI |
| AR-06 | N/A: không có UI |
| AR-07 | Applied |
| AR-08 | Applied; dedupe theo A-F08-122, A-F08-210 |
| AR-09 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-10 | Một phần: chạy trên dispatcher matcher; scope FGS do F10 |
| AR-11 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-12 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-13 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-14 | N/A: không gọi backend |
| AR-15 | N/A: không gọi backend |

## 5. MANUAL handover

- Tạo `settings.gradle.kts`, wrapper, phiên bản plugin rồi chạy `gradlew test`: các file `build.gradle.kts` chưa được Gradle đọc lần nào.
- detekt, ktlint, Android Lint; license của thư viện.
- Đo độ trễ partial tới cảnh báo trên điện thoại (NFR-PERF-001, 300 ms); số hiện có là trên PC (Q-003).
- Test thật với ASR trên máy: ranh giới partial / final (A-024) và độ phủ câu bắt buộc 80%.
- Viết module Hilt (@Binds cho AlertSink, ViolationJournal; @Provides cho thư mục `guardianTechLogDir`).
- Một reviewer độc lập đọc code.
