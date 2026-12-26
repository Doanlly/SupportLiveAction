package app.livedirector.core.violation

/**
 * Non-Unit Model.
 * One change of a mandatory phrase that is kept for the report: said, reminded or missed.
 */
public data class MandatoryEvent(
    val sessionId: String,
    val phraseId: String,
    val status: MandatoryState,
    val atMs: Long,
    val elapsedSec: Int,
)
