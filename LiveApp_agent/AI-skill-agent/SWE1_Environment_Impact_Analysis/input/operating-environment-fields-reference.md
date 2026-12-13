# Operating Environment — Fields Reference (Android / LiveApp)

Bảng tra **Resource** cho Section 5 ("Operating environment impact analysis") của SRS SWE.1 dự án LD. Dùng ở STEP 2b (đặt tên Resource), STEP 3b (căn cứ `Impact Description` = cột **Responsibility**), STEP 3a/4 (cột **Android gate** = luật nền tảng thật, căn cứ cho Constraint và Risk).

Đây là dữ liệu môi trường THẬT của Android áp dụng cho LiveApp (micro, loa/tai nghe BT, rung, màn hình, pin, FGS microphone, audio focus, Doze/OEM, quyền, HTTPS Supabase, Play Billing, Room, model ASR). Không có tài liệu hệ thống nào của khách; không phải danh sách đóng: Resource chưa có trong bảng → vẫn dùng tên thực tế (STEP 2b) và đề xuất chủ dự án bổ sung dòng.

> **Độ tin cậy:** nội dung cột "Android gate" là tri thức nền Android (tới Android 14/15) và các mã của SRS nguồn (FR-/NFR-/BR-/C-). Phiên viết tài liệu này KHÔNG có mạng nên chưa đối chiếu lại với `developer.android.com`; mức API ghi dạng `API n`. Chỗ chưa chắc ghi `UNKNOWN`. Khi SWE.2 chốt thiết kế, kiểm lại các gate này trước khi dựa vào chúng.

> **Cột đích khi ghi vào SRS:** Hardware → `HW Element` (mục 5.1) · Operating System → `Resource Type` (5.2) · Communication → `Resource Type` (5.3) · Memory / Storage → `Resource Type` (5.4). "Resource Type" là TÊN CỘT chứa `Resource`, không phải tên Environment Group.

---

## 1. Hardware — HW Element (mục 5.1)

> Chỉ phần cứng vật lý của thiết bị. Vẽ/cập nhật UI của chính app trên màn hình KHÔNG phải impact (STEP 2d).

| Resource | Description | Responsibility (động từ dùng trong Impact Description) | Android gate (luật nền tảng thật) |
| --- | --- | --- | --- |
| Microphone | Micro tích hợp, có dây hoặc micro BT; app PHẢI cho chọn nguồn vào (SRS §6) | capture voice for speech recognition; capture a 5-second level test (FR-LIVE-001) | `RECORD_AUDIO` runtime; app nền bị cho âm lặng từ Android 9 (API 28); từ Android 10 (API 29) hai app cùng thu thì chỉ app ưu tiên (đang tiền cảnh) nhận âm thật; Android 12+ (API 31) có chỉ báo riêng tư micro và công tắc tắt micro toàn hệ thống; không bao giờ lưu âm thanh (BR-004) |
| Speaker / Bluetooth headset output | Loa máy hoặc tai nghe BT phát âm "Ting" | play the optional Ting cue (FR-LIVE-009) | chọn luồng alarm/notification (FR-LIVE-009); tai nghe BT cần `BLUETOOTH_CONNECT` runtime từ API 31 để biết trạng thái kết nối; KHÔNG mặc định rằng tắt beep bằng `STREAM_SYSTEM` là đúng (SRS Phụ lục E.4) |
| Bluetooth radio | Liên kết vật lý tới tai nghe/remote BT (profile phím media của Bluetooth) | maintain the link that carries headset audio and media button events | `BLUETOOTH_CONNECT` runtime từ API 31; phần xử lý profile/phím media là phần mềm hệ điều hành → ghi ở "MediaSession" (mục 2), KHÔNG ghi ở đây |
| Vibration Motor | Động cơ rung | vibrate the device with a one-shot pulse (200 ms, FR-LIVE-006) | `VIBRATE` (normal, cấp lúc cài); `VibrationEffect` từ API 26, `VibratorManager` từ API 31; cài đặt rung/Không làm phiền có thể chặn; xung rung có thể lọt vào micro tích hợp |
| Screen | Màn hình thiết bị (Pure Black `#000000`) | keep the screen awake during a LIVE session (FR-LIVE-016); hold the reference brightness | `FLAG_KEEP_SCREEN_ON` không cần quyền, chỉ hiệu lực khi Activity đang hiển thị; độ sáng 50% là điều kiện đo của NFR-BAT-001; nền đen giảm điện năng trên OLED |
| Battery | Pin và trạng thái sạc | read the battery level and charging state for the pre-live check (FR-LIVE-001: ≥30% hoặc đang sạc); sustain the LIVE session within the drain budget (NFR-BAT-001: ≤20% pin/60 phút) | đọc qua `BatteryManager` / sticky broadcast `ACTION_BATTERY_CHANGED`, không cần quyền; mức tiêu hao thực tế KHÔNG ước lượng ở SWE.1 |
| CPU (SoC compute) | Bộ xử lý dùng chung cho ASR, matcher, render | complete real-time processing within a stated latency budget (NFR-PERF-001 ≤300 ms p95; NFR-PERF-002 ≤500 ms p95) | không có quyền liên quan; throttling nhiệt và governor của hãng ảnh hưởng độ trễ; KHÔNG ước lượng % CPU (nguyên tắc cốt lõi) — chỉ ghi ngân sách có trong SRS |

## 2. Operating System — Resource Type (mục 5.2)

> Dịch vụ/khả năng của Android (framework) ở giữa app và phần cứng, kể cả IPC cục bộ và phần mềm xử lý profile Bluetooth. Gọi ra mạng IP thuộc mục 3.

| Resource | Description | Responsibility | Android gate (luật nền tảng thật) |
| --- | --- | --- | --- |
| Foreground Service (microphone) | Dịch vụ tiền cảnh loại `microphone` chạy live-engine, giữ thu âm khi tắt màn hình/ra nền | run the LIVE session capture while the app is not on screen; show the ongoing-session notification | manifest `foregroundServiceType="microphone"` + quyền `FOREGROUND_SERVICE` và `FOREGROUND_SERVICE_MICROPHONE` (bắt buộc khi target Android 14, API 34); `RECORD_AUDIO` PHẢI đã được cấp trước khi start, nếu không có `SecurityException`; KHÔNG được start từ nền (C-3; Android 11+ hạn chế truy cập micro của FGS khởi động từ nền, Android 12+ ném `ForegroundServiceStartNotAllowedException`); Android 13+ người dùng dừng được FGS từ Task Manager; phải khai báo loại FGS và video minh họa trên Play Console (SRS §9.3) |
| Audio Focus | Cơ chế phân xử âm thanh giữa các app, cuộc gọi | acquire and hold audio focus; react to focus loss (FR-LIVE-014 → `PAUSED_INTERRUPTED`) | `AudioFocusRequest` từ API 26; mất focus tạm thời/vĩnh viễn; cuộc gọi đến lấy micro; rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi (FR-LIVE-014) |
| Audio routing and volume | `AudioManager`: chọn thiết bị vào/ra, âm lượng, chế độ âm thanh | select the input device; raise or restore the stream volume used by the Ting cue | chọn thiết bị vào/ra qua `AudioManager`/`AudioRecord.setPreferredDevice`; rút/cắm tai nghe đổi route (FR-LIVE-014); Android 12+ (API 31) có `setCommunicationDevice`; phải khôi phục trạng thái ban đầu khi rời phiên |
| Platform speech recognition (SpeechRecognizer) | Dịch vụ ASR của hệ thống, adapter `SpeechRecognizerAdapter` | request partial and final speech results | `createOnDeviceSpeechRecognizer` từ API 31, `isOnDeviceRecognitionAvailable` từ API 33; tiếng Việt on-device KHÔNG chắc có trên mọi máy (SRS Phụ lục E.4); phiên nhận dạng tự kết thúc sau khi hết tiếng nói nên phải khởi động lại để ASR phục hồi ≤2 giây (NFR-REL-002); khởi động/dừng có thể phát tiếng beep hệ thống |
| Power management (Doze, App Standby, battery optimization, OEM background kill) | Quản lý năng lượng của Android và lớp tối ưu pin riêng của hãng (Xiaomi, Samsung, Oppo, Vivo) | keep the process alive for the whole LIVE session (đến 120 phút, NFR-REL-001); check and guide the battery-optimization exemption | Doze/App Standby ảnh hưởng tiến trình nền; `PowerManager.isIgnoringBatteryOptimizations` kiểm tra được (NFR-OEM-001); mở màn hình cài đặt bằng `ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS`, đừng xin `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` bừa vì chính sách Google Play hạn chế quyền này; "tự khởi chạy"/task-killer của hãng không có API chuẩn để phát hiện → `UNKNOWN` (RK-4) |
| Thermal management | Trạng thái nhiệt hệ thống (`PowerManager`) | observe the thermal status and reduce visual effects at the SEVERE level or above (NFR-THERM-001) | `getCurrentThermalStatus()` và `OnThermalStatusChangedListener` từ API 29; các mức NONE, LIGHT, MODERATE, SEVERE, CRITICAL, EMERGENCY, SHUTDOWN |
| Permission manager | Cấp/thu hồi quyền truy cập tài nguyên được bảo vệ | request and re-check runtime permissions before the session | runtime: `RECORD_AUDIO`, `POST_NOTIFICATIONS` (API 33), `BLUETOOTH_CONNECT` (API 31); cài đặt (normal): `INTERNET`, `ACCESS_NETWORK_STATE`, `VIBRATE`, `WAKE_LOCK`, `FOREGROUND_SERVICE`(+`_MICROPHONE`); người dùng thu hồi bất cứ lúc nào; Android 11+ có quyền một lần và tự thu hồi quyền của app không dùng lâu → kiểm lại ở PRECHECK (FR-LIVE-001) |
| Notification manager | Thông báo hệ thống, kênh thông báo | post the ongoing-session notification; deliver the timeline cue | `POST_NOTIFICATIONS` runtime từ API 33; nếu bị từ chối, FGS vẫn chạy nhưng thông báo không hiện trong ngăn thông báo (vẫn thấy ở Task Manager); Không làm phiền có thể tắt tiếng thông báo; app chỉ GỢI Ý bật Không làm phiền (FR-LIVE-001), không tự đổi |
| MediaSession (media button events) | `MediaSession` nhận phím play/pause/next/prev từ tai nghe/remote BT (profile phím media của Bluetooth) | receive media button events from a headset or remote (FR-LIVE-012, AC-LIVE-012: ≤200 ms) | hệ thống chuyển phím media tới phiên media đang hoạt động gần nhất; app media khác có thể chiếm; profile phím media của Bluetooth là phần mềm hệ điều hành (không phải bus) |
| Process lifecycle | Vòng đời tiến trình, bị kill khi thiếu bộ nhớ hoặc bị hãng dọn | survive and recover from process death (checkpoint 5 giây, FR-LIVE-015) | tiến trình không phải FGS có thể bị kill bất cứ lúc nào; mở lại sau crash đề nghị "Tiếp tục phiên" |
| Background task scheduling | Bộ lập lịch tác vụ nền (đồng bộ trì hoãn) | schedule deferred dictionary or quota synchronization outside LIVE (FR-DICT-001/002) | tác vụ định kỳ bị Doze trì hoãn; chỉ chạy khi có mạng; Live Mode không phụ thuộc đồng bộ |

## 3. Communication — Resource Type (mục 5.3)

> Dữ liệu rời thiết bị qua mạng IP hoặc kết nối Google Play. IPC cục bộ giữa các tiến trình và profile Bluetooth KHÔNG thuộc mục này (xếp vào mục 2). Live Mode chạy hoàn toàn offline (SRS §6) → mục 5.3 của function Live thường là "No impact identified".

| Resource | Description | Responsibility | Android gate (luật nền tảng thật) |
| --- | --- | --- | --- |
| HTTPS network (Wi-Fi or cellular) | Gọi Supabase (Auth, Postgres/RLS, Edge Functions `generate-script`, `verify-purchase`, `dict-delta`) bằng HTTPS + JWT | send a request to a Supabase endpoint and receive the response; download a dictionary delta | `INTERNET` + `ACCESS_NETWORK_STATE` (normal); HTTP không mã hóa bị chặn mặc định khi target API 28+; KHÔNG có khóa AI trong APK (C-1); Edge Function giới hạn 10 request/phút/user (NFR-SEC-003); AI ≤30 giây p90 (AC-AI-001); KHÔNG gửi transcript/âm thanh khi chưa có đồng ý FR-ACC-003(b) (BR-004) |
| Google Play Billing | Kết nối Play Store/Google Play để mua và xác minh gói Pro | start a purchase flow; query and acknowledge purchases; trigger server-side verification | `BillingClient` cần Google Play services/Play Store trên máy; thanh toán số chỉ qua Play Billing (C-2); KHÔNG VietQR/PayOS/SePay trong app (FR-PAY-003, Won't); xác minh phía server `verify-purchase`; RTDN là việc phía server, không phải client; bộ nhớ đệm quyền lợi offline ≤7 ngày (FR-PAY-002) |
| Network connectivity state | Trạng thái online/offline của thiết bị | observe whether a network is available to start or defer synchronization | `ConnectivityManager`/`NetworkCallback` cần `ACCESS_NETWORK_STATE`; Live Mode không được phụ thuộc kết quả này |

## 4. Memory / Storage — Resource Type (mục 5.4)

> Nơi scenario đọc/ghi dữ liệu. RAM chỉ ghi khi SW **giữ một tập dữ liệu** (chỉ mục, bộ đệm, model) vượt quá một lần gọi hàm (STEP 2g).

| Resource | Description | Responsibility | Android gate (luật nền tảng thật) |
| --- | --- | --- | --- |
| RAM | Bộ nhớ tạm của tiến trình | hold the in-memory phrase index and the per-session runtime state; hold the loaded ASR model | thiết bị tham chiếu RAM ≥4 GB (SRS §2.2); tải model ASR ≤5 giây (NFR-PERF-003); tiến trình nền có thể bị thu hồi khi thiếu RAM; chỉ mục Guardian PHẢI nằm trong bộ nhớ (FR-LIVE-005) |
| Room / SQLite database | CSDL cục bộ, schema theo SRS §7.1, offline-first | persist checkpoints (5 giây), violation and mandatory events, dictionary versions, sessions | không cần quyền, riêng của app; lưu giữ: sự kiện vi phạm 12 tháng, transcript chỉ khi bật và ≤30 ngày trên thiết bị, KHÔNG lưu âm thanh (SRS §7.2, BR-004); đồng bộ last-write-wins theo `updated_at` |
| Internal storage (app-private files) | Thư mục riêng của app | store the ASR model files; keep the technical log | model ASR cần ≥500 MB trống (SRS §2.2); log kỹ thuật giữ 30 ngày (SRS §7.2); gỡ cài đặt là xóa hết; không cần quyền |
| Encrypted key-value storage (EncryptedSharedPreferences) | Kho khóa-giá trị mã hóa bằng khóa trong Android Keystore | persist the offline entitlement cache and tokens | bộ nhớ đệm quyền lợi offline ≤7 ngày (FR-PAY-002); trạng thái hỗ trợ của thư viện `security-crypto` là `UNKNOWN` → kiểm ở SWE.2, SWE.1 chỉ ghi nhu cầu "lưu khóa-giá trị mã hóa" |

## 5. Bảng tra nhanh: cụm trong Then / Output Data → Resource

| Cụm trong scenario | Resource (mục) |
| --- | --- |
| vibrate, haptic | Vibration Motor (5.1) |
| play the Ting cue, play a sound | Speaker / Bluetooth headset output (5.1) + Notification manager hoặc Audio routing and volume (5.2) nếu đổi âm lượng |
| keep the screen on / awake | Screen (5.1) |
| check battery ≥30% or charging | Battery (5.1, Observe) |
| capture audio, 5-second microphone test | Microphone (5.1) + Permission manager (5.2) |
| start/stop recording while the app is in background | Foreground Service (microphone) (5.2) |
| call, headset unplugged, microphone taken | Audio Focus + Audio routing and volume (5.2) |
| restart ASR within 2 seconds | Platform speech recognition (5.2) |
| headset/remote Next/Previous | MediaSession (5.2) |
| thermal SEVERE, reduce effects | Thermal management (5.2) |
| battery optimization guide | Power management (5.2) |
| call Edge Function, download delta | HTTPS network (5.3) |
| buy Pro, restore purchase | Google Play Billing (5.3) |
| record an event, checkpoint | Room / SQLite database (5.4) |
| hold the rules / index for the session | RAM (5.4) |
| load the offline model, write the technical log | Internal storage (5.4) (+ RAM nếu nạp vào bộ nhớ) |
| cache entitlement offline | Encrypted key-value storage (5.4) |

## 6. Điều KHÔNG mặc định là đúng (SRS Phụ lục E.4) — cấm dùng làm căn cứ Impact

1. Tắt beep của SpeechRecognizer bằng `STREAM_SYSTEM`. 2. Tiếng Việt on-device có sẵn trên mọi máy. 3. Có API comment của TikTok (cũng là C-4: không đọc dữ liệu app TikTok/Shopee/Facebook). 4. Được dùng VietQR trong app. Gặp scenario dựa vào các giả định này → ghi `UNKNOWN` + Q-code, không viết Impact như thể chắc chắn.

## Ghi chú sử dụng

- Bảng tra chung, không phải danh sách đóng; không bịa Resource khi scenario không có căn cứ (STEP 2b: thiếu căn cứ → dùng tên Environment Group).
- Cột **Responsibility** → căn cứ viết `Impact Description` (STEP 3b); cột **Android gate** → căn cứ phân loại Constraint (STEP 3a) và Risk lens 2 (STEP 4); cột Description → căn cứ chọn Resource (STEP 2b).
- Số liệu (≤300 ms, ≥500 MB, ≤7 ngày, ≤20% pin/60 phút...) chỉ được dùng khi scenario/AC/NFR của SRS đang phân tích nêu ra; bảng này chỉ nhắc nguồn để đối chiếu.
