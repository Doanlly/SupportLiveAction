package app.livedirector.ui.live

import androidx.compose.runtime.Immutable
import kotlinx.collections.immutable.ImmutableList
import kotlinx.collections.immutable.persistentListOf

/** UiState của S10 — GENERATED SKELETON từ bảng UiState của spec. Bất biến, có default (rules/06 §2). */
@Immutable
data class LiveUiState(
    val sentences: ImmutableList<SentenceUi> = persistentListOf(),
    val currentIndex: Int = 0,
    val fontSizeSp: Int = 48,
    val mirror: Boolean = false,
    val elapsedLabel: String = "00:00",
    val remainingLabel: String = "00:00",
    val nextMilestoneLabel: String = "",
    val paused: Boolean = false,
    val fallbackActive: Boolean = false,
    val micLost: Boolean = false,
    val alert: AlertUi? = null,
    val reminderText: String? = null,
    val milestoneText: String? = null,
    val panicPopupText: String? = null,
    val confirmingEnd: Boolean = false,
    val reduceEffects: Boolean = false,
)

@Immutable
data class SentenceUi(
    val id: String,
    val text: String,
)

@Immutable
data class AlertUi(
    val severity: Int,
    val spoken: String,
    val suggestion: String,
)

/** Hành động người dùng UI → ViewModel (spec §UiEvent). */
sealed interface LiveUiEvent {
    data object PauseToggleClicked : LiveUiEvent
    data object EndRequested : LiveUiEvent
    data object EndConfirmed : LiveUiEvent
    data object EndCancelled : LiveUiEvent
    data class PanicClicked(val slot: Int) : LiveUiEvent
    data object PanicDismissed : LiveUiEvent
    data object MilestoneDone : LiveUiEvent
    data object MilestoneSkipped : LiveUiEvent
    data object FallbackBackSentence : LiveUiEvent
    data object FallbackForwardSentence : LiveUiEvent
    data object FallbackPauseHold : LiveUiEvent
}

/** Sự kiện MỘT LẦN ViewModel → UI (spec §UiEffect): điều hướng, rung, thông báo. */
sealed interface LiveUiEffect {
    data class NavigateToReport(val sessionId: String) : LiveUiEffect
    data class Vibrate(val durationMs: Long) : LiveUiEffect
    data object PlayMilestoneCue : LiveUiEffect
}
