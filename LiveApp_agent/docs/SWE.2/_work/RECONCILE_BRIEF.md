# RECONCILE_BRIEF: đối chiếu liên-SAD sau đợt sửa PROP-02 (2026-12-24)

Cả 14 SAD đã sửa xong theo FIX_BRIEF.md và đang đạt `check_sad` + `verify_sequence --strict`. Việc còn lại là các chỗ lệch giữa các SAD mà mỗi agent một-Function không được phép sửa.

## 0. Quy tắc
- Được sửa: mọi `LD_SWE2_SAD_*.md`, QA Log, `_work/registry_additions/`, `QA/fix_logs/` trong `docs/SWE.2`, `_work/shared_ports.md`, `_work/component_registry.md`, `QA/SharedPorts_QA_Log.md`. Không sửa `docs/SWE.1`, `docs/REVIEW`, công cụ.
- Hard rules, cách dùng writer và lệnh tự kiểm: theo FIX_BRIEF.md. Output chỉ văn bản. Không gửi gì cho ai.
- Kiểm trên đĩa trước khi sửa: một số mục có thể đã đúng sẵn, khi đó ghi "đã đúng".
- SAD nào sửa: lên 1.0.4, thêm Record of change "24-Dec-2026 cross-SAD reconciliation", cập nhật 2.4.2/TOC khi cần, ghi thêm một mục vào FIX_LOG của nó.
- Không thêm chuỗi, hành vi hay giá mới ngoài các quyết định dưới đây. Chỗ khác SRS thì ghi một dòng đề nghị đổi SRS (Q-spec, `Open`) trong QA Log của Function đó.

## 1. Quyết định điều phối (chủ dự án giao agent quyết, PD-09). Ghi vào SharedPorts_QA_Log, cùng định dạng và trạng thái với A-SP-48..64.
- A-SP-65: hạn mức AI lưu phía server ở `ai_usage.units` (đơn vị 1/4 lượt, theo A-F03-207). Client đọc cột này, KHÔNG nhân 4; S13 chia 4 khi hiển thị. `usage_quotas.ai_scripts_used` không còn được ghi.
- A-SP-66: `Platform`, `SessionType`, `Plan` thuộc package `app.livedirector.matcher.model` (A-F05-200). Kiểm chiều phụ thuộc module trong registry: không được tạo vòng.
- A-SP-67: Data gọi Domain cùng module: được gọi trực tiếp kiểu và hàm Domain thuần (không trạng thái, không side effect); còn lại qua interface khai ở Domain, hiện thực ở Data.
- A-SP-68: S03 có mục "Lịch sử" trên thanh trên cùng, điều hướng tới route `report` không `sessionId`. Kiểm SRS F02/F11 và SAD F11 trước; nếu SRS đã đặt lối vào ở chỗ khác thì theo SRS và ghi lại. Nếu SRS không nói: thêm vào SAD F02 và ghi đề nghị đổi SRS.
- A-SP-69: sau đăng nhập, nếu route đích đã có trong back stack thì `popBackStack` về đó (giữ trạng thái màn), nếu không thì navigate mới. Cập nhật nhiệm vụ AppNavHost trong registry §5 và SAD F01.
- A-SP-70: `NetworkMonitor.isOnline(): StateFlow<Boolean>` có giá trị đầu đọc đồng bộ từ ConnectivityManager khi khởi tạo.
- A-SP-71: cửa sổ khớp câu bắt buộc: xem SRS F05/F08 và SAD F05 hiện thiết kế gì. Nếu câu bắt buộc nhiều câu trong cùng một block đã khớp được thì chỉ ghi lại; nếu không thì quyết cửa sổ tối đa bằng độ dài cụm bắt buộc, không vượt ranh giới block, và cập nhật SAD F05.

## 2. Việc theo tệp
- F01 AccountPrivacy: bảng TableSpec ghi function chủ của `timeline_items` là F06 (không phải F09); thêm bảng server `ai_usage` vào danh sách RLS và xóa tài khoản (ghi đề nghị đổi SRS vì SRS đếm 13 bảng); dòng còn ghi `host(returnRoute, callback)` đổi theo A-SP-60; `MyDataViewModel -> LocalDataManager` và `AccountViewModel -> ExternalLauncher` là ngoại lệ lớp được chấp nhận, ghi rõ; A-SP-69.
- F02 SessionSetup: `ScriptEditorScreen` gọi `PreCheckPanel.markTransformation(blockId)` chỉ khi text ô soạn bằng text đã lưu (đúng chữ ký trong SAD F04); xử lý `Result` của `scanText` (lỗi thì hiện "chưa kiểm", không bao giờ "sạch"); "Shared types used" thêm `SessionConfig.sponsored`; A-SP-66; A-SP-68; bảng chuyển pha của `SessionRepository` thêm PAUSED_MANUAL -> PAUSED_INTERRUPTED.
- F03 ScriptAI: tham chiếu tệp vector dùng chung `matcher_vectors.json` của module `matcher` (chủ là F05, A-F05-203).
- F05 TextMatcher: A-SP-71; kiểm nêu rõ F05 là chủ bộ vector Kotlin/TypeScript.
- F06 TimelinePlanner: xác nhận `OpenGateDialog`/`GateOverrideConfirmed` chỉ còn ở Record of change.
- F08 LiveGuardian: 2.3 hàng 1 (khoảng dòng 410) arm Guardian trước khi vào LIVE (A-SP-54), không phải "when the session enters LIVE".
- F09 LiveDirectorClock: theo yêu cầu F11, `stop` chỉ trả về sau khi ghi xong kết quả mốc (kiểm chữ ký `stop` trong shared_ports; chờ tối đa có giới hạn, ghi giả định); package của `CMP-UI-CLK-COMPOSE` là `app.livedirector.ui.live.panic.domain`.
- F10 LiveSessionLifecycle: 2.4 hàng saveExecutionRate (#28) thêm `ReportViewModel` (module `ui`) là bên gọi (A-SP-27, phát hiện Serious của F11).
- F11 PostLiveReport: nguồn đọc có `TimelineRepository` (tính Execution Rate); A-SP-68.
- F12 DictionarySync: consumer của `DictionaryStore.snapshot` thêm F06 (`TemplateFramePlanner`, `RepeatMilestoneService`) và `RuleIndexHolder` thay `PreCheckService`; `DictServerDb.latestVersion` và `effectiveContent` thêm consumer `generate-script`; dòng từ điển nền chứa câu công khai hợp tác quảng cáo có `session_types` = review (A-F05-211, việc dữ liệu).
- F13 BillingEntitlement: A-SP-65 (`BillingApiClient.readUsage` và mọi chỗ nói `ai_scripts_used` x4; F03 gợi ý các dòng 128, 142, 168, 381, 385, 437, 546, 589, 606, 631, 1812-1936 và A-F13-113/203/207); A-SP-66; consumer `RuleIndexHolder` của `EntitlementRepository`.
- F14 AppSettings: consumer `RuleIndexHolder` của `PersonalKeywordStore` thay `PreCheckService`.
- shared_ports.md: A-SP-65..71; SP-02 và SP-28 bỏ consumer `PreCheckService`; nguồn đọc báo cáo (A-SP-49) thêm `TimelineRepository`; rà cột Consumers của SP-01/02/07/14/21/26/30/31 theo SAD thực tế; thêm `ClockState.unavailable` và consumer `LocalDataManager` của `requestSync` nếu các SAD đang dùng.
- component_registry.md: đăng ký `CMP-LIVE-LSL-FGSCTL`; gộp trùng `CMP-LIVE-LSL-CKPTW`; sửa mô tả `CMP-DICT`, `CMP-CORE-PKW`, `CMP-LIVE-ENGINE` cho khớp A-SP-06/48.

## 3. Kiểm cuối
Chạy lệnh ở FIX_BRIEF.md cho mọi SAD đã sửa (14 SAD nếu shared_ports đổi chữ ký). Kết quả phải 0 lỗi 0 cảnh báo, PASS, không sequence chờ. Xóa thư mục tạm của mình trong `_work/_tmp/`, không để `__pycache__` (dùng `py -3 -B`).

## 4. Báo cáo cuối
Ngắn: từng mục ở §2 là "đã sửa" / "đã đúng" / "chưa sửa + lý do"; kết quả kiểm; đề nghị đổi SRS mới; điều gì cần chủ dự án xác nhận.
