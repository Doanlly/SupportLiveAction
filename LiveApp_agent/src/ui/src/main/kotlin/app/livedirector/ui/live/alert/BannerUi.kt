package app.livedirector.ui.live.alert

/**
 * Non-Unit Model.
 * Banner of one alert.
 *
 * @property replacement suggested wording; null shows the said phrase only.
 * @property personalLabel true shows the label of a keyword added by the user.
 */
public data class BannerUi(
    val alertId: String,
    val style: BannerStyle,
    val phrase: String,
    val replacement: String?,
    val personalLabel: Boolean,
)
