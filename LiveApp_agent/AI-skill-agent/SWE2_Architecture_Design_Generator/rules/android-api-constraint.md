# Android API Constraint — Ràng buộc khi mô tả component Platform

Áp dụng khi mô tả component Platform/RELATED (`PLT-*`), khi gán interface `Origin = ANDROID` ở `## 2.4`, khi viết T-SEQ có hàng gọi API Android, và khi review (viewpoint Platform API).

> Nguồn tra cứu: tài liệu chính thức `developer.android.com` (agent chạy **không có mạng** — dùng kiến thức nội tại, đánh dấu `†` nếu không chắc chữ ký chính xác, ghi `A-nnn` trong QA Log: "chữ ký API chưa kiểm chứng với docs").

---

## 1. Quy tắc chung

| # | Quy tắc |
|---|---|
| AC-1 | Chỉ dùng **public API** (SDK/AndroidX/Play Billing/Coroutines/Room). Không dùng `@hide`, reflection vào framework, Binder trực tiếp. |
| AC-2 | `minSdk = 28`, khuyến nghị thiết kế cho `31+`; API xuất hiện sau minSdk phải ghi rõ mức API (`API 31+`) và có **đường lùi** ghi trong 2.2 hoặc `A-nnn`. |
| AC-3 | Mô tả component Platform chỉ nêu API thật mà dự án **dùng**, đúng chữ ký (`ClassName.methodName(param: Type): ReturnType`). Không bịa method. |
| AC-4 | Component dự án KHÔNG gọi API Android trực tiếp ở tầng Domain: bọc trong adapter (Data/Platform) để Domain thuần Kotlin, test được. (Matcher/GuardianEngine không phụ thuộc Android.) |
| AC-5 | Callback của framework chạy trên luồng nhất định (vd `RecognitionListener` trên Main thread) → T-SEQ phải có hàng `async` + `thread=` khi chuyển luồng (xem `sad-text-format.md` rule 12). |

## 2. Foreground Service & micro (C-3)

| # | Quy tắc |
|---|---|
| FG-1 | Live Mode dùng **Foreground Service** loại `microphone`: manifest khai báo `android:foregroundServiceType="microphone"` + quyền `FOREGROUND_SERVICE` + `FOREGROUND_SERVICE_MICROPHONE` (API 34+) + `RECORD_AUDIO`. |
| FG-2 | FGS microphone **chỉ được start khi app ở tiền cảnh** (hoặc từ nguồn được miễn). Thiết kế KHÔNG start FGS từ `BroadcastReceiver`/`WorkManager`/boot (Android 12+ chặn background start; Android 14 chặn thêm FGS micro). Điểm start hợp lệ: thao tác người dùng ở `LiveScreen` (vd "Bắt đầu Live") → `LiveEngine.start`. |
| FG-3 | Khi đã có FGS: `startForeground()` phải gọi trong thời hạn (≈5 s) sau `startForegroundService()`; notification bắt buộc hiển thị (cần `POST_NOTIFICATIONS` ở Android 13+). |
| FG-4 | Đổi/kết thúc: `stopForeground`/`stopSelf` khi phiên `ENDED`/`PAUSED_MANUAL` kéo dài theo thiết kế; giải phóng `AudioRecord`/`SpeechRecognizer` ở `onDestroy`. |
| FG-5 | Không có "tiếp tục thu âm khi app ở nền không có FGS". Mất tiền cảnh khi đang LIVE → thiết kế `PAUSED_INTERRUPTED`/`FALLBACK` theo SRS, không giả định micro còn sống. |

## 3. Audio & ASR

| # | Quy tắc |
|---|---|
| AU-1 | Audio focus: dùng `AudioManager.requestAudioFocus(AudioFocusRequest)` + `OnAudioFocusChangeListener`; mất focus (`AUDIOFOCUS_LOSS*`, cuộc gọi) → `LiveEngine` chuyển `PAUSED_INTERRUPTED`. |
| AU-2 | **Không giả định** tắt beep của `SpeechRecognizer` bằng `STREAM_SYSTEM` (SRS E.4 "không mặc định là đúng"). Thiết kế phải chấp nhận beep/độ trễ khởi động lại và ghi rủi ro. |
| AU-3 | **Không giả định** nhận dạng tiếng Việt on-device có trên mọi máy: `AsrEngine` có adapter dự phòng (`SherpaOnnxAdapter`) và trạng thái `FALLBACK`. `SpeechRecognizer.isRecognitionAvailable`/`createOnDeviceSpeechRecognizer` (API 31+) là điểm kiểm tra. |
| AU-4 | Không ghi âm ra file / không giữ PCM lâu hơn nhu cầu nhận dạng (BR-004). Không `MediaRecorder` ghi file. |
| AU-5 | `SpeechRecognizer` gọi/nhận callback trên **Main thread**; kết quả partial chuyển sang `Dispatchers.Default` trước khi vào Matcher. |

## 4. Quyền (xem `permission-definer`)

`RECORD_AUDIO` là quyền runtime (xin tại `PRECHECK`, giải thích lý do trước); `POST_NOTIFICATIONS` runtime ở API 33+; `FOREGROUND_SERVICE*`, `INTERNET`, `WAKE_LOCK`, `VIBRATE` là quyền normal (khai báo manifest). `BLUETOOTH_CONNECT` (runtime, API 31+) chỉ khi dùng tai nghe/remote cho media key. Không xin quyền ngoài danh sách thiết kế; thêm quyền mới = cập nhật SAD + `A-nnn`.

## 5. Mạng, bảo mật, billing

| # | Quy tắc |
|---|---|
| NW-1 | Live Mode **offline hoàn toàn** (NFR): mọi component trên đường Live không được phụ thuộc mạng. Component dùng mạng (`CMP-SYNC`, `CMP-BILL`, ScriptAI) nằm ngoài đường nóng. |
| NW-2 | Không có khóa AI/khóa dịch vụ trong APK (C-1): chỉ gọi Edge Function với JWT của Supabase Auth. |
| NW-3 | Thanh toán số chỉ qua `BillingClient` (C-2); xác minh bằng `verify-purchase`; trạng thái entitlement do Data layer sở hữu. Không VietQR trong app. |
| NW-4 | Không đọc/hook app TikTok/Shopee/Facebook (C-4): không AccessibilityService, không MediaProjection để lấy nội dung app khác. |
| NW-5 | Lưu trữ cục bộ: Room (dữ liệu nghiệp vụ), DataStore (cấu hình nhỏ). Không lưu transcript/âm thanh (BR-004). |

## 6. Cách ghi trong SAD / T-SEQ

- Component Platform (`PLT-*`) luôn **RELATED**, mô tả: "API Android đại diện, dự án dùng `X.y`, từ API N+".
- Interface Android trong 2.4: `Origin = ANDROID`, Provider = tên component `PLT-*`, Package = package framework (`android.media`, `android.speech`, `android.os`).
- T-SEQ: hàng gọi API Android dùng `Kind=sync`/`async` đúng thực tế (callback = `async`), Note nêu luồng (`thread=Main`).
- Chữ ký không chắc → thêm `†` ở cuối chữ ký và `A-nnn` "kiểm chứng với developer.android.com".

## 7. Ba bẫy phải tránh (SRS Phụ lục E.4)

1. Tắt beep bằng `STREAM_SYSTEM` không bảo đảm → không viết như sự thật.
2. Tiếng Việt on-device không có sẵn trên mọi máy → phải có đường fallback.
3. TikTok không có API comment công khai → không thiết kế đọc comment từ TikTok; nguồn comment duy nhất là người dùng nhập thủ công / import hợp lệ (nếu SRS cho phép).
