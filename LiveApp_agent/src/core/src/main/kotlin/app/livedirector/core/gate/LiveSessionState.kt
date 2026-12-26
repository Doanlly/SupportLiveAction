package app.livedirector.core.gate

/**
 * Non-Unit Model.
 * Live session and its phase (shared_ports section 2, owner F10).
 */
public data class LiveSessionState(val sessionId: String, val phase: SessionPhase, val sinceElapsedMs: Long)
