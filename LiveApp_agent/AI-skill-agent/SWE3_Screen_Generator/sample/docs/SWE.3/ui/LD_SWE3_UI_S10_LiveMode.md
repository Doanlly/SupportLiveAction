# LD_SWE3_UI_S10 — Live Mode (Screen Spec)

> Spec mẫu do `/design-screen-spec` đề xuất (không có tài liệu UI của khách — LIVEAPP_PROFILE §6). Mọi quyết định tự thiết kế là `ASSUMPTION A-S10-nn`, chi tiết ở `QA/LD_SWE3_UI_S10_QA.md`. Status = DRAFT cho tới khi chủ dự án duyệt.

## 1. Metadata

| Key | Value |
|---|---|
| Screen ID | S10 |
| Name | LiveMode |
| Feature | live |
| Composable | LiveScreen |
| Mode | live |
| Orientation | landscape+portrait |
| Status | DRAFT |
| Source | SRS §4.8 FR-LIVE-002..016, FR-SET-001, §5.2, §6, NFR-A11Y-001 |

## 2. Traceability

| Source ID | Requirement | Covered by |
|---|---|---|
| FR-LIVE-002 | Teleprompter cuộn theo giọng nói; câu kế tiếp lên vùng đọc ⅓ trên | C12 |
| FR-LIVE-003 | Smart Pause (trạng thái tạm dừng hiển thị) | C07, C09 |
| FR-LIVE-004 | Fallback cuộn đều WPM; chạm nửa trên/dưới, chạm giữ | C08, C13 |
| FR-LIVE-006 | Cảnh báo severity 2/3 (banner, viền đỏ nhấp nháy ≤ 3 Hz) | C15, C16, C30 |
| FR-LIVE-007 | Thẻ xanh dương nhắc câu bắt buộc | C17 |
| FR-LIVE-008 | Đồng hồ đạo diễn: đã trôi, còn lại, mốc kế tiếp | C04, C05, C06 |
| FR-LIVE-009 | Banner mốc timeline với Xong/Bỏ qua | C19, C20, C21, C22 |
| FR-LIVE-010 | 3 panic button cạnh phải (ngang) / dưới (dọc) | C31, C32, C33, C34 |
| FR-LIVE-011 | Đóng popup panic quay lại đúng câu đang đọc | C23, C24, C25 |
| FR-LIVE-014 | Banner "Mất micro" khi PAUSED_INTERRUPTED | C18 |
| FR-LIVE-016 | Giữ màn hình sáng | C01 |
| FR-SET-001 | Cỡ chữ 24–64 sp, mirror | C12 |
| NFR-A11Y-001 | ≥ 7:1, nhấp nháy ≤ 3 Hz, vùng chạm ≥ 64 dp | C09, C10, C16, C30, C32 |

## 3. Component table

| ID | Parent | Kind | Name | Text | Binds | Event | Visible | Style | Color | Size | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | root | AdaptiveRow | liveRoot | - | - | - | always | - | - | fill | Landscape: nội dung ¦ panic bar phải; portrait: nội dung ¦ panic bar dưới. Giữ sáng màn hình (KeepScreenOnEffect) |
| C02 | C01 | Column | contentArea | - | - | - | always | - | - | weight=1 | |
| C03 | C02 | Row | statusStrip | - | - | - | always | - | - | fillW; pad=8dp | Đồng hồ đạo diễn + nhãn trạng thái |
| C04 | C03 | Text | elapsedText | live_clock_elapsed_fmt | uiState.elapsedLabel | - | always | clock | onBackground | weight=1 | |
| C05 | C03 | Text | remainingText | live_clock_remaining_fmt | uiState.remainingLabel | - | always | clock | onBackground | weight=1 | |
| C06 | C03 | Text | nextMilestoneText | live_clock_next_fmt | uiState.nextMilestoneLabel | - | uiState.nextMilestoneLabel.isNotEmpty() | clock | onBackground | weight=1 | |
| C07 | C03 | Text | pausedLabel | live_state_paused | - | - | uiState.paused | label | accent | - | Trạng thái PAUSED_MANUAL ¦ PAUSED_INTERRUPTED (icon+chữ, không chỉ màu — ASSUMPTION A-S10-04) |
| C08 | C03 | Text | fallbackLabel | live_state_fallback | - | - | uiState.fallbackActive | label | accent | - | Trạng thái FALLBACK |
| C09 | C03 | IconButton | pauseButton | live_pause_cd | - | PauseToggleClicked | always | - | onBackground | min=64dp | icon=Pause. Nút tạm dừng/tiếp tục thay cho cử chỉ chạm giữ — ASSUMPTION A-S10-04, A-S10-09 |
| C10 | C03 | Button | endButton | live_end | - | EndRequested | always | button | accent | min=64dp | Kết thúc phiên (mở xác nhận C26, không dùng dialog) — ASSUMPTION A-S10-03 |
| C11 | C02 | Box | overlayArea | - | - | - | always | - | - | weight=1 | Vùng đọc + các lớp phủ |
| C12 | C11 | LazyColumn | readingZone | - | uiState.sentences | - | always | teleprompter | onBackground | fill | mirror=uiState.mirror. Câu hiện tại neo ⅓ trên; đã đọc = readLine; cỡ = uiState.fontSizeSp (FR-SET-001) |
| C13 | C11 | Custom | fallbackGestures | - | - | FallbackBackSentence ¦ FallbackForwardSentence ¦ FallbackPauseHold | uiState.fallbackActive | - | - | fill | Chạm nửa trên = lùi 1 câu, nửa dưới = tiến 1 câu, chạm giữ = tạm dừng (FR-LIVE-004) — ASSUMPTION A-S10-05 |
| C14 | C11 | Column | alertsHost | - | - | - | always | - | - | fillW | align=TopCenter. Chứa các banner phủ lên vùng đọc, không đẩy chữ |
| C15 | C14 | Banner | alertSev2 | live_alert_sev2_fmt | uiState.alert.spoken | - | uiState.alert != null && uiState.alert.severity == 2 | banner | accent | fillW | Banner vàng 3 s, không rung (FR-LIVE-006) |
| C16 | C14 | Banner | alertSev3 | live_alert_sev3_fmt | uiState.alert.spoken, uiState.alert.suggestion | - | uiState.alert != null && uiState.alert.severity == 3 | banner | danger | fillW | Nền đen + viền đỏ + chữ trắng, giữ 5 s — ASSUMPTION A-S10-01 |
| C17 | C14 | Banner | reminderCard | live_reminder_fmt | uiState.reminderText | - | uiState.reminderText != null | banner | info | fillW | Thẻ xanh dương nhắc câu bắt buộc (FR-LIVE-007) |
| C18 | C14 | Banner | interruptBanner | live_mic_lost | - | - | uiState.micLost | banner | accent | fillW | PAUSED_INTERRUPTED (FR-LIVE-014) |
| C19 | C11 | Column | milestoneCard | - | - | - | uiState.milestoneText != null | - | background | pad=16dp | align=Center. Mốc timeline (FR-LIVE-009) |
| C20 | C19 | Text | milestoneLabel | live_milestone_fmt | uiState.milestoneText | - | always | banner | onBackground | - | |
| C21 | C19 | Button | milestoneDone | live_milestone_done | - | MilestoneDone | always | button | accent | min=64dp | |
| C22 | C19 | Button | milestoneSkip | live_milestone_skip | - | MilestoneSkipped | always | button | background | min=64dp | |
| C23 | C11 | Column | panicPopup | - | - | - | uiState.panicPopupText != null | - | background | pad=16dp | align=Center. Nội dung do domain cấp, đã qua tiền kiểm (FR-LIVE-010) — ASSUMPTION A-S10-06 |
| C24 | C23 | Text | panicPopupText | - | uiState.panicPopupText | - | always | banner | onBackground | - | Dữ liệu (không phải chuỗi UI) |
| C25 | C23 | Button | panicClose | live_panic_close | - | PanicDismissed | always | button | accent | min=64dp | Không đổi vị trí câu (FR-LIVE-011) |
| C26 | C11 | Column | endConfirm | - | - | - | uiState.confirmingEnd | - | background | pad=16dp | align=Center. Xác nhận kết thúc tại chỗ — ASSUMPTION A-S10-03 |
| C27 | C26 | Text | endConfirmTitle | live_end_confirm_title | - | - | always | banner | onBackground | - | |
| C28 | C26 | Button | endConfirmYes | live_end_confirm_yes | - | EndConfirmed | always | button | accent | min=64dp | |
| C29 | C26 | Button | endConfirmNo | live_end_confirm_no | - | EndCancelled | always | button | background | min=64dp | |
| C30 | root | BlinkBorder | alertBorder | - | - | - | uiState.alert != null && uiState.alert.severity == 3 | - | danger | border=6dp; hz=2 | Viền đỏ nhấp nháy 2 Hz ≤ 3 Hz, 3 s do VM tắt — ASSUMPTION A-S10-07 |
| C31 | C01 | AdaptiveBar | panicBar | - | - | - | always | - | - | bar=120dp | Cố định cạnh phải (landscape) / dưới (portrait) — ASSUMPTION A-S10-08 |
| C32 | C31 | Button | panicQuiet | live_panic_quiet | - | PanicClicked(slot = 1) | always | button | background | weight=1; min=64dp | Nhãn theo loại phiên Bán hàng |
| C33 | C31 | Button | panicTooExpensive | live_panic_too_expensive | - | PanicClicked(slot = 2) | always | button | background | weight=1; min=64dp | |
| C34 | C31 | Button | panicKeepNewcomers | live_panic_keep_newcomers | - | PanicClicked(slot = 3) | always | button | background | weight=1; min=64dp | |

## 4. UiState

| Field | Type | Default | Source | Note |
|---|---|---|---|---|
| sentences | ImmutableList<SentenceUi> | persistentListOf() | domain Script | Câu của kịch bản (dữ liệu) |
| currentIndex | Int | 0 | LiveEngine/Matcher | Vị trí câu hiện tại — VM giữ khi mở/đóng panic (FR-LIVE-011) |
| fontSizeSp | Int | 48 | Settings FR-SET-001 | 24..64 bước 4, VM bảo đảm |
| mirror | Boolean | false | Settings FR-SET-001 | Lật gương vùng đọc |
| elapsedLabel | String | "00:00" | LiveEngine | Đã định dạng bởi VM |
| remainingLabel | String | "00:00" | LiveEngine | |
| nextMilestoneLabel | String | "" | Timeline | Rỗng = không có mốc kế |
| paused | Boolean | false | LiveEngine | PAUSED_MANUAL ¦ PAUSED_INTERRUPTED |
| fallbackActive | Boolean | false | LiveEngine | Trạng thái FALLBACK |
| micLost | Boolean | false | LiveEngine | PAUSED_INTERRUPTED |
| alert | AlertUi? | null | Guardian | Cảnh báo hiện tại; VM đưa về null sau 3 s/5 s |
| reminderText | String? | null | Guardian | Câu bắt buộc cần nhắc |
| milestoneText | String? | null | Timeline | Mốc đang đến |
| panicPopupText | String? | null | Panic | Nội dung đã tiền kiểm |
| confirmingEnd | Boolean | false | UI/VM | Đang hỏi xác nhận kết thúc |
| reduceEffects | Boolean | false | PowerManager thermal | NFR-THERM-001: viền tĩnh thay vì nhấp nháy |

### 4.1 Models

| Model | Fields | Note |
|---|---|---|
| SentenceUi | id: String; text: String | |
| AlertUi | severity: Int; spoken: String; suggestion: String | severity ∈ {2, 3} |

## 5. UiEvent

| Event | Payload | Emitted by (Component ID) | Handled by | Note |
|---|---|---|---|---|
| PauseToggleClicked | - | C09 | LiveViewModel.onEvent | |
| EndRequested | - | C10 | LiveViewModel.onEvent | Cũng phát từ BackHandler ở Route |
| EndConfirmed | - | C28 | LiveViewModel.onEvent | |
| EndCancelled | - | C29 | LiveViewModel.onEvent | |
| PanicClicked | slot: Int | C32, C33, C34 | LiveViewModel.onEvent | slot 1..3 |
| PanicDismissed | - | C25 | LiveViewModel.onEvent | |
| MilestoneDone | - | C21 | LiveViewModel.onEvent | Ghi Execution Rate |
| MilestoneSkipped | - | C22 | LiveViewModel.onEvent | |
| FallbackBackSentence | - | C13 | LiveViewModel.onEvent | Cử chỉ nửa trên |
| FallbackForwardSentence | - | C13 | LiveViewModel.onEvent | Cử chỉ nửa dưới |
| FallbackPauseHold | - | C13 | LiveViewModel.onEvent | Chạm giữ |

## 6. UiEffect

| Effect | Payload | Produced when | UI reaction | Note |
|---|---|---|---|---|
| NavigateToReport | sessionId: String | EndConfirmed ¦ hết quota Free 30' | Route gọi lambda điều hướng S11 | T-FLOW #1 |
| Vibrate | durationMs: Long | Severity 3 (200 ms) | Route/service rung | Không rung trong Composable |
| PlayMilestoneCue | - | Đến mốc timeline có âm báo | Route phát "Ting" qua luồng alarm | Tùy chọn người dùng |

## 7. UI variants

| Variant | Condition (UiState) | Visible components | Note |
|---|---|---|---|
| NORMAL | alert == null && !paused && !fallbackActive && !micLost | C01, C02, C03, C04, C05, C06, C09, C10, C11, C12, C31, C32, C33, C34 | Trạng thái LIVE |
| PAUSED_MANUAL | paused && !micLost | C07, C09, C12 | Trạng thái PAUSED_MANUAL |
| PAUSED_INTERRUPTED | paused && micLost | C07, C18, C12 | Trạng thái PAUSED_INTERRUPTED, đồng hồ vẫn chạy |
| FALLBACK | fallbackActive | C08, C13, C12 | Trạng thái FALLBACK |
| ALERT_SEV2 | alert.severity == 2 | C14, C15 | Banner vàng 3 s |
| ALERT_SEV3 | alert.severity == 3 | C14, C16, C30 | Viền đỏ + banner 5 s |
| REMINDER | reminderText != null | C14, C17 | |
| MILESTONE | milestoneText != null | C19, C20, C21, C22 | |
| PANIC_POPUP | panicPopupText != null | C23, C24, C25 | |
| END_CONFIRM | confirmingEnd | C26, C27, C28, C29 | |

## 8. T-FLOW

| # | From Screen | Trigger | Guard | To Screen | Note |
|---|---|---|---|---|---|
| 1 | S10 | UiEffect.NavigateToReport | EndConfirmed ¦ hết quota Free 30' | S11 | popUpTo S03; Live không còn trong back stack |
| 2 | S09 | UiEffect.NavigateToLive | checklist OK ¦ override | S10 | thuộc spec S09; popUpTo S09 inclusive |
| 3 | S03 | UiEvent.ResumeSessionClicked | trạng thái RECOVERABLE | S10 | thuộc spec S03 (FR-LIVE-015); đọc checkpoint từ DB |

## 9. Strings

| Key | vi | Note |
|---|---|---|
| live_clock_elapsed_fmt | Đã trôi %1$s | |
| live_clock_remaining_fmt | Còn lại %1$s | |
| live_clock_next_fmt | Mốc kế: %1$s | |
| live_state_paused | Đang tạm dừng | |
| live_state_fallback | Cuộn theo tốc độ | Fallback WPM |
| live_pause_cd | Tạm dừng hoặc tiếp tục cuộn | contentDescription |
| live_end | Kết thúc | |
| live_alert_sev2_fmt | Lưu ý: %1$s | |
| live_alert_sev3_fmt | Đã nói: %1$s → Hãy nói: %2$s | FR-LIVE-006 |
| live_reminder_fmt | Nhắc: hãy nói %1$s | FR-LIVE-007 |
| live_mic_lost | Mất micro | FR-LIVE-014 |
| live_milestone_fmt | Đến mốc: %1$s | |
| live_milestone_done | Xong | |
| live_milestone_skip | Bỏ qua | |
| live_panic_close | Đóng | |
| live_end_confirm_title | Kết thúc phiên live? | |
| live_end_confirm_yes | Kết thúc | |
| live_end_confirm_no | Tiếp tục live | |
| live_panic_quiet | Phòng vắng | Phiên Bán hàng |
| live_panic_too_expensive | Khách chê đắt | Phiên Bán hàng |
| live_panic_keep_newcomers | Giữ chân người mới | Phiên Bán hàng |

## 10. Preview matrix

| Preview | Variant | Fixture | Device/Orientation |
|---|---|---|---|
| LivePreview_Normal_Landscape | NORMAL | - | landscape |
| LivePreview_Normal_Portrait | NORMAL | - | portrait |
| LivePreview_Normal_Font24 | NORMAL | LivePreviewData.base.copy(fontSizeSp = 24) | landscape |
| LivePreview_Normal_Font64 | NORMAL | LivePreviewData.base.copy(fontSizeSp = 64) | landscape |
| LivePreview_PausedManual | PAUSED_MANUAL | LivePreviewData.base.copy(paused = true) | landscape |
| LivePreview_PausedInterrupted | PAUSED_INTERRUPTED | LivePreviewData.base.copy(paused = true, micLost = true) | landscape |
| LivePreview_Fallback | FALLBACK | LivePreviewData.base.copy(fallbackActive = true) | landscape |
| LivePreview_AlertSev2 | ALERT_SEV2 | LivePreviewData.base.copy(alert = AlertUi(severity = 2, spoken = "cam kết", suggestion = "hỗ trợ")) | landscape |
| LivePreview_AlertSev3Landscape | ALERT_SEV3 | LivePreviewData.base.copy(alert = AlertUi(severity = 3, spoken = "trị dứt điểm", suggestion = "hỗ trợ cải thiện")) | landscape |
| LivePreview_Reminder | REMINDER | LivePreviewData.base.copy(reminderText = "thực phẩm này không phải là thuốc") | landscape |
| LivePreview_Milestone | MILESTONE | LivePreviewData.base.copy(milestoneText = "Giới thiệu sản phẩm 2") | portrait |
| LivePreview_PanicPopup | PANIC_POPUP | LivePreviewData.base.copy(panicPopupText = "Mình đợi thêm vài bạn vào phòng nhé") | portrait |
| LivePreview_EndConfirm | END_CONFIRM | LivePreviewData.base.copy(confirmingEnd = true) | landscape |

## 11. Assumptions

Xem `QA/LD_SWE3_UI_S10_QA.md` (A-S10-01 … A-S10-10).
