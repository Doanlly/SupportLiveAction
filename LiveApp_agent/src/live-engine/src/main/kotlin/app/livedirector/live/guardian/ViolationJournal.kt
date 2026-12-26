package app.livedirector.live.guardian

import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.core.violation.ViolationEvent

/**
 * Non-Unit Interface.
 * Asynchronous event log of the armed session. Owned by the domain, implemented by ViolationLogger.
 */
public interface ViolationJournal {
    /** Opens the queue of a session and removes technical log files older than [retentionCutoffMs]. */
    public fun start(retentionCutoffMs: Long)

    /** Queues a violation event without waiting for the disk. */
    public suspend fun record(event: ViolationEvent)

    /** Queues a mandatory event without waiting for the disk. */
    public suspend fun recordMandatory(event: MandatoryEvent)

    /** Closes the queue and waits for the queued events to be written. */
    public suspend fun flush()

    public companion object {
        /** How long technical log files are kept: 30 days. */
        public const val TECH_LOG_RETENTION_MS: Long = 30L * 24 * 60 * 60 * 1000
    }
}
