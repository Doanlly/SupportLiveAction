package app.livedirector.core.violation

/**
 * Non-Unit Model.
 * Row of table mandatory_events. Local only, never synchronised. Room annotations are added with CMP-CORE-DB.
 */
public data class MandatoryEventEntity(
    val id: String,
    val sessionId: String,
    val phraseId: String,
    val status: String,
    val elapsedSec: Int,
    val atMs: Long,
    val ownerId: String,
    val updatedAtMs: Long,
    val deletedAtMs: Long?,
    val dirty: Boolean,
)
