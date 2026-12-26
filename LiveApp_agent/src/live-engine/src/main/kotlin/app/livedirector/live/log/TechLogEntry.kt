package app.livedirector.live.log

/**
 * Non-Unit Model.
 * One technical log entry. It never holds a matched phrase or ASR text (BR-004).
 */
public data class TechLogEntry(val source: String, val code: String, val atMs: Long)
