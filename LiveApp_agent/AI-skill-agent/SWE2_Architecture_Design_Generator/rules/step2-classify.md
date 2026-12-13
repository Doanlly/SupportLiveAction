# Step 2 — Classify Functional Responsibility

## Objective

Gán **đúng một** loại trách nhiệm cho mỗi step trước khi chọn component. Tránh giao nhầm vì tên component giống tên hành động.

## Responsibility Types

| Responsibility | Ý nghĩa | Layer của owner |
|---|---|---|
| **UI** | Tương tác người dùng, render Compose, cử chỉ, dialog, banner, rung/âm do UI quyết định | `UI` |
| **Application** | Điều phối use-case, giữ UiState, nhận UiEvent, phát UiEffect, phối hợp nhiều service, định tuyến quyết định | `Presentation` (ViewModel), UseCase điều phối |
| **Service** | Quy tắc nghiệp vụ, thực thi hành vi, sở hữu state/dữ liệu, thông báo state mình sở hữu | `Domain`, `Data` (repository sở hữu dữ liệu), `Core` |
| **Platform** | Tương tác với API Android framework (`AudioRecord`, `SpeechRecognizer`, `AudioManager`, `Vibrator`, `MediaSession`, `BillingClient`…) | `Platform` (component RELATED) |
| **Backend** | Xử lý trong Edge Function (verify purchase, generate script, dict delta, RTDN) | `Backend` |
| **External System** | Hệ thống/tác nhân bên ngoài: Google Play, Supabase DB/Auth, nhà cung cấp AI, người dùng ngoài app | `External` |

(`HAL` của bản gốc được thay bằng `Backend`; không có phần cứng ngoài Android framework.)

## Forbidden Responsibility Types

KHÔNG tạo trách nhiệm cho **cơ chế hiện thực**:
```
Event Bus / Repository / Database / Room / Storage / Cache / DataStore / SharedPreferences
Flow / StateFlow / SharedFlow / LiveData / Callback / Broadcast / Observer / Coroutine / Dispatcher
```

## Classification Rules

| Rule | Điều kiện | Gán |
|---|---|---|
| R1 – UI | bấm nút, chạm màn hình, cuộn, đổi icon, banner, viền đỏ, dialog | `UI` |
| R2 – Application | điều phối use-case, gom nhiều service, quyết định luồng, reduce sự kiện thành UiState | `Application` |
| R3 – Service | đánh giá luật, kiểm tra quota, quản lý state, chính sách, sở hữu dữ liệu, publish state mình sở hữu | `Service` |
| R4 – Platform | gọi/nhận API Android framework | `Platform` |
| R5 – Backend | xử lý trong Edge Function | `Backend` |
| R6 – External System | Google Play, Supabase, AI provider, người dùng | `External System` |

## Important Notes

- `Publish Guardian Alert` → `Service` (GuardianEngine **sở hữu** alert), không phải "Event Bus/SharedFlow".
- `Save Violation Event` → `Service` (ViolationLogger sở hữu dữ liệu vi phạm), không phải "Database".
- Không gán trách nhiệm theo cơ chế (Room, Flow, DataStore).

### Service Entry Point Rule (lỗi thường gặp)

`Receive [Operation] from [Component]` tại entry của một component Service → **`Service`**, không phải `Application`. `Application` chỉ dành cho component **điều phối nhiều service / định tuyến use-case** (ViewModel quyết định gọi UseCase nào). Component Service nhận lời gọi là đã ở trong tầng service: nó thực thi, không điều phối.

Test nhanh: *"Component này đang quyết định gọi service NÀO?"* → Application. *"Đang thực thi service được gọi?"* → Service.

### Component–Responsibility Consistency (BẮT BUỘC)

Responsibility của step phải khớp **Layer của owner** (xem cột "Layer của owner" ở trên):

| Layer owner | Responsibility cho phép |
|---|---|
| `UI` | UI |
| `Presentation` | Application **hoặc** UI (cập nhật UiState hiển thị) |
| `Domain`, `Core` | Service (hoặc Application nếu là UseCase điều phối) |
| `Data` | Service (sở hữu dữ liệu) **hoặc** Platform (adapter bọc API Android — nhưng chỉ khi step thực sự là hành động trên API đó) |
| `Platform` | Platform |
| `Backend` | Backend |
| `External` | External System |

Owner quyết định Responsibility, **không phải đích của lời gọi**: step `Request audio focus from AudioManager` do `LiveEngine` (Domain) khởi tạo là `Service`; chỉ step `Grant audio focus` thuộc `AudioManager` mới là `Platform`.

## Output Format

```markdown
| Step ID | Processing Step | Functional Responsibility |
|---|---|---|
| STEP-01 | Receive Generate Request | UI |
| STEP-02 | Validate Weekly Quota | Service |
| STEP-03 | Call generate-script Edge Function | Service |
| STEP-04 | Execute Script Generation | Backend |
| STEP-05 | Generate Script Text | External System |
| STEP-06 | Refresh Script Editor | UI |
```

## Rejection Criteria

Từ chối nếu: step có nhiều trách nhiệm (quay lại Step 1 tách); trách nhiệm theo cơ chế; UI chứa nghiệp vụ; Backend chứa điều phối UI.

## Self-Check

R1–R4 ở `scenario-components-mapping.md` — Phase 2 Self-Check.
