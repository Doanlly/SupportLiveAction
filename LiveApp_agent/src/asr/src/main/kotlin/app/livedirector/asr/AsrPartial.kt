package app.livedirector.asr

/**
 * Non-Unit Model.
 * Partial ASR text; [receivedAtNanos] has the origin of TimeSource.elapsedNanos (shared_ports section 2).
 */
public data class AsrPartial(val text: String, val receivedAtNanos: Long)
