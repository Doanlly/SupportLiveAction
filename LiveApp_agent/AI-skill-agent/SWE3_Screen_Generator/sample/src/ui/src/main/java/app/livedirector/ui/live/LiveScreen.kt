package app.livedirector.ui.live

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import app.livedirector.ui.R
import app.livedirector.ui.common.AdaptiveBar
import app.livedirector.ui.common.AdaptiveRow
import app.livedirector.ui.common.AlertBanner
import app.livedirector.ui.common.BlinkBorder
import app.livedirector.ui.common.KeepScreenOnEffect
import app.livedirector.ui.theme.LdTheme
import kotlinx.collections.immutable.persistentListOf

/**
 * S10 — LiveMode. GENERATED SKELETON (tools/gen_layout.py) từ Screen Spec.
 * Chỉ bố cục: stateless, không ViewModel, không nghiệp vụ (rules/06). Hành động → onEvent(LiveUiEvent.X).
 * Nguồn: SRS §4.8 FR-LIVE-002..016, FR-SET-001, §5.2, §6, NFR-A11Y-001
 */
@Composable
fun LiveScreen(
    uiState: LiveUiState,
    onEvent: (LiveUiEvent) -> Unit,
    modifier: Modifier = Modifier,
) {
    KeepScreenOnEffect()
    Box(
        modifier = modifier
            .fillMaxSize()
            .background(LdTheme.colors.background),
    ) {
        // C01 liveRoot — Landscape: nội dung ¦ panic bar phải; portrait: nội dung ¦ panic bar dưới. Giữ sáng màn hình (KeepScreenOnEffect)
        AdaptiveRow(
            modifier = Modifier.fillMaxSize().testTag("S10_liveRoot"),
        ) { itemModifier ->
            // C02 contentArea
            Column(
                modifier = itemModifier.testTag("S10_contentArea"),
            ) {
                // C03 statusStrip — Đồng hồ đạo diễn + nhãn trạng thái
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(8.dp)
                        .testTag("S10_statusStrip"),
                ) {
                    // C04 elapsedText
                    Text(
                        text = stringResource(R.string.live_clock_elapsed_fmt, uiState.elapsedLabel),
                        style = LdTheme.typography.clock,
                        color = LdTheme.colors.onBackground,
                        modifier = Modifier.weight(1f).testTag("S10_elapsedText"),
                    )
                    // C05 remainingText
                    Text(
                        text = stringResource(R.string.live_clock_remaining_fmt, uiState.remainingLabel),
                        style = LdTheme.typography.clock,
                        color = LdTheme.colors.onBackground,
                        modifier = Modifier.weight(1f).testTag("S10_remainingText"),
                    )
                    // C06 nextMilestoneText
                    if (uiState.nextMilestoneLabel.isNotEmpty()) {
                        Text(
                            text = stringResource(R.string.live_clock_next_fmt, uiState.nextMilestoneLabel),
                            style = LdTheme.typography.clock,
                            color = LdTheme.colors.onBackground,
                            modifier = Modifier.weight(1f).testTag("S10_nextMilestoneText"),
                        )
                    }
                    // C07 pausedLabel — Trạng thái PAUSED_MANUAL ¦ PAUSED_INTERRUPTED (icon+chữ, không chỉ màu — ASSUMPTION A-S10-04)
                    if (uiState.paused) {
                        Text(
                            text = stringResource(R.string.live_state_paused),
                            style = LdTheme.typography.label,
                            color = LdTheme.colors.accent,
                            modifier = Modifier.testTag("S10_pausedLabel"),
                        )
                    }
                    // C08 fallbackLabel — Trạng thái FALLBACK
                    if (uiState.fallbackActive) {
                        Text(
                            text = stringResource(R.string.live_state_fallback),
                            style = LdTheme.typography.label,
                            color = LdTheme.colors.accent,
                            modifier = Modifier.testTag("S10_fallbackLabel"),
                        )
                    }
                    // C09 pauseButton
                    IconButton(
                        onClick = { onEvent(LiveUiEvent.PauseToggleClicked) },
                        modifier = Modifier
                            .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                            .testTag("S10_pauseButton"),
                    ) {
                        Icon(
                            imageVector = Icons.Filled.Pause,
                            contentDescription = stringResource(R.string.live_pause_cd),
                            tint = LdTheme.colors.onBackground,
                        )
                    }
                    // C10 endButton — Kết thúc phiên (mở xác nhận C26, không dùng dialog) — ASSUMPTION A-S10-03
                    Button(
                        onClick = { onEvent(LiveUiEvent.EndRequested) },
                        modifier = Modifier
                            .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                            .testTag("S10_endButton"),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = LdTheme.colors.accent,
                            contentColor = LdTheme.colors.onAccent,
                        ),
                    ) {
                        Text(
                            text = stringResource(R.string.live_end),
                            style = LdTheme.typography.button,
                        )
                    }
                }
                // C11 overlayArea — Vùng đọc + các lớp phủ
                Box(
                    modifier = Modifier.weight(1f).testTag("S10_overlayArea"),
                ) {
                    // C12 readingZone
                    LazyColumn(
                        modifier = Modifier
                            .fillMaxSize()
                            .graphicsLayer { scaleX = if (uiState.mirror) -1f else 1f }
                            .testTag("S10_readingZone"),
                    ) {
                        // Hoàn thiện từ TODO(layout): 1 item = 1 câu; đã đọc = readLine, còn lại = onBackground (rules/02 §3).
                        // TODO(perf): thay phép so sánh bằng derivedStateOf theo rules/10 §2.3 khi nối LazyListState ở /generate-screen-logic.
                        itemsIndexed(uiState.sentences, key = { _, sentence -> sentence.id }) { index, sentence ->
                            Text(
                                text = sentence.text,
                                style = LdTheme.typography.teleprompter(uiState.fontSizeSp),
                                color = if (index < uiState.currentIndex) LdTheme.colors.readLine else LdTheme.colors.onBackground,
                            )
                        }
                    }
                    // C13 fallbackGestures
                    if (uiState.fallbackActive) {
                        FallbackGestures(
                            onEvent = onEvent,
                            modifier = Modifier.fillMaxSize().testTag("S10_fallbackGestures"),
                        )
                    }
                    // C14 alertsHost
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .align(Alignment.TopCenter)
                            .testTag("S10_alertsHost"),
                    ) {
                        // C15 alertSev2 — Banner vàng 3 s, không rung (FR-LIVE-006)
                        if (uiState.alert != null && uiState.alert.severity == 2) {
                            AlertBanner(
                                text = stringResource(R.string.live_alert_sev2_fmt, uiState.alert.spoken),
                                tint = LdTheme.colors.accent,
                                onTint = LdTheme.colors.onAccent,
                                filled = true,
                                modifier = Modifier.fillMaxWidth().testTag("S10_alertSev2"),
                            )
                        }
                        // C16 alertSev3 — Nền đen + viền đỏ + chữ trắng, giữ 5 s — ASSUMPTION A-S10-01
                        if (uiState.alert != null && uiState.alert.severity == 3) {
                            AlertBanner(
                                text = stringResource(R.string.live_alert_sev3_fmt, uiState.alert.spoken, uiState.alert.suggestion),
                                tint = LdTheme.colors.danger,
                                onTint = LdTheme.colors.onBackground,
                                filled = false,
                                modifier = Modifier.fillMaxWidth().testTag("S10_alertSev3"),
                            )
                        }
                        // C17 reminderCard — Thẻ xanh dương nhắc câu bắt buộc (FR-LIVE-007)
                        if (uiState.reminderText != null) {
                            AlertBanner(
                                text = stringResource(R.string.live_reminder_fmt, uiState.reminderText),
                                tint = LdTheme.colors.info,
                                onTint = LdTheme.colors.onInfo,
                                filled = true,
                                modifier = Modifier.fillMaxWidth().testTag("S10_reminderCard"),
                            )
                        }
                        // C18 interruptBanner — PAUSED_INTERRUPTED (FR-LIVE-014)
                        if (uiState.micLost) {
                            AlertBanner(
                                text = stringResource(R.string.live_mic_lost),
                                tint = LdTheme.colors.accent,
                                onTint = LdTheme.colors.onAccent,
                                filled = true,
                                modifier = Modifier.fillMaxWidth().testTag("S10_interruptBanner"),
                            )
                        }
                    }
                    // C19 milestoneCard
                    if (uiState.milestoneText != null) {
                        Column(
                            modifier = Modifier
                                .padding(16.dp)
                                .background(LdTheme.colors.background)
                                .align(Alignment.Center)
                                .testTag("S10_milestoneCard"),
                        ) {
                            // C20 milestoneLabel
                            Text(
                                text = stringResource(R.string.live_milestone_fmt, uiState.milestoneText),
                                style = LdTheme.typography.banner,
                                color = LdTheme.colors.onBackground,
                                modifier = Modifier.testTag("S10_milestoneLabel"),
                            )
                            // C21 milestoneDone
                            Button(
                                onClick = { onEvent(LiveUiEvent.MilestoneDone) },
                                modifier = Modifier
                                    .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                                    .testTag("S10_milestoneDone"),
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = LdTheme.colors.accent,
                                    contentColor = LdTheme.colors.onAccent,
                                ),
                            ) {
                                Text(
                                    text = stringResource(R.string.live_milestone_done),
                                    style = LdTheme.typography.button,
                                )
                            }
                            // C22 milestoneSkip
                            OutlinedButton(
                                onClick = { onEvent(LiveUiEvent.MilestoneSkipped) },
                                modifier = Modifier
                                    .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                                    .testTag("S10_milestoneSkip"),
                                border = BorderStroke(2.dp, LdTheme.colors.accent),
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = LdTheme.colors.onBackground),
                            ) {
                                Text(
                                    text = stringResource(R.string.live_milestone_skip),
                                    style = LdTheme.typography.button,
                                )
                            }
                        }
                    }
                    // C23 panicPopup
                    if (uiState.panicPopupText != null) {
                        Column(
                            modifier = Modifier
                                .padding(16.dp)
                                .background(LdTheme.colors.background)
                                .align(Alignment.Center)
                                .testTag("S10_panicPopup"),
                        ) {
                            // C24 panicPopupText — Dữ liệu (không phải chuỗi UI)
                            Text(
                                text = uiState.panicPopupText,
                                style = LdTheme.typography.banner,
                                color = LdTheme.colors.onBackground,
                                modifier = Modifier.testTag("S10_panicPopupText"),
                            )
                            // C25 panicClose — Không đổi vị trí câu (FR-LIVE-011)
                            Button(
                                onClick = { onEvent(LiveUiEvent.PanicDismissed) },
                                modifier = Modifier
                                    .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                                    .testTag("S10_panicClose"),
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = LdTheme.colors.accent,
                                    contentColor = LdTheme.colors.onAccent,
                                ),
                            ) {
                                Text(
                                    text = stringResource(R.string.live_panic_close),
                                    style = LdTheme.typography.button,
                                )
                            }
                        }
                    }
                    // C26 endConfirm
                    if (uiState.confirmingEnd) {
                        Column(
                            modifier = Modifier
                                .padding(16.dp)
                                .background(LdTheme.colors.background)
                                .align(Alignment.Center)
                                .testTag("S10_endConfirm"),
                        ) {
                            // C27 endConfirmTitle
                            Text(
                                text = stringResource(R.string.live_end_confirm_title),
                                style = LdTheme.typography.banner,
                                color = LdTheme.colors.onBackground,
                                modifier = Modifier.testTag("S10_endConfirmTitle"),
                            )
                            // C28 endConfirmYes
                            Button(
                                onClick = { onEvent(LiveUiEvent.EndConfirmed) },
                                modifier = Modifier
                                    .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                                    .testTag("S10_endConfirmYes"),
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = LdTheme.colors.accent,
                                    contentColor = LdTheme.colors.onAccent,
                                ),
                            ) {
                                Text(
                                    text = stringResource(R.string.live_end_confirm_yes),
                                    style = LdTheme.typography.button,
                                )
                            }
                            // C29 endConfirmNo
                            OutlinedButton(
                                onClick = { onEvent(LiveUiEvent.EndCancelled) },
                                modifier = Modifier
                                    .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                                    .testTag("S10_endConfirmNo"),
                                border = BorderStroke(2.dp, LdTheme.colors.accent),
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = LdTheme.colors.onBackground),
                            ) {
                                Text(
                                    text = stringResource(R.string.live_end_confirm_no),
                                    style = LdTheme.typography.button,
                                )
                            }
                        }
                    }
                }
            }
            // C31 panicBar — Cố định cạnh phải (landscape) / dưới (portrait) — ASSUMPTION A-S10-08
            AdaptiveBar(
                thickness = 120.dp,
                modifier = Modifier.testTag("S10_panicBar"),
            ) { itemModifier ->
                // C32 panicQuiet — Nhãn theo loại phiên Bán hàng
                OutlinedButton(
                    onClick = { onEvent(LiveUiEvent.PanicClicked(slot = 1)) },
                    modifier = itemModifier
                        .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                        .testTag("S10_panicQuiet"),
                    border = BorderStroke(2.dp, LdTheme.colors.accent),
                    colors = ButtonDefaults.outlinedButtonColors(contentColor = LdTheme.colors.onBackground),
                ) {
                    Text(
                        text = stringResource(R.string.live_panic_quiet),
                        style = LdTheme.typography.button,
                    )
                }
                // C33 panicTooExpensive
                OutlinedButton(
                    onClick = { onEvent(LiveUiEvent.PanicClicked(slot = 2)) },
                    modifier = itemModifier
                        .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                        .testTag("S10_panicTooExpensive"),
                    border = BorderStroke(2.dp, LdTheme.colors.accent),
                    colors = ButtonDefaults.outlinedButtonColors(contentColor = LdTheme.colors.onBackground),
                ) {
                    Text(
                        text = stringResource(R.string.live_panic_too_expensive),
                        style = LdTheme.typography.button,
                    )
                }
                // C34 panicKeepNewcomers
                OutlinedButton(
                    onClick = { onEvent(LiveUiEvent.PanicClicked(slot = 3)) },
                    modifier = itemModifier
                        .sizeIn(minWidth = LdTheme.dimens.liveTouchMin, minHeight = LdTheme.dimens.liveTouchMin)
                        .testTag("S10_panicKeepNewcomers"),
                    border = BorderStroke(2.dp, LdTheme.colors.accent),
                    colors = ButtonDefaults.outlinedButtonColors(contentColor = LdTheme.colors.onBackground),
                ) {
                    Text(
                        text = stringResource(R.string.live_panic_keep_newcomers),
                        style = LdTheme.typography.button,
                    )
                }
            }
        }
        // C30 alertBorder — Viền đỏ nhấp nháy 2 Hz ≤ 3 Hz, 3 s do VM tắt — ASSUMPTION A-S10-07
        if (uiState.alert != null && uiState.alert.severity == 3) {
            BlinkBorder(
                color = LdTheme.colors.danger,
                borderWidth = 6.dp,
                hz = 2f,
                animate = !uiState.reduceEffects,
                modifier = Modifier.testTag("S10_alertBorder"),
            )
        }
    }
}

/**
 * C13 fallbackGestures (FR-LIVE-004, A-S10-05): chạm nửa trên = lùi 1 câu, nửa dưới = tiến 1 câu, chạm giữ = tạm dừng.
 * Hoàn thiện bởi /generate-screen-from-specs từ stub do gen_layout.py sinh; chỉ phát UiEvent, không logic.
 */
@Composable
private fun FallbackGestures(onEvent: (LiveUiEvent) -> Unit, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier.pointerInput(onEvent) {
            detectTapGestures(
                onTap = { offset ->
                    onEvent(
                        if (offset.y < size.height / 2) LiveUiEvent.FallbackBackSentence else LiveUiEvent.FallbackForwardSentence,
                    )
                },
                onLongPress = { onEvent(LiveUiEvent.FallbackPauseHold) },
            )
        },
    )
}

// ---------- Preview (mỗi UI variant của spec ≥ 1 @Preview — rules/07) ----------

/** Dữ liệu mẫu cho @Preview (câu thoại tiếng Việt; rút gọn còn 6 câu — bản đầy đủ ≥ 20 câu theo rules/07 §1). */
internal object LivePreviewData {
    val base: LiveUiState = LiveUiState(
        sentences = persistentListOf(
            SentenceUi("s1", "Chào mừng cả nhà đã vào phòng live của mình."),
            SentenceUi("s2", "Hôm nay mình giới thiệu dòng sản phẩm chăm sóc da mới."),
            SentenceUi("s3", "Sản phẩm này có ba điểm nổi bật mà mình muốn chia sẻ."),
            SentenceUi("s4", "Điểm đầu tiên là thành phần dịu nhẹ, phù hợp da nhạy cảm."),
            SentenceUi("s5", "Điểm thứ hai là kết cấu mỏng nhẹ, thấm nhanh sau một phút."),
            SentenceUi("s6", "Cả nhà để lại bình luận nếu muốn mình hướng dẫn cách dùng nhé."),
        ),
        currentIndex = 2,
        elapsedLabel = "12:30",
        remainingLabel = "47:30",
        nextMilestoneLabel = "15:00",
    )
}

@Preview(
    name = "LivePreview_Normal_Landscape",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Normal_Landscape() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base, onEvent = { }) }
}

@Preview(
    name = "LivePreview_Normal_Portrait",
    device = "spec:width=411dp,height=891dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Normal_Portrait() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base, onEvent = { }) }
}

@Preview(
    name = "LivePreview_Normal_Font24",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Normal_Font24() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(fontSizeSp = 24), onEvent = { }) }
}

@Preview(
    name = "LivePreview_Normal_Font64",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Normal_Font64() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(fontSizeSp = 64), onEvent = { }) }
}

@Preview(
    name = "LivePreview_PausedManual",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_PausedManual() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(paused = true), onEvent = { }) }
}

@Preview(
    name = "LivePreview_PausedInterrupted",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_PausedInterrupted() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(paused = true, micLost = true), onEvent = { }) }
}

@Preview(
    name = "LivePreview_Fallback",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Fallback() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(fallbackActive = true), onEvent = { }) }
}

@Preview(
    name = "LivePreview_AlertSev2",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_AlertSev2() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(alert = AlertUi(severity = 2, spoken = "cam kết", suggestion = "hỗ trợ")), onEvent = { }) }
}

@Preview(
    name = "LivePreview_AlertSev3Landscape",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_AlertSev3Landscape() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(alert = AlertUi(severity = 3, spoken = "trị dứt điểm", suggestion = "hỗ trợ cải thiện")), onEvent = { }) }
}

@Preview(
    name = "LivePreview_Reminder",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Reminder() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(reminderText = "thực phẩm này không phải là thuốc"), onEvent = { }) }
}

@Preview(
    name = "LivePreview_Milestone",
    device = "spec:width=411dp,height=891dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_Milestone() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(milestoneText = "Giới thiệu sản phẩm 2"), onEvent = { }) }
}

@Preview(
    name = "LivePreview_PanicPopup",
    device = "spec:width=411dp,height=891dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_PanicPopup() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(panicPopupText = "Mình đợi thêm vài bạn vào phòng nhé"), onEvent = { }) }
}

@Preview(
    name = "LivePreview_EndConfirm",
    device = "spec:width=891dp,height=411dp",
    showBackground = true,
    backgroundColor = 0xFF000000,
)
@Composable
private fun LivePreview_EndConfirm() {
    LdTheme { LiveScreen(uiState = LivePreviewData.base.copy(confirmingEnd = true), onEvent = { }) }
}

