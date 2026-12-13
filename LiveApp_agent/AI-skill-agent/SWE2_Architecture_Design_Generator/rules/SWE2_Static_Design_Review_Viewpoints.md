# SWE.2 Static Design Review Viewpoints (LiveApp)

- **Phạm vi:** static design của `LD_SWE2_SAD_<Function>.md` — 2.1 Component Model (T-CMP), 2.2, 2.3, 2.4. Section 3.1 (ma trận) chỉ là dữ liệu vào: block nào dùng cho việc gì.
- **Ba nhóm:** **A. Block** (đủ chưa, đúng nhiệm vụ chưa) · **B. Quan hệ** (đúng chưa, tuân phân tầng chưa) · **C. Interface** (2.4 so với registry interface do SAD tự thiết kế + API Android thật).
- **Không có nguồn ngoài** (không spec khách hàng, source FW, interface baseline). "Chuẩn độc lập" của reviewer: SRS (`docs/SWE.1/`), `_COMMON/LIVEAPP_PROFILE.md`, `docs/SWE.2/_work/component_registry.md`, QA Log `docs/SWE.2/QA/<Function>_QA_Log.md` (mục Assumptions `A-nnn`), `rules/sad-text-format.md`, API Android công khai (developer.android.com — kiến thức đã biết, không tra mạng; không chắc → `Confirm` / "Không kiểm tra được").
- **"Cách làm"** là quan điểm và bước tư duy của reviewer, không quy định tool. Dữ liệu trung gian (cuối file) dùng lại cho `rules/SWE2_Dynamic_Design_Review_Viewpoints.md`.

---

## Quyết định đã chốt (áp dụng như luật, không đặt câu hỏi lại)

| # | Quyết định |
|---|---|
| D1 | **Domain / Matcher là Kotlin thuần**: không import `android.*`, Compose, Room, Hilt-Android. Nhu cầu platform đi qua **port do Domain sở hữu** (vd `AlertSink`), Data triển khai. |
| D2 | **`UI → Presentation → Domain ← Data`.** Không module / layer nào gọi ngược lên `ui`; Platform / External chỉ trả về qua callback hoặc Flow. |
| D3 | Chỉ component **Data của `sync` / `billing`** (client của `generate-script`, `verify-purchase`, `dict-delta`) gọi Edge Function qua HTTPS. **AI chỉ nằm trong Edge Function**, không API key AI trong APK (C-1). `rtdn-webhook` do EXT-PLAY gọi. |
| D4 | **Live Mode offline**: đường LIVE (CMP-LIVE, CMP-ASR, CMP-MATCH, CMP-DICT đọc Room) không quan hệ với Backend / External qua mạng. Partial ASR → alert ≤ 300 ms p95 (NFR-PERF-001). |
| D5 | **FGS `microphone` chỉ start khi app ở tiền cảnh** (C-3): trigger là thao tác người dùng / Activity visible, không phải receiver, worker, alarm ở nền. |
| D6 | **BR-004**: không lưu âm thanh dưới mọi hình thức; không lưu / gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b). Log vi phạm chỉ gồm keyword, thời điểm, mức độ. |
| D7 | **Chỉ Play Billing** (C-2): `BillingClient` ở CMP-BILL, xác minh bằng `verify-purchase`, trạng thái bằng RTDN. Không VietQR / cổng khác trong app. |
| D8 | Block **Platform (`PLT-*`) luôn RELATED**, không bao giờ MAIN. UI / Domain dùng Platform qua Data adapter (ngoại lệ: API gắn UI — window flag, permission launcher, Intent hệ thống). |
| D9 | Sự kiện / luồng dữ liệu dùng `Flow` / `SharedFlow` / `StateFlow` / `Channel` (Source = bên phát). `get…()` chỉ cho dữ liệu tĩnh / snapshot; không polling thay cho event. |
| D10 | **Không đọc dữ liệu từ TikTok / Shopee / Facebook** (C-4): không comment, đơn hàng, màn hình hay thông báo của app khác (kể cả AccessibilityService, MediaProjection, NotificationListener). |

**"KHÔNG mặc định là đúng" (SRS Phụ lục E.4)** — thiết kế giả định bất kỳ điều sau mà không có ASSUMPTION + phương án dự phòng là `Defect`: (1) tắt beep bằng `STREAM_SYSTEM`; (2) tiếng Việt on-device có sẵn trên mọi máy (cần đường FALLBACK, trạng thái `FALLBACK`); (3) có API comment của TikTok; (4) dùng VietQR trong app.

**Bằng chứng hợp lệ:** SRS (UC / Scenario ID, `FR-/NFR-/BR-/C-`), vị trí trong SAD (mục + dòng), QA Log (`A-nnn`, `Q-…`), API Android (class / method / API level / permission). Không có bằng chứng → `Question` hoặc `Confirm`, không `Defect`.

## Severity

| Mức | Khi nào |
|---|---|
| **Fatal** | Crash, ANR, deadlock, `SecurityException` / `ForegroundServiceStartNotAllowedException`, mất dữ liệu người dùng, vi phạm trực tiếp D3–D7, D10 |
| **Serious** | Sai hành vi, thiếu chức năng, thiếu block / quyền / thứ tự khởi tạo, state không nhất quán giữa component, vỡ ngân sách 300 ms |
| **Medium** | Sai ở case biên, block thừa, lệch nội bộ SAD không ảnh hưởng hiện thực |
| **Cosmetic** | Không gây sai hành vi (hầu như không dùng) |

## Type

| Type | Khi nào |
|---|---|
| **Defect** | Lỗi đã khẳng định, có bằng chứng (SAD ↔ SRS / QA Log / API Android) |
| **Confirm** | Nhiều khả năng là lỗi, bằng chứng chưa đủ, cần tác giả xác nhận |
| **Question** | Thiếu thông tin (SRS / QA Log không nói), cần trả lời trước khi kết luận |
| **Request** | Thiết kế chạy được nhưng nên bổ sung để tránh bug tiềm ẩn |

---

# A. Block — đủ chưa, đúng nhiệm vụ chưa

## A.1 Xác định đủ block

**Nguyên tắc.** Không lấy 3.1 làm chuẩn (nó dựng từ SRS nên thiếu giống SRS). Dựng danh sách block **kỳ vọng** từ nguồn độc lập (SRS, registry, kỹ thuật Android), rồi so 3 tập: Kỳ vọng · Mapping (3.1) · Tĩnh (2.1 + 2.2). Mỗi chỗ lệch: Thiếu / Thừa / Sai owner / Lệch nội bộ / Chưa xác định.

**ST-A0 — Phạm vi.** Function, UC + Scenario (kèm version SRS), `FR-/NFR-/BR-` liên quan, màn hình S01–S14 liên quan (SRS §5.1), số `A-nnn` trong QA Log, registry. Nguồn thiếu → DT-00, phần phụ thuộc chỉ kết luận ở mức Confirm / Question.

**ST-A1 — UI block.** Mỗi màn hình liên quan (S01–S14) có Composable + ViewModel sở hữu (`CMP-UI-*`)? Gom chuyển màn hình / chuyển trạng thái phiên (`DRAFT…RECOVERABLE`) từ SRS: nội bộ · vào trong (notification FGS, resume app, media key — hay bị sót) · ra ngoài (S13 Nâng cấp, quyền hệ thống). Màn hình của function là MAIN; step "hiển thị X" giao đúng UI của X; transition SRS không scenario nào hiện thực → thiếu scenario / step.

**ST-A2 — Domain / Data block.** Đi từ nhu cầu (Output Data, lệnh, cập nhật bất đồng bộ, giá trị lưu bền, điều kiện cho phép) tới block đáp ứng. Nhu cầu bất đồng bộ cần Flow / callback; mỗi port Domain cần adapter Data (`AlertSink` ↔ `AlertDispatcher`). Chức năng thuộc module khác của registry (ASR, Matcher, Dict, Sync, Billing) do module đó sở hữu. Nhu cầu không có block → thiếu block.

**ST-A3 — Phụ thuộc Data → Platform / External / Backend (độc lập với 3.1).** Suy từ SRS + Android: `AudioRecord` / `SpeechRecognizer`, audio focus, FGS + Notification, `Vibrator`, WakeLock / keep-screen-on, `MediaSession`, Room, Supabase / Edge Function, `BillingClient`, `ConnectivityManager`. Phụ thuộc **trực tiếp** của MAIN phải là block RELATED (`PLT-` / `EXT-` / `CMP-EF-`); phụ thuộc sau một RELATED thì không đưa vào. Có trong kỳ vọng mà thiếu ở 3.1 / 2.2 → thiếu block (thường kéo theo thiếu permission / FGS type: Serious). Có ở SAD mà SRS không cần → Question.

**ST-A4 — Hành động platform của app.** Thu âm · chạy khi tắt màn hình (FGS `microphone`, D5) · thông báo · rung · giữ màn hình sáng · audio focus (gián đoạn → `PAUSED_INTERRUPTED`) · media key · mạng · thanh toán · xin quyền runtime. Mỗi hành động có block Platform và ngược lại (Platform không gắn hành động → thừa). UI / Domain gọi Platform trực tiếp → nghi D1 / D2 (kết luận ở ST-B4).

**ST-A5 — Nguồn trigger.** Mọi trigger không phải chạm UI của function — `MediaKey`, `Voice`, `System` (cuộc gọi, mất audio focus / mic / mạng, OEM kill, pin / nhiệt, timer, lifecycle) — phải chỉ ra component phát hiện và component chuyển tới function; không chỉ ra → thiếu block (Question nếu SRS chưa định).

**ST-A6 — Thành phần dùng chung.** Điều kiện hiển thị / cho phép (quyền micro, consent FR-ACC-003, Free / Pro + hạn mức 30 phút, trạng thái phiên, snapshot từ điển) phải có component cung cấp state (CMP-CORE, LiveEngine, CMP-BILL, CMP-DICT), có trong mapping và 2.2.

**ST-A7 — Tổng hợp → DT-08.** Cột: Block · Loại · Vì sao kỳ vọng (ID dòng DT-01…07) · Có ở 3.1 / 2.2 / 2.1 · Kết luận (Đủ / Thiếu / Thừa / Sai owner / Lệch nội bộ / Chưa xác định). Thiếu làm mất chức năng hoặc quyền / FGS → Serious; gây `SecurityException` / crash → Fatal; thừa / lệch nội bộ → Medium.

## A.2 Đúng chức năng nhiệm vụ

Chỉ làm sau A.1; block bị kết luận thừa không xét. Reviewer tự dựng trách nhiệm kỳ vọng trước rồi mới so với 2.2. Trách nhiệm = việc cụ thể ("giữ cooldown 10 s theo từng entry"), không phải "quản lý Guardian".

**ST-A8 — Trách nhiệm kỳ vọng → DT-09.** Mỗi scenario tách khâu: nhận trigger → kiểm tra điều kiện → xử lý → đổi state → kết quả. Thêm trách nhiệm ngầm: khởi tạo / khôi phục (`RECOVERABLE` sau crash hoặc process death), đồng bộ state cho observer, mất phụ thuộc (ASR lỗi ≥ 3 / 60 s → `FALLBACK`, mất mic, mất mạng), lưu bền, giải phóng tài nguyên (FGS, `AudioRecord`, wake lock).

**ST-A9 — Đúng layer.**

| Layer | Được | Không được |
|---|---|---|
| UI | Render `UiState`, gửi `UiEvent`, thu `UiEffect`, điều hướng, xin quyền | Logic / timer nghiệp vụ, lưu bền, gọi Data / Platform nghiệp vụ |
| Presentation | Reduce domain event → `UiState`, gọi UseCase | Import Data / Platform, giữ nguồn sự thật nghiệp vụ |
| Domain | UseCase, engine, matcher, state machine, port | Import Android, I/O, gọi lên UI (D1) |
| Data | Repository, Room, adapter (ASR, rung, FGS), client Edge Function | Quyết định nghiệp vụ, gọi ngược lên Presentation |
| Core · Backend · Platform / External | Tiện ích · AI / Play / webhook · năng lực hệ thống | Nghiệp vụ riêng của một module · phụ thuộc client · logic riêng của function |

Lệch → Defect (Serious nếu sai hành vi / mất state, vd timer nghiệp vụ nằm trong ViewModel bị huỷ khi xoay màn hình; Medium nếu chỉ lệch mô tả).

**ST-A10 — Đúng component.** Owner phải có năng lực (interface / dữ liệu) trong registry; việc thuộc module khác do module đó giữ. Quyết định dùng chung (state phiên giữa LiveEngine và các engine, consent, quota) có đúng một bên quyết định cuối và nhận được dữ liệu cần để quyết định.

**ST-A11 — Đủ.** Mỗi trách nhiệm có block nhận (2.2) và step (3.1); mỗi scenario đủ chuỗi khâu; Responsibilities của MAIN bao trùm việc được giao. Mồ côi làm mất chức năng → Serious; chỉ thiếu mô tả → Medium.

**ST-A12 — Không thừa, không chồng chéo.** Trách nhiệm trong 2.2 không có nguồn → Question; block không có interface / phụ thuộc để làm → Defect; hai block cùng làm một việc (phát alert, ghi log, giữ cooldown) mà không chỉ rõ ai làm → Defect.

**ST-A13 — State.** Mỗi state (session state, guardian cooldown, ASR state, dictionary version, entitlement, consent) có một **owner**; **bên ghi** chỉ qua API của owner; **bên cache** chỉ qua Flow của owner. State phải sống qua process death / `RECOVERABLE` do owner lưu bền (Room / DataStore), không chỉ RAM. State bị ép giá trị: chỉ ra nơi giữ giá trị người dùng chọn → DT-10.

**ST-A14 — Block RELATED.** Description nêu cái RELATED cung cấp cho MAIN (khớp lý do ở A.1); Related Use Cases là UC có thật và block có tham gia (danh sách được rút gọn "…", không báo thiếu); không gán cho RELATED việc của MAIN.

**ST-A15 — Định danh.** Component ID / Layer / Type khớp registry; `Name` trùng tuyệt đối giữa 2.1 / 2.2 / 2.3 / 2.4; package `app.livedirector.<module>.<layer>`; Platform dùng tên API công khai (`AudioRecord`); scope Hilt hợp vòng đời (Singleton / ViewModelScoped / ServiceScoped); FGS cùng process app.

**ST-A16 — Required Permissions → DT-11.** Quyền Android đủ cho trách nhiệm, đúng chuỗi `android.permission.X`: `RECORD_AUDIO` (runtime), `FOREGROUND_SERVICE` + `FOREGROUND_SERVICE_MICROPHONE` (API 34) + `foregroundServiceType="microphone"`, `POST_NOTIFICATIONS` (runtime, API 33), `INTERNET`, `WAKE_LOCK`, `VIBRATE`, `BLUETOOTH_CONNECT` (runtime, API 31, chỉ khi dùng tai nghe / remote BT). Hai chiều: mọi quyền ở 2.2 có lý do; mọi trách nhiệm cần quyền đều có quyền. Quyền nhạy cảm không cần (bộ nhớ, danh bạ, Accessibility) → Defect (D6, D10). Thiếu quyền gây `SecurityException` → Fatal; chức năng im lặng không chạy → Serious; quyền thừa → Medium; không chắc yêu cầu của API → Confirm.

**ST-A17 — Tổng hợp → DT-09 / DT-10 / DT-11.** Trách nhiệm · Nguồn · Layer kỳ vọng · Owner kỳ vọng · Owner trong SAD · Kết luận (Đúng / Sai layer / Sai owner / Mồ côi / Thừa / Chồng chéo / Lệch state owner / Chưa xác định). ST-A14…A16 ghi finding riêng.

---

# B. Quan hệ — đúng chưa, tuân phân tầng chưa

**Nguyên tắc.** Làm sau A. Reviewer tự dựng quan hệ kỳ vọng từ 3.1 + A + SRS rồi mới so với 2.3 / 2.1. Một quan hệ gồm: bên gọi → bên được gọi, **Relationship Type**, cơ chế, mục đích. Loại: `Presentation Dependency`, `UseCase Dependency`, `Repository Dependency`, `Flow Subscription`, `Callback Dependency`, `Platform API Dependency`, `Backend API Dependency`, `Persistence Dependency`, `External Dependency`. Không có mũi tên để đọc: chiều là cột `From → To`; chiều ngữ nghĩa theo loại (Flow: Source = bên **phát**; Callback: Source = bên **gọi** callback).

**ST-B0 — Quan hệ kỳ vọng → DT-12.** Mỗi step 3.1 → quan hệ + interface + mục đích; thêm quan hệ hay sót: đăng ký / huỷ nhận Flow hoặc listener, phụ thuộc Platform tìm ở ST-A3 / A4, quan hệ từ trigger (ST-A5).

**ST-B1 — Đủ.** Mỗi quan hệ kỳ vọng có dòng 2.3; mỗi Flow / callback có đủ publisher–subscriber và điểm bắt đầu / dừng thu (`repeatOnLifecycle`, `WhileSubscribed`, register / unregister); mỗi block có ≥ 1 quan hệ. Thiếu làm mất chức năng (callback không bao giờ tới) → Serious; chỉ thiếu ở 2.3 → Medium.

**ST-B2 — Không thừa.** Mỗi dòng 2.3 gắn với ≥ 1 step 3.1 hoặc phụ thuộc kỳ vọng, không → Question. Quan hệ dùng interface không có ở 2.4 → nhóm C.

**ST-B3 — Chiều, loại, đầu mút.** Event từ Domain / Data tới UI là Flow mà ViewModel **thu**, không phải "Domain gọi UI". Kết quả lệnh bất đồng bộ là event về, không phải giá trị trả về của lệnh `sync` (sai loại → polling hoặc chờ vô hạn). UI chỉ quan hệ với ViewModel; Domain → Data qua port của Domain.

**ST-B4 — Phân tầng (ma trận được phép).**

| Từ → Đến | Quy định | Căn cứ |
|---|---|---|
| UI → Presentation | Được (`Presentation Dependency`) | D2 |
| UI → Domain / Data / Backend / External · Presentation → Data / Platform | **Cấm**, đi qua ViewModel / UseCase / port | D2 |
| UI → Platform | Chỉ API gắn UI (window flag, permission launcher, Intent hệ thống) | D8 |
| Presentation → Domain · Domain → Domain | Được (`UseCase Dependency`) | D2 |
| Domain → Data | Chỉ qua port do Domain sở hữu (`Repository Dependency`) | D1, D2 |
| Data → Domain | Chỉ cài port của Domain hoặc phát Flow mà Domain thu (`Flow Subscription`); không gọi method Domain | D2 |
| Domain → Platform / Backend / External | **Cấm** | D1 |
| Domain / Data → UI / Presentation (gọi lên) | **Cấm**; chỉ phát Flow / event để Presentation thu | D2, D9 |
| Data → Platform | Được (`Platform API Dependency`) | D8 |
| Data (sync / billing) → Edge Function | Được, HTTPS (`Backend API Dependency`); Data khác **cấm** | D3 |
| Data → External trực tiếp | Supabase client, `BillingClient` chỉ Data sync / billing; AI **cấm** | D3, D7 |
| Edge Function → AI / Supabase / Play; EXT-PLAY → `rtdn-webhook` | Được | D3, D7 |
| Đường LIVE → Backend / External qua mạng | **Cấm** | D4 |
| Platform / External → app | Chỉ `Callback Dependency` / Flow; không gọi thẳng UI / Presentation / Domain | D2, D8 |
| Bất kỳ → TikTok / Shopee / Facebook | **Cấm** | D10 |
| Start FGS `microphone` | Chỉ từ UI / Activity visible; **cấm** receiver / worker / alarm | D5 |

Rơi vào ô "Cấm" hoặc không thuộc ô nào → vi phạm → Defect. D3–D7 / D10 → Serious (Fatal nếu gây vi phạm C-1…C-4 / BR-004 / crash FGS); D1, D2, D8 → Serious (vì người hiện thực sẽ làm sai kiến trúc); D9 → Medium.

**ST-B5 — Cơ chế.** Nối bằng constructor injection (Hilt), không service locator / singleton tĩnh. Biên luồng (Main ↔ `Dispatchers.Default` / `IO`) không chặn Main. Chỉ báo khi cơ chế sai, không báo vì thiếu mô tả. Edge Function chỉ REST / JSON qua HTTPS kèm JWT Supabase.

**ST-B6 — Khởi tạo và vòng phụ thuộc.** Đồ thị phụ thuộc (Hilt graph) không vòng. Mỗi quan hệ xác định được thứ tự sẵn sàng (vd `GuardianEngine.arm` chỉ sau khi có dictionary snapshot) hoặc cách xử lý khi chưa sẵn sàng. Phụ thuộc "không đảm bảo" — ASR (E.4), quyền micro, mạng, start FGS — phải có xử lý. Có vòng → Defect.

**ST-B7 — Nhất quán 2.1 ↔ 2.3 ↔ 3.1.** `R-nn` của 2.1 ứng với dòng nn của 2.3; `Tên` / `From` / `To` trùng tuyệt đối; mọi quan hệ 3.1 dùng có ở 2.3 và ngược lại; MAIN / RELATED khớp 2.2. Trước khi kết luận "thiếu" hay "sai chiều": xét mọi dòng có cả hai component ở **cả hai chiều**, ghi số dòng SAD làm bằng chứng cho cả "có" lẫn "không có". Medium; Serious nếu khiến người hiện thực bỏ sót phụ thuộc.

**ST-B8 — Tổng hợp → DT-12.** Từ · Đến · Loại · Cơ chế · Kỳ vọng (bằng chứng) · Có ở 2.3 / 2.1 / 3.1 · Kết luận (Đúng / Thiếu / Thừa / Sai chiều-loại-đầu mút / Vi phạm phân tầng / Sai cơ chế / Vòng phụ thuộc / Lệch nội bộ / Chưa xác định).

---

# C. Interface — 2.4 có nhất quán, khả thi và trung thực về nguồn không

**Nguyên tắc.** 2.4 do agent **thiết kế**, không có baseline bên ngoài. Chuẩn so sánh: (1) registry của chính SAD (2.2 ↔ 2.3 ↔ 3.1 ↔ T-SEQ), (2) QA Log (mỗi `DESIGNED` / `EF-CONTRACT` có `A-nnn`), (3) API Android thật cho dòng `ANDROID`. Không báo lỗi trình bày chữ ký; chỉ báo khi nội dung sai. Dùng lại DT-02…DT-12, không dựng lại.

**ST-C0 — Chuẩn bị → DT-02.** Mỗi dòng 2.4 + Origin + nguồn xác nhận (`A-nnn`, hoặc API Android: package, class, method, API level, permission, deprecated). `A-nnn` phải có trong QA Log với đúng interface đó; `T.B.D Q-if-nn` phải là quyết định sản phẩm có thật của chủ dự án.

**ST-C1 — API Android thật (`ANDROID`).** Class / method / package đúng; tham số đúng thứ tự và kiểu; API level so với minSdk 28 (khuyến nghị 31+) và targetSdk; không `@hide`, không deprecated khi đã có thay thế (vd `Vibrator.vibrate(long)` deprecated từ API 26 → `VibrationEffect`); quyền / FGS type đi kèm có ở 2.2; API có điều kiện (vd `SpeechRecognizer.isOnDeviceRecognitionAvailable`, E.4) có phương án khi không khả dụng. Method không tồn tại / sai chữ ký → Serious (không build được); deprecated còn chạy → Request; không chắc → Confirm.

**ST-C2 — Thiếu / thừa / sai.**
1. **Thiếu** — đi từ DT-12 (`REL-`), DT-03 (`MAP-`), DT-04, DT-07 và T-SEQ: mỗi quan hệ và mỗi interface dùng ở 3.1 / T-SEQ có ở 2.4; có `register` thì có `unregister`; Flow có cách bắt đầu / dừng thu; kiểu dữ liệu cần dùng có ở `2.4.1`. Điểm vào Android chuẩn (`Context.getSystemService`) ghi "Không yêu cầu".
2. **Thừa** — dòng 2.4 không gắn `REL-` / `MAP-` / `NEED-` → Question.
3. **Sai** — Provider không phải component sở hữu; Consumer không phải bên gọi / nhận thật hoặc cặp rơi vào ô "Cấm" của ST-B4; Package sai; Purpose mâu thuẫn SRS; tên ở 3.1 / 2.3 / T-SEQ khác 2.4.
Quy ước: callback Android → Provider = component app cài listener, Consumer = framework gọi; Flow → Provider = bên phát.

**ST-C3 — Trung thực về Origin.** `ANDROID` chỉ cho API framework thật; interface tự thiết kế mang nhãn `ANDROID` (hoặc ngược lại) → Defect. `DESIGNED A-nnn` / `EF-CONTRACT A-nnn` phải có dòng `A-nnn` trong QA Log (quyết định, lý do, phương án loại). Dòng không có Origin → Defect. `T.B.D` cho việc agent tự quyết được → Request.

**ST-C4 — Chất lượng chữ ký.** *Ổn định*: Domain interface không dùng kiểu Android (D1); kiểu dữ liệu ở `2.4.1`. *Tối thiểu*: không method đa năng, không lộ chi tiết nội bộ. *Kiểm thử được*: phụ thuộc là interface inject được. *Bất đồng bộ*: tác vụ một lần = `suspend`; luồng = `Flow`; trạng thái = `StateFlow`; sự kiện một lần = `SharedFlow` / `Channel`; không blocking trên Main; lỗi trả qua `Result` / sealed type, không ném qua biên module; không `get…()` để chờ event (D9).
**Edge Function (C-1, C-2, D3).** Mỗi Edge Function ở `2.4.1` có Method + Path, request / response JSON (field, kiểu), mã lỗi, xác thực (JWT Supabase), `verify-purchase` idempotent; Consumer là Data sync / billing; không field chứa API key AI hay transcript khi chưa có consent (D6). Thiếu hợp đồng cho Edge Function được dùng → Serious.

**ST-C5 — Tổng hợp → DT-13.** Mỗi dòng 2.4 một dòng; interface thiếu thêm dòng "Không có". Kết luận C: Đúng / Origin sai / API sai / Chữ ký kém / Thiếu / Thừa / Sai Provider / Sai Consumer / Lệch nội bộ / Không kiểm tra được. Cùng nguyên nhân → một finding; nếu là gốc của finding A / B thì gộp, thêm `IFC-` vào "Dữ liệu".

---

# Dữ liệu trung gian — dùng lại cho dynamic review

**Quy tắc ghi.** (1) Ghi đầy đủ kể cả dòng "Đúng". (2) ID ổn định theo tiền tố; không đánh lại, dòng bỏ ghi "Đã bỏ". (3) Mỗi dòng có bằng chứng (SRS ID, dòng SAD, `A-nnn`, API Android) hoặc "Chưa xác định". (4) Giữ nguyên tên gốc. (5) Header mỗi file: SAD (đường dẫn + revision), SRS (file + version), QA Log (số `A-nnn`), registry, ngày review, nguồn thiếu. (6) Chỉ đọc SAD. (7) Dùng lại: so header với nguồn hiện tại, dựng lại bảng có nguồn đã đổi (cột "Phụ thuộc").

**Nơi lưu:** `../../docs/REVIEW/<SAD_stem>/static/NN_<tên>.md`. Mỗi dòng còn có "Bằng chứng" và "Kết luận".

| Mã · file | ID | Phụ thuộc | Cột chính |
|---|---|---|---|
| DT-00 `00_scope.md` | — | SRS, QA Log, registry | Function, UC / Scenario + version SRS, `FR/NFR/BR`, S-id, số `A-nnn`, nguồn thiếu + ảnh hưởng |
| DT-01 `01_screens_transitions.md` | `SCR-` `TRN-` | SRS §5.1, scenario | Screen S01–S14 · Owner `CMP-UI-*` · Trigger (Touch / MediaKey / Voice / System) · Điều kiện · Đích · Loại (nội bộ / vào / ra) · Scenario hiện thực |
| DT-02 `02_interfaces.md` | `IF-` | SAD 2.4, QA Log, API Android | Component · Package · Interface · Loại (suspend / Flow / callback / EF / Android) · Chữ ký · Origin · Nguồn xác nhận · API level, permission, deprecated · Có ở 2.4? |
| DT-03 `03_mapping_extract.md` | `MAP-` | SAD 3.1 | Scenario ID · Step · Component · Layer · Interface · Hành động · Screen · Dòng SAD (cột 0–6 đúng thứ tự, tool đọc; `STP-nnnn` = `MAP-nnnn`) |
| DT-04…06 `04_needs.md`, `05_platform_dependencies.md`, `06_platform_actions.md` | `NEED-` `DEP-` `PLT-` | SRS, SAD 3.1, API Android | Nhu cầu / phụ thuộc / hành động platform · nguồn SRS · block + interface đáp ứng · cách nhận kết quả (Flow / callback) · trực tiếp? · có ở 3.1 / 2.2? |
| DT-07 `07_triggers_conditions.md` | `TRG-` `CND-` | SRS | Trigger / điều kiện · Scenario · Bên phát hiện / cung cấp state · Bên chuyển · Interface |
| DT-08 `08_blocks.md` | `BLK-` | DT-01…07, SAD 2.1 / 2.2, registry | Block (cột 1 = tên) · Component ID · Type · Layer · MAIN / RELATED · Vì sao kỳ vọng · Có ở 3.1 / 2.2 / 2.1 |
| DT-09, 10 `09_responsibilities.md`, `10_states.md` | `RSP-` `STA-` | SRS, SAD 2.2 / 3.1 | Trách nhiệm · Khâu · Layer / Owner kỳ vọng · Owner trong SAD. State · Owner · Bên ghi · Bên cache · Lưu bền? · Giá trị ép |
| DT-11 `11_permissions.md` | `PRM-` | SAD 2.2, API Android | Block · `android.permission.X` · Lý do · Loại (normal / runtime) · API level · Có ở 2.2? |
| DT-12 `12_relations.md` | `REL-` `PAIR-` `INIT-` | DT-01…11, SAD 2.1 / 2.3 | `REL-` Từ · Đến · Loại · Interface · Cơ chế · Xuyên luồng? · **Ô ST-B4 (cột 7)** · Có ở 2.3 / 2.1 / 3.1. `PAIR-` Đăng ký ↔ Callback ↔ Huỷ. `INIT-` Block · Cần sẵn sàng trước · Cách xử lý · Đảm bảo? |
| DT-13 `13_interface_check.md` | `IFC-` | DT-02, 03, 04, 07, 12, SAD 2.4, QA Log | Dòng 2.4 (`#n` + dòng SAD, hoặc "Không có") · Interface · `IF-` · Origin / Provider / Consumer · Gắn với (`REL-` / `MAP-` / `NEED-`) · Kết luận C. `IFC-nn` ứng với dòng 2.4 số nn (tool dùng quy ước này khi không có DT-13) |

**Dùng lại.**

| Khi review dynamic | Kiểm tra | Bảng |
|---|---|---|
| Matrix 3.1 | Step đúng block có trách nhiệm; interface có ở 2.4 đúng Origin, Provider / Consumer; mỗi trigger / điều kiện / transition có step | DT-09, 08, 13, 02, 01, 07, 04 |
| T-SEQ | Participant ∈ kiểm kê block; message ∈ 2.4; cặp ∈ quan hệ được phép; callback sau đăng ký; khởi tạo đúng thứ tự | DT-08, 13, 12 (`PAIR-`, `INIT-`) |
| T-SEQ | State đổi qua đúng owner; state bền được lưu | DT-10 |
