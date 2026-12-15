# Common blocks — dùng chung cho mọi `LD_SWE1_<Function>_SRS.md`

> Mỗi SRS tự chứa đủ (self-contained): dán các khối dưới đây vào Section 2 / 3.1 của file, **cắt đúng phạm vi function** (chỉ giữ Entity/Interface/trạng thái/Condition mà function thật sự dùng), giữ NGUYÊN VĂN tên và ID. Function có thể thêm Entity/Interface/Condition riêng với tiền tố ID không trùng. Review phải kiểm đồng bộ.
> TEXT-ONLY: không sơ đồ. Nguồn: SRS nguồn §5.2, §6, Phụ lục E.

## A. Entity dùng chung (Section 2.1, bảng 1)

| Entity ID | Entity | Type |
| --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor |
| EXT-ADMIN | Quản trị từ điển (vai trò `admin`, Supabase Studio) | Actor |
| EXT-MIC | Micro thiết bị / micro cài áo có dây hoặc BT | Hardware |
| EXT-HAPTIC | Bộ rung | Hardware |
| EXT-SCREEN | Màn hình thiết bị | Hardware |
| EXT-BT-REMOTE | Tai nghe / remote Bluetooth (AVRCP/HID) | Hardware |
| EXT-BATTERY | Pin và trạng thái sạc | Hardware |
| EXT-OS | Hệ điều hành Android (foreground service, audio focus, cuộc gọi, nhiệt, tối ưu pin) | Internal service |
| EXT-ASR | Engine ASR qua interface `AsrEngine` (`start()`, `stop()`, `onPartial(text, ts)`, `onFinal`, `onError(code)`) | Internal service |
| EXT-DICT | Từ điển cục bộ có phiên bản (SQLite/Room + chỉ mục trong bộ nhớ) | Data store |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ (Room/SQLite) của phiên, kịch bản, sản phẩm, sự kiện | Data store |
| EXT-AUTH | Supabase Auth (email OTP / Google) | External service |
| EXT-EDGE-GEN | Edge Function `generate-script` (gọi AI, kiểm JWT + quota) | External service |
| EXT-EDGE-DICT | Edge Function `dict-delta` (từ điển delta + checksum) | External service |
| EXT-EDGE-VERIFY | Edge Function `verify-purchase` | External service |
| EXT-RTDN | Real-time Developer Notifications của Google Play | External service |
| EXT-PLAY-BILLING | Google Play Billing | External service |
| EXT-PLATFORM-APPS | App TikTok / Shopee / Facebook trên cùng thiết bị (KHÔNG được đọc dữ liệu — C-4) | External service |
| EXT-LIVE-ENGINE | Live engine (điều phối phiên Live: ASR, matcher, đồng hồ, trạng thái) | Internal service |
| EXT-MATCHER | Bộ so khớp (chức năng TextMatcher): chuẩn hóa, so khớp cụm, căn chỉnh kịch bản | Internal service |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle; phát LIVE/FALLBACK/PAUSED_*/ENDED/RECOVERABLE) | Internal service |
| EXT-DIRECTOR-CLOCK | Đồng hồ đạo diễn (chức năng LiveDirectorClock; phát mốc timeline, mốc lặp, mốc đổi sản phẩm) | Internal service |

> Entity nội bộ ở 4 dòng trên đã được LiveGuardian (F08) dùng; function khác dùng lại đúng ID khi cần (đừng tạo ID trùng nghĩa).

## B. Interface dùng chung (Section 2.1, bảng 2)

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-ASR-TEXT | ASR → live-engine | partial/final text + timestamp | Kết quả nhận dạng liên tục |
| IF-ASR-CONTROL | live-engine → ASR | start / stop / chọn engine | Điều khiển engine; lỗi qua `onError(code)` |
| IF-DICT-RULES | Dict → matcher/UI | danh sách luật hiệu lực của phiên (BR-001) | Nạp lúc tạo/bắt đầu phiên |
| IF-UI-ALERT | live-engine → UI | alert (severity, phrase, replacement) / thẻ nhắc | Banner, viền, thẻ nhắc |
| IF-HAPTIC | live-engine → Rung | xung rung | Cảnh báo, mốc timeline |
| IF-AUDIO-FOCUS | OS ↔ live-engine | sự kiện audio focus / cuộc gọi / tai nghe | Gián đoạn |
| IF-MEDIA-KEYS | BT remote → live-engine | phím play/pause/next/prev, phím âm lượng | Điều khiển rảnh tay |
| IF-LOCALDB | core ↔ Room | đọc/ghi thực thể §7.1 | Offline-first |
| IF-SYNC | sync ↔ Supabase | bản ghi người dùng (RLS) | Đồng bộ khi có mạng (HTTPS, JWT) |
| IF-AUTH | UI ↔ Supabase Auth | OTP / Google token | Đăng nhập |
| IF-AI-GEN | client → EXT-EDGE-GEN | {session, products, tone, session_type} → JSON schema Phụ lục C | Chỉ qua Edge Function (C-1) |
| IF-DICT-DELTA | client ↔ EXT-EDGE-DICT | `dict_version`, delta, checksum SHA-256 | Đồng bộ từ điển |
| IF-BILLING | client ↔ Play Billing / Edge | purchase token, entitlement | Chỉ Play Billing (C-2) |

## C. Chế độ vận hành — T-STM trạng thái phiên (Section 2.3; trích SRS nguồn §5.2, không chép mermaid)

Mã trạng thái: `DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE`.

#### State Machine: SM_<FUNCTION>_MODES — Trạng thái phiên
Initial: DRAFT · Final: REPORTED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DRAFT | kịch bản + tiền kiểm xong | — | READY | | |
| 2 | READY | người dùng bấm "Bắt đầu" | — | PRECHECK | | |
| 3 | PRECHECK | checklist OK hoặc override | — | LIVE | | |
| 4 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | | |
| 5 | PAUSED_MANUAL | tiếp tục | — | LIVE | | |
| 6 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | đồng hồ vẫn chạy | |
| 7 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | | |
| 8 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | | |
| 9 | FALLBACK | quay lại | — | LIVE | | |
| 10 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | | |
| 11 | ENDED | tạo báo cáo | — | REPORTED | | |
| 12 | LIVE | crash | — | RECOVERABLE | | |
| 13 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | | |

Chọn tập con trạng thái mà function hoạt động; đổi tên `SM_<FUNCTION>_MODES` theo function.

## D. Condition dùng chung (Section 3.1) — dùng NGUYÊN VĂN trong Given

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 2 | The session is in PRECHECK state | Session state = PRECHECK; the pre-live checklist is displayed. |
| 3 | The session is in READY state | Session state = READY; the script and the pre-check scan are complete. |
| 4 | The session is in PAUSED_INTERRUPTED state | Session state = PAUSED_INTERRUPTED; the director clock keeps running. |
| 5 | The session is in FALLBACK state | Session state = FALLBACK; the teleprompter scrolls at a fixed words-per-minute pace without ASR. |
| 6 | The user is signed in | A valid Supabase Auth session exists on the device. |
| 7 | The device is offline | No network connectivity is available. |
| 8 | The microphone permission is granted | The Android microphone runtime permission is granted to the app. |
| 9 | The user has the Free plan | Entitlement = Free (BR-003). |
| 10 | The user has the Pro plan | Entitlement = Pro (BR-003), valid or within the 7-day offline cache. |
| 11 | The privacy mode is ON | Privacy mode = ON (default, FR-SET-002): no audio and no transcript are stored; only violation events are stored. |
| 12 | The session has a loaded script | The session has a script with at least one block, stored on the device. |

## E. Hằng số lấy từ SRS nguồn (dùng đúng số này trong AC/Output; không tự đổi — P7e)

| Hạng mục | Giá trị | Nguồn |
| --- | --- | --- |
| Màu | nền `#000000`, chữ `#FFFFFF`, nhấn `#FBBF24`, nguy hiểm `#DC2626`, thông tin `#60A5FA`, dòng đã đọc `#6B7280` | §6 |
| Cảnh báo severity 1 | chỉ ghi vào báo cáo | FR-LIVE-006 |
| Cảnh báo severity 2 | banner vàng 3 giây, không rung | FR-LIVE-006 |
| Cảnh báo severity 3 | viền đỏ nhấp nháy 3 giây (≤3 lần/giây), rung 200 ms, banner "Đã nói: … → Hãy nói: …" 5 giây | FR-LIVE-006 |
| Độ trễ guardian | ≤300 ms (p95) từ partial | NFR-PERF-001, AC-LIVE-006 |
| Không báo lặp | cùng một mục trong 10 giây | FR-LIVE-005 |
| Teleprompter | vùng đọc 1/3 trên; cuộn xong ≤500 ms (p95); ≥90% câu cuộn đúng (20 câu, <45 dBA) | FR-LIVE-002, NFR-PERF-002, AC-LIVE-002 |
| Smart Pause | dừng khi ≥3 giây không có token khớp; tiếp tục khi khớp ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp | FR-LIVE-003 |
| Fallback | cuộn đều 80–200 WPM; ASR lỗi ≥3 lần/60 giây thì đề xuất | FR-LIVE-004 |
| Remote BT | Next → cuộn tiến 1 câu ≤200 ms | AC-LIVE-012 |
| Căn chỉnh | N=12 âm tiết ASR gần nhất; cửa sổ 2 câu kế tiếp; khớp có dấu 1, không dấu 0,7, sai −0,5 | BR-006 |
| Báo động giả | không dấu cho cụm ≥3 âm tiết; fuzzy sai 1 âm tiết cho cụm ≥4; cụm 1 âm tiết khớp chính xác | BR-007 |
| Câu bắt buộc | nhắc khi chưa ghi nhận (khớp ≥80% âm tiết) trong 15 phút; thẻ xanh dương `#60A5FA` "Nhắc: hãy nói …" | FR-LIVE-007 |
| Checkpoint | mỗi 5 giây vào SQLite | FR-LIVE-015 |
| Khởi động lại ASR | ≤2 giây khi tài nguyên trở lại | FR-LIVE-014 |
| Cỡ chữ | 24–64 sp (bước 4) | FR-SET-001 |
| Vùng chạm Live | ≥64 dp | §6 |
| Quota | Free: 3 kịch bản AI/tuần (reset 00:00 thứ Hai giờ VN), 30 phút/phiên, lưu 3 kịch bản; Pro: 100 kịch bản/tháng, không giới hạn thời lượng; tạo lại 1 block = 0,25 lượt | BR-003, FR-AI-004/005 |
| Entitlement offline | cache tối đa 7 ngày | FR-PAY-002 |
| Giá | tham số `PRICE_X1` (Pro tháng), `PRICE_X2` (Pro năm); không hard-code số tiền (PD-01) | §3A hồ sơ dự án |
| Edge Function | 10 req/phút/user, xác minh JWT | NFR-SEC-003 |
| Lưu giữ | sự kiện vi phạm 12 tháng; transcript chỉ khi bật, ≤30 ngày, chỉ trên thiết bị; âm thanh không bao giờ lưu; log kỹ thuật 30 ngày | §7.2 |
| Câu bắt buộc TPBVSK (nguyên văn) | "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" | BR-008 |
| Tuyên bố miễn trừ (nguyên văn) | "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." | BR-005 |
