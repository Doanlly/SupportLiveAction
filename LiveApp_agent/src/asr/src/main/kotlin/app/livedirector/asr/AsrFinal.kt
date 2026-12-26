package app.livedirector.asr

/**
 * Non-Unit Model.
 * Final ASR text of one utterance (shared_ports section 2).
 */
public data class AsrFinal(val text: String, val receivedAtNanos: Long)
