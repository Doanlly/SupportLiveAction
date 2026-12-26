# SWE.3: F08 LiveGuardian (cảnh báo từ cấm khi đang live)

Chủ dự án đã duyệt pilot `matcher` và PROP-03 ngày 2026-12-24 và cho làm tiếp Function này.

Làm như `SWE3_PILOT_BRIEF.md` (đọc tệp đó trước: cách chạy không tương tác, validator, build và test không tải gì từ mạng, ràng buộc, báo cáo), với các khác biệt sau.

## Đầu vào và đầu ra
- `docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md` (bản 0.4), `docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md` (1.0.6), `docs/SWE.2/_work/shared_ports.md`, `component_registry.md`, QA Log F08 và SharedPorts (A-SP-48..72), `docs/SWE.3/_work/PROP03_BRIEF.md`.
- Mẫu định dạng đã được duyệt: `docs/SWE.3/matcher/`.
- SDD, QA Log, review theo quy ước của skill cho component của F08 (module theo SAD/registry); code và test trong `src/<module>/`.

## Phụ thuộc
- `src/matcher/` đã có: biên dịch nó trước rồi dùng; không sửa. Nếu thấy lỗi trong `matcher`, ghi lại và báo.
- Cổng tới module chưa hiện thực (`core`, `asr`, ...): chỉ khai báo interface và kiểu cần dùng, đặt đúng module chủ (`src/<module>/src/main/kotlin/...`), chữ ký đúng theo `shared_ports.md`, không viết hiện thực. Liệt kê các tệp này trong báo cáo vì chúng thành hợp đồng cho các component sau.
- Thư viện có sẵn trên máy: coroutines `kotlinx-coroutines-core-jvm-1.6.4.jar` và `javax.inject-1.jar`, `hamcrest-core-1.3.jar` trong cache Gradle; JUnit 4 của Android Studio. Nếu cần `android.jar` thì lấy từ Android SDK cài sẵn; tránh API Android khi SAD không bắt buộc, test chạy trên JVM với đối tượng giả.

## Phải có test riêng cho
- Đường partial ASR → cảnh báo (đo thời gian trên PC, ghi rõ không phải trên điện thoại).
- Trạng thái "Cảnh báo từ cấm đang tắt" (`warningsOff`, A-SP-72, scenario EXCEPTION_004): LIVE và PAUSED_MANUAL khi không nghe quá 2 giây, FALLBACK, mất micro; không hiện khi đang nghe.
- Cooldown và không lặp cảnh báo trên partial cộng dồn.
