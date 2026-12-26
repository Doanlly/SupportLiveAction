package app.livedirector.live.guardian

import app.livedirector.core.gate.SessionPhase
import app.livedirector.core.violation.MandatoryState
import app.livedirector.live.testing.GuardianEnv
import app.livedirector.live.testing.SESSION
import app.livedirector.live.testing.TPBVSK
import kotlinx.coroutines.CompletableDeferred
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/** Arm, disarm, phases and the events around them. SYNTHETIC TEST DATA. */
class GuardianEngineLifecycleTest {
    private lateinit var env: GuardianEnv

    private val statuses get() = env.engine.mandatoryStatus().value.map { it.status }
    private val stored get() = env.harness.dao.mandatory.map { it.status }

    @Before
    fun setUp() {
        env = GuardianEnv()
    }

    @After
    fun tearDown() {
        env.close()
        assertEquals(emptyList<Throwable>(), env.failures)
    }

    @Test
    fun unknownSessionFailsAndStaysDisarmed() {
        val error = env.call { env.engine.arm("other") }.exceptionOrNull()
        assertTrue(error is GuardianError.SessionNotFound)
        env.partial("trị dứt điểm")
        assertTrue(env.alerts.isEmpty())
    }

    @Test
    fun unreadableRulesFailAndListenToNothing() {
        env.harness.dictionary.failure = IllegalStateException("broken")
        val error = env.call { env.engine.arm(SESSION) }.exceptionOrNull()
        assertEquals("IllegalStateException", (error as GuardianError.RulesUnavailable).reason)
        assertEquals(0, env.harness.asr.partialFlow.subscriptionCount.value)
        env.harness.dictionary.failure = null
        env.armLive()
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }

    @Test
    fun armWaitsForTheStartGate() {
        val gate = CompletableDeferred<Unit>()
        env.harness.startGate.closed = gate
        var done = false
        val waiting = runCatching { env.call { env.engine.arm(SESSION).also { done = true } } }
        assertTrue(waiting.isFailure)
        assertEquals(0, env.harness.asr.partialFlow.subscriptionCount.value)
        gate.complete(Unit)
        env.clock.runCurrent()
        assertTrue(done)
        assertEquals(1, env.harness.asr.partialFlow.subscriptionCount.value)
    }

    @Test
    fun disarmWhileArmIsLoadingLeavesTheEngineDisarmed() {
        val gate = CompletableDeferred<Unit>()
        env.harness.startGate.closed = gate
        runCatching { env.call { env.engine.arm(SESSION) } }
        runCatching { env.call { env.engine.disarm() } }
        gate.complete(Unit)
        env.clock.runCurrent()
        assertEquals(0, env.harness.asr.partialFlow.subscriptionCount.value)
        env.partial("trị dứt điểm")
        assertTrue(env.alerts.isEmpty())
    }

    @Test
    fun twoOverlappingArmsKeepOneSetOfCollectors() {
        val gate = CompletableDeferred<Unit>()
        env.harness.startGate.closed = gate
        runCatching { env.call { env.engine.arm(SESSION) } }
        runCatching { env.call { env.engine.arm(SESSION) } }
        gate.complete(Unit)
        env.clock.runCurrent()
        assertEquals(1, env.harness.asr.partialFlow.subscriptionCount.value)
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }

    @Test
    fun secondArmReplacesTheFirstCollectors() {
        env.armLive()
        env.call { env.engine.arm(SESSION).getOrThrow() }
        env.clock.runCurrent()
        assertEquals(1, env.harness.asr.partialFlow.subscriptionCount.value)
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }

    @Test
    fun disarmTwiceReleasesEverything() {
        env.armLive()
        env.call { env.engine.disarm() }
        env.call { env.engine.disarm() }
        assertEquals(0, env.harness.asr.partialFlow.subscriptionCount.value)
        assertEquals(0, env.harness.asr.finalFlow.subscriptionCount.value)
    }

    @Test
    fun phaseOfAnotherSessionIsIgnored() {
        env.armLive()
        env.phase(SessionPhase.ENDED, sessionId = "old-session")
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }

    @Test
    fun endedSessionRaisesNothingMore() {
        env.armLive()
        env.phase(SessionPhase.ENDED)
        env.partial("trị dứt điểm")
        env.phase(SessionPhase.LIVE)
        env.partial("trị dứt điểm")
        assertTrue(env.alerts.isEmpty())
    }

    @Test
    fun missedIsRecordedOnceAndStatusSurvivesDisarm() {
        env.armLive()
        env.repeatMilestone()
        env.phase(SessionPhase.ENDED)
        env.call { env.engine.disarm() }
        assertEquals(listOf("REMINDED", "MISSED"), stored)
        assertEquals(listOf(MandatoryState.MISSED), statuses)
    }

    @Test
    fun disarmThatOvertakesThePhaseStillRecordsMissed() {
        env.armLive()
        env.repeatMilestone()
        env.harness.live.to(SessionPhase.ENDED)
        env.call { env.engine.disarm() }
        assertEquals(listOf("REMINDED", "MISSED"), stored)
    }

    @Test
    fun disarmWithoutEndRecordsNoMissed() {
        env.armLive()
        env.repeatMilestone()
        env.call { env.engine.disarm() }
        assertEquals(listOf("REMINDED"), stored)
    }

    @Test
    fun rearmRestoresTheSaidPhraseFromTheStoredEvents() {
        env.armLive()
        env.finalResult(TPBVSK)
        env.call { env.engine.disarm() }
        env.advance(60_000)
        env.armLive()
        assertEquals(listOf(MandatoryState.SAID), statuses)
        env.repeatMilestone()
        assertTrue(env.alerts.isEmpty())
    }

    @Test
    fun milestoneWhileDisarmedIsDropped() {
        env.repeatMilestone()
        env.armLive()
        assertTrue(env.alerts.isEmpty())
        assertEquals(emptyList<String>(), stored)
    }

    @Test
    fun alertsAreNotReplayedToANewCollector() {
        env.armLive()
        env.partial("trị dứt điểm")
        assertEquals(0, env.engine.alerts().replayCache.size)
    }

    @Test
    fun elapsedSecondsCountFromArm() {
        env.armLive()
        env.advance(42_500)
        env.partial("trị dứt điểm")
        val event = env.harness.dao.violations.single()
        assertEquals(42, event.elapsedSec)
        assertEquals(env.time.nowMs(), event.atMs)
    }
}
