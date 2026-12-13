# LD SWE.4 - QA Log (Assumptions / Questions / Defects)

> Copy file này sang `docs/SWE.4/QA/LD_SWE4_QA_Log.md` ở lần chạy đầu tiên. Chỉ thêm/sửa dòng, không xóa lịch sử.
> Dự án cá nhân, **không có tài liệu đặc tả khách hàng**: mọi tiêu chí test chưa có nguồn trong SDD/SRS là `ASSUMPTION` và phải nằm ở đây.
> Trạng thái: `Open` (chờ chủ dự án) | `Confirmed` | `Rejected` (đã bác - đã chạy lại với giá trị mới) | `Superseded by A-nnn`.

## 1. Assumptions

| ID | Date | Component | Statement | Rationale | Impact if wrong | Status |
|---|---|---|---|---|---|---|
| A-001 | seed | all | Stack test: Kotlin + JUnit 5 (Jupiter) + MockK + Turbine + kotlinx-coroutines-test (`runTest`, `StandardTestDispatcher`) + Kover. Robolectric / Compose UI Test chỉ khi Android framework không tránh được (Room, Context, `@Composable`) | Khớp stack app (Kotlin/Compose/Coroutines/Flow/Room/Hilt) và brief; MockK hiểu `suspend`/object/extension, Mockito thì không | Phải viết lại test sang công cụ khác | Open |
| A-002 | seed | all | Ngưỡng coverage đơn vị: LINE >= 90 %, BRANCH >= 80 % cho các class thuộc phạm vi test (không bắt buộc, thông tin) | 90 % line là mục tiêu phổ biến cho code logic; Kover đo line/branch tách bạch, branch 80 % thực tế hơn với `when`/`?:` của Kotlin | Báo cáo đánh dấu NOT MET sai chỗ | Open |
| A-003 | seed | all | Chạy Gradle là TÙY CHỌN. Không có wrapper/JDK → chạy STATIC mode: sinh test + `verify_tests_static.py` + bàn giao MANUAL; báo cáo ghi `NOT EXECUTED - MANUAL HAND-OVER`, mọi row Auto = `Planned` | Môi trường agent có thể không có Gradle; không được giả vờ đã chạy | Người dùng tưởng có kết quả chạy thật | Open |
| A-004 | seed | all | Row `Device`/`Manual` (độ trễ thật NFR-PERF-001, pin, nhiệt, OEM, TalkBack) luôn `Manual` cho tới khi chủ dự án ghi kết quả vào `_work/..._manual_results.json`; Manual không làm đổi Unit Result | Các yêu cầu này không đo được trên JVM | Unit Result sai (quá lạc quan/quá bi quan) | Open |
| A-005 | seed | all | Tên test: hàm Kotlin `<method>_<NNN>` (`<init>` -> `init`), `@DisplayName` mang ID `SWUT_<method>_<NNN>` + câu mô tả; tag KDoc `ID:`, `Unit ID:`, `Method ID:`, SRS IDs (`FR-`/`NFR-`/`BR-`/`AC-`) | Cho phép join row↔JUnit XML ngay cả với `@ParameterizedTest` | Join row↔test lỏng, nhiều row Planned giả | Open |
| A-006 | seed | all | Mở rộng Test Design Method: thêm `State Transition Analysis` (T-STM của SDD); mở rộng Test Type: `State Transition Test`, `Concurrency/Timing Test`, `Accuracy Test`. Override Resource Usage/Accuracy/Concurrency-Timing dùng được với mọi TDM | App có state machine (`LiveSession`), Flow/thời gian, và NFR đo độ chính xác | Báo cáo dùng nhãn khác kỳ vọng ASPICE | Open |
| A-007 | seed | Matcher | Phần độ trễ của riêng matcher (NFR-PERF-001 tổng <= 300 ms) được chia: **p95 <= 50 ms trên JVM** cho `findMatches` với transcript <= 40 từ và từ điển 500 mục; phần còn lại (ASR, UI) đo trên thiết bị (Device/Manual) | SRS chỉ nêu tổng <= 300 ms; cần budget cho từng khối đo được ở mức đơn vị | Matcher bị coi là đạt/trượt sai | Open |
| A-008 | seed | Matcher | NFR-ACC-001 (recall >= 85 %, precision >= 90 %) kiểm ở mức unit bằng **corpus transcript** (`guardian_corpus_v1.jsonl`, nhãn tay, Bắc/Trung/Nam x 2 mức nhiễu) chạy qua `ForbiddenPhraseMatcher`; kiểm audio thật là Device/Manual | Unit test không có audio; corpus transcript đủ để bảo vệ quy tắc BR-006/BR-007 | Số đo accuracy không tương đương số đo end-to-end | Open |
| A-009 | seed | all | BR-004 (không lưu audio) được kiểm bằng: (1) fake `AudioStorageGateway` khẳng định `save*()` không bao giờ được gọi; (2) test Robolectric quét `filesDir`/`cacheDir` sau phiên giả lập không có file `*.wav`/`*.pcm`/`*.m4a`/`*.opus` | Không thể chứng minh phủ định tuyệt đối ở mức unit; hai kiểm tra là bằng chứng hợp lý | Rò rỉ lưu audio không bị phát hiện | Open |
| A-010 | seed | all | Phạm vi Kover = các class thuộc tập SUT của test case; phần còn lại bị loại bằng `src/<module>/kover-exclude.txt` (sinh bởi `scan_source.py --write-kover-exclude`) | Báo cáo coverage phản ánh đúng phạm vi test | Coverage % bị pha loãng hoặc thổi phồng | Open |
| A-011 | seed | all | Robolectric và `createComposeRule` là JUnit 4: dùng `junit-vintage-engine` chỉ cho các class đó (đánh dấu `// JUNIT4-ROBOLECTRIC`); mọi test khác dùng Jupiter thuần | Tránh viết lại thư viện; hạn chế vintage tối thiểu | Cấu hình Gradle khó hơn | Open |
| A-012 | seed | all | Row coverage tính theo ROW (một `@ParameterizedTest` = một row), không theo số lần gọi | Spec đóng: một row = một test | Số liệu pass/fail khác số `testcase` trong XML | Open |

## 2. Questions (cho chủ dự án)

| ID | Date | Component | Question | Blocking? | Answer | Status |
|---|---|---|---|---|---|---|
| Q-001 | seed | all | Có Gradle wrapper + JDK 17/21 trên máy chạy test không? (quyết định RUN hay STATIC mode) | No | | Open |

## 3. Defects / Findings

| ID | Date | Component | Row (Name) | Description | Evidence | Status |
|---|---|---|---|---|---|---|
| (none) | | | | | | |
