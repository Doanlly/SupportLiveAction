package app.livedirector.core.gate

/**
 * Non-Unit Model.
 * Phase of a session (shared_ports section 2, owner F10).
 */
public enum class SessionPhase {
    DRAFT,
    READY,
    PRECHECK,
    LIVE,
    PAUSED_MANUAL,
    PAUSED_INTERRUPTED,
    FALLBACK,
    ENDED,
    REPORTED,
    RECOVERABLE,
}
