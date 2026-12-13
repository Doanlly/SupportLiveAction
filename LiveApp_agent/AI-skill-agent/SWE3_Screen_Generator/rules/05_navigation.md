# 05 — Navigation (Navigation Compose)

Nguồn: SRS §5.1 (luồng chính S03 → S04 → S05 → S06 → S07 → S08 → S09 → S10 → S11), §5.2 (trạng thái phiên). Bảng chuyển màn trong spec = **T-FLOW** (`rules/00 §4`); code navigation phải khớp từng dòng T-FLOW.

## 1. Nguyên tắc
1. **Navigation Compose** với route **type-safe** (`@Serializable`), đặt trong `ui/navigation/LdRoute.kt`; tham số chỉ là **ID/kiểu nguyên thủy** (`sessionId: String`), không truyền object/UiState (ASSUMPTION A-UI-NAV-01).
2. Một `NavHost` duy nhất (`LdNavHost`) ở module `ui`; mỗi feature cung cấp `NavGraphBuilder.<feature>Route(...)` (vd `liveRoute`) → mỗi màn đăng ký **một** composable destination = `<Name>Route`.
3. `NavController` **không** vượt qua `Route`: Screen (stateless) nhận lambda `onEvent`; ViewModel **không** giữ `NavController`. ViewModel phát `UiEffect.Navigate…`, `Route` thu thập và gọi lambda điều hướng truyền từ `LdNavHost`.
4. Điều hướng chỉ theo T-FLOW: mỗi `UiEffect.Navigate*` ↔ 1 dòng T-FLOW (cột `Trigger`); thiếu/thừa = `NG` (review R12/R13).

## 2. Mẫu code

```kotlin
// LdRoute.kt
@Serializable data object SessionListRoute
@Serializable data class LiveRoute(val sessionId: String)

// feature/live/LiveNav.kt
fun NavGraphBuilder.liveRoute(onSessionEnded: (String) -> Unit, onExitToList: () -> Unit) {
    composable<LiveRoute> { LiveRoute(onSessionEnded = onSessionEnded, onExitToList = onExitToList) }
}
```
`LiveRoute(...)` (stateful composable) lấy `hiltViewModel()`, `collectAsStateWithLifecycle()`, thu `effects` và gọi lambda (rules/06).

## 3. Back stack theo luồng

| Tình huống | Quy tắc |
|---|---|
| S03→…→S09 | `navigate` thường; Back về màn trước (dữ liệu giữ ở DB/VM, không ở Composable) |
| S09 → S10 | `navigate(LiveRoute)`; **bỏ** S09 khỏi back stack (`popUpTo(S09){inclusive=true}`) để Back không quay lại checklist khi đang live (A-UI-NAV-02) |
| Trong S10 | Back hệ thống bị chặn → `UiEvent.EndRequested` → xác nhận (rules/03 L11); không có thanh điều hướng |
| S10 → S11 | `UiEffect.NavigateToReport(sessionId)`; `popUpTo(S03)` (Live/Rehearsal không còn trong stack) |
| Crash khi LIVE (`RECOVERABLE`) | Mở app → S03 hiện thẻ "Tiếp tục phiên" (FR-LIVE-015) → `navigate(LiveRoute(sessionId))` với `resume = true` đọc từ DB, không từ argument |
| Hết quota Free (30') → ENDED | Live tự phát `UiEffect.NavigateToReport` (hoặc S13 nếu chủ dự án muốn — `T.B.D`) |
| Đăng nhập/Onboarding | Start destination quyết định ở `LdNavHost` từ `AppStartState` (chưa đồng ý/chưa đăng nhập → S01/S02), không if-else trong Screen |

## 4. Deep link / điều hướng ngoài
MVP không có deep link. Mở màn hệ thống (cài đặt pin OEM — NFR-OEM-001, quyền micro) qua `UiEffect.OpenSystemSettings(kind)` → `Route` thực hiện `startActivity` (không trong Screen/ViewModel).

## 5. Trạng thái & rotation
Hướng ngang/dọc đổi không được mất vị trí câu: vị trí nằm ở ViewModel/DB; UI cục bộ (focus, scroll không quan trọng) dùng `rememberSaveable`. Cấu hình `android:configChanges` KHÔNG dùng để né recreate (rules/06 §6).

## 6. Test hợp đồng
Mỗi dòng T-FLOW có ≥ 1 test `NavHost` (SWE.4) hoặc khẳng định trong review: `Trigger` → đích đúng. Spec là nguồn sự thật; không thêm đích ngoài T-FLOW mà không cập nhật spec.
