package app.livedirector.live.guardian

import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.matcher.model.MandatoryRule

/**
 * Non-Unit Model.
 * What [MandatoryPhraseTracker] needs when a session is armed.
 */
public data class MandatorySetup(
    val rules: List<MandatoryRule>,
    val productCategories: Map<String, String>,
    val restoredEvents: List<MandatoryEvent>,
    val nowMs: Long,
    val nowNanos: Long,
)
