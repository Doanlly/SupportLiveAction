# PROP-02 — Gói đề xuất sửa cổng chung SWE.2 (LD)

Ngày: 2026-12-21. Người soạn: điều phối SWE.2 (agent). Quy tắc: PD-09 (chủ dự án đưa ý tưởng, agent nghiên cứu và quyết định, một gói duyệt cả gói). Chủ dự án đã yêu cầu "gom lỗi chung thành gói đề xuất, tự trả lời câu hỏi, sửa chỗ cần sửa, đóng gói lại" (2026-12-21), nên gói này được áp dụng ngay vào cổng chung `shared_ports.md` v1.2, `SharedPorts_QA_Log.md` (A-SP-48..A-SP-64), registry và 14 SAD. Mục nào ghi "Cần chủ dự án" vẫn chờ xác nhận về tiền, chi phí cố định hoặc dữ liệu rời máy; quyết định mặc định đã chọn để SAD không bị chặn.

Nguồn bằng chứng: 28 báo cáo review trong `docs/REVIEW/` (14 static, 14 dynamic; tổng 237 finding, không có Fatal). Bảng tổng hợp theo SAD nằm ở `docs/SWE.2/QA/fix_logs/` sau khi sửa.

## 1. Chín mẫu lỗi chung và quyết định (A-SP-48..A-SP-57)

| # | Mẫu lỗi (SAD bị ảnh hưởng) | Quyết định | A-SP |
|---|---|---|---|
| 1 | Vòng phụ thuộc Hilt: `LiveEngine` ↔ GuardianEngine, TeleprompterEngine, DirectorClock, InterruptionHandler, CheckpointWriter; và vòng 7 khối qua `LiveActivityGate` (EntitlementRepository, AppSettingsStore, PersonalKeywordStore, ConsentStore, AuthRepository, TelemetryQueue, TranscriptRepository, SyncEngine, SessionRepository) — F01, F07, F08, F09, F10, F13, F14 | Một chủ ghi trạng thái: `LiveStateHolder` (module `core`, `@Singleton`, không phụ thuộc gì) cài đặt `LiveStateReader`, `LiveStateWriter`, `LiveActivityGate`. `LiveEngine` ghi qua `LiveStateWriter`; mọi engine con và mọi bên dùng `LiveActivityGate` chỉ tiêm `LiveStateReader` hoặc `LiveActivityGate`, KHÔNG tiêm `LiveEngine`. Chiều duy nhất là `LiveEngine` → engine con; engine con báo ngược lên bằng Flow (`status`, `notices`, `errors`), không gọi `LiveEngine`. | A-SP-48 |
| 2 | `ReportRepository` (core) là Consumer của cổng engine thuộc `live-engine`/`dict-store` (SP-08/09/10, `DictionaryStore.entry`), trái A-SP-26 — F11, F08, F07, F09, F12 | Báo cáo chỉ nhận dữ liệu qua `EndedHandover` (thêm `mandatoryStatus`) và qua repository của `core` (`ViolationRepository`, `MilestoneResultRepository`). Câu thay thế lưu trong `ViolationEvent.replacement` lúc ghi, nên không gọi `DictionaryStore.entry`. `MISSED` do `ReportRepository.createFor` suy ra từ `mandatoryStatus` chưa SAID (PENDING hoặc REMINDED); `GuardianEngine.disarm()` không ghi `missed` (khôi phục A-F08-130) và trở thành `suspend` để xả các lần ghi đang chờ rồi thả chỉ mục luật. | A-SP-49 |
| 3 | `ref [<Function>_INIT_SQ_001]` không giới hạn step kéo theo bước thoát (SD-G3) — hầu hết SAD | Mọi hàng `ref` tới INIT ghi giới hạn trong Note: `Step 1 only` hoặc `Steps 1 to k only` (k = số bước mở trước bước "exit sequence"). Đã chạy `tools/fix_init_ref_steps.py` cho F01, F02, F06, F12 (151 hàng); F07, F08, F09, F10, F14 có nhiều bước thoát nên agent từng SAD tự ghi theo màn tương ứng. | A-SP-50 |
| 4 | Đọc `.value` của StateFlow trước khi nạp xong; `scanText` trả rỗng khi chỉ mục chưa sẵn sàng và bên gọi coi là PASSED — F01, F02, F04, F09, F13, F14 | Cổng `AppStartGate` (core): `ready(): StateFlow<Boolean>`, `suspend await()`. `AppStartInitializer` (module `app`) chờ `awaitLoaded()` của AuthRepository, ConsentStore, EntitlementRepository, AppSettingsStore, PersonalKeywordStore (tối đa 2 giây; quá hạn thì vẫn `ready` với giá trị mặc định và ghi `TechLogStore`). Mọi nơi đóng dấu `ownerId` hoặc đọc đồng ý/gói gọi `AppStartGate.await()` trước. `PreCheckService.scanText` đổi thành `Result<List<MatchHit>>`; thất bại `IndexNotReady` sau tối đa 3 giây; bên gọi coi là "chưa kiểm", không bao giờ là sạch. | A-SP-51 |
| 5 | Đại lượng hạn mức AI có phần lẻ 0,25 lượt khai báo `Int` — F13, F03 | Đơn vị hạn mức là 1/4 lượt (quarter-turn). `QuotaDecision.remaining: Int?` tính theo đơn vị này; `UsageSummary`, `AiConfig`, `GenerationDb` và `ai_usage.units` dùng cùng đơn vị; giao diện chia 4 khi hiển thị. Số của SRS (3 lượt/tuần, 100 lượt/tháng) thành 12 và 400 đơn vị, là cấu hình, không viết cứng. | A-SP-52 |
| 6 | Màn S13 (route `plan`) không có cạnh vào — F10, F02, F03, F14, F13, F01 | Ba đường vào: (1) hàng "Gói của tôi" ở S12 (F14); (2) snackbar `free_limit_reached` và hộp "hết lượt AI" có nút "Nâng cấp" phát `Navigate("plan", null)` (F02, F03; F10 chỉ sau LIVE kết thúc, không điều hướng trong LIVE); (3) khách bấm gói thì qua `SignInGateDialog` rồi tới `plan`. Registry mục 5 thêm bảng cạnh vào. | A-SP-53 |
| 7 | Thứ tự bắt đầu/kết thúc LIVE sai và thiếu nhánh lỗi — F10, F08, F07, F09 | Bắt đầu: (1) dịch vụ nền + audio focus; (2) `GuardianEngine.arm` (thất bại = hủy bắt đầu, pha giữ PRECHECK, effect `StartFailed`); (3) `TeleprompterEngine.start` và (4) `DirectorClock.start` (thất bại = vẫn LIVE, khung đó báo "không khả dụng", ghi `TechLogStore`); (5) `AsrEngine.start`; (6) `updatePhase(LIVE)` rồi công bố pha; (7) điều hướng S10. Bước 5 thất bại thì bù trừ (disarm, stop). Kết thúc: chụp trạng thái (mandatoryStatus, sentences/blockProgress, đồng hồ) → dừng ASR → công bố ENDED → dừng engine → `disarm()` (suspend) → dựng `EndedHandover` → `ReportRepository.createFor` → `saveExecutionRate` → xóa checkpoint (A-SP-47). F09 không tự gọi lại `DirectorClock.start` khi mở S10. | A-SP-54 |
| 8 | `AsrEngine.stop()` do F07 gọi trong FALLBACK trước khi F10 ghi pha, vòng khởi động lại ASR của F10 đạp lên — F07, F10 | Chỉ F10 (`LiveEngine`, `InterruptionHandler`) được gọi `AsrEngine.start/stop`; F07 chỉ đọc `AsrEngine.state()` và phát `TeleprompterEngine.status`. Vào FALLBACK: F10 ghi pha FALLBACK trước rồi mới dừng ASR; vòng khởi động lại hủy khi pha là FALLBACK, ENDED hoặc PAUSED_MANUAL. | A-SP-55 |
| 9 | `startForeground` 3 tham số cần API 29 khi minSdk 28; `LiveForegroundService.start(): Result<Unit>` không thấy lỗi `startForeground` — F10 | Dùng `ServiceCompat.startForeground(service, id, notification, FOREGROUND_SERVICE_TYPE_MICROPHONE)`; kết quả trả qua `CompletableDeferred<Result<Unit>>` của `FgsController` (hết hạn 2 giây = thất bại); manifest khai `FOREGROUND_SERVICE_MICROPHONE` cho API 34. | A-SP-56 |

## 2. Dữ liệu người dùng và đăng nhập (A-SP-57..A-SP-64)

| Vấn đề (SAD) | Quyết định | A-SP |
|---|---|---|
| `UserTableDao` (F01) giả định 11 bảng đều có 4 cột chuẩn, ghi bảng của repository khác (F06 A-F06-114), `personal_keywords` có trong danh sách đồng bộ nhưng không bao giờ xóa cờ `dirty` | `UserTableDao` là nơi DUY NHẤT thực hiện 4 thao tác hệ thống (đổi chủ, đánh dấu đã đồng bộ, áp dữ liệu từ xa, xóa theo chủ); ghi nghiệp vụ vẫn thuộc repository chủ bảng. Mỗi bảng có `TableSpec(name, ownerCol, updatedCol, deletedCol, dirtyCol, sync)`; mọi bảng đồng bộ dùng đúng 4 cột chuẩn A-SP-20 (`panic_templates` đổi `updated_at_ms`/`deleted_at_ms` thành tên chuẩn). Bảng KHÔNG đồng bộ (`sync = false`): `personal_keywords`, `session_reports`, `violation_events`, `mandatory_events`, `milestone_results`, `live_runs`, `tech_log`. `personal_keywords` là chỉ-ở-máy (SP-15, PD-07) nhưng vẫn nằm trong xóa, xuất và đổi chủ khi người dùng chọn "Thêm" (sao lưu theo SRS LocalData UC_001, không chứa từ khóa riêng). `countDirty` chỉ đếm bảng đồng bộ. | A-SP-57 |
| Đồng bộ đang chạy ghi đè lại dòng của chủ cũ; `markSynced` xóa cờ theo id; đăng xuất xóa phiên trước, dữ liệu sau | `markSynced(table, ids, upTo)` chỉ xóa `dirty` khi `updated_at <= upTo` (giá trị đọc lúc tải lên). `SyncEngine` giữ `ownerEpoch` (tăng khi đăng nhập, đăng xuất, xóa); mỗi lượt đồng bộ chụp epoch, `applyRemote` và `markSynced` hủy nếu epoch đổi; đăng xuất/xóa hủy rồi chờ lượt đang chạy (`cancelAndJoin`) trước khi xóa. Dấu bền `wipe_pending=<ownerId>` trong DataStore: đặt cờ → hủy đồng bộ → xóa bảng (kể cả hàng `users` có email, `tech_log`, `live_runs`, `session_reports`, tệp riêng) → xóa phiên → xóa cờ; khởi động lại gặp cờ thì làm tiếp. | A-SP-58 |
| `reassignOwnerless` chuyển cả `consent_records` của khách (trái SRS AccountAuth UC_005) | `consent_records` của khách KHÔNG đổi chủ; cả "Thêm" lẫn "Không thêm" đều để các hàng đó ở lại không chủ và ẩn (SRS AccountPrivacy UC_005); quyết định của tài khoản thắng. | A-SP-59 |
| Mất `sessionId` sau đăng nhập; đăng nhập email/Google luôn về `sessions`; "Để sau"/"Đăng nhập" không trả quyền điều khiển | Kiểu mới `NavTarget(route: String, sessionId: String?)`. `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)`. `ReturnTargetStore.remember/take/clear` (core). Mọi chỗ khách bị chặn (S06, S09 lần dùng micro đầu, S12, S13) gọi `remember`; đăng nhập xong → `Navigate(target.route, target.sessionId)`, không có thì `sessions`; rời S02 mà chưa đăng nhập → `clear()`. `GateCallback` có `onSignedIn(target)` và `onDismiss()`; "Để sau" quay lại đúng nơi gọi với tư cách khách. | A-SP-60 |
| `CredentialManager.getCredential` cần Activity mà không nơi nào cung cấp | Lớp giao diện giữ Activity: ViewModel phát `UiEffect.LaunchGoogleCredential(requestId)`, Screen gọi `CredentialManager.getCredential(activity, …)` rồi gửi `GoogleCredentialReceived(idToken)` hoặc `GoogleCredentialFailed(code)`. `AuthRepository.signInWithGoogle(idToken)` không nhận Context. | A-SP-61 |
| Phiên bị kill khi LIVE không có đường khôi phục trong F02 | INIT của S03 (F02 `SetupViewModel`) gọi `suspend LiveEngine.recoverableSession(): RecoverableOffer?` và hiện "Tiếp tục phiên"; chạm vào thì `PreLiveViewModel` (F10) xin quyền micro rồi `LiveEngine.resume`; "Bỏ phiên" gọi `declineResume`. Trả lời Q-des-F10-07. | A-SP-62 |
| Hộp xác nhận bị hủy (CANCELLED) hoặc xoay màn hình để `busy` kẹt | Mọi hộp thoại làm đặt `busy` phải có sự kiện kết quả cho MỌI lối ra (xác nhận, hủy, đóng, xoay); khả năng hiển thị hộp suy ra từ `UiState.dialog` (sống sót khi xoay), effect chỉ dùng cho điều hướng và snackbar. `GateDialogCallback.onResult(CANCELLED)` được F10 `PreLiveViewModel.onGateDialogResult` xử lý và gỡ `busy`. | A-SP-63 |
| Mẫu SQL/đường đi lặp: bảng `ViolationEvent` thiếu `replacement`; `EndedHandover` thiếu `mandatoryStatus`; hai kiểu `NavTarget`, `RecoverableOffer` | Đã thêm vào mục "Shared data types" của `shared_ports.md` v1.2. | A-SP-64 |

## 3. Thay đổi cổng (đã ghi vào `shared_ports.md` v1.2, mục 5)

- SP-02: nhà cung cấp `LiveActivityGate.isLive()` là `LiveStateHolder`, không còn là `LiveEngine`. Hàng mới SP-28 (`LiveStateReader.state()`, `LiveStateReader.isLive()`, `LiveStateWriter.publish(state)`).
- SP-08: `suspend GuardianEngine.disarm(): Unit`.
- SP-12: `suspend PreCheckService.scanText(sessionId: String, text: String): Result<List<MatchHit>>`.
- SP-13/14/15: `awaitLoaded()` cho `EntitlementRepository`, `AuthRepository`, `ConsentStore`, `PersonalKeywordStore`; SP-29 `AppStartGate`.
- SP-20: `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)`; SP-30 `ReturnTargetStore`.
- SP-31: `LiveEngine.recoverableSession()` (đã có trong F10, nay là cổng chung cho F02).
- Kiểu: `NavTarget`, `RecoverableOffer`, `EndedHandover.mandatoryStatus`, `ViolationEvent.replacement`, `QuotaDecision.remaining` (đơn vị 1/4 lượt).

## 4. Trả lời các câu hỏi của chủ dự án (PD-09, "tự trả lời")

Quy ước: **Quyết định mặc định** có hiệu lực ngay trong SAD; mục có nhãn **Cần chủ dự án** vẫn cần bạn xác nhận khi phát hành (tiền, chi phí cố định, dữ liệu rời máy). Các mục không nhãn đã đóng.

| Câu hỏi | Trả lời | Nhãn |
|---|---|---|
| Q-spec-F13-09 mã sản phẩm Play, số tiền | Mã: `ld_pro_monthly` (base plan `monthly`) và `ld_pro_yearly` (base plan `yearly`), hằng số trong `BillingConfig`. Số tiền KHÔNG ghi trong mã: `PRICE_X1` (tháng) và `PRICE_X2` (năm) lấy từ `ProductDetails` lúc chạy (Play trả giá đã địa phương hóa). Số tiền thật đặt ở Play Console. | Cần chủ dự án (số tiền) |
| Q-beh-F13-18 máy chủ từ chối token thì Google tự hoàn tiền sau khoảng 3 ngày | Chấp nhận. Giao diện báo "Đang xác minh", thử lại 3 lần (30 giây, 5 phút, lần mở app kế), sau đó báo lỗi kèm liên hệ; không cấp Pro khi chưa xác minh. | — |
| Q-beh-F13-20 chỉnh đồng hồ máy để kéo dài cache 7 ngày | Dùng `elapsedRealtime` cộng mốc `verifiedAtMs`; nếu đồng hồ treo tường lùi hơn 5 phút so với mốc đã lưu thì coi cache hết hạn. Rủi ro còn lại ghi nhận (RK hoãn theo PD-08). | — |
| Q-spec-F03-13 nhà cung cấp AI, model, giá, khóa | Edge Function `generate-script` có lớp `AiProvider` (đổi nhà cung cấp không đổi hợp đồng). Mặc định: model nhanh có gói miễn phí của Google Gemini, tên model đặt trong biến môi trường `AI_MODEL` của Supabase (không đặt trong APK), khóa là Supabase secret (C-1). Ngân sách bị chặn bởi hạn mức đơn vị 1/4 lượt (A-SP-52). Chưa kiểm hạn mức miễn phí hiện hành. | Cần chủ dự án (chi phí, gửi chữ ra ngoài) |
| Q-spec-F09-14 nội dung 6 mẫu panic hệ thống | Agent F09 viết 6 câu tiếng Việt trung tính, mỗi câu ≤ 80 ký tự, đã qua quét từ điển (không chứa từ cấm), nằm trong dữ liệu hạt `panic_templates` của hệ thống; người dùng sửa được bản của mình. | — |
| Q-spec-F09-17 gửi telemetry `milestone_done` | Không gửi (PD-07, tối thiểu dữ liệu). | — |
| Q-if-F01-01 bảng nhận telemetry | Bảng Postgres `telemetry_events(day, name, dict_version, asr_engine, n)` trong chính Supabase của dự án, chỉ INSERT qua Edge Function, RLS chặn đọc từ app, không có `owner_id`. | Cần chủ dự án (dữ liệu rời máy) |
| Q-spec-F01-24 ai bảo đảm xóa dữ liệu còn lại trong 30 ngày | `delete-account` xóa ngay người dùng Auth và hàng của người đó; lịch `pg_cron` hằng ngày quét phần còn sót. Chủ dự án chỉ cần kiểm thời hạn lưu bản sao lưu của Supabase. | — |
| Q-spec-F01-25 kích thước lô và thời hạn lưu telemetry | Lô 50 sự kiện hoặc 24 giờ (cái nào đến trước); máy chủ giữ 90 ngày. | — |
| Q-des-F01-11 "Dọn báo cáo" có xóa `session_reports` | Có, kèm `ReportRepository.purgeViolationSnapshots`. | — |
| Q-beh-F01-26 tệp sao lưu có sự kiện từ khóa riêng | Không: sự kiện có `source = PERSONAL` bị loại khỏi tệp sao lưu; từ khóa riêng (`personal_keywords`) không nằm trong tệp sao lưu (theo SRS LocalData UC_001). | — |
| Q-spec-F10-18, Q-spec-F10-21 ASR mặc định và cách cài model | Mặc định Sherpa-ONNX (streaming, tiếng Việt, chạy tại máy); `SpeechRecognizer` trên máy làm phương án chọn được. Tệp model tải một lần qua Wi-Fi lúc thiết lập, kiểm sha256, lưu ở thư mục riêng của app; cổng bắt đầu từ chối nếu chưa có model. Chưa đo RAM và độ trễ. | Cần chủ dự án (nơi lưu tệp model, dung lượng) |
| Q-spec-F10-22, Q-spec-F11-17 chữ giao diện chưa có trong SRS | Agent từng SAD viết chữ tiếng Việt ngắn, ghi khóa chuỗi và chuyển vào QA như đề xuất; không chặn. | — |
| Q-spec-F04-16 cổng ở S07 hay S08 | Giữ A-SP-12/A-SP-43 (S08). SRS không sửa; ghi "SRS-CR-01" trong status để chủ dự án quyết nếu muốn đổi SRS. | — |
| Q-spec-F01-27 `violation_events` tải lên hay không | Giữ A-SP-40 (chỉ ở máy). SRS không sửa; ghi "SRS-CR-02". | — |
| Q-spec-F02-20 BR-003 30 phút của F09 so với F02 | Giới hạn 30 phút của gói Free chỉ áp lúc LIVE (`liveLimitMinutes`); F02 chỉ cảnh báo khi `plannedMinutes` > 30 với Free, không chặn. | — |
| A-027 telemetry khi là khách | Telemetry cần đồng ý (c) cho mọi người dùng; khách có thể bật, sự kiện không gắn tài khoản. | — |

Các câu Q-des/Q-if/Q-spec/Q-beh còn lại của từng SAD: agent sửa SAD chọn phương án khuyến nghị theo cùng nguyên tắc (PD-09), ghi `A-Fnn-2nn` và đóng dòng QA bằng ghi chú "2026-12-21: quyết định theo PD-09". Câu nào chạm vào tiền, chi phí cố định, dữ liệu rời máy, hoặc đổi ràng buộc cứng thì giữ trạng thái chờ xác nhận và liệt kê trong báo cáo.

## 5. Phạm vi sửa từng SAD

- Mức Serious: sửa hết (hoặc ghi lý do không sửa, ví dụ cần đổi SRS).
- Medium kiểu Defect và Confirm: sửa. Medium kiểu Request và Question: quyết định rồi sửa nếu trực tiếp, nếu không thì ghi `A-Fnn-2nn`.
- Cosmetic: sửa nếu rẻ.
- Chỉ sửa phía SAD của mình theo cổng v1.2; không sửa SRS; không sửa SAD khác.
- Mỗi SAD ghi `QA/fix_logs/<Function>_FIX_LOG.md` (finding → Đã sửa / Đã quyết / Chưa sửa + lý do).

## 6. Giới hạn trung thực

- Các quyết định chưa được thử bằng mã Kotlin; Hilt, Room, WorkManager, Credential Manager, Compose chưa biên dịch.
- Số liệu thời gian (2 giây, 3 giây, 5 giây) là ngân sách thiết kế, chưa đo.
- Gemini (hạn mức miễn phí, tên model) và Sherpa-ONNX (kích thước model tiếng Việt, RAM) chưa được kiểm tra trên nguồn chính thức trong lần này.
- Các điểm cần xác nhận của tác giả (cài đặt thật của `Mutex`, `Channel`, Credential Manager) còn mở ở từng SAD.
