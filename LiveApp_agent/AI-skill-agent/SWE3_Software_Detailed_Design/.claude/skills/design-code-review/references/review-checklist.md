# Review Checklist (chuẩn hoá — mode `code`)

> **Tài liệu tự chứa** — checklist review code Kotlin của LiveApp (`LD`). Rule ID tham chiếu
> `kotlin-coding-rules.md` (KT-xx) và `android-architecture-rules.md` (AR-xx) trong cùng thư mục.
> Hai cột: **Severity** (khi NG: Critical/Major/Minor) và **Kiểm** — `AUTO` (agent kiểm được trên artifact) /
> `MANUAL` (cần người/tool ngoài môi trường agent — KHÔNG được tự đánh OK, phải đưa vào mục MANUAL handover).

Trạng thái mỗi item: `OK` / `NG` / `N-A` (không áp dụng, kèm lý do) / `MANUAL` (bàn giao người kiểm).
Item AUTO phải kèm evidence (`file:line` / lệnh đã chạy).

## 1. General

| # | Item | Severity | Kiểm | Hướng dẫn kiểm |
|---|---|---|---|---|
| 1.1 | Dùng đúng nhánh/baseline của repo app (nếu có git) | Major | MANUAL | Ghi nhận nhánh/commit hiện tại vào report, người review xác nhận |
| 1.2 | (Bỏ — mặc định không build; chỉ kiểm source map đúng SDD. Giữ số để không lệch tham chiếu) | - | N-A | Luôn N-A, trừ khi PHASE_D đã chạy bước build tùy chọn: ghi kết quả `compileDebugKotlin` |
| 1.3 | Đã chạy detekt + ktlint + Android Lint, fix hết warning | Major | MANUAL | Ngoài môi trường agent (hoặc chưa có Gradle wrapper) — bàn giao; nếu chạy được thì đính kèm kết quả và đánh AUTO |
| 1.4 | Tuân thủ `kotlin-coding-rules.md` | Major | AUTO | Spot-check bảng Rule coverage (`code-trace-rules.md` §7) + `validate_phase_d.py` |
| 1.5 | Có KDoc: top-level class/interface/object, hàm public, logic phức tạp, case đặc biệt | Major | AUTO | KT-43; logic phức tạp không comment → NG |
| 1.6 | Comment/KDoc chính xác, không lệch code | Major | AUTO | So KDoc với body thực tế (semantic trace Bước 3) |
| 1.7 | Dùng 4 space, không tab, ≤120 cột | Minor | AUTO | KT-01; validator FAIL tab, WARN >120 |
| 1.8 | CẤM refactor/reformat code cũ đã merge — chỉ sửa trong scope finding đã approve | Critical | AUTO | Diff với baseline (`--compare-backup`): thay đổi ngoài scope → NG |

## 2. Traceability

| # | Item | Severity | Kiểm | Hướng dẫn kiểm |
|---|---|---|---|---|
| 2.1 | Mọi class/property/hàm được implement ĐÚNG theo design | Critical | AUTO | `validate_phase_d.py` (Unit ID/Method ID 2 chiều, KT-44) + semantic trace 100% Method ID |
| 2.2 | Code khác design vì lý do hợp lệ → SDD đã cập nhật tương ứng | Critical | AUTO | Mọi DEVIATION phải có SDD change (Record of Change §1) — không có → NG |
| 2.3 | Mọi quyết định thiết kế tự đặt (không có spec khách hàng) có `A-nnn` trong QA Log | Major | AUTO | Đối chiếu QA Log với phần NEW của SDD/code |

## 3. Source Code

| # | Item | Severity | Kiểm | Hướng dẫn kiểm |
|---|---|---|---|---|
| 3.1 | Package đúng `app.livedirector.<module>.<layer>` và khớp thư mục | Major | AUTO | KT-03; validator |
| 3.2 | Class/hàm/biến đơn trách nhiệm | Major | AUTO | Theo §2.2 responsibility + §3.x.1 |
| 3.3 | Không logic trùng lặp | Major | AUTO | Trùng do §6.2 quy định (2 method giống nhau trong design) → finding thuộc DD |
| 3.4 | Util/helper không chứa business logic | Major | AUTO | KT-45, AR-02: util/helper chỉ hàm thuần, không state nghiệp vụ |
| 3.5 | Không hard-code giá trị miền (ngưỡng, cửa sổ thời gian, từ khóa) và không secret/endpoint AI | Critical | AUTO | KT-07/KT-40; hằng từ §5/resource/config |
| 3.6 | Log cho case bất thường/hiếm qua `AppLogger` | Minor | AUTO | KT-38; nhánh error/exception có log theo `logging-rules.md` |
| 3.7 | Init/teardown tài nguyên đúng thời điểm (AudioRecord, FGS, scope) | Major | AUTO | KT-19/AR-12 + §3.x.4 |
| 3.8 | Xử lý lỗi khi gọi external interface (Result sealed / catch cụ thể) | Critical | AUTO | KT-15/KT-16/KT-17; khớp error flow §4 |
| 3.9 | Callback/listener bọc `callbackFlow` có `awaitClose { unregister }`; không rò listener | Critical | AUTO | KT-25; validator FAIL thiếu `awaitClose` |
| 3.10 | Không `!!`; không lateinit state nghiệp vụ | Critical | AUTO | KT-09/KT-12; grep `!!` |
| 3.11 | Không giữ static/Singleton reference tới Context/Activity/View/Composable state | Critical | AUTO | KT-13/KT-33; grep `companion object` giữ Context |
| 3.12 | `override` đúng; sealed `when` exhaustive không `else` che | Minor | AUTO | KT-11; đọc code |
| 3.13 | Không `GlobalScope`/`runBlocking`/`Thread.sleep`; dispatcher inject | Critical | AUTO | KT-19/20/22; validator |
| 3.14 | Không branch/statement thừa (dead code) | Major | AUTO | Trùng Trace-Excess; KT-08 |
| 3.15 | Tần suất log hợp lý, không log trong vòng lặp/partial ASR | Minor | AUTO | KT-38; validator WARN log trong loop |
| 3.16 | Compose: Screen stateless, không UseCase/Repository, collect đúng cách, effect đúng chỗ | Major | AUTO | KT-27..KT-31; không có Screen → N-A |
| 3.17 | Layer đúng: domain không import android/data/ui; ViewModel không gọi Repository/DataSource | Critical | AUTO | AR-01/AR-04/AR-05; validator import |
| 3.18 | Luồng thời gian thực có backpressure + không blocking trên đường Matcher | Major | AUTO | KT-26/AR-10; không có luồng thời gian thực → N-A |

## 4. Security & Privacy

| # | Item | Severity | Kiểm | Hướng dẫn kiểm |
|---|---|---|---|---|
| 4.1 | KHÔNG lưu âm thanh (không MediaRecorder, không ghi PCM/WAV ra file/DB/log/cloud) | Critical | AUTO | KT-41 (BR-004, C-1); validator FAIL MediaRecorder, WARN AudioRecord+file |
| 4.2 | KHÔNG log transcript / văn bản người dùng nói / token / ID người dùng | Critical | AUTO | KT-39; grep call site log, đối chiếu §5 |
| 4.3 | KHÔNG secret/API key AI/service-role key/URL nhà cung cấp AI trong source/APK; AI chỉ qua Edge Function đã khai | Critical | AUTO | KT-40/AR-14; validator FAIL pattern |
| 4.4 | Room/Supabase: Entity/Dao chỉ ở `data/local`; DTO có schema tường minh; truy cập ngoài main thread | Major | AUTO | KT-35/36, AR-15 |
| 4.5 | FGS microphone: chỉ start khi tiền cảnh, đúng `foregroundServiceType`, quyền khai đúng; không start từ nền | Critical | AUTO | KT-34, AR-09..AR-12; không có FGS → N-A |
| 4.6 | Thanh toán số chỉ Play Billing; không đọc dữ liệu từ app khác (TikTok/Shopee/Facebook) | Critical | AUTO | KT-42; grep |
| 4.7 | Input từ ngoài (Intent extra, deep link, JSON Edge Function) được validate trước khi dùng | Major | AUTO | AR-15, KT-15 |
| 4.8 | Không bịa chính sách/pháp lý trong hằng số, thông điệp, từ khóa | Critical | AUTO | Đối chiếu SRS/QA Log (`T.B.D` cho PO quyết) |

## 5. Third-party & Build

| # | Item | Severity | Kiểm | Hướng dẫn kiểm |
|---|---|---|---|---|
| 5.1 | Thư viện bên thứ ba được product owner chấp nhận | Major | MANUAL | Agent liệt kê mọi dependency mới (build.gradle.kts / version catalog) — owner xác nhận |
| 5.2 | License của thư viện đã kiểm tra, tương thích | Major | MANUAL | Agent liệt kê license nếu metadata có; kết luận là của người review |
| 5.3 | Version catalog / dependency phù hợp ranh giới module (AR §3) | Minor | AUTO | `build.gradle.kts` của module không phụ thuộc module cấm |
