# ADAPTATION_MAP — Từ agent nguồn (dự án khác, lĩnh vực ô tô) sang LiveApp (app cá nhân)

> Dùng khi chỉnh một skill: gặp khái niệm ở cột trái thì thay/bỏ theo cột phải. Bảng này **cố ý không nêu tên riêng** của khách hàng, mã dự án, package, tên file hay tên thành phần của dự án nguồn (chủ dự án yêu cầu xóa hết dữ liệu liên quan tới app gốc). Mọi chỗ còn sót khái niệm cột trái trong skill đã chỉnh = lỗi.

## 1. Bảng ánh xạ

| Loại khái niệm ở agent nguồn | LiveApp |
|---|---|
| Tên khách hàng/OEM, tên dự án và mã dự án nguồn, package vendor | Không có khách hàng. Mã dự án `LD`; package `app.livedirector.*` |
| Tiền tố tên file tài liệu theo mã dự án nguồn | `LD_SWE1_` / `LD_SWE2_SAD_` / `LD_SWE3_SDD_` / `LD_SWE4_` |
| Tài liệu yêu cầu cấp hệ thống của khách (đầu vào SWE.1), ID trace của khách, cột "system reference" | SRS nguồn v1.0 của app: ID `FR-/NFR-/BR-/AC-/BG-/RK-/C-/A-`; cột đổi tên thành **"Source reference"** |
| Operation-spec dạng Excel, screen-transition dạng sơ đồ/JSON, danh sách màn hình và message do khách cấp | Danh sách màn hình S01–S14 (SRS §5.1) + **spec màn hình do agent tự thiết kế** (bảng T-FLOW + bảng thành phần UI) |
| FW Interface Spec, file định nghĩa giao diện nền tảng ô tô (AIDL) | Interface do agent tự thiết kế: Kotlin `interface`, hợp đồng REST của Edge Function (JSON), API Android framework thật (`AudioRecord`, `SpeechRecognizer`, `AudioManager`, `BillingClient`, `ForegroundService`…) |
| Kho mã/nhánh/tag của khách, script tải interface từ kho đó, đường dẫn máy chủ git nội bộ | Không dùng |
| Bảng ánh xạ App–FW, Overall SAD, quy tắc đặt tên feature của khách | `docs/SWE.2/_work/` do agent tạo: bảng Function ID/Name, Component ID registry |
| Service/App/Manager đặc thù ô tô và Component ID tương ứng | Component của LiveApp: `CMP-UI`, `CMP-LIVE`, `CMP-ASR`, `CMP-MATCH`, `CMP-DICT`, `CMP-SYNC`, `CMP-BILL`, `CMP-CORE`, backend `CMP-EF-GEN`, `CMP-EF-VERIFY`, `CMP-EF-RTDN`, `CMP-EF-DICT`; ngoài hệ thống `EXT-SUPABASE`, `EXT-PLAY`, `EXT-AI` |
| Tài liệu ràng buộc AOSP/API xe | Ràng buộc Android API: FGS type microphone, quy tắc FGS Android 14, audio focus, giới hạn khởi động nền; tham chiếu `developer.android.com` |
| Công cụ định nghĩa/đọc quyền của dịch vụ xe | Quyền Android thật: `RECORD_AUDIO`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE`, `POST_NOTIFICATIONS`, `INTERNET`, `WAKE_LOCK`, `VIBRATE`, `BLUETOOTH_CONNECT` — khai báo trong SAD, đối chiếu manifest |
| Chính sách giao tiếp giữa các dịch vụ xe | Chính sách giao tiếp giữa module LiveApp: `ui → presentation(ViewModel) → domain(UseCase) ← data(Repository)`; `live-engine` ↔ `asr` ↔ `matcher` qua interface + Flow; không module nào gọi ngược lên `ui` |
| Java, bộ rule bảo mật/coding của khách, công cụ phân tích tĩnh của khách | **Kotlin**; Kotlin Coding Conventions + Android Architecture guide + detekt/ktlint/Android Lint; bộ rule rút gọn viết mới trong `references/kotlin-coding-rules.md` |
| Thư viện nền/UI riêng của khách, lớp thông điệp riêng | Không có thư viện vendor: Jetpack `ViewModel`, Hilt, Compose Material3, `SnackbarHost`/dialog chuẩn; chuỗi trong `strings.xml` |
| Khái niệm riêng của xe (hạn chế khi lái, ACC, phím vật lý trên xe, màn hình Home của xe) | Không áp dụng. Tương đương LiveApp: gián đoạn (cuộc gọi, mất audio focus), OEM kill, nhiệt độ/pin, quyền micro |
| View/XML layout, Fragment, `LiveData`, sự kiện điều hướng kiểu cũ | Composable + `UiState` (StateFlow) / `UiEvent` (UI→VM) / `UiEffect` (VM→UI một lần), Navigation Compose |
| Screen Generator nguồn: spec UI theo thiết kế khách, Excel đặc tả thao tác, thư viện UI chung của khách | Compose screens sinh từ SRS §5 (S01–S14) + token thiết kế SRS §6 (Pure Black `#000000`, nhấn `#FBBF24`, nguy hiểm `#DC2626`, info `#60A5FA`, đã đọc `#6B7280`; Be Vietnam Pro; vùng chạm ≥64dp trong Live) |
| JUnit4, Mockito/PowerMock, JaCoCo | JUnit5, MockK, Turbine, Robolectric, Compose UI Test, Kover |
| Tài liệu tiếng Anh/Nhật | Tiếng Việt (ID/keyword/identifier tiếng Anh) |

## 2. Quy trình sửa skill (cho agent con)

1. Đọc `LIVEAPP_PROFILE.md`, `TEXT_ONLY_OUTPUT_POLICY.md`, file này.
2. Giữ **cấu trúc & state machine của skill gốc** (phase, HITL checkpoint, validator, ID rule) — chỉ thay nội dung miền (domain) và đầu vào/ra.
3. Với mỗi bước gốc "chờ người dùng cung cấp spec/interface/thư viện" → đổi thành "agent tự thiết kế + ghi ASSUMPTION vào QA Log" (LIVEAPP_PROFILE §6).
4. Với mỗi bước sinh/render diagram → áp `TEXT_ONLY_OUTPUT_POLICY` (giữ phương pháp, đổi kết xuất; phần hướng dẫn `.puml` chỉ còn lại dưới nhãn `[DORMANT: DIAGRAM_MODE=puml]`, ví dụ trung tính theo LiveApp).
5. Script Python: chạy được trên Windows, không phụ thuộc mạng/kho git nội bộ/plantuml ở chế độ `text`; **XÓA HẲN** script/rule/ví dụ/dữ liệu chỉ phục vụ app gốc (ô tô) — yêu cầu của chủ dự án: không lưu trữ lại. Báo cáo chỉ ghi số lượng và loại đã xóa, **không chép lại tên riêng** của dự án gốc.
6. Cập nhật `README.md` + `CLAUDE.md` của thư mục agent cho đúng (bảng skill, đường dẫn, ví dụ LiveApp). Không để lại ví dụ ô tô — thay bằng ví dụ LiveApp (Guardian, Teleprompter, ScriptAI, Timeline…).
7. Tự kiểm: tìm trong thư mục agent mọi tên khách hàng/mã dự án/package/tên thành phần ô tô mà bạn biết từ bản nguồn; không được còn sót chỗ nào (kể cả trong báo cáo).
