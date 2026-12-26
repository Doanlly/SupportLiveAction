package app.livedirector.core.session

import app.livedirector.matcher.model.Platform
import app.livedirector.matcher.model.SessionType

/**
 * Non-Unit Model.
 * Configuration of a session (shared_ports section 2, owner F02).
 */
public data class SessionConfig(
    val sessionId: String,
    val sessionType: SessionType,
    val plannedMinutes: Int,
    val platform: Platform,
    val categories: List<String>,
    val products: List<ProductRef>,
    val sponsored: Boolean,
)
