package app.livedirector.core.violation

/**
 * Non-Unit Model.
 * Row of table violation_events. Local only, never synchronised. Room annotations are added with CMP-CORE-DB.
 */
public data class ViolationEventEntity(
    val id: String,
    val sessionId: String,
    val entryId: String,
    val severity: Int,
    val matchedText: String,
    val replacement: String?,
    val elapsedSec: Int,
    val atMs: Long,
    val source: String,
    val ownerId: String,
    val updatedAtMs: Long,
    val deletedAtMs: Long?,
    val dirty: Boolean,
)
