package app.livedirector.live.guardian

import app.livedirector.billing.entitlement.Entitlement
import app.livedirector.live.testing.GuardianEnv
import app.livedirector.live.testing.SESSION
import app.livedirector.matcher.model.Plan
import kotlinx.coroutines.CompletableDeferred
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/** The path from an ASR partial to the alert. SYNTHETIC TEST DATA. */
class PartialAlertPathTest {
    private lateinit var env: GuardianEnv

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

    @Test
    fun alertCarriesTheReceiveTimeAndNeedsNoTimePass() {
        env.armLive()
        val received = env.time.elapsedNanos()
        val before = env.clock.nowMs
        env.partial("bên em trị dứt điểm")
        val alert = env.alerts.single()
        assertEquals(before, env.clock.nowMs)
        assertEquals(received, alert.receivedAtNanos)
        assertEquals(AlertKind.FORBIDDEN, alert.kind)
        assertEquals("T_TRI", alert.entryId)
        assertEquals("1", alert.alertId)
    }

    @Test
    fun aHangingDatabaseDoesNotDelayTheNextAlert() {
        env.harness.dao.hang = CompletableDeferred()
        env.armLive()
        env.partial("trị dứt điểm")
        env.partial("trị dứt điểm, cam kết 100%")
        assertEquals(listOf("T_TRI", "T_CAMKET"), env.alerts.map { it.entryId })
        assertEquals(0, env.harness.dao.violations.size)
        env.harness.dao.hang?.complete(Unit)
        env.clock.runCurrent()
        assertEquals(2, env.harness.dao.violations.size)
    }

    @Test
    fun severityOneNeverReachesTheAlertStream() {
        env.armLive()
        env.partial("siêu rẻ")
        assertTrue(env.alerts.isEmpty())
        assertEquals(1, env.harness.dao.violations.size)
    }

    @Test
    fun freePlanKeepsOnlySeverityThree() {
        env.harness.entitlements.flow.value = Entitlement(Plan.FREE, null, null, false)
        env.armLive()
        env.partial("tốt nhất và siêu rẻ")
        assertTrue(env.alerts.isEmpty())
        assertEquals(0, env.harness.dao.violations.size)
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }

    @Test
    fun nothingIsEvaluatedBeforeArmAndAfterDisarm() {
        env.partial("trị dứt điểm")
        assertTrue(env.alerts.isEmpty())
        env.armLive()
        env.call { env.engine.disarm() }
        env.partial("trị dứt điểm")
        assertTrue(env.alerts.isEmpty())
    }

    @Test
    fun precheckIsAlreadyListening() {
        env.call { env.engine.arm(SESSION).getOrThrow() }
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
    }
}
