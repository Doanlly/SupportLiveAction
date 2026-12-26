# SWE.3 Status (LD)

Cập nhật: 2026-12-24.

## Đã làm
| Component | Thiết kế | Code | Test (JVM trên PC) | Review |
|---|---|---|---|---|
| F05 TextMatcher (`matcher`) | SDD 0.2 | xong | 96/96 | tự review, PASS |
| F08 LiveGuardian (`live-engine`, `core`, `ui`) | SDD 3 module | xong phần logic; chưa có `AlertOverlay.kt` | core 4/4, live-engine 59/59, ui 36/36 | tự review; `core` PASS, `live-engine` PASS có điều kiện, `ui` chưa đủ |

Tổng 195/195 test; 7 module biên dịch được theo đúng phụ thuộc khai báo trong `build.gradle.kts`, không có vòng.

`src/asr`, `src/billing`, `src/dict-store` và một phần `src/core` chỉ là khai báo port (hợp đồng), chưa có hiện thực.

PROP-03 (chủ dự án duyệt 2026-12-24) đã áp vào SRS, SAD, `matcher` và bản xem thử `ui_preview/` (bản xem thử không phải tài liệu thiết kế).

## Chưa làm
- 12 Function còn lại.
- Chưa có dự án Gradle (`settings.gradle.kts`, wrapper, module app); các `build.gradle.kts` chưa được Gradle chạy.
- `AlertOverlay.kt` (Compose) chờ có module app.
- Chưa chạy detekt, ktlint, Android Lint; chưa chạy trên điện thoại.

## Số đo (PC, JVM, dữ liệu giả lập; không phải điện thoại)
Partial → cảnh báo p95 0,49 ms (406 mục cấm, câu 39 âm tiết). Không gồm thời gian nhận giọng và vẽ màn hình, nên chưa kết luận được ngưỡng 300 ms.

## Cần chủ dự án
- Một final có hai cụm cấm mới: cụm thứ hai hiện không báo và không ghi (A-F08-122, live-engine Q-001). Đề xuất: vẫn hiện một cảnh báo mức cao nhất, nhưng ghi đủ mọi cụm.
- Banner mức 2 thay ngay banner mức 3 (ui Q-002). Đề xuất: mức thấp hơn không thay mức cao hơn đang hiện.
- So khớp còn sót: "giảm 1 triệu" khớp "giảm 1 triệu 500"; số đọc bằng chữ không dấu chưa được hiểu là số; matcher Q-007, Q-008.

## SAD chưa cập nhật theo code
- F08: quy tắc kết thúc câu nói (live-engine A-024); tuần tự hóa `arm`/`disarm` (A-025); port `ViolationJournal`, `AlertCooldown` (A-001, A-002); `GuardianError.reason`; `AppDispatchers` là interface (core A-005).
- F14 phải giữ điều kiện `HapticPlayer.pulse` không ném exception.

## Biên dịch lại
`kotlinc` kèm Android Studio; thư viện: `javax.inject` 1, `kotlinx-coroutines-core` 1.6.4, JUnit 4, `hamcrest-core` 1.3. Test fixtures của `live-engine` dùng chung cho test `ui`.
