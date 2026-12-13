# Step 1 — Decompose Scenario into Atomic Processing Steps

## Objective

Chuyển một scenario SWE.1 (Given/When/Then) thành danh sách bước xử lý mà mỗi bước có **một** mục đích và có thể giao cho **một** component. Đây là nền cho mọi bước phân tích sau.

---

## SWE.1 Field Mapping

| SWE.1 Field | Cách dùng |
|---|---|
| **When** | Luôn là trigger → STEP đầu tiên (thao tác UI, giọng nói qua ASR, media key, sự kiện hệ thống, timer) |
| **Given** | Tiền điều kiện → chỉ sinh *validation step* khi hệ thống PHẢI kiểm tra lúc chạy (vd "còn quota AI", "quyền micro đã cấp"). KHÔNG sinh step cho giả định kiến trúc (vd "phiên đang LIVE" khi component chỉ chạy trong LIVE) |
| **Then** | Kết quả → step cập nhật state, thông báo, cập nhật UI |
| **Input Data / Output Data** | Giá trị state cụ thể → dùng để kiểm tra đủ step cập nhật state/UI (xem `step-input-output-state.md`) |
| **Exception Flow** | Đi theo `exception-pattern.md` |

## Decomposition Order

```
Trigger → Validation → Decision → Business Processing → Platform/Backend/External Interaction → State Update → Notification → UI Update
```

## Extraction Rules

| Rule | Nguồn | Hành động | Ví dụ (ScriptAI / Guardian) |
|---|---|---|---|
| R1 Trigger | `When` | Bước nhận sự kiện khởi đầu | "người dùng bấm Tạo kịch bản" → `Receive Generate Request` |
| R2 Validation | `Given`, ràng buộc | Một step/điều kiện kiểm tra lúc chạy | "còn quota tuần" → `Validate Weekly Quota` |
| R3 Decision | từ khóa rẽ nhánh (nếu/khi/tùy) | Step quyết định | `Check Alert Cooldown` |
| R4 Business Processing | hành động lõi trong `Then` | 1 step / hành động | `Search Forbidden Phrase` |
| R5 State Update | `Then`/`Output Data` đổi state | Step cập nhật state | `Update Guardian Cooldown` |
| R6 Notification | component khác cần biết | Step publish (Flow/SharedFlow) | `Publish Guardian Alert` |
| R7 UI Update | thay đổi hiển thị | Step cập nhật UI | `Refresh Alert Banner` |

## Atomicity

Một step là **nguyên tử** khi: đúng một mục đích; giao được cho đúng một component; không trộn cập nhật UI với xử lý nghiệp vụ; không trộn validation với thực thi; không trộn cập nhật state với thông báo nếu hai việc có ý nghĩa thiết kế khác nhau.

## STEP-ID

STEP-ID là **nhãn phân tích theo chủ đề**, không phải thứ tự chạy. Thứ tự chạy do Step Grouping (`step-grouping.md`) và đồ thị phụ thuộc component quyết định.

---

## Cross-Component Call Symmetry (BẮT BUỘC)

**Rule A — Send/Receive.** Mỗi step `Receive [X] from [Caller]` ở callee phải có step `Send/Forward [X] to [Callee]` ở caller.

| Caller step | Callee step |
|---|---|
| `Forward Generate Request to ScriptViewModel` \| ScriptScreen | `Receive Generate Request from ScriptScreen` \| ScriptViewModel |
| `Publish Partial Result` \| AsrEngine | `Receive Partial Result from AsrEngine` \| GuardianEngine |

Test: với mỗi step "Receive" hỏi *"step nào của caller gửi nó?"*; không có → thêm.

**Rule B — Request/Response.** Mỗi lời gọi đồng bộ mà caller **chờ kết quả** cần cặp `Return` (callee) + `Receive` (caller). Không áp dụng cho fire-and-forget (emit vào SharedFlow, `launch` không chờ).

| Request (caller) | Response (callee) | Receive (caller) |
|---|---|---|
| `Send Quota Check Request` \| GenerateScriptUseCase | `Return Quota Result` \| EntitlementRepository | `Receive Quota Result` \| GenerateScriptUseCase |

**Rule C — Chuỗi nhiều bước A → B → C.** Khi B là trung gian, B có đủ 4 step: Receive từ A · Forward tới C · Receive kết quả từ C · Return cho A. Lỗi thường gặp: chỉ mô hình cặp ngoài (A↔B) và bỏ cặp trong (B↔C).

| Step | Hành động | Owner |
|---|---|---|
| STEP-06 | Send Generate Request to ScriptRepository | GenerateScriptUseCase |
| STEP-07 | Receive Generate Request from GenerateScriptUseCase | ScriptRepository |
| STEP-08 | Forward Request to generate-script Edge Function | ScriptRepository |
| STEP-09 | Receive Script Result from generate-script | ScriptRepository |
| STEP-10 | Return Script Result to GenerateScriptUseCase | ScriptRepository |

## Cross-Component Entry Steps (BẮT BUỘC)

Khi step kế tiếp có **owner khác**, phải thêm `Receive [Operation] from [Caller]` ở bên nhận để bên nhận có trigger nhìn thấy được trong ma trận. Entry step cùng owner với step sau sẽ được gộp bằng G3.

```
STEP-01 | Receive Start Request            | UI          | LiveScreen
STEP-02 | Receive Start Request from Screen| Application | LiveViewModel   ← entry step
STEP-03 | Validate Microphone Permission   | Service     | PreCheckUseCase
```

## External System Async Response Pattern (BẮT BUỘC)

Khi gửi lệnh tới hệ thống ngoài/Platform và trạng thái đổi **bất đồng bộ**, phải mô hình chuỗi thông báo về — nó là trigger của step cập nhật state.

| Ví dụ | Chuỗi |
|---|---|
| Thanh toán | `BillingManager` → `BillingClient.launchBillingFlow` → Google Play → `PurchasesUpdatedListener.onPurchasesUpdated` → `BillingManager` (nhận) → `verify-purchase` → `Update Entitlement` |
| ASR | `AsrEngine` → `SpeechRecognizer.startListening` → `RecognitionListener.onPartialResults` → `AsrEngine` (nhận) → `Publish Partial Result` |
| Audio focus | `LiveEngine` → `AudioManager.requestAudioFocus` → `OnAudioFocusChangeListener.onAudioFocusChange` → `LiveEngine` (nhận) → `Update Session State` |

Ngoại lệ: thiết kế **optimistic update** (cập nhật ngay khi gửi lệnh) — phải ghi rõ là quyết định thiết kế (ASSUMPTION trong QA Log).

Test: với mọi step `Update [State]` ở Service, step ngay trước nó có phải là trigger không? Nếu là `Send/Forward` tới Platform/External → thiếu chuỗi thông báo.

## State Update Trigger Rule (BẮT BUỘC)

Mỗi step `Update [X] State` phải đứng ngay sau **trigger tường minh**: (a) response đồng bộ đã nhận (D9); (b) notification bất đồng bộ đã nhận (D8); (c) kết quả tính toán cục bộ ngay trước đó (cùng owner). **Không hợp lệ**: chỉ có `Send/Forward [Command]` tới component khác — gửi lệnh không xác nhận đã thực thi.

## Callback Registration Pattern

Khi có step `Receive [Notification/Callback/Flow emission]`, phải có đăng ký/collect trước đó:

| Loại | Tiêu chí | Hành động |
|---|---|---|
| **Architectural** | Trách nhiệm ở SAD 2.2 là lắng nghe liên tục (always-on) hoặc đăng ký lúc khởi tạo function/process | KHÔNG thêm step. Ghi `Registration: architectural` và thêm vào `ARCH_REGISTRY` (dùng cho `3.1.1 Initialization`) |
| **Runtime** | Đăng ký xảy ra trong luồng scenario (lần đầu / mỗi lượt) | Thêm step `Register [Callback] with [Component]` TRƯỚC step Receive; cần Interface (R11) |

Mặc định khi không chắc: **Runtime**.

Entry `ARCH_REGISTRY`: `{component, callback_type, registered_with, interface, deregister_interface}`; `deregister_interface` suy ra bằng đổi `register/subscribe/collect` → `unregister/cancel` (không suy được → `—`, ghi chú "cancel by scope"). Khử trùng theo (component + registered_with + callback_type).

| Callback (LiveApp) | Bên đăng ký | Đăng ký với | Phân loại |
|---|---|---|---|
| Partial/final result của ASR | GuardianEngine, TeleprompterEngine | AsrEngine (`AsrEngine.partials`) | Architectural (đăng ký khi arm/start phiên) |
| Alert của Guardian | LiveViewModel | GuardianEngine (`GuardianEngine.alerts`) | Architectural (collect khi ViewModel Started) |
| Thay đổi audio focus | LiveEngine | AudioManager (`AudioManager.requestAudioFocus` + listener) | Runtime (mỗi lần vào LIVE) |
| Media key từ tai nghe/remote | LiveEngine | MediaSession (`MediaSession.setCallback`) | Architectural (tạo lúc vào LIVE, hủy khi rời) |
| Kết quả mua hàng | BillingManager | BillingClient (`PurchasesUpdatedListener`) | Architectural (khi khởi tạo BillingClient) |
| Delta từ điển đã tải | DictionaryStore | SyncManager (`SyncManager.syncState`) | Architectural |

## Conditional Flow in Then Clause

Khi `Then` có nhánh ("nếu X thì Y, ngược lại Z"): mặc định chỉ phân rã nhánh của scenario hiện tại, nhánh còn lại thuộc scenario Alternate/Exception riêng. Chỉ khi hai nhánh khác nhau đúng một step mới thêm Decision step (R3) và ghi cả hai kết quả. KHÔNG đưa hai nhánh vào cùng một ma trận.

## Output Format

```markdown
| Step ID | Processing Step |
|---|---|
| STEP-01 | Receive Generate Request |
| STEP-02 | Show Loading State |
| STEP-03 | Validate Weekly Quota |
| STEP-04 | Send Generate Request to ScriptRepository |
| STEP-05 | Call generate-script Edge Function |
| STEP-06 | Update Script Draft State |
| STEP-07 | Refresh Script Editor |
```

## Rejection Criteria

Từ chối bản phân rã nếu: một step chứa nhiều hành động ("Validate quota and call AI"); trộn UI với nghiệp vụ; `Then` có đổi state mà không có step cập nhật state; `Then` có tương tác Platform/Backend/External mà không có step tương tác.

## Self-Check

Tiêu chí D1–D16 (phân rã), R1–R4, C1–C5 ở `scenario-components-mapping.md` — Phase 2 Self-Check. Không nhân đôi ở đây.
