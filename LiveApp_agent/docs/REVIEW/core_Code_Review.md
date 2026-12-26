# core — Code Review Report

- Date: 2026-12-24. Mode: code. SDD hash đã verify: `12b2d78b131cde6e66a0d225185c760e3d5e53bbf3549ac47534b4db22972386` (khớp dd_reviewed_hash). DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của `src/core/`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 core; mã nguồn. Không có commit (không phải git).
- **Tính độc lập: đây là tự review.** Cùng một agent viết SDD, code, test và review, nên test và code có thể chung một cách hiểu sai.
- Bộ agent yêu cầu chủ dự án duyệt từng finding; lượt này chạy không tương tác, agent tự sửa các mục FIXED và để các mục ACCEPTED chờ chủ dự án xác nhận.

## 1. Verdict

PASS. `validate_phase_d.py core`: 0 FAIL, 0 WARN (24 file, 28 hàm, 9 Method ID). JUnit 4/4. Không finding Critical hay Major.

Findings: 6 Minor. Trạng thái: 4 ACCEPTED, 2 FIXED.

Test của `ViolationRepository` chạy với DAO giả trong bộ nhớ; chưa chạy với SQLite.

## 2. Findings

| ID | Severity | Category | Location | Evidence | Mô tả / hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-CD-001 | Minor | Convention-KT-01 | file port trong src/core | validate_phase_d.py 10 WARN | Dòng KDoc > 120 cột | Ngắt dòng | FIXED |
| RV-CD-002 | Minor | Convention-KT-45 / KT-07 / KT-02 | file non-unit, const, import trong src/core | Đọc code đối chiếu rule khi review | File non-unit thiếu `Non-Unit <stereotype>`, hằng thiếu KDoc Signal ID, import chưa sort | Bổ sung KDoc, sort import; biên dịch và test lại | FIXED |
| RV-CD-003 | Minor | Convention-KT-35 | violation/GuardianEventDao.kt, *Entity.kt | Chưa có annotation Room | Máy không có Room | Thêm ở CMP-CORE-DB | ACCEPTED (A-002) |
| RV-CD-004 | Minor | Trace | ViolationRepository.purgeOlderThan | validate_phase_b.py 1 WARN | Không bên gọi nào trong F08 | Nối khi thiết kế F01 | ACCEPTED (A-006) |
| RV-CD-005 | Minor | Checklist-4.7 | ViolationRepository.toViolationEvent, toMandatoryEvent | `valueOf` trên cột source và status | Giá trị lạ trong DB làm đọc ném exception | Chỉ lớp này ghi hai cột; kiểm lại khi có đồng bộ từ server (F01) | ACCEPTED |
| RV-CD-006 | Minor | Convention-KT-05 / AR-03 | ViolationRepository, test | Repository là class, không tách `I…Repository` + `Impl`; test JUnit4 | Lệch quy ước bộ agent | Giữ theo SAD | ACCEPTED (chờ chủ dự án) |

## 3. Trace Matrix

| Method ID | File:line | Kết quả | Evidence / Note |
|---|---|---|---|
| CMP_CORE_UT_001_MT_001 | core/violation/ViolationRepository.kt:29 insert | MATCH | Gắn owner, updatedAt, dirty; trên IO |
| CMP_CORE_UT_001_MT_002 | core/violation/ViolationRepository.kt:40 insertMandatory | MATCH | Như MT_001 cho mandatory_events |
| CMP_CORE_UT_001_MT_003 | core/violation/ViolationRepository.kt:51 eventsFor | MATCH | Bỏ dòng đã xóa, xếp theo atMs |
| CMP_CORE_UT_001_MT_004 | core/violation/ViolationRepository.kt:60 mandatoryEventsFor | MATCH | Bỏ dòng đã xóa, xếp theo atMs |
| CMP_CORE_UT_001_MT_005 | core/violation/ViolationRepository.kt:69 purgeOlderThan | MATCH | Trả số dòng đã xóa |
| CMP_CORE_UT_001_MT_006 | core/violation/ViolationRepository.kt:76 toViolationEntity | MATCH | Mapper sang entity, không thiếu cột |
| CMP_CORE_UT_001_MT_007 | core/violation/ViolationRepository.kt:96 toMandatoryEntity | MATCH | Mapper sang entity, không thiếu cột |
| CMP_CORE_UT_001_MT_008 | core/violation/ViolationRepository.kt:113 toViolationEvent | MATCH | Mapper ngược; xem RV-CD-005 |
| CMP_CORE_UT_001_MT_009 | core/violation/ViolationRepository.kt:127 toMandatoryEvent | MATCH | Mapper ngược; xem RV-CD-005 |

File:line tính từ `src/core/src/main/kotlin/app/livedirector/`.

File non-unit (23): kết quả MATCH với §2.3 (khai báo dữ liệu và port, không có logic).

| File | Stereotype |
|---|---|
| core/auth/AuthRepository.kt | Non-Unit Interface |
| core/dispatch/AppDispatchers.kt | Non-Unit Interface |
| core/feedback/HapticPlayer.kt | Non-Unit Interface |
| core/gate/LiveSessionState.kt | Non-Unit Model |
| core/gate/LiveStateReader.kt | Non-Unit Interface |
| core/gate/SessionPhase.kt | Non-Unit Model |
| core/keywords/PersonalKeywordStore.kt | Non-Unit Interface |
| core/product/ProductRecord.kt | Non-Unit Model |
| core/product/ProductRepository.kt | Non-Unit Interface |
| core/session/ProductRef.kt | Non-Unit Model |
| core/session/SessionConfig.kt | Non-Unit Model |
| core/session/SessionRepository.kt | Non-Unit Interface |
| core/settings/AppSettingsStore.kt | Non-Unit Interface |
| core/settings/FeedbackSettings.kt | Non-Unit Model |
| core/settings/HapticLevel.kt | Non-Unit Model |
| core/start/AppStartGate.kt | Non-Unit Interface |
| core/time/TimeSource.kt | Non-Unit Interface |
| core/violation/GuardianEventDao.kt | Non-Unit Dao |
| core/violation/MandatoryEvent.kt | Non-Unit Model |
| core/violation/MandatoryEventEntity.kt | Non-Unit Model |
| core/violation/MandatoryState.kt | Non-Unit Model |
| core/violation/ViolationEvent.kt | Non-Unit Model |
| core/violation/ViolationEventEntity.kt | Non-Unit Model |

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
| 3.1 | OK | Khớp thư mục |
| 3.2 | OK | Theo §2.2 và §3.x.1 |
| 3.3 | OK | Hai hàm insert và hai mapper đối xứng do SAD định nghĩa hai loại sự kiện |
| 3.4 | N-A | Không có util hay helper |
| 3.5 | OK | Ngưỡng và thời gian là const có KDoc Signal ID; không từ khóa thật, không secret |
| 3.6 | N-A | Module không log |
| 3.7 | N-A | Không giữ tài nguyên |
| 3.8 | OK | Lỗi kho được ném cho bên gọi, KDoc ghi rõ |
| 3.9 | N-A | Không có callback Android |
| 3.10 | OK | grep `!!`, `lateinit`: 0 kết quả |
| 3.11 | N-A | Không có Context, Activity, View |
| 3.12 | OK | `when` trên enum và sealed không dùng else |
| 3.13 | OK | grep GlobalScope, runBlocking, Thread.sleep, `Dispatchers.`: 0 kết quả trong main |
| 3.14 | OK | Không thấy nhánh chết khi trace; chưa đo coverage bằng công cụ |
| 3.15 | N-A | Không log |
| 3.16 | N-A | Không Compose |
| 3.17 | OK | Không import android |
| 3.18 | N-A | Không nằm trên đường thời gian thực |
| 4.1 | OK | Không API âm thanh |
| 4.2 | OK | Không có lời gọi log |
| 4.3 | OK | Không secret, không URL |
| 4.4 | NG | Entity và DAO ở `core.violation`, chưa có annotation Room (RV-CD-003) |
| 4.5 | N-A | Không có FGS (F10) |
| 4.6 | OK | Không thanh toán, không đọc app khác |
| 4.7 | OK | Xem RV-CD-005 |
| 4.8 | OK | Không nội dung pháp lý hay từ điển thật; dữ liệu test ghi rõ là giả lập |
| 5.1 | MANUAL | javax.inject:javax.inject:1, kotlinx-coroutines-core:1.6.4, junit:junit:4.13.2 (test) |
| 5.2 | MANUAL | Chưa đọc metadata license trong môi trường này; người review xác nhận |
| 5.3 | OK | Phụ thuộc matcher; không Gradle run |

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
| KT-14 | Applied; mapper Entity ↔ model |
| KT-15 | N/A: không có lỗi nghiệp vụ trả ra |
| KT-16 | N/A: không có catch |
| KT-17 | N/A: không có catch |
| KT-18 | N/A: không có UI |
| KT-19 | N/A: không tạo scope |
| KT-20 | Applied |
| KT-21 | Applied |
| KT-22 | Applied |
| KT-23 | N/A: không có ViewModel / Flow từ Repository |
| KT-24 | N/A: không có UI |
| KT-25 | N/A: không có callback Android |
| KT-26 | N/A: không có luồng thời gian thực riêng |
| KT-27 | N/A: không có Compose |
| KT-28 | N/A: không có Compose |
| KT-29 | N/A: không có Compose |
| KT-30 | N/A: không có Compose |
| KT-31 | N/A: không có Compose |
| KT-32 | Constructor injection applied; chưa viết @Binds (A-021) |
| KT-33 | Theo SAD |
| KT-34 | N/A: không có FGS |
| KT-35 | Lệch, ACCEPTED (RV-CD-003) |
| KT-36 | Applied; DAO gọi trên io |
| KT-37 | Applied; ghi local, cờ dirty |
| KT-38 | N/A: không log |
| KT-39 | Applied |
| KT-40 | Applied |
| KT-41 | Applied |
| KT-42 | Applied |
| KT-43 | Applied |
| KT-44 | Applied |
| KT-45 | Applied |
| AR-01 | Applied; không import Android; engine ghi qua port ViolationJournal |
| AR-02 | Lệch, ACCEPTED (tên unit theo SAD) |
| AR-03 | Lệch, ACCEPTED (RV-CD-006) |
| AR-04 | N/A: không có ViewModel |
| AR-05 | N/A: không có UI |
| AR-06 | N/A: không có UI |
| AR-07 | N/A: không giữ trạng thái miền |
| AR-08 | N/A: không xử lý callback |
| AR-09 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-10 | N/A |
| AR-11 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-12 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-13 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-14 | N/A: không gọi backend |
| AR-15 | N/A: không gọi backend |

## 5. MANUAL handover

- Annotation Room, database, migration ở CMP-CORE-DB; chạy lại test với SQLite thật, gồm giao dịch của `purgeOlderThan`.
- detekt, ktlint, Android Lint; Gradle build.
- Các file port là hợp đồng cho Function chủ: chủ Function đối chiếu với `shared_ports.md` khi hiện thực.
