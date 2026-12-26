# ui — Code Review Report

- Date: 2026-12-24. Mode: code. SDD hash đã verify: `4bb7a2a3a83b8114805913ba535c5c5e04bfe4ee4a4ac7896c5a7da3c48c5a3f` (khớp dd_reviewed_hash). DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của `src/ui/`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 ui; mã nguồn. Không có commit (không phải git).
- **Tính độc lập: đây là tự review.** Cùng một agent viết SDD, code, test và review, nên test và code có thể chung một cách hiểu sai.
- Bộ agent yêu cầu chủ dự án duyệt từng finding; lượt này chạy không tương tác, agent tự sửa các mục FIXED và để các mục ACCEPTED chờ chủ dự án xác nhận.

## 1. Verdict

FAIL (chưa đủ): `validate_phase_d.py ui` 1 FAIL và 1 finding Major OPEN, đều là `AlertOverlay.kt` chưa viết. Phần đã viết (`GuardianPresenter` và model): `--baseline` 0 FAIL, 1 WARN; 9/9 Method ID MATCH; JUnit 36/36.

Findings: 1 Major, 2 Minor. Trạng thái: 1 ACCEPTED, 1 FIXED, 1 OPEN.

Phần hiển thị của các scenario mới được test tới mức `AlertUiState`, chưa test trên màn hình.

## 2. Findings

| ID | Severity | Category | Location | Evidence | Mô tả / hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-CD-001 | Major | Trace-Missing | live/alert/AlertOverlay.kt (SDD §6.1) | validate_phase_d.py ui: 1 FAIL | Composable chưa viết: chưa có viền đỏ, banner, thẻ, dòng cảnh báo tắt trên màn hình | Viết khi có module app Android và Compose | OPEN → chủ dự án (Q-001) |
| RV-CD-002 | Minor | Convention-KT-45 / KT-07 / KT-02 | file non-unit, const, import trong src/ui | Đọc code đối chiếu rule khi review | File non-unit thiếu `Non-Unit <stereotype>`, hằng thiếu KDoc Signal ID, import chưa sort | Bổ sung KDoc, sort import; biên dịch và test lại | FIXED |
| RV-CD-003 | Minor | Convention-KT-05 / KT-19 / AR-04 / AR-06 | GuardianPresenter | Không phải ViewModel, tự tạo CoroutineScope trên main; test JUnit4 | Lệch quy ước bộ agent | Giữ theo SAD: LiveViewModel (F10) sở hữu presenter và phải gửi PaneDetached | ACCEPTED |

## 3. Trace Matrix

| Method ID | File:line | Kết quả | Evidence / Note |
|---|---|---|---|
| CMP_UI_UT_001_MT_001 | ui/live/alert/GuardianPresenter.kt:53 state | MATCH | StateFlow một nguồn |
| CMP_UI_UT_001_MT_002 | ui/live/alert/GuardianPresenter.kt:58 onEvent | MATCH | PaneAttached / PaneDetached |
| CMP_UI_UT_001_MT_003 | ui/live/alert/GuardianPresenter.kt:68 attach | MATCH | detach trước; 3 collector UNDISPATCHED |
| CMP_UI_UT_001_MT_004 | ui/live/alert/GuardianPresenter.kt:84 detach | MATCH | Hủy collector, timer; giữ thẻ chưa đánh dấu (A-004) |
| CMP_UI_UT_001_MT_005 | ui/live/alert/GuardianPresenter.kt:96 onAlert | MATCH | Tách theo AlertKind |
| CMP_UI_UT_001_MT_006 | ui/live/alert/GuardianPresenter.kt:108 showForbidden | MATCH | Banner 5 s / 3 s, viền 3 s; mức 2 không tắt viền (A-002) |
| CMP_UI_UT_001_MT_007 | ui/live/alert/GuardianPresenter.kt:122 showReminder | MATCH | Mở thẻ rồi đối chiếu ngay với trạng thái |
| CMP_UI_UT_001_MT_008 | ui/live/alert/GuardianPresenter.kt:131 onStatus | MATCH | SAID: tick rồi gỡ sau 3 s; MISSED, PENDING, không còn: gỡ (A-003) |
| CMP_UI_UT_001_MT_009 | ui/live/alert/GuardianPresenter.kt:146 restart | MATCH | Hủy timer cũ, chạy timer mới trong scope của pane |

File:line tính từ `src/ui/src/main/kotlin/app/livedirector/`.

File non-unit (6): kết quả MATCH với §2.3 (khai báo dữ liệu và port, không có logic).

| File | Stereotype |
|---|---|
| ui/live/alert/AlertUiEvent.kt | Non-Unit Model |
| ui/live/alert/AlertUiState.kt | Non-Unit Model |
| ui/live/alert/BannerStyle.kt | Non-Unit Model |
| ui/live/alert/BannerUi.kt | Non-Unit Model |
| ui/live/alert/BorderUi.kt | Non-Unit Model |
| ui/live/alert/ReminderCardUi.kt | Non-Unit Model |

## 4. Checklist result

| # | Kết quả | Evidence / lý do |
|---|---|---|
| 1.1 | N-A | Workspace không phải git repository |
| 1.2 | OK | Chưa có Gradle wrapper; biên dịch bằng kotlinc (explicit API strict), main và test, không cảnh báo Kotlin |
| 1.3 | MANUAL | detekt, ktlint, Android Lint chưa chạy (không có tool, không tải mạng) |
| 1.4 | NG | Xem Findings và bảng Rule coverage; các lệch còn lại đã ghi |
| 1.5 | OK | Mọi type top-level và hàm public có KDoc; hàm của unit có Method ID (override và hàm khai trong port theo KDoc của port) |
| 1.6 | OK | Đối chiếu KDoc với body khi trace (tự review) |
| 1.7 | OK | Mọi file .kt của module (main và test): không tab, không dòng > 120 |
| 1.8 | N-A | Code mới hoàn toàn, không có baseline |
| 2.1 | NG | Trace Matrix; AlertOverlay thiếu (RV-CD-001) |
| 2.2 | OK | SDD và code đổi cùng nhau; hash SDD khớp dd_reviewed_hash |
| 2.3 | OK | QA Log của module |
| 3.1 | OK | Khớp thư mục |
| 3.2 | OK | Theo §2.2 và §3.x.1 |
| 3.3 | OK | Không thấy logic lặp |
| 3.4 | N-A | Không có util hay helper |
| 3.5 | OK | Ngưỡng và thời gian là const có KDoc Signal ID; không từ khóa thật, không secret |
| 3.6 | N-A | Module không log |
| 3.7 | OK | Scope và hàng đợi được hủy ở disarm / detach |
| 3.8 | OK | Chỉ gọi StateFlow / SharedFlow của engine |
| 3.9 | N-A | Không có callback Android |
| 3.10 | OK | grep `!!`, `lateinit`: 0 kết quả |
| 3.11 | N-A | Không có Context, Activity, View |
| 3.12 | OK | `when` trên enum và sealed không dùng else |
| 3.13 | OK | grep GlobalScope, runBlocking, Thread.sleep, `Dispatchers.`: 0 kết quả trong main |
| 3.14 | OK | Không thấy nhánh chết khi trace; chưa đo coverage bằng công cụ; `PaneAttached.sessionId` chưa dùng, là trường do SAD định nghĩa |
| 3.15 | N-A | Không log |
| 3.16 | N-A | Composable chưa viết (RV-CD-001) |
| 3.17 | OK | Không import android |
| 3.18 | N-A | Không nằm trên đường thời gian thực |
| 4.1 | OK | Không API âm thanh |
| 4.2 | OK | Không có lời gọi log |
| 4.3 | OK | Không secret, không URL |
| 4.4 | N-A | Không chạm Room trực tiếp |
| 4.5 | N-A | Không có FGS (F10) |
| 4.6 | OK | Không thanh toán, không đọc app khác |
| 4.7 | OK | Dữ liệu vào đến từ port nội bộ; không Intent, không JSON |
| 4.8 | OK | Không nội dung pháp lý hay từ điển thật; dữ liệu test ghi rõ là giả lập |
| 5.1 | MANUAL | javax.inject:javax.inject:1, kotlinx-coroutines-core:1.6.4, junit:junit:4.13.2 (test) |
| 5.2 | MANUAL | Chưa đọc metadata license trong môi trường này; người review xác nhận |
| 5.3 | OK | Phụ thuộc live-engine, core, matcher; không Gradle run |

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
| KT-15 | N/A: không có lỗi nghiệp vụ trả ra |
| KT-16 | N/A: không có catch |
| KT-17 | N/A: không có catch |
| KT-18 | N/A: chuỗi hiển thị nằm ở AlertOverlay (chưa viết) |
| KT-19 | Lệch một phần, ACCEPTED |
| KT-20 | Applied |
| KT-21 | Applied |
| KT-22 | Applied |
| KT-23 | Applied; StateFlow của presenter |
| KT-24 | Applied; AlertUiState một StateFlow |
| KT-25 | N/A: không có callback Android |
| KT-26 | N/A: không có luồng thời gian thực riêng |
| KT-27 | N/A: không có Compose |
| KT-28 | N/A: không có Compose |
| KT-29 | N/A: không có Compose |
| KT-30 | N/A: không có Compose |
| KT-31 | N/A: không có Compose |
| KT-32 | Constructor injection applied; chưa viết @Binds (A-021) |
| KT-33 | Applied; không scope |
| KT-34 | N/A: không có FGS |
| KT-35 | N/A: không dùng Room |
| KT-36 | N/A: không DB, không mạng |
| KT-37 | N/A: không đồng bộ |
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
| AR-03 | N/A: không có Repository trong module |
| AR-04 | Lệch, ACCEPTED (presenter thay ViewModel) |
| AR-05 | Applied; ui chỉ phụ thuộc lớp dưới |
| AR-06 | Applied (UiState, UiEvent); không có UiEffect |
| AR-07 | Applied |
| AR-08 | N/A: không xử lý callback |
| AR-09 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-10 | N/A |
| AR-11 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-12 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-13 | N/A: thuộc ASR / FGS (F10, F03) |
| AR-14 | N/A: không gọi backend |
| AR-15 | N/A: không gọi backend |

## 5. MANUAL handover

- Viết `AlertOverlay` (S10): màu, vị trí không che vùng đọc (PROP-03/U4, U6), viền nháy tối đa 3 lần mỗi giây (A-F08-208), chuỗi trong resource, @Preview.
- detekt, ktlint, Android Lint; Gradle build.
- Một người xem màn hình thật khi nhiều cảnh báo liên tiếp (RV-DD-003 của ui, Q-002).
