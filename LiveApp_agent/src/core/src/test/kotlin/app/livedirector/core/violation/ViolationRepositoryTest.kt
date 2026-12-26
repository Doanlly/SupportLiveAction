package app.livedirector.core.violation

import app.livedirector.core.auth.AuthRepository
import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.time.TimeSource
import app.livedirector.matcher.model.SourceLabel
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Mapping, owner stamp, order and purge of the event tables. SYNTHETIC TEST DATA. */
class ViolationRepositoryTest {
    private class Dao : GuardianEventDao {
        val violations = mutableListOf<ViolationEventEntity>()
        val mandatory = mutableListOf<MandatoryEventEntity>()

        override suspend fun insertViolation(entity: ViolationEventEntity) {
            violations.add(entity)
        }

        override suspend fun insertMandatory(entity: MandatoryEventEntity) {
            mandatory.add(entity)
        }

        override suspend fun violationsFor(sessionId: String) = violations.filter { it.sessionId == sessionId }

        override suspend fun mandatoryFor(sessionId: String) = mandatory.filter { it.sessionId == sessionId }

        override suspend fun purgeOlderThan(cutoffMs: Long): Int {
            val before = violations.size + mandatory.size
            violations.removeAll { it.atMs < cutoffMs }
            mandatory.removeAll { it.atMs < cutoffMs }
            return before - violations.size - mandatory.size
        }
    }

    private val dao = Dao()
    private val owner = MutableStateFlow("user-1")
    private val repository = ViolationRepository(
        dao,
        object : AuthRepository {
            override fun ownerId(): StateFlow<String> = owner
        },
        object : TimeSource {
            override fun nowMs(): Long = 5_000

            override fun elapsedNanos(): Long = 0
        },
        object : AppDispatchers {
            override fun main(): CoroutineDispatcher = Dispatchers.Unconfined

            override fun io(): CoroutineDispatcher = Dispatchers.Unconfined

            override fun default(): CoroutineDispatcher = Dispatchers.Unconfined

            override fun matcher(): CoroutineDispatcher = Dispatchers.Unconfined
        },
    )

    private fun violation(atMs: Long, session: String = "s") =
        ViolationEvent(session, "T1", 3, atMs, "cụm giả lập", "gợi ý", 7, SourceLabel.PERSONAL)

    @Test
    fun rowsAreStampedAndReadBackUnchanged() = runBlocking {
        repository.insert(violation(100))
        val row = dao.violations.single()
        assertEquals("user-1", row.ownerId)
        assertEquals(5_000L, row.updatedAtMs)
        assertTrue(row.dirty)
        assertNull(row.deletedAtMs)
        assertEquals("PERSONAL", row.source)
        assertEquals(listOf(violation(100)), repository.eventsFor("s"))
    }

    @Test
    fun eachRowHasItsOwnIdAndTheOwnerOfTheMoment() = runBlocking {
        repository.insert(violation(1))
        owner.value = "guest"
        repository.insert(violation(2))
        assertNotEquals(dao.violations[0].id, dao.violations[1].id)
        assertEquals(listOf("user-1", "guest"), dao.violations.map { it.ownerId })
    }

    @Test
    fun readsAreBySessionOldestFirstWithoutDeletedRows() = runBlocking {
        repository.insert(violation(30))
        repository.insert(violation(10))
        repository.insert(violation(20))
        repository.insert(violation(5, session = "other"))
        dao.violations[2] = dao.violations[2].copy(deletedAtMs = 99)
        assertEquals(listOf(10L, 30L), repository.eventsFor("s").map { it.atMs })
    }

    @Test
    fun mandatoryEventsRoundTripAndPurgeCoversBothTables() = runBlocking {
        val event = MandatoryEvent("s", "M1", MandatoryState.MISSED, 10, 3)
        repository.insertMandatory(event)
        repository.insert(violation(10))
        repository.insert(violation(1_000))
        assertEquals("MISSED", dao.mandatory.single().status)
        assertEquals(listOf(event), repository.mandatoryEventsFor("s"))
        assertEquals(2, repository.purgeOlderThan(1_000))
        assertEquals(listOf(1_000L), repository.eventsFor("s").map { it.atMs })
    }
}
