package app.livedirector.live.log

import app.livedirector.core.violation.ViolationEvent
import app.livedirector.live.testing.GuardianEnv
import app.livedirector.live.testing.SESSION
import app.livedirector.matcher.model.SourceLabel
import java.io.File
import kotlinx.coroutines.CompletableDeferred
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/** Event writer and technical log. SYNTHETIC TEST DATA. */
class GuardianLogTest {
    private lateinit var env: GuardianEnv

    private val logger get() = env.harness.logger
    private val techLog get() = env.harness.techLog
    private val dir get() = env.harness.logDir
    private val day = 86_400_000L

    @Before
    fun setUp() {
        env = GuardianEnv()
    }

    @After
    fun tearDown() {
        env.harness.dao.hang?.complete(Unit)
        env.close()
        assertEquals(emptyList<Throwable>(), env.failures)
    }

    private fun event(id: String) =
        ViolationEvent(SESSION, id, 3, env.time.nowMs(), id, null, 0, SourceLabel.DICTIONARY)

    private fun record(id: String) {
        env.call { logger.record(event(id)) }
    }

    @Test
    fun queuedEventsAreWrittenAndFlushEndsTheWriter() {
        logger.start(0)
        record("a")
        record("b")
        env.call { logger.flush() }
        assertEquals(listOf("a", "b"), env.harness.dao.violations.map { it.entryId })
        record("late")
        assertEquals(2, env.harness.dao.violations.size)
    }

    @Test
    fun aFailedWriteLeavesOneEntryAndTheNextEventIsStillWritten() {
        logger.start(0)
        env.harness.dao.failInserts = true
        record("a")
        env.harness.dao.failInserts = false
        record("b")
        assertEquals(listOf("b"), env.harness.dao.violations.map { it.entryId })
        assertEquals(1, env.harness.techLogLines().size)
    }

    @Test
    fun flushGivesUpAfterTwoSecondsAndTheWriterStillDrains() {
        val hang = CompletableDeferred<Unit>()
        env.harness.dao.hang = hang
        logger.start(0)
        record("a")
        var flushed = false
        runCatching { env.call { logger.flush().also { flushed = true } } }
        env.advance(1_999)
        assertTrue(!flushed)
        env.advance(1)
        assertTrue(flushed)
        hang.complete(Unit)
        env.clock.runCurrent()
        assertEquals(1, env.harness.dao.violations.size)
    }

    private fun entry(atMs: Long) = TechLogEntry("test", "code", atMs)

    @Test
    fun filesOlderThanThirtyDaysAreDeletedAndOthersKept() {
        val now = env.time.nowMs()
        File(dir, "guardian-${now / day - 31}.log").writeText("old\n")
        File(dir, "guardian-${now / day - 30}.log").writeText("still partly inside 30 days\n")
        File(dir, "notes.txt").writeText("keep\n")
        env.call { techLog.write(entry(now)) }
        val names = dir.list().orEmpty().sorted()
        assertEquals(listOf("guardian-${now / day - 30}.log", "guardian-${now / day}.log", "notes.txt"), names)
    }

    @Test
    fun purgeReturnsTheNumberOfFilesDeleted() {
        File(dir, "guardian-1.log").writeText("x\n")
        File(dir, "guardian-2.log").writeText("x\n")
        assertEquals(1, env.call { techLog.purgeOlderThan(2 * day) })
        assertEquals(listOf("guardian-2.log"), dir.list().orEmpty().toList())
    }

    @Test
    fun anUnwritableLogIsCountedAndDoesNotThrow() {
        dir.deleteRecursively()
        dir.writeText("a file where the directory should be")
        env.call { techLog.write(entry(env.time.nowMs())) }
        assertEquals(1, techLog.failedWrites)
        dir.delete()
    }
}
