# Q&A Log — LiveGuardian

**Project:** LD (Livestream Director)
**Function:** LiveGuardian
**Created:** 2026-12-12
**Last updated:** 2026-12-12

---

## Specs

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Interface

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Design

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|
| Q-des-01 | scenario-components-mapping | Cảnh báo rung do component nào sở hữu? | LD_LiveGuardian_UC_001_SC_MAIN_001 Step 5 — SRS chỉ nói "máy rung" | 🅰 ASSUMPTION A-010: AlertDispatcher (Data adapter) sở hữu rung; domain chỉ gọi AlertSink | 🅰 ASSUMPTION | SRS FR-LIVE-006; SAD §2.2.1.7 | Low | — |

## Behavior

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Assumptions

> Mọi quyết định do agent tự thiết kế (thay cho tài liệu đặc tả không tồn tại). Chủ dự án có thể ghi đè bằng cách sửa dòng và chạy lại skill liên quan.

| # | Origin | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng | Tham chiếu | Status |
|---|---|---|---|---|---|---|---|
| A-001 | component-generator | `AsrEngine.partials(): Flow<AsrPartial>` là cổng duy nhất phát partial result | Flow cho phép nhiều subscriber (Guardian, Teleprompter) và tách khỏi Android framework | Callback listener; `Channel` một subscriber | Teleprompter và Guardian cùng collect | SAD §2.4 #1 | 🅰 ASSUMPTION |
| A-002 | component-generator | `suspend GuardianEngine.arm(sessionId): Result<Unit>` do LiveEngine gọi khi vào LIVE | Giữ một điểm khởi động; suspend để nạp snapshot không chặn luồng | Guardian tự quan sát state của LiveEngine | LiveEngine phụ thuộc Guardian | SAD §2.4 #2 | 🅰 ASSUMPTION |
| A-003 | component-generator | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` (replay=0, extraBufferCapacity=8) | Cảnh báo là sự kiện một lần, không phát lại khi UI xoay màn hình | StateFlow (mất cảnh báo trùng) | ViewModel phải collect khi Started | SAD §2.4 #3 | 🅰 ASSUMPTION |
| A-004 | component-generator | `suspend DictionaryStore.snapshot(sessionType)` trả snapshot bất biến | Snapshot ổn định suốt phiên (FR-DICT-002) | Truy vấn DB cho mỗi partial | Cần xây trie một lần khi arm | SAD §2.4 #4 | 🅰 ASSUMPTION |
| A-005 | component-generator | `Matcher.findForbidden(partialText, index): List<MatchHit>` thuần Kotlin | Dễ unit test, tái dùng KMP (BR-006/007) | Matcher giữ index nội bộ (stateful) | Index do GuardianEngine giữ | SAD §2.4 #5 | 🅰 ASSUMPTION |
| A-006 | component-generator | Cổng `AlertSink.dispatch(alert)` do domain sở hữu, `AlertDispatcher` triển khai | Domain không import Android (Vibrator) | GuardianEngine gọi Vibrator trực tiếp | Hilt bind AlertSink → AlertDispatcher | SAD §2.4 #6 | 🅰 ASSUMPTION |
| A-007 | component-generator | `suspend ViolationLogger.record(event)` chỉ lưu keyword/thời điểm/mức độ | BR-004, FR-SET-002 | Lưu cả đoạn transcript | Báo cáo không có transcript | SAD §2.4 #7 | 🅰 ASSUMPTION |
| A-008 | component-generator | `LiveViewModel.uiState(): StateFlow<LiveUiState>` | Mô hình UiState của dự án (LIVEAPP_PROFILE §3) | LiveData | Compose dùng collectAsStateWithLifecycle | SAD §2.4 #8 | 🅰 ASSUMPTION |
| A-009 | sad-dynamic-design | Trie ~5.000 mục, ~8 MB RAM, CPU đỉnh 5% | Ước lượng từ kích thước từ điển mẫu SRS Phụ lục A; chưa đo | — | Cần đo ở POC tuần 1–2 | SAD §3.4 | 🅰 ASSUMPTION |
| A-010 | scenario-components-mapping | AlertDispatcher (Data adapter) sở hữu việc rung | Domain không phụ thuộc Android | Rung trong LiveScreen (UI) | Rung hoạt động cả khi UI không compose | SAD §3.1.2 Step 5 | 🅰 ASSUMPTION |
