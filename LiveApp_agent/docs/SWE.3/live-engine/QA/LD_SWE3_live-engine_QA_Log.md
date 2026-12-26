# QA Log — SWE.3 live-engine (F08 LiveGuardian)

> Giao thức: `pipeline-orchestrator/references/qa-log-protocol.md`. Chạy không tương tác theo `docs/SWE.3/_work/SWE3_GUARDIAN_BRIEF.md`: ở mỗi checkpoint agent chọn phương án khuyến nghị và ghi vào đây; chủ dự án duyệt sau.

## 1. Câu hỏi cho chủ dự án (T.B.D)

Code hiện làm theo cột "Đang làm".

| ID | Câu hỏi | Đang làm | Khuyến nghị | Ảnh hưởng | Nhãn |
|---|---|---|---|---|---|
| Q-001 | Một kết quả ASR có từ hai cụm cấm mới trở lên. SAD A-F08-122 chỉ báo một, cụm còn lại "báo ở kết quả kế tiếp". Hai hệ quả: (a) nếu kết quả đó là final, cụm còn lại không được báo và không được ghi vào báo cáo; (b) nếu là partial tích lũy, cụm thứ hai (mức thấp hơn, có thể là mức 2) được báo ngay ở partial sau và banner vàng thay banner đỏ gần như tức thì (A-F08-132: cảnh báo mới thay banner cũ) | Đúng SAD: một cảnh báo mỗi kết quả; cụm chưa được chọn không bị đánh dấu | Ghi sự kiện cho mọi cụm đủ điều kiện, vẫn chỉ một cảnh báo; không cho banner mức thấp thay banner mức cao đang hiện | CMP_LIVE_UT_001_MT_010, CMP_LIVE_UT_002_MT_001; SDD ui | T.B.D |
| Q-002 | SAD và component registry đặt package `app.livedirector.live.*`; bộ agent SWE.3 đòi `app.livedirector.<tên module bỏ dấu gạch>` = `liveengine`. `validate_phase_c.py` và `validate_phase_d.py` báo FAIL ở quy tắc này | Theo SAD | Giữ `live.*` (nhiều SAD đã dùng), sửa quy tắc của bộ agent hoặc thêm ngoại lệ | §6.1; mọi file của module | T.B.D |
| Q-003 | Độ trễ partial tới cảnh báo mới đo trên PC (JVM). NFR-PERF-001 (300 ms) là trên điện thoại | Ghi số PC, không kết luận đạt trên máy thật | Đo trên điện thoại khi có app Android chạy được | NFR-PERF-001 | T.B.D |

## 2. Giả định và quyết định tự thiết kế

| ID | Phase | Quyết định | Lý do (nguồn: SRS §/FR/BR) | Phương án bị loại | Ảnh hưởng (§SDD / Unit / Method) | Nhãn |
|---|---|---|---|---|---|---|
| A-001 | A | Thêm port domain `ViolationJournal` trong `live.guardian`; `ViolationLogger` (data) cài port. GuardianEngine gọi qua port | AR-01: domain không phụ thuộc data. SAD gọi thẳng `ViolationLogger` | Gọi thẳng lớp data (vi phạm AR-01) | §2.1, CMP_LIVE_UT_005 | ASSUMPTION |
| A-002 | A | Tách `AlertCooldown` khỏi `GuardianEngine` | Luật chống lặp có trạng thái riêng, test riêng được (SRS UC_002) | Để trong GuardianEngine | CMP_LIVE_UT_002 | ASSUMPTION |
| A-003 | A | Bộ nhớ "đã thấy" chỉ ghi cho mục được chọn hoặc bị chặn; mục đủ điều kiện nhưng không được chọn không ghi | A-F08-122 (cụm còn lại được báo ở kết quả kế tiếp) áp cùng A-F08-210 (bộ nhớ số lần xuất hiện) theo nghĩa đen sẽ coi cụm đó là "vẫn đang thấy" và nuốt mất nó trong partial tích lũy | Đánh dấu mọi hit | CMP_LIVE_UT_002_MT_001 | ASSUMPTION |
| A-004 | B | Bỏ qua `LiveSessionState` có `sessionId` khác phiên đang armed | StateFlow còn giữ trạng thái phiên trước khi arm | Tin mọi trạng thái | CMP_LIVE_UT_001_MT_013 | ASSUMPTION |
| A-005 | B | Engine có trạng thái nội bộ `Mode` {DISARMED, ARMING, LISTENING, PAUSED, FINISHED} tách khỏi `SessionPhase` | Một nơi quyết định có đánh giá văn bản và mốc hay không | Kiểm tra pha ở từng chỗ | CMP_LIVE_UT_001 | ASSUMPTION |
| A-006 | B | Mọi collector khởi động bằng `CoroutineStart.UNDISPATCHED`: đã đăng ký khi `arm` trả về | ASR flow không replay; partial đầu tiên không được mất | Start mặc định (có thể mất phát đầu) | CMP_LIVE_UT_001_MT_008 | ASSUMPTION |
| A-007 | B | Pha ngoài PRECHECK, LIVE, PAUSED_MANUAL, ENDED đưa engine sang PAUSED | SRS UC_001 EXCEPTION_001/002: FALLBACK, gián đoạn không báo. PAUSED_MANUAL vẫn nghe (SRS SM_LIVEGUARDIAN_MODES) | Danh sách pha bị chặn | CMP_LIVE_UT_001_MT_013 | ASSUMPTION |
| A-008 | A | `GuardianError` kế thừa `Exception`; trường `cause: String` của SAD đổi tên `reason` (trùng `Throwable.cause`); `SessionNotFound` khi kho ném `NoSuchElementException` | `Result.failure` cần Throwable | Sealed class không kế thừa Throwable | §2.3 GuardianError, CMP_LIVE_UT_001_MT_001 | ASSUMPTION |
| A-009 | B | `arm` khi đang armed: nhả phiên cũ rồi arm phiên mới | Không để hai bộ thu cùng chạy | Trả lỗi | CMP_LIVE_UT_001_MT_001 | ASSUMPTION |
| A-010 | B | Công bố `mandatoryStatus` trước khi phát thẻ nhắc | Presenter đối chiếu trạng thái khi mở thẻ, không lỡ SAID | Phát thẻ trước | CMP_LIVE_UT_001_MT_011 | ASSUMPTION |
| A-011 | B | `mandatoryStatus` giữ nguyên sau `disarm` cho tới lần arm sau | LiveEngine đọc trạng thái cuối để làm báo cáo | Xóa khi disarm | CMP_LIVE_UT_001_MT_017 | ASSUMPTION |
| A-012 | B | Sự kiện REMINDED khôi phục khi arm lại: status REMINDED, không thẻ, vẫn tính MISSED khi kết thúc và có thể nhắc lại | SRS ALTERNATE_005 (mỗi câu có trạng thái cuối reminded tính 1 missed) | Mở lại thẻ cũ | CMP_LIVE_UT_003_MT_006 | ASSUMPTION |
| A-013 | B | Mốc PRODUCT_CHANGE chọn câu cùng category với sản phẩm mới, không chọn mọi câu PER_PRODUCT | SRS MandatoryPhrase ALTERNATE_001 (sản phẩm TPBVSK) | Mọi câu PER_PRODUCT | CMP_LIVE_UT_003_MT_007 | ASSUMPTION |
| A-014 | A | Package theo SAD `app.livedirector.live.*`; chạy thêm một bản sao validator trong scratchpad với ánh xạ `live-engine → live` để kiểm phần còn lại. Bộ agent không bị sửa | Xem Q-002 | Đổi package sang `liveengine` | §6.1 | ASSUMPTION |
| A-015 | B | Hàng đợi ghi chưa mở thì mục bị bỏ | Không xảy ra: engine gọi `start` trước khi bộ thu chạy | Ném lỗi | CMP_LIVE_UT_005_MT_005 | ASSUMPTION |
| A-016 | B | Thời gian "không nghe" tính từ lúc rời LISTENING, bất kể pha; dòng tắt bật khi quá 2000 ms (timer 2001 ms) | SRS EXCEPTION_004, A-SP-72: "trên 2 giây"; gap ≤ 2 s hiện 0 lần | Tính từ lúc vào LIVE | CMP_LIVE_UT_001_MT_014 | ASSUMPTION |
| A-017 | B | `RulesQuery.sponsored` lấy từ `SessionConfig.sponsored` | matcher có tham số này | Luôn false | CMP_LIVE_UT_001_MT_007 | ASSUMPTION |
| A-018 | B | Log kỹ thuật là file theo ngày `guardian-<epochDay>.log`; lỗi ghi file được đếm (`failedWrites`), không ném | SAD: giữ 30 ngày; log không được làm hỏng đường cảnh báo | Một file duy nhất | CMP_LIVE_UT_006 | ASSUMPTION |
| A-019 | A | Port của Function chưa làm chỉ khai báo phần method F08 dùng; chữ ký đúng `shared_ports.md`; không hiện thực | Brief: hợp đồng cho component sau | Khai báo cả port | Danh sách file trong SDD §6.1 (core) và A-020 | ASSUMPTION |
| A-020 | A | Port ngoài `core`: `src/asr/.../asr/{AsrEngine, AsrPartial, AsrFinal, AsrState}.kt`, `src/dict-store/.../dict/DictionaryStore.kt`, `src/billing/.../billing/entitlement/{EntitlementRepository, Entitlement}.kt`. Chưa có SDD riêng cho các module này | Như A-019 | Đặt trong live-engine | §2.3 | ASSUMPTION |
| A-021 | A | Chưa viết `@Binds`/`@Provides` của Hilt; constructor dùng `javax.inject` | Máy không có thư viện Hilt; chưa có module `app` | Viết module Hilt không biên dịch được | §6.1 | ASSUMPTION |
| A-022 | A | Fake dùng chung cho test đặt ở `src/live-engine/src/testFixtures` (java-test-fixtures) | `ui` dùng lại cùng fake | Chép hai bản | §6.1 | ASSUMPTION |
| A-023 | B | Cảnh báo "đang tắt" ở PAUSED_MANUAL theo SRS v0.4, SAD §2.4 và §3.2 (quá 2 giây không nghe). Câu ở SAD §2.2.1.3 nói `warningsOff` = false khi PAUSED_MANUAL đã cũ, cần sửa ở SWE.2 | A-SP-72 | Theo §2.2.1.3 | CMP_LIVE_UT_001_MT_015 | ASSUMPTION |
| A-024 | DD review | `AsrFinal` kết thúc một câu nói: sau khi đánh giá final, engine gọi `AlertCooldown.endUtterance()` (seenCount = 0, cửa sổ 10 s giữ nguyên). Đây là chi tiết hóa quy tắc "nhìn thấy liên tục" của A-F08-210, SWE.2 nên bổ sung | A-F08-210 nói "đã thấy ở văn bản trước cách ≤ 2 s": một câu nói mới bắt đầu ngay sau final (≤ 2 s) và đã quá 10 s từ lần báo sẽ bị coi là nhìn thấy liên tục và không báo, trái SRS UC_002_SC_EDGE_001 | Theo nghĩa đen của A-F08-210 | CMP_LIVE_UT_001_MT_009, CMP_LIVE_UT_002_MT_003 | ASSUMPTION |
| A-025 | Code review | `arm` và `disarm` chạy tuần tự bằng một `Mutex`; đường ASR tới cảnh báo không lấy khóa | Hai hàm có điểm suspend: `disarm` gọi trong lúc `arm` đang nạp bị `arm` ghi đè (Guardian vẫn nghe sau khi đã disarm), hai `arm` chồng nhau tạo hai bộ thu. A-F08-125 (không khóa) vẫn đúng cho đường nóng | Bộ đếm thế hệ; không xử lý | CMP_LIVE_UT_001_MT_001, MT_002 | ASSUMPTION |
