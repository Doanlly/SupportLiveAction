package app.livedirector.live.guardian

import app.livedirector.matcher.model.SourceLabel

/**
 * Non-Unit Model.
 * One forbidden-phrase alert or one reminder card. For a reminder [entryId] is the phrase id, [severity] is 0.
 *
 * @property receivedAtNanos time the ASR text was received; the 300 ms budget is measured from it.
 */
public data class GuardianAlert(
    val alertId: String,
    val entryId: String,
    val phrase: String,
    val replacement: String?,
    val severity: Int,
    val kind: AlertKind,
    val source: SourceLabel,
    val receivedAtNanos: Long,
)
