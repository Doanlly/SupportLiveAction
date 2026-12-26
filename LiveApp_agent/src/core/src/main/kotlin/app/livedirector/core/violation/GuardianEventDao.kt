package app.livedirector.core.violation

/**
 * Non-Unit Dao.
 * Access to the two event tables of the Guardian. Room generates the implementation (CMP-CORE-DB).
 */
public interface GuardianEventDao {
    /** Adds one row to violation_events. */
    public suspend fun insertViolation(entity: ViolationEventEntity)

    /** Adds one row to mandatory_events. */
    public suspend fun insertMandatory(entity: MandatoryEventEntity)

    /** Rows of violation_events of one session. */
    public suspend fun violationsFor(sessionId: String): List<ViolationEventEntity>

    /** Rows of mandatory_events of one session. */
    public suspend fun mandatoryFor(sessionId: String): List<MandatoryEventEntity>

    /** Deletes, in one transaction, the rows of both tables older than [cutoffMs]; returns the number deleted. */
    public suspend fun purgeOlderThan(cutoffMs: Long): Int
}
