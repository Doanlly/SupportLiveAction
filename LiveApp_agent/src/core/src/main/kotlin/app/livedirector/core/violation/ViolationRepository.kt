package app.livedirector.core.violation

import app.livedirector.core.auth.AuthRepository
import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.time.TimeSource
import app.livedirector.matcher.model.SourceLabel
import java.util.UUID
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.withContext

/**
 * Stores, reads and purges the violation and mandatory events of the sessions.
 *
 * Unit ID: `CMP_CORE_UT_001`
 */
@Singleton
public class ViolationRepository @Inject constructor(
    private val dao: GuardianEventDao,
    private val auth: AuthRepository,
    private val time: TimeSource,
    private val dispatchers: AppDispatchers,
) {
    /**
     * Stores one violation event, stamped with the current owner. A storage error is not caught here.
     *
     * Method ID: `CMP_CORE_UT_001_MT_001`
     */
    public suspend fun insert(event: ViolationEvent) {
        withContext(dispatchers.io()) {
            dao.insertViolation(toViolationEntity(event, auth.ownerId().value, time.nowMs()))
        }
    }

    /**
     * Stores one mandatory event, stamped with the current owner. A storage error is not caught here.
     *
     * Method ID: `CMP_CORE_UT_001_MT_002`
     */
    public suspend fun insertMandatory(event: MandatoryEvent) {
        withContext(dispatchers.io()) {
            dao.insertMandatory(toMandatoryEntity(event, auth.ownerId().value, time.nowMs()))
        }
    }

    /**
     * Violation events of a session, oldest first, without deleted rows.
     *
     * Method ID: `CMP_CORE_UT_001_MT_003`
     */
    public suspend fun eventsFor(sessionId: String): List<ViolationEvent> = withContext(dispatchers.io()) {
        dao.violationsFor(sessionId).filter { it.deletedAtMs == null }.sortedBy { it.atMs }.map { toViolationEvent(it) }
    }

    /**
     * Mandatory events of a session, oldest first, without deleted rows.
     *
     * Method ID: `CMP_CORE_UT_001_MT_004`
     */
    public suspend fun mandatoryEventsFor(sessionId: String): List<MandatoryEvent> = withContext(dispatchers.io()) {
        dao.mandatoryFor(sessionId).filter { it.deletedAtMs == null }.sortedBy { it.atMs }.map { toMandatoryEvent(it) }
    }

    /**
     * Deletes both kinds of events older than [cutoffMs] and returns the number of rows deleted.
     *
     * Method ID: `CMP_CORE_UT_001_MT_005`
     */
    public suspend fun purgeOlderThan(cutoffMs: Long): Int = withContext(dispatchers.io()) {
        dao.purgeOlderThan(cutoffMs)
    }

    /**
     * Method ID: `CMP_CORE_UT_001_MT_006`
     */
    private fun toViolationEntity(event: ViolationEvent, ownerId: String, nowMs: Long): ViolationEventEntity =
        ViolationEventEntity(
            id = UUID.randomUUID().toString(),
            sessionId = event.sessionId,
            entryId = event.entryId,
            severity = event.severity,
            matchedText = event.matchedText,
            replacement = event.replacement,
            elapsedSec = event.elapsedSec,
            atMs = event.atMs,
            source = event.source.name,
            ownerId = ownerId,
            updatedAtMs = nowMs,
            deletedAtMs = null,
            dirty = true,
        )

    /**
     * Method ID: `CMP_CORE_UT_001_MT_007`
     */
    private fun toMandatoryEntity(event: MandatoryEvent, ownerId: String, nowMs: Long): MandatoryEventEntity =
        MandatoryEventEntity(
            id = UUID.randomUUID().toString(),
            sessionId = event.sessionId,
            phraseId = event.phraseId,
            status = event.status.name,
            elapsedSec = event.elapsedSec,
            atMs = event.atMs,
            ownerId = ownerId,
            updatedAtMs = nowMs,
            deletedAtMs = null,
            dirty = true,
        )

    /**
     * Method ID: `CMP_CORE_UT_001_MT_008`
     */
    private fun toViolationEvent(entity: ViolationEventEntity): ViolationEvent = ViolationEvent(
        sessionId = entity.sessionId,
        entryId = entity.entryId,
        severity = entity.severity,
        atMs = entity.atMs,
        matchedText = entity.matchedText,
        replacement = entity.replacement,
        elapsedSec = entity.elapsedSec,
        source = SourceLabel.valueOf(entity.source),
    )

    /**
     * Method ID: `CMP_CORE_UT_001_MT_009`
     */
    private fun toMandatoryEvent(entity: MandatoryEventEntity): MandatoryEvent = MandatoryEvent(
        sessionId = entity.sessionId,
        phraseId = entity.phraseId,
        status = MandatoryState.valueOf(entity.status),
        atMs = entity.atMs,
        elapsedSec = entity.elapsedSec,
    )
}
