package app.livedirector.live.guardian

import app.livedirector.asr.AsrState
import app.livedirector.core.gate.SessionPhase
import app.livedirector.live.testing.GuardianEnv
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/** The "forbidden-phrase warnings are off" flag (A-SP-72, LD_GuardianAlert_UC_001_SC_EXCEPTION_004). */
class WarningsOffTest {
    private lateinit var env: GuardianEnv

    private val off get() = env.engine.warningsOff().value

    @Before
    fun setUp() {
        env = GuardianEnv()
        env.armLive()
    }

    @After
    fun tearDown() {
        env.close()
        assertEquals(emptyList<Throwable>(), env.failures)
    }

    @Test
    fun notShownWhileListening() {
        env.advance(60_000)
        assertFalse(off)
    }

    @Test
    fun liveGapOfTwoSecondsIsNeverShown() {
        val seen = mutableListOf<Boolean>()
        env.asrState(AsrState.RESTARTING)
        repeat(20) {
            env.advance(100)
            seen.add(off)
        }
        env.asrState(AsrState.LISTENING)
        env.advance(5_000)
        assertFalse(seen.any { it })
        assertFalse(off)
    }

    @Test
    fun liveNotListeningOverTwoSecondsIsShownThenRemoved() {
        env.asrState(AsrState.RESTARTING)
        env.advance(2_001)
        assertTrue(off)
        env.asrState(AsrState.LISTENING)
        assertFalse(off)
    }

    @Test
    fun severalNotListeningStatesDoNotRestartTheTwoSeconds() {
        env.asrState(AsrState.RESTARTING)
        env.advance(1_500)
        env.asrState(AsrState.STARTING)
        env.advance(501)
        assertTrue(off)
    }

    @Test
    fun pausedManualFollowsTheSameRule() {
        env.phase(SessionPhase.PAUSED_MANUAL)
        assertFalse(off)
        env.asrState(AsrState.IDLE)
        env.advance(2_000)
        assertFalse(off)
        env.advance(1)
        assertTrue(off)
        env.asrState(AsrState.LISTENING)
        assertFalse(off)
    }

    @Test
    fun fallbackIsShownAtOnceEvenWhenTheAsrListens() {
        env.phase(SessionPhase.FALLBACK)
        assertTrue(off)
        env.phase(SessionPhase.LIVE)
        assertFalse(off)
    }

    @Test
    fun interruptedIsShownAtOnce() {
        env.phase(SessionPhase.PAUSED_INTERRUPTED)
        assertTrue(off)
    }

    @Test
    fun microphoneLost() {
        env.asrState(AsrState.FAILED)
        env.advance(2_001)
        assertTrue(off)
    }

    @Test
    fun notShownBeforeLiveAndClearedByDisarm() {
        env.phase(SessionPhase.PRECHECK)
        env.asrState(AsrState.FAILED)
        env.advance(10_000)
        assertFalse(off)
        env.phase(SessionPhase.LIVE)
        assertTrue(off)
        env.call { env.engine.disarm() }
        assertFalse(off)
    }

    @Test
    fun silenceTimeCountsFromLeavingListeningNotFromEnteringLive() {
        env.phase(SessionPhase.PRECHECK)
        env.asrState(AsrState.RESTARTING)
        env.advance(3_000)
        env.phase(SessionPhase.LIVE)
        assertTrue(off)
    }
}
