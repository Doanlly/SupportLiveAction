# SWE.2 Scenario–Component–Interface Mapping Guideline (LiveApp, v4.0)

> Bản rút gọn, viết lại cho LiveApp từ phương pháp v3.x của bản gốc. Giữ nguyên phương pháp (Steps 1–5, Step Grouping, Exception Pattern, Input/Output State, Owner vs User, Callback Registration, ARCH_REGISTRY, check ID D/R/C/I/G/M/S/W). Chi tiết từng bước nằm ở `rules/step1…step5`, `rules/step-grouping.md`, `rules/exception-pattern.md`, `rules/step-input-output-state.md`; danh sách check đầy đủ ở `.claude/commands/scenario-components-mapping.md`. File này là **bản đồ khái niệm** + ví dụ end-to-end + lỗi thường gặp.
>
> Thay đổi lớn so với bản gốc: (1) không có file spec interface của khách — interface do agent **thiết kế** + `A-nnn`; (2) tên component, tầng và ví dụ là của LiveApp; (3) ma trận → T-SEQ (text) thay cho sequence diagram; (4) bỏ nhóm trách nhiệm HAL, thêm Backend; (5) trigger phân loại Touch/MediaKey/Voice/System/Mixed.

---

## 1. Mục đích

```
Scenario (SRS, Given/When/Then)
  ↓ Step 1: Phân rã thành bước xử lý nguyên tử (STEP-XX)
  ↓ Step 2: Phân loại trách nhiệm chức năng
  ↓ Step 3: Giao bước cho component owner
  ↓ Step 4: Ánh xạ interface (tra 2.4 → API Android → tự thiết kế)
  ↓ Step Grouping: Chọn STEP nào thành hàng ma trận
  ↓ Step 5: Sinh Scenario Realization Matrix  ← output cho SAD 3.1.x.x.1
  ↓ (skill sequence-generator) T-SEQ         ← output cho SAD 3.1.x.x.2
```

Mục tiêu: truy vết từ yêu cầu đến thiết kế; review được từng bước; đủ thông tin để sinh T-SEQ.

## 2. Nguyên tắc cốt lõi

**KHÔNG ánh xạ thẳng Scenario → Component.** Luôn đi: Scenario → Step → Responsibility → Component Owner → Interface → Matrix.

Lý do: một scenario chứa nhiều hành động khác trách nhiệm; bỏ qua phân rã làm agent chọn component "tên giống" thay vì component chịu trách nhiệm; bỏ qua interface làm T-SEQ thiếu hợp đồng.

## 3. Đầu vào

| Đầu vào | Nội dung | Khi thiếu |
|---|---|---|
| Scenario SWE.1 | Given / When / Then / Input Data / Output Data / Exception Flow, từ `docs/SWE.1/LD_SWE1_<Function>_SRS.md` | Bắt buộc |
| SAD file | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` có 2.2, 2.3, 2.4 và placeholder 3.1 | Chạy `component-generator` trước |
| Interface | `## 2.4 Interface Definition` (nạp thành `IF_REGISTRY`) | Agent tự thiết kế + `A-nnn` (không dừng hỏi file spec) |
| Component registry | `docs/SWE.2/_work/component_registry.md` | Agent tạo từ `_COMMON/ADAPTATION_MAP.md` §1 |

## 4. Step 1 — Phân rã (tóm tắt)

Thứ tự: `Trigger → Validation → Decision → Business → Platform/Backend/External → State Update → Notification → UI Update`.

- `When` → step đầu; `Given` → chỉ sinh step Validation khi hệ thống phải kiểm tra lúc chạy; không biến giả định kiến trúc ("phiên đang LIVE" trong component chỉ sống ở LIVE) thành step.
- **D8 — Ranh giới cross-component**: mỗi ranh giới có step **Send** ở caller VÀ step **Receive** ở callee.
- **D9 — Lời gọi đồng bộ có giá trị trả về**: bộ ba Send + Return + Receive-Return.
- **D14 — Callback/Flow subscription**: phân loại Architectural (đăng ký lúc khởi tạo, vào `ARCH_REGISTRY`) hoặc Runtime (thêm step `Register ...` trước step Receive).
- Phản hồi bất đồng bộ từ Platform/External (Play Billing, ASR, audio focus) phải được mô hình là chuỗi thông báo về.
- Mỗi `Update [X] State` phải đứng ngay sau trigger tường minh (D8/D9/kết quả cục bộ).

Ví dụ phân rã (ScriptAI generate-script): `Receive Generate Request · Show Loading State · Validate Weekly Quota · Send Generate Request to ScriptRepository · Call generate-script Edge Function · Update Script Draft State · Refresh Script Editor`.

## 5. Step 2 — Trách nhiệm

`UI` · `Application` · `Service` · `Platform` · `Backend` · `External System`. Cấm trách nhiệm theo cơ chế (Event Bus, Repository, Database, Storage, Cache, Flow, Coroutine…). `Publish Guardian Alert` là `Service` (GuardianEngine sở hữu alert). Component Service nhận lời gọi là `Service`, không phải `Application`.

## 6. Step 3 — Owner

Chọn theo: (1) sở hữu state bị đổi; (2) thực thi hành vi; (3) orchestrator; (4) UI chỉ cho hành động UI. Không tạo component giả (`EventBus`, `PersistenceManager`). Component thật sự thiếu → thêm vào registry/2.2 + `A-nnn`.

## 7. Step 4 — Interface

Core: `Caller ≠ Owner → cần interface`; `Caller = Owner, không thông báo → N/A`; `Caller = Owner, thông báo → interface sự kiện (Flow)`.

Tra theo thứ tự: `## 2.4` (Mapped) → API Android thật (`ANDROID`, Mapped (Android API)) → **tự thiết kế** (`DESIGNED A-nnn` / `EF-CONTRACT A-nnn`, Status Designed). `T.B.D Q-if-nn` chỉ cho quyết định sản phẩm của chủ sở hữu. R10: không định nghĩa interface tại ô External System. R11: đăng ký Runtime cần interface.

Định dạng 2.4: `[suspend ]ClassName.methodName(param: Type): ReturnType`; ô ma trận dùng `ClassName.methodName`. Quy tắc thiết kế interface: ổn định, tối thiểu, testable, Flow/suspend, get vs event, lỗi là giá trị, Edge Function = REST/JSON, không mang audio/transcript ra ngoài tiến trình.

## 8. Step Grouping

G1 trigger hàng đầu · G2 cross-component = ranh giới hàng · G3 gộp bước nội bộ liên tiếp cùng owner · G4 External đứng một mình = hàng riêng · G5 chuỗi A→B→C = một hàng (G5 > G4) · G6 completion (state + publish + UI refresh) gộp hàng cuối. Thứ tự hàng theo thực thi, không theo số STEP.

## 9. Step 5 — Ma trận

Header: `**Scenario ID:**`, `**Sequence ID:**`, `**Description:**` (có `Trigger: ...`). Cột = component tham gia, thứ tự tầng UI → Presentation → Domain → Data → Platform → Backend → External. Ô có danh sách đánh số khi nhiều hành động; dòng `*Interface: ...*` đặt sau hành động; relay có Incoming + Outgoing; `↳` cho dòng con; `Input State` đầu, `→ Output State` inline.

## 10. Exception Pattern

Trigger → Detect Error → Reject → Notify → UI. Không có nghiệp vụ thành công, không đổi state thành công, không External/Backend thừa (trừ khi lỗi đến từ phản hồi của chúng). 3–4 hàng.

## 11. Lỗi thường gặp (LiveApp)

| # | Lỗi | Sai | Đúng |
|---|---|---|---|
| 1 | Component giả Event Bus | `Publish alert → AlertEventBus` | `Publish alert → GuardianEngine` (owner của alert) |
| 2 | Component giả Persistence | `Save violation → RoomManager` | `Save violation → ViolationLogger` (owner dữ liệu) |
| 3 | UI sở hữu validation nghiệp vụ | `Validate quota → ScriptScreen` | `Validate quota → GenerateScriptUseCase` |
| 4 | Nội bộ bị ép gán interface | `Update State → IGuardianState.update()` | N/A (nội bộ GuardianEngine) |
| 5 | API Android thô trong mô tả ô | `Call AudioManager.requestAudioFocus()` | `Request audio focus` + dòng `Interface: AudioManager.requestAudioFocus` |
| 6 | Một step nhiều interface | `Start Live → AudioManager.requestAudioFocus + LiveEngine.start` | Tách hai step |
| 7 | Cột luôn `—` | Cột chỉ toàn `—` | Bỏ cột |
| 8 | Bỏ qua Step 1–4 | Nhảy vào ma trận | Luôn phân tích Step 1–4 |
| 9 | Event publish gán N/A vì Caller = Owner | `Publish uiState → N/A` | `LiveViewModel.uiState` ở cả hai ô |
| 10 | Dùng `T.B.D` vì "chưa có spec" | `Interface: T.B.D` | Thiết kế interface + `A-nnn` |
| 11 | Sai thứ tự hàng | Hàng 2 "UseCase validate…", hàng 3 "ViewModel gọi UseCase" | Hàng 2 ViewModel gọi UseCase; hàng 3 UseCase validate rồi gọi repo |
| 12 | Giả định API Android sai mức | Dùng API 34 không có đường lùi | Ghi API level + đường lùi (`rules/android-api-constraint.md`) |
| 13 | Thiếu Send ở caller (D8) | Chỉ có `Receive` ở callee | Thêm step Send ở caller |
| 14 | Thiếu Return (D9) | `Request quota` không có `Return quota result` | Bộ ba Send/Return/Receive |
| 15 | Định nghĩa interface tại External | Ô `Google Play` có `Interface: T.B.D` | `Not needed` (R10) |
| 16 | `get` cho dữ liệu động | `LiveEngine.getSessionState()` | `LiveEngine.sessionState(): StateFlow<SessionState>` |
| 17 | State gán cho User | `Session = LIVE` ở `LiveViewModel` | Gán cho `LiveEngine` (Owner) |
| 18 | Phá ràng buộc cứng | Đường Live gọi mạng; transcript đi ra `Sync` | Giữ offline; không gửi transcript (C-1…C-4, BR-004) |

## 12. Ví dụ end-to-end (Guardian alert, Main)

Scenario: `LD_LiveGuardian_UC_001_SC_MAIN_001` — Given Guardian = Armed, ASR = Listening; When seller says a forbidden phrase (severity 3); Then alert within 300 ms: vibrate 200 ms, red border 3 s, banner 5 s, violation stored (keyword, time, severity only).

Step 1 → 2 → 3 (rút gọn):

| Step ID | Processing Step | Responsibility | Component Owner |
|---|---|---|---|
| STEP-01 | Hear forbidden phrase | External System/Platform | SpeechRecognizer |
| STEP-02 | Deliver partial result | Platform | AsrEngine |
| STEP-03 | Publish partial result | Service | AsrEngine |
| STEP-04 | Search forbidden phrase | Service | Matcher |
| STEP-05 | Decide alert (allowlist, duplicate window) | Service | GuardianEngine |
| STEP-06 | Alert the device (vibrate) | Platform | Vibrator |
| STEP-07 | Record violation | Service | ViolationLogger |
| STEP-08 | Publish alert event | Service | GuardianEngine |
| STEP-09 | Show alert (border, banner) | UI | LiveScreen |

Step 4 (interface) và Grouping: STEP-02/03 → hàng 2; STEP-04 → hàng 3 (G2); STEP-05 → hàng 4 (G3, nội bộ); STEP-06 → hàng 5; STEP-07 → hàng 6; STEP-08/09 → hàng 7 (G6). Ma trận đầy đủ và T-SEQ tương ứng: `sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md` mục 3.1.2.1.1.

## 13. Checklist review nhanh

- Phân rã: một hành động/step; không trộn UI với nghiệp vụ; mọi state đổi có step cập nhật; Send/Receive/Return đủ.
- Trách nhiệm: một loại/step; không theo cơ chế.
- Owner: một owner/step; có trong mô hình; theo sở hữu state/hành vi.
- Interface: cross-component đều có; sự kiện có Flow; nội bộ `Not needed`; `IF_REGISTRY` dùng lại; interface mới → 2.4 + `A-nnn`; chữ ký đúng dạng.
- Grouping: trigger hàng đầu; ranh giới hàng theo cross-component; thứ tự theo thực thi.
- Ma trận: chỉ cột tham gia; interface inline; event ở cả hai ô; Sequence ID nhất quán; `—` cho ô không tham gia; thứ tự cột theo tầng.

## 14. Mẫu prompt khi giao việc cho agent khác

```
Bạn là agent SWE.2 cho app Android LiveApp (Kotlin, Compose, MVVM+Clean).
Sinh Scenario Realization Matrix cho scenario SWE.1 đã cho.
Đầu vào: scenario; SAD (2.2, 2.3, 2.4); registry component.
Làm đúng: Step 1 phân rã → Step 2 trách nhiệm (UI/Application/Service/Platform/Backend/External) →
Step 3 owner → Step 4 interface (2.4 → API Android thật → tự thiết kế + A-nnn) → Grouping (G1–G6) → Matrix.
Cấm: component giả, T.B.D vì thiếu tài liệu, diagram (chỉ bảng văn bản), tên API trong mô tả ô.
Ràng buộc: C-1…C-4, BR-004, NFR-PERF-001. Ghi mọi quyết định tự thiết kế vào QA Log dạng A-nnn.
```
