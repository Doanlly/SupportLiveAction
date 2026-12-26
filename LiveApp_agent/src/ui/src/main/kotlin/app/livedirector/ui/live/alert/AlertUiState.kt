package app.livedirector.ui.live.alert

/**
 * Non-Unit Model.
 * What the Guardian pane of screen S10 shows.
 *
 * @property warningsOff true shows the fixed line that says the forbidden-phrase warnings are off.
 */
public data class AlertUiState(
    val border: BorderUi? = null,
    val banner: BannerUi? = null,
    val card: ReminderCardUi? = null,
    val warningsOff: Boolean = false,
)
