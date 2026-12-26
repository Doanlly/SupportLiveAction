package app.livedirector.ui.live.alert

import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.violation.MandatoryState
import app.livedirector.live.guardian.AlertKind
import app.livedirector.live.guardian.GuardianAlert
import app.livedirector.live.guardian.GuardianEngine
import app.livedirector.live.guardian.MandatoryStatus
import app.livedirector.matcher.model.SourceLabel
import javax.inject.Inject
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** SIG_GuardianUi_006: severity shown with the red border. */
private const val SEVERE = 3
/** SIG_GuardianUi_001: red border time. */
private const val BORDER_MS = 3_000L
/** SIG_GuardianUi_002: severity 3 banner time. */
private const val BANNER_HIGH_MS = 5_000L
/** SIG_GuardianUi_003: severity 2 banner time. */
private const val BANNER_MEDIUM_MS = 3_000L
/** SIG_GuardianUi_004: ticked card time. */
private const val CARD_DONE_MS = 3_000L

/**
 * Reduces the alerts, the mandatory status and the warnings-off flag of the Guardian to [AlertUiState] and runs the
 * display timers. All its state is used on the main dispatcher.
 *
 * Unit ID: `CMP_UI_UT_001`
 */
public class GuardianPresenter @Inject constructor(
    private val engine: GuardianEngine,
    private val dispatchers: AppDispatchers,
) {
    private val ui = MutableStateFlow(AlertUiState())
    private var scope: CoroutineScope? = null
    private var borderTimer: Job? = null
    private var bannerTimer: Job? = null
    private var cardTimer: Job? = null

    /**
     * Method ID: `CMP_UI_UT_001_MT_001`
     */
    public fun state(): StateFlow<AlertUiState> = ui.asStateFlow()

    /**
     * Method ID: `CMP_UI_UT_001_MT_002`
     */
    public fun onEvent(event: AlertUiEvent) {
        when (event) {
            is AlertUiEvent.PaneAttached -> attach()
            AlertUiEvent.PaneDetached -> detach()
        }
    }

    /**
     * Method ID: `CMP_UI_UT_001_MT_003`
     */
    private fun attach() {
        detach()
        val running = CoroutineScope(SupervisorJob() + dispatchers.main())
        scope = running
        running.launch(start = CoroutineStart.UNDISPATCHED) { engine.alerts().collect { onAlert(it) } }
        running.launch(start = CoroutineStart.UNDISPATCHED) { engine.mandatoryStatus().collect { onStatus(it) } }
        running.launch(start = CoroutineStart.UNDISPATCHED) {
            engine.warningsOff().collect { off -> ui.update { it.copy(warningsOff = off) } }
        }
    }

    /**
     * Stops the collectors and timers. An unticked reminder card is kept, because no new one comes while it is open.
     *
     * Method ID: `CMP_UI_UT_001_MT_004`
     */
    private fun detach() {
        scope?.cancel()
        scope = null
        borderTimer = null
        bannerTimer = null
        cardTimer = null
        ui.update { previous -> AlertUiState(card = previous.card?.takeUnless { it.checked }) }
    }

    /**
     * Method ID: `CMP_UI_UT_001_MT_005`
     */
    private fun onAlert(alert: GuardianAlert) {
        when (alert.kind) {
            AlertKind.FORBIDDEN -> showForbidden(alert)
            AlertKind.MANDATORY_REMINDER -> showReminder(alert)
        }
    }

    /**
     * A new alert replaces the banner. A severity 2 alert leaves a running border alone.
     *
     * Method ID: `CMP_UI_UT_001_MT_006`
     */
    private fun showForbidden(alert: GuardianAlert) {
        val severe = alert.severity >= SEVERE
        val style = if (severe) BannerStyle.SEVERITY_3 else BannerStyle.SEVERITY_2
        val personal = alert.source == SourceLabel.PERSONAL
        val banner = BannerUi(alert.alertId, style, alert.phrase, alert.replacement, personal)
        ui.update { it.copy(banner = banner, border = if (severe) BorderUi(flashing = true) else it.border) }
        if (severe) borderTimer = restart(borderTimer, BORDER_MS) { it.copy(border = null) }
        val shownFor = if (severe) BANNER_HIGH_MS else BANNER_MEDIUM_MS
        bannerTimer = restart(bannerTimer, shownFor) { it.copy(banner = null) }
    }

    /**
     * Method ID: `CMP_UI_UT_001_MT_007`
     */
    private fun showReminder(alert: GuardianAlert) {
        cardTimer?.cancel()
        ui.update { it.copy(card = ReminderCardUi(alert.entryId, alert.phrase, checked = false)) }
        onStatus(engine.mandatoryStatus().value)
    }

    /**
     * Method ID: `CMP_UI_UT_001_MT_008`
     */
    private fun onStatus(statuses: List<MandatoryStatus>) {
        val card = ui.value.card ?: return
        when (statuses.firstOrNull { it.phraseId == card.phraseId }?.status) {
            MandatoryState.REMINDED -> Unit
            MandatoryState.SAID -> if (!card.checked) {
                ui.update { it.copy(card = card.copy(checked = true)) }
                cardTimer = restart(cardTimer, CARD_DONE_MS) { it.copy(card = null) }
            }
            MandatoryState.MISSED, MandatoryState.PENDING, null -> ui.update { it.copy(card = null) }
        }
    }

    /**
     * Method ID: `CMP_UI_UT_001_MT_009`
     */
    private fun restart(previous: Job?, afterMs: Long, change: (AlertUiState) -> AlertUiState): Job? {
        previous?.cancel()
        return scope?.launch {
            delay(afterMs)
            ui.update(change)
        }
    }
}
