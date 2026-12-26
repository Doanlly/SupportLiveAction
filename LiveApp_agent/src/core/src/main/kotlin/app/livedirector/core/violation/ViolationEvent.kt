package app.livedirector.core.violation

import app.livedirector.matcher.model.SourceLabel

/**
 * Non-Unit Model.
 * One prohibited phrase said during a session. It holds the matched phrase only, never a transcript (BR-004).
 */
public data class ViolationEvent(
    val sessionId: String,
    val entryId: String,
    val severity: Int,
    val atMs: Long,
    val matchedText: String,
    val replacement: String?,
    val elapsedSec: Int,
    val source: SourceLabel,
)
